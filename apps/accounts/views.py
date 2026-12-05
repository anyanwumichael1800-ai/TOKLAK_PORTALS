from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.core import audit
from apps.core.audit import _client_ip
from apps.core.email import send_email
from apps.core.integrations import all_statuses
from apps.core.models import AuditLog
from apps.tenants.middleware import clear_active_school, set_active_school
from apps.tenants.models import School

from . import services
from .decorators import require_perm, school_required
from .forms import (AccountFieldsForm, ChangeRoleForm, InvitationForm, LoginForm, ProfileForm,
                    SchoolProfileForm, SchoolRegistrationForm, TeacherCodeForm)
from .models import Invitation, Membership, Role

# ------------------------------------------------------------------ auth


def _rate_key(request, email):
    return f"login-fail:{(email or '').lower()}:{_client_ip(request)}"


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].strip().lower()
        key = _rate_key(request, email)
        attempts = cache.get(key, 0)
        if attempts >= settings.LOGIN_RATE_LIMIT_ATTEMPTS:
            form.add_error(None, "Too many failed attempts. Please wait 15 minutes and try again.")
            audit.record("auth.login_throttled", request=request, metadata={"email": email})
        else:
            user = authenticate(request, username=email, password=form.cleaned_data["password"])
            if user is None:
                cache.set(key, attempts + 1, settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS)
                form.add_error(None, "Incorrect email or password.")
            else:
                cache.delete(key)
                login(request, user)
                audit.record("auth.login", request=request, actor=user)
                nxt = request.GET.get("next", "")
                if nxt.startswith("/") and not nxt.startswith("//"):
                    return redirect(nxt)
                return redirect("dashboard:home")
    return render(request, "accounts/login.html", {"form": form})


@require_POST
def logout_view(request):
    if request.user.is_authenticated:
        audit.record("auth.logout", request=request)
    logout(request)
    return redirect("accounts:login")


def _signup_or_current_user(request, account_form):
    """Return the user who is joining: the logged-in user, or a newly created one."""
    if request.user.is_authenticated:
        return request.user
    user = account_form.create_user()
    return user


def _finish_join(request, user, school, message):
    if not request.user.is_authenticated:
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    set_active_school(request, school)
    messages.success(request, message)
    return redirect("dashboard:home")


# ------------------------------------------------------------------ the four doors

def register_school(request):
    """'Head Admin' door: registers a new school; the registrant becomes its Head Admin."""
    account_form = None if request.user.is_authenticated else AccountFieldsForm(request.POST or None)
    school_form = SchoolRegistrationForm(request.POST or None)
    if request.method == "POST":
        ok = school_form.is_valid() and (account_form is None or account_form.is_valid())
        if ok:
            with transaction.atomic():
                user = _signup_or_current_user(request, account_form)
                d = school_form.cleaned_data
                school = services.provision_school(
                    name=d["school_name"], head_user=user, request=request,
                    email=d["school_email"], phone=d["school_phone"], state=d["state"],
                )
            return _finish_join(request, user, school, f"{school.name} is registered. You are its Head Admin.")
    return render(request, "accounts/register_school.html", {"account_form": account_form, "school_form": school_form})


def join_admin(request, token):
    """'Admin' door: only via the Head Admin's invite link."""
    school = School.objects.filter(admin_invite_token=token, status=School.ACTIVE).first()
    if school is None:
        return render(request, "accounts/join_invalid.html", {"what": "admin invite link"}, status=404)
    account_form = None if request.user.is_authenticated else AccountFieldsForm(request.POST or None)
    if request.method == "POST" and (account_form is None or account_form.is_valid()):
        try:
            with transaction.atomic():
                user = _signup_or_current_user(request, account_form)
                services.join_with_admin_token(user, token, request=request)
        except services.MembershipError as exc:
            messages.error(request, str(exc))
        else:
            return _finish_join(request, user, school, f"Welcome to {school.name}. You joined as Admin.")
    return render(request, "accounts/join_admin.html", {"school": school, "account_form": account_form})


