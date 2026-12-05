from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from apps.core import views as core_views

urlpatterns = [
    path("", core_views.landing, name="landing"),
    path("healthz", core_views.healthz, name="healthz"),
    path("app/", include("apps.dashboard.urls")),
    path("app/m/", include("apps.navigation.urls")),
    path("app/students/", include("apps.students.urls")),
    path("app/familylink/", include("apps.familylink.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("platform/", include("apps.platform_admin.urls")),
]

# Django's built-in admin is for emergency data repair only; keep it off unless
# explicitly enabled, and never at a guessable path.
if getattr(settings, "DJANGO_ADMIN_PATH", ""):
    urlpatterns.append(path(settings.DJANGO_ADMIN_PATH, admin.site.urls))
