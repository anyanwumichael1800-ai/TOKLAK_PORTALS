"""Super Admin Console (module 30). Separate from school navigation; requires
User.is_platform_admin. Every state change is audited."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts import services
from apps.accounts.decorators import platform_admin_required
from apps.accounts.models import Membership, User
from apps.core.integrations import all_statuses
from apps.core.models import AuditLog
from apps.tenants.models import School


@platform_admin_required
def overview(request):
    return render(request, "platform_admin/overview.html", {
        "school_total": School.objects.count(),
        "school_active": School.objects.filter(status=School.ACTIVE).count(),
        "school_suspended": School.objects.filter(status=School.SUSPENDED).count(),
        "user_total": User.objects.count(),
        "recent": AuditLog.objects.select_related("school", "actor")[:10],
        "providers": all_statuses(),
    })


@platform_admin_required
def schools(request):
    q = request.GET.get("q", "").strip()
    qs = School.objects.annotate(
        members=Count("memberships", filter=Q(memberships__status=Membership.ACTIVE))
    ).order_by("name")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(slug__icontains=q) | Q(state__icontains=q))
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(request, "platform_admin/schools.html", {"page": page, "q": q})


@platform_admin_required
def school_detail(request, pk):
    school = get_object_or_404(School, pk=pk)
    head = Membership.objects.filter(school=school, is_head=True).select_related("user").first()
    return render(request, "platform_admin/school_detail.html", {
        "school": school, "head": head,
        "members": Membership.objects.filter(school=school, status=Membership.ACTIVE).count(),
        "recent": AuditLog.objects.filter(school=school).select_related("actor")[:15],
    })


@platform_admin_required
@require_POST
def school_set_status(request, pk):
    school = get_object_or_404(School, pk=pk)
    status = request.POST.get("status")
    try:
        services.set_school_status(school, status, request=request)
        messages.success(request, f"{school.name} is now {school.get_status_display().lower()}.")
    except services.MembershipError as exc:
        messages.error(request, str(exc))
    return redirect("platform_admin:school_detail", pk=pk)


@platform_admin_required
def audit(request):
    page = Paginator(AuditLog.objects.select_related("school", "actor"), 50).get_page(request.GET.get("page"))
    return render(request, "platform_admin/audit.html", {"page": page})