def join_teacher(request):
    """'Teacher' door: needs the school's teacher code."""
    account_form = None if request.user.is_authenticated else AccountFieldsForm(request.POST or None)
    code_form = TeacherCodeForm(request.POST or None)
    if request.method == "POST" and code_form.is_valid() and (account_form is None or account_form.is_valid()):
        try:
            with transaction.atomic():
                user = _signup_or_current_user(request, account_form)
                m = services.join_with_teacher_code(user, code_form.cleaned_data["teacher_code"], request=request)
        except services.MembershipError as exc:
            code_form.add_error("teacher_code", str(exc))
        else:
            return _finish_join(request, user, m.school, f"Welcome to {m.school.name}. You joined as Teacher.")
    return render(request, "accounts/join_teacher.html", {"account_form": account_form, "code_form": code_form})


def parent_info(request):
    """'Parent' door: parents join through an invitation from their school."""
    return render(request, "accounts/parent_info.html")


def accept_invite(request, token):
    inv = Invitation.objects.select_related("school", "role").filter(token=token).first()
    if inv is None or not inv.is_usable or not inv.school.is_active:
        return render(request, "accounts/join_invalid.html", {"what": "invitation"}, status=404)
    if request.user.is_authenticated and request.user.email.lower() != inv.email.lower():
        messages.error(request, f"This invitation is for {inv.email}. Log out and open the link again.")
        return redirect("dashboard:home")
    account_form = None
    if not request.user.is_authenticated:
        account_form = AccountFieldsForm(request.POST or None, initial={"email": inv.email})
    if request.method == "POST" and (account_form is None or account_form.is_valid()):
        if account_form is not None and account_form.cleaned_data["email"] != inv.email.lower():
            account_form.add_error("email", "Use the email address this invitation was sent to.")
        else:
            try:
                with transaction.atomic():
                    user = _signup_or_current_user(request, account_form)
                    services.accept_invitation(user, inv, request=request)
            except services.MembershipError as exc:
                messages.error(request, str(exc))
            else:
                return _finish_join(request, user, inv.school, f"Welcome to {inv.school.name}.")
    return render(request, "accounts/accept_invite.html", {"inv": inv, "account_form": account_form})


# ------------------------------------------------------------------ tenancy

@login_required
def no_school(request):
    if request.school is not None:
        return redirect("dashboard:home")
    return render(request, "accounts/no_school.html", {"suspended": request.school_suspended})


@login_required
@require_POST
def switch_school(request):
    try:
        school_id = int(request.POST.get("school_id", ""))
    except ValueError as exc:
        raise Http404 from exc
    m = Membership.objects.filter(user=request.user, school_id=school_id, status=Membership.ACTIVE,
                                  school__status=School.ACTIVE).select_related("school").first()
    if m is None:
        audit.record("tenant.switch_denied", request=request, metadata={"school_id": school_id})
        raise Http404
    set_active_school(request, m.school)
    audit.record("tenant.switched", request=request, school=m.school)
    return redirect("dashboard:home")


# ------------------------------------------------------------------ settings

@school_required
def settings_home(request):
    return render(request, "accounts/settings_home.html")


@school_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        audit.record("user.profile_updated", request=request, target=request.user)
        messages.success(request, "Profile saved.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})


@require_perm("school.settings")
def school_profile(request):
    school = request.school
    form = SchoolProfileForm(request.POST or None, instance=school)
    if request.method == "POST" and form.is_valid():
        changed = form.changed_data
        form.save()
        audit.record("school.updated", request=request, target=school, summary="School profile updated",
                     metadata={"fields": changed})
        messages.success(request, "School profile saved.")
        return redirect("accounts:school_profile")
    return render(request, "accounts/school_profile.html", {"form": form})


@require_perm("users.manage")
def members(request):
    qs = (Membership.objects.filter(school=request.school, status=Membership.ACTIVE)
          .select_related("user", "role").order_by("-is_head", "role__name", "user__full_name"))
    role_filter = request.GET.get("role", "")
    if role_filter:
        qs = qs.filter(role__key=role_filter)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(user__full_name__icontains=q) | Q(user__email__icontains=q))
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    rows = []
    for m in page:
        try:
            services.check_can_manage(request.membership, m)
            manageable = True
        except services.MembershipError:
            manageable = False
        rows.append((m, manageable))
    return render(request, "accounts/members.html", {
        "page": page, "rows": rows, "roles": Role.objects.filter(school=request.school),
        "role_filter": role_filter, "q": q,
        "role_form": ChangeRoleForm(school=request.school),
    })


def _target_membership(request, pk):
    # Scoped to the verified school: another school's membership id is a 404.
    return get_object_or_404(Membership.objects.select_related("user", "role"),
                             pk=pk, school=request.school, status=Membership.ACTIVE)


