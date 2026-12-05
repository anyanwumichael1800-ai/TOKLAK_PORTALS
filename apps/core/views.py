from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render


def healthz(request):
    """Render health check: confirms the app runs and the database answers."""
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        db_ok = True
    except Exception:  # noqa: BLE001 - report, don't leak details
        db_ok = False
    return JsonResponse({"status": "ok" if db_ok else "degraded", "database": db_ok}, status=200 if db_ok else 503)


def landing(request):
    return render(request, "core/landing.html")
