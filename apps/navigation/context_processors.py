from django.urls import reverse

from apps.accounts.models import Membership

from .registry import BUILT, GROUPS, MODULES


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
        if items:
            groups.append({"name": group, "items": items})
    other_schools = (Membership.objects.filter(user=request.user, status=Membership.ACTIVE)
                     .exclude(school=request.school).select_related("school", "role"))
    return {"nav_groups": groups, "other_memberships": other_schools}