@require_perm("users.manage")
@require_POST
def member_remove(request, pk):
    target = _target_membership(request, pk)
    try:
        services.remove_member(actor_membership=request.membership, target_membership=target, request=request)
        messages.success(request, f"{target.user} was removed from the school.")
    except services.MembershipError as exc:
        messages.error(request, str(exc))
    return redirect("accounts:members")


@require_perm("users.manage")
@require_POST
def member_change_role(request, pk):
    target = _target_membership(request, pk)
    form = ChangeRoleForm(request.POST, school=request.school)
    if not form.is_valid():
        messages.error(request, "Choose a valid role.")
        return redirect("accounts:members")
    try:
        services.change_role(actor_membership=request.membership, target_membership=target,
                             new_role=form.cleaned_data["role"], request=request)
        messages.success(request, f"{target.user} is now {form.cleaned_data['role'].name}.")
    except services.MembershipError as exc:
        messages.error(request, str(exc))
    return redirect("accounts:members")


@require_perm("users.manage")
def invitations(request):
    form = InvitationForm(request.POST or None, school=request.school)
    if request.method == "POST" and form.is_valid():
        try:
            inv = services.create_invitation(actor_membership=request.membership, email=form.cleaned_data["email"],
                                             role=form.cleaned_data["role"], request=request)
        except services.MembershipError as exc:
            form.add_error(None, str(exc))
        else:
            link = request.build_absolute_uri(reverse("accounts:accept_invite", args=[inv.token]))
            sent = send_email(inv.email, f"You're invited to {request.school.name} on TOKLAK PORTALS",
                              f"You have been invited to join {request.school.name} as {inv.role.name}.\n\n"
                              f"Accept here (valid 7 days): {link}")
            if sent:
                messages.success(request, f"Invitation emailed to {inv.email}.")
            else:
                messages.warning(request, "Invitation created, but email is not configured, so nothing was sent. "
                                          "Copy the link from the list below and share it yourself.")
            return redirect("accounts:invitations")
    invites = Invitation.objects.filter(school=request.school).select_related("role")[:100]
    return render(request, "accounts/invitations.html", {"form": form, "invites": invites})


@require_perm("users.manage")
@require_POST
def invitation_revoke(request, pk):
    inv = get_object_or_404(Invitation, pk=pk, school=request.school)
    try:
        services.revoke_invitation(actor_membership=request.membership, invitation=inv, request=request)
        messages.success(request, "Invitation revoked.")
    except services.MembershipError as exc:
        messages.error(request, str(exc))
    return redirect("accounts:invitations")


@school_required
def join_codes(request):
    m = request.membership
    can_teacher, can_admin = m.has_perm("join.teacher_code"), m.has_perm("join.admin_link")
    if not (can_teacher or can_admin):
        raise PermissionDenied
    if request.method == "POST":
        which = request.POST.get("rotate")
        if which == "teacher" and can_teacher:
            request.school.rotate_teacher_code()
            audit.record("join.teacher_code_rotated", request=request, target=request.school)
            messages.success(request, "New teacher code created. The old code no longer works.")
        elif which == "admin" and can_admin:
            request.school.rotate_admin_invite()
            audit.record("join.admin_link_rotated", request=request, target=request.school)
            messages.success(request, "New admin invite link created. The old link no longer works.")
        else:
            raise PermissionDenied
        return redirect("accounts:join_codes")
    admin_link = (request.build_absolute_uri(reverse("accounts:join_admin", args=[request.school.admin_invite_token]))
                  if can_admin else None)
    return render(request, "accounts/join_codes.html", {"can_teacher": can_teacher, "admin_link": admin_link})


@require_perm("roles.view")
def roles(request):
    roles_qs = Role.objects.filter(school=request.school).prefetch_related("permissions")
    return render(request, "accounts/roles.html", {"roles": roles_qs})


@require_perm("audit.view")
def audit_log(request):
    qs = AuditLog.objects.filter(school=request.school).select_related("actor")
    action = request.GET.get("action", "").strip()
    if action:
        qs = qs.filter(action__startswith=action)
    page = Paginator(qs, 50).get_page(request.GET.get("page"))
    return render(request, "accounts/audit_log.html", {"page": page, "action": action})


@require_perm("integrations.view")
def integrations(request):
    return render(request, "accounts/integrations.html", {"providers": all_statuses()})
