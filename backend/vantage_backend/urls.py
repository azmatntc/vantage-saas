from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from django.db import connection
import redis
import os

from api.router import api


def live_view(request):
    return JsonResponse({"status": "ok"})


def ready_view(request):
    checks = {}
    # DB check
    try:
        connection.ensure_connection()
        checks["db"] = "ok"
    except Exception as e:
        checks["db"] = f"error: {e}"

    # Redis check
    try:
        r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        r.ping()
        checks["redis"] = "ok"
    except Exception as e:
        checks["redis"] = f"error: {e}"

    status = 200 if all(v == "ok" for v in checks.values()) else 503
    return JsonResponse({"status": "ready" if status == 200 else "degraded", "checks": checks}, status=status)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
    path("health/live", live_view),
    path("health/ready", ready_view),
]
