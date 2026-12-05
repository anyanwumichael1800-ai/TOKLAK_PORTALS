from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.decorators import school_required
from apps.accounts.models import Invitation, Membership
from apps.core.models import AuditLog


@school_required
def home(request):
    m = request.membership
    school = request.school
    ctx = {"widgets": []}

    if m.has_perm("users.manage"):
        counts = dict(
            Membership.objects.filter(school=school, status=Membership.ACTIVE)
            .values_list("role__name").annotate(n=Count("id")).values_list("role__name", "n")
        )
        ctx["role_counts"] = sorted(counts.items(), key=lambda kv: -kv[1])
        ctx["member_total"] = sum(counts.values())
        ctx["pending_invites"] = Invitation.objects.filter(
            school=school, accepted_at__isnull=True, revoked_at__isnull=True, expires_at__gt=timezone.now()
        ).count()
        ctx["show_people"] = True

    if m.has_perm("audit.view"):
        ctx["recent_activity"] = AuditLog.objects.filter(school=school).select_related("actor")[:8]

    # Quick actions are only offered when the action really exists and the user may do it.
    actions = []
    if m.has_perm("users.manage"):
        actions.append(("Invite a member", "accounts:invitations"))
        actions.append(("Manage members", "accounts:members"))
    if m.has_perm("join.teacher_code") or m.has_perm("join.admin_link"):
        actions.append(("Teacher code & admin link", "accounts:join_codes"))
    if m.has_perm("school.settings"):
        actions.append(("Edit school profile", "accounts:school_profile"))
    actions.append(("My profile", "accounts:profile"))
    ctx["quick_actions"] = actions
    return render(request, "dashboard/home.html", ctx)
