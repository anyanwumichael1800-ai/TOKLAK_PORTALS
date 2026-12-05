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

    if m.has_perm("students.view"):
        from apps.students.models import Application, Student
        ctx["student_total"] = Student.objects.for_school(school).filter(status=Student.ACTIVE).count()
        if m.has_perm("students.manage"):
            ctx["open_applications"] = Application.objects.for_school(school).filter(
                status__in=[Application.SUBMITTED, Application.REVIEW]).count()
    if m.has_perm("familylink.manage"):
        from apps.familylink.models import Guardian
        ctx["unverified_guardians"] = Guardian.objects.for_school(school).filter(
            verification_status=Guardian.UNVERIFIED).count()

    from apps.familylink.access import guardian_record, own_student_record, visible_children
    if guardian_record(request.user, school) is not None:
        ctx["my_children"] = visible_children(request.user, school)
        ctx["is_guardian"] = True
    ctx["my_student"] = own_student_record(request.user, school)

    if m.has_perm("audit.view"):
        ctx["recent_activity"] = AuditLog.objects.filter(school=school).select_related("actor")[:8]

    # Quick actions are only offered when the action really exists and the user may do it.
    actions = []
    if m.has_perm("users.manage"):
        actions.append(("Invite a member", "accounts:invitations"))
        actions.append(("Manage members", "accounts:members"))
    if m.has_perm("join.teacher_code") or m.has_perm("join.admin_link"):
        actions.append(("Teacher code & admin link", "accounts:join_codes"))
    if m.has_perm("students.manage"):
        actions.insert(0, ("Register a student", "students:create"))
        actions.insert(1, ("Admissions", "students:admissions"))
    if m.has_perm("familylink.manage"):
        actions.insert(2, ("FamilyLink", "familylink:families"))
    if m.has_perm("school.settings"):
        actions.append(("Edit school profile", "accounts:school_profile"))
    actions.append(("My profile", "accounts:profile"))
    ctx["quick_actions"] = actions
    return render(request, "dashboard/home.html", ctx)
