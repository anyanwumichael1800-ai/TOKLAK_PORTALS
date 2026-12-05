from django.urls import reverse

from apps.accounts.models import Membership

from .registry import BUILT, GROUPS, MODULES


def _personal_items(request, group, current):
    """Entries that come from who you ARE in this school (a linked guardian or
    student record), not from your role, e.g. a teacher whose child attends."""
    from types import SimpleNamespace

    from apps.familylink.access import guardian_record, own_student_record

    m = request.membership
    out = []
    if group == "Community" and not m.has_perm("familylink.view") and guardian_record(request.user, request.school):
        url = reverse("familylink:portal")
        out.append({"module": SimpleNamespace(icon="⌂", name="My children", phase=""), "url": url,
                    "ready": True, "active": current.startswith(url)})
    if group == "Overview" and own_student_record(request.user, request.school):
        url = reverse("students:me")
        out.append({"module": SimpleNamespace(icon="☺", name="My record", phase=""), "url": url,
                    "ready": True, "active": current.startswith(url)})
    return out


def navigation(request):
    membership = getattr(request, "membership", None)
    if membership is None:
        return {}
    groups = []
    current = request.path
    for group in GROUPS:
        items = []
        for m in MODULES:
            if m.group != group or not membership.has_perm(m.view_permission):
                continue
            url = reverse(m.url_name) if m.url_name else reverse("navigation:module", args=[m.slug])
            items.append({
                "module": m, "url": url, "ready": bool(m.url_name),
                "active": current.startswith(url) if url != "/" else current == "/",
                "built": m.status == BUILT,
            })
        items.extend(_personal_items(request, group, current))
        if items:
            groups.append({"name": group, "items": items})
    other_schools = (Membership.objects.filter(user=request.user, status=Membership.ACTIVE)
                     .exclude(school=request.school).select_related("school", "role"))
    return {"nav_groups": groups, "other_memberships": other_schools}
