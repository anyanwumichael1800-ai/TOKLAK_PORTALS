"""Business rules for schools, roles and membership. Views call these; they never
change memberships directly. Every consequential change is audited."""
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.core import audit
from apps.navigation.registry import ROLE_TEMPLATES, all_permission_codes
from apps.tenants.models import School

from .models import Invitation, Membership, Permission, Role

HEAD_ROLE = "head_admin"
ADMIN_ROLE = "admin"


class MembershipError(Exception):
    """A rule was broken. The message is safe to show to the user."""


# ---------------------------------------------------------------- permissions

def sync_permissions():
    """Create/refresh Permission rows from the registry. Idempotent."""
    codes = all_permission_codes()
    existing = {p.code: p for p in Permission.objects.filter(code__in=codes)}
    for code, desc in codes.items():
        perm = existing.get(code)
        if perm is None:
            Permission.objects.create(code=code, description=desc)
        elif perm.description != desc:
            perm.description = desc
            perm.save(update_fields=["description"])
    return codes


def sync_system_roles():
    """Additive upgrade for existing schools: give each system role any template
    permission it is missing (e.g. after a new module ships). Never removes a
    permission, so schools' own adjustments survive. Returns count added."""
    perms = {p.code: p for p in Permission.objects.all()}
    added = 0
    for key, tmpl in ROLE_TEMPLATES.items():
        wanted = {perms[c].pk for c in tmpl["permissions"] if c in perms}
        for role in Role.objects.filter(key=key, is_system=True).prefetch_related("permissions"):
            missing = wanted - {p.pk for p in role.permissions.all()}
            if missing:
                role.permissions.add(*missing)
                added += len(missing)
    return added


def create_system_roles(school):
    sync_permissions()
    perms = {p.code: p for p in Permission.objects.all()}
    roles = {}
    for key, tmpl in ROLE_TEMPLATES.items():
        role, _ = Role.objects.get_or_create(
            school=school, key=key, defaults={"name": tmpl["name"], "is_system": True}
        )
        role.permissions.set([perms[c] for c in tmpl["permissions"] if c in perms])
        roles[key] = role
    return roles


# ---------------------------------------------------------------- schools

def _unique_slug(name):
    base = slugify(name)[:60] or "school"
    slug, n = base, 2
    while School.objects.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


@transaction.atomic
def provision_school(*, name, head_user, request=None, **profile):
    """Create a school, its system roles, and the protected Head Admin membership."""
    school = School.objects.create(name=name.strip(), slug=_unique_slug(name), **profile)
    roles = create_system_roles(school)
    Membership.objects.create(user=head_user, school=school, role=roles[HEAD_ROLE], is_head=True)
    audit.record("school.created", request=request, actor=head_user, school=school, target=school,
                 summary=f"School '{school.name}' registered")
    return school


@transaction.atomic
def set_school_status(school, status, *, request):
    if status not in dict(School.STATUS_CHOICES):
        raise MembershipError("Unknown status.")
    old = school.status
    school.status = status
    school.save(update_fields=["status", "updated_at"])
    audit.record(f"school.{status}", request=request, school=school, target=school,
                 summary=f"School status {old} → {status}", metadata={"from": old, "to": status})


# ---------------------------------------------------------------- joining

def _add_membership(user, school, role_key):
    role = Role.objects.get(school=school, key=role_key)
    existing = Membership.objects.filter(user=user, school=school).first()
    if existing is not None:
        if existing.status == Membership.ACTIVE:
            raise MembershipError("You are already a member of this school.")
        raise MembershipError("Your access to this school was removed. Contact the school to be re-added.")
    try:
        return Membership.objects.create(user=user, school=school, role=role)
    except IntegrityError as exc:  # race: two joins at once
        raise MembershipError("You are already a member of this school.") from exc


@transaction.atomic
def join_with_teacher_code(user, code, *, request=None):
    code = (code or "").strip().upper()
    school = School.objects.filter(teacher_join_code=code).first() if code else None
    if school is None:
        raise MembershipError("That teacher code is not valid.")
    if not school.is_active:
        raise MembershipError("This school is not currently active.")
    m = _add_membership(user, school, "teacher")
    audit.record("member.joined", request=request, actor=user, school=school, target=m,
                 summary=f"{user.email} joined as Teacher (teacher code)")
    return m


@transaction.atomic
def join_with_admin_token(user, token, *, request=None):
    school = School.objects.filter(admin_invite_token=token).first() if token else None
    if school is None:
        raise MembershipError("This admin invite link is no longer valid.")
    if not school.is_active:
        raise MembershipError("This school is not currently active.")
    m = _add_membership(user, school, ADMIN_ROLE)
    audit.record("member.joined", request=request, actor=user, school=school, target=m,
                 summary=f"{user.email} joined as Admin (invite link)")
    return m


@transaction.atomic
def accept_invitation(user, invitation, *, request=None):
    inv = Invitation.objects.select_for_update().select_related("school", "role").get(pk=invitation.pk)
    if not inv.is_usable:
        raise MembershipError("This invitation has expired or was already used.")
    if inv.email.lower() != user.email.lower():
        raise MembershipError("This invitation was sent to a different email address.")
    if not inv.school.is_active:
        raise MembershipError("This school is not currently active.")
    existing = Membership.objects.filter(user=user, school=inv.school, status=Membership.ACTIVE).first()
    if existing is not None and (inv.guardian_id or inv.student_id):
        # e.g. a teacher who is also a parent here: keep their role, just link the record.
        m = existing
    else:
        m = _add_membership(user, inv.school, inv.role.key)
    _link_invited_record(user, inv)
    inv.accepted_at = timezone.now()
    inv.save(update_fields=["accepted_at", "updated_at"])
    audit.record("invitation.accepted", request=request, actor=user, school=inv.school, target=m,
                 summary=f"{user.email} accepted invitation as {inv.role.name}")
    return m


