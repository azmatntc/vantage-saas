import logging
from uuid import UUID
from typing import List, Optional

from django.contrib.auth import authenticate, login, logout
from django.http import HttpRequest
from ninja import NinjaAPI, Router
from ninja.security import HttpBearer
from ninja.errors import HttpError

from api.schemas import (
    LoginIn, LoginOut, UserOut,
    DataSourceIn, DataSourceOut,
    DashboardIn, DashboardOut, WidgetIn, WidgetOut,
    QueryIn, QueryOut,
)

logger = logging.getLogger(__name__)


class OrgAuth(HttpBearer):
    """
    Bearer token auth + X-Org-ID header validation.
    Attaches request.auth = user if token is valid.
    The TenantMiddleware already validated X-Org-ID and set request.org.
    """
    def authenticate(self, request, token):
        # Validate session-based auth (simple approach; swap for JWT in production)
        if request.user.is_authenticated:
            return request.user
        return None


org_auth = OrgAuth()

api = NinjaAPI(
    title="Vantage API",
    version="1.0",
    description="Multi-tenant analytics platform API. All routes (except /auth) require X-Org-ID header.",
    docs_url="/docs",
)

# ── Auth Router ──────────────────────────────────────────────────────────────

auth_router = Router(tags=["Auth"])

@auth_router.post("/login", response=LoginOut, auth=None)
def api_login(request: HttpRequest, data: LoginIn):
    user = authenticate(request, username=data.email, password=data.password)
    if not user:
        raise HttpError(401, "Invalid credentials")
    login(request, user)
    # In production, return a JWT token here
    return {"token": "session", "user": user}

@auth_router.post("/logout", auth=None)
def api_logout(request: HttpRequest):
    logout(request)
    return {"message": "Logged out"}

@auth_router.get("/me", response=UserOut, auth=org_auth)
def me(request: HttpRequest):
    return request.user

api.add_router("/auth", auth_router)

# ── Data Sources Router ───────────────────────────────────────────────────────

ds_router = Router(tags=["Data Sources"])

@ds_router.get("/", response=List[DataSourceOut], auth=org_auth)
def list_data_sources(request: HttpRequest):
    from ingestion.models import DataSource
    return list(DataSource.objects.filter(org=request.org))

@ds_router.post("/", response=DataSourceOut, auth=org_auth)
def create_data_source(request: HttpRequest, data: DataSourceIn):
    from ingestion.models import DataSource
    if not request.user.has_permission('create_dashboard'):  # reuse as "manage sources"
        raise HttpError(403, "Insufficient permissions")
    source = DataSource.objects.create(org=request.org, **data.dict())
    return source

@ds_router.get("/{source_id}", response=DataSourceOut, auth=org_auth)
def get_data_source(request: HttpRequest, source_id: UUID):
    from ingestion.models import DataSource
    try:
        return DataSource.objects.get(id=source_id, org=request.org)
    except DataSource.DoesNotExist:
        raise HttpError(404, "Data source not found")

@ds_router.delete("/{source_id}", auth=org_auth)
def delete_data_source(request: HttpRequest, source_id: UUID):
    from ingestion.models import DataSource
    if not request.user.has_permission('delete_data_source'):
        raise HttpError(403, "Insufficient permissions")
    deleted, _ = DataSource.objects.filter(id=source_id, org=request.org).delete()
    if not deleted:
        raise HttpError(404, "Data source not found")
    return {"message": "Deleted"}

api.add_router("/data-sources", ds_router)

# ── Dashboards Router ─────────────────────────────────────────────────────────

dash_router = Router(tags=["Dashboards"])

@dash_router.get("/", response=List[DashboardOut], auth=org_auth)
def list_dashboards(request: HttpRequest):
    from analytics.models import Dashboard
    return list(Dashboard.objects.filter(org=request.org))

@dash_router.post("/", response=DashboardOut, auth=org_auth)
def create_dashboard(request: HttpRequest, data: DashboardIn):
    from analytics.models import Dashboard
    if not request.user.has_permission('create_dashboard'):
        raise HttpError(403, "Insufficient permissions")
    return Dashboard.objects.create(org=request.org, created_by=request.user, **data.dict())

@dash_router.get("/{dashboard_id}", response=DashboardOut, auth=org_auth)
def get_dashboard(request: HttpRequest, dashboard_id: UUID):
    from analytics.models import Dashboard
    try:
        return Dashboard.objects.get(id=dashboard_id, org=request.org)
    except Dashboard.DoesNotExist:
        raise HttpError(404, "Dashboard not found")

@dash_router.post("/{dashboard_id}/widgets", response=WidgetOut, auth=org_auth)
def add_widget(request: HttpRequest, dashboard_id: UUID, data: WidgetIn):
    from analytics.models import Dashboard, Widget
    from ingestion.models import DataSource
    if not request.user.has_permission('create_dashboard'):
        raise HttpError(403, "Insufficient permissions")
    try:
        dashboard = Dashboard.objects.get(id=dashboard_id, org=request.org)
        source = DataSource.objects.get(id=data.source_id, org=request.org)
    except (Dashboard.DoesNotExist, Exception):
        raise HttpError(404, "Dashboard or data source not found")
    widget_data = data.dict()
    widget_data.pop('source_id')
    return Widget.objects.create(org=request.org, dashboard=dashboard, source=source, **widget_data)

@dash_router.get("/{dashboard_id}/widgets", response=List[WidgetOut], auth=org_auth)
def list_widgets(request: HttpRequest, dashboard_id: UUID):
    from analytics.models import Dashboard, Widget
    try:
        dashboard = Dashboard.objects.get(id=dashboard_id, org=request.org)
    except Dashboard.DoesNotExist:
        raise HttpError(404, "Dashboard not found")
    return list(Widget.objects.filter(dashboard=dashboard))

api.add_router("/dashboards", dash_router)

# ── Analytics Router ──────────────────────────────────────────────────────────

analytics_router = Router(tags=["Analytics"])

@analytics_router.post("/execute-query", response=QueryOut, auth=org_auth)
def execute_query(request: HttpRequest, data: QueryIn):
    from analytics.query_engine import get_cached_or_execute, execute_safe_query
    if not request.user.has_permission('view_reports'):
        raise HttpError(403, "Insufficient permissions")
    try:
        if data.use_cache:
            rows = get_cached_or_execute(str(request.org.id), data.sql, data.params)
            cached = True
        else:
            rows = execute_safe_query(str(request.org.id), data.sql, data.params)
            cached = False
        return {"rows": rows, "row_count": len(rows), "cached": cached}
    except Exception as exc:
        raise HttpError(400, f"Query error: {exc}")

api.add_router("/analytics", analytics_router)