def _link_invited_record(user, inv):
    """Attach the new login to the guardian/student record the invitation was for."""
    from apps.familylink.models import Guardian
    from apps.students.models import Student

    if inv.guardian_id:
        g = Guardian.objects.select_for_update().get(pk=inv.guardian_id, school=inv.school)
        if g.user_id and g.user_id != user.pk:
            raise MembershipError("This guardian record is already linked to another account.")
        if Guardian.objects.filter(school=inv.school, user=user).exclude(pk=g.pk).exists():
            raise MembershipError("Your account is already linked to a different guardian record here. "
                                  "Ask the school to merge them.")
        g.user = user
        g.save(update_fields=["user", "updated_at"])
    if inv.student_id:
        s = Student.objects.select_for_update().get(pk=inv.student_id, school=inv.school)
        if s.user_id and s.user_id != user.pk:
            raise MembershipError("This student record is already linked to another account.")
        s.user = user
        s.save(update_fields=["user", "updated_at"])


def create_invitation(*, actor_membership, email, role, request=None, guardian=None, student=None,
                      required_perm="users.manage"):
    _require(actor_membership, required_perm)
    school = actor_membership.school
    if role.school_id != school.pk:
        raise MembershipError("Unknown role.")
    if role.key in (HEAD_ROLE, ADMIN_ROLE):
        raise MembershipError("Admins join through the admin invite link, which only the Head Admin holds.")
    if guardian is not None and (guardian.school_id != school.pk or guardian.user_id):
        raise MembershipError("This guardian already has a login, or belongs to another school.")
    if student is not None and (student.school_id != school.pk or student.user_id):
        raise MembershipError("This student already has a login, or belongs to another school.")
    email = email.strip().lower()
    if not email:
        raise MembershipError("An email address is needed to send an invitation.")
    if guardian is None and student is None and Membership.objects.filter(
            school=school, user__email__iexact=email, status=Membership.ACTIVE).exists():
        raise MembershipError("That person is already a member of this school.")
    # Only one open invitation per record/email: revoke older pending ones.
    pending = Invitation.objects.filter(school=school, accepted_at__isnull=True, revoked_at__isnull=True)
    if guardian is not None:
        pending.filter(guardian=guardian).update(revoked_at=timezone.now())
    elif student is not None:
        pending.filter(student=student).update(revoked_at=timezone.now())
    inv = Invitation.objects.create(school=school, email=email, role=role,
                                    invited_by=actor_membership.user, guardian=guardian, student=student)
    audit.record("invitation.created", request=request, school=actor_membership.school, target=inv,
                 summary=f"Invited {email} as {role.name}")
    return inv


def revoke_invitation(*, actor_membership, invitation, request=None):
    _require(actor_membership, "users.manage")
    if invitation.school_id != actor_membership.school_id:
        raise MembershipError("Unknown invitation.")
    invitation.revoked_at = timezone.now()
    invitation.save(update_fields=["revoked_at", "updated_at"])
    audit.record("invitation.revoked", request=request, school=actor_membership.school, target=invitation,
                 summary=f"Revoked invitation for {invitation.email}")


# ---------------------------------------------------------------- managing members

def _require(membership, code):
    if membership is None or not membership.has_perm(code):
        raise MembershipError("You don't have permission to do that.")


def check_can_manage(actor, target):
    """Raise MembershipError unless `actor` may remove or re-role `target`.

    Rules (from the product owner):
      * Nobody can remove or act against the Head Admin.
      * Only the Head Admin can remove or change an Admin.
      * Anyone with users.manage can manage other roles.
      * Nobody manages themselves.
    """
    if actor.school_id != target.school_id:
        raise MembershipError("Unknown member.")
    if target.is_head:
        raise MembershipError("The Head Admin cannot be removed or changed.")
    if actor.pk == target.pk:
        raise MembershipError("You cannot change your own membership.")
    _require(actor, "users.manage")
    if target.role.key == ADMIN_ROLE and not actor.is_head:
        raise MembershipError("Only the Head Admin can remove or change an Admin.")


@transaction.atomic
def remove_member(*, actor_membership, target_membership, request=None):
    target = Membership.objects.select_for_update().select_related("role", "user").get(pk=target_membership.pk)
    check_can_manage(actor_membership, target)
    target.status = Membership.REMOVED
    target.save(update_fields=["status", "updated_at"])
    audit.record("member.removed", request=request, school=actor_membership.school, target=target,
                 summary=f"Removed {target.user.email} ({target.role.name})")


@transaction.atomic
def change_role(*, actor_membership, target_membership, new_role, request=None):
    target = Membership.objects.select_for_update().select_related("role", "user").get(pk=target_membership.pk)
    check_can_manage(actor_membership, target)
    if new_role.school_id != actor_membership.school_id:
        raise MembershipError("Unknown role.")
    if new_role.key == HEAD_ROLE:
        raise MembershipError("There is only one Head Admin per school.")
    if new_role.key == ADMIN_ROLE and not actor_membership.is_head:
        raise MembershipError("Only the Head Admin can make someone an Admin.")
    old = target.role
    target.role = new_role
    target.save(update_fields=["role", "updated_at"])
    audit.record("member.role_changed", request=request, school=actor_membership.school, target=target,
                 summary=f"{target.user.email}: {old.name} → {new_role.name}",
                 metadata={"from": old.key, "to": new_role.key})
