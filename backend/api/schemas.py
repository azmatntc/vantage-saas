from uuid import UUID
from typing import Optional, Any
from datetime import datetime
from ninja import Schema


class OrganizationOut(Schema):
    id: UUID
    name: str
    slug: str
    tier: str
    is_active: bool
    created_at: datetime


class UserOut(Schema):
    id: UUID
    email: str
    username: str
    role: str
    avatar_url: str
    org: Optional[OrganizationOut] = None


class LoginIn(Schema):
    email: str
    password: str


class LoginOut(Schema):
    token: str
    user: UserOut


class DataSourceIn(Schema):
    name: str
    source_type: str
    config: dict[str, Any] = {}


class DataSourceOut(Schema):
    id: UUID
    name: str
    source_type: str
    schema_: dict[str, Any] = {}
    status: str
    last_synced_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        fields = {'schema_': 'schema'}


class DashboardIn(Schema):
    name: str
    is_public: bool = False


class DashboardOut(Schema):
    id: UUID
    name: str
    is_public: bool
    embed_token: UUID
    created_at: datetime
    updated_at: datetime


class WidgetIn(Schema):
    widget_type: str
    source_id: UUID
    title: str
    query_template: str
    visual_config: dict[str, Any] = {}
    position: dict[str, Any] = {}


class WidgetOut(Schema):
    id: UUID
    widget_type: str
    title: str
    query_template: str
    visual_config: dict[str, Any]
    position: dict[str, Any]


class QueryIn(Schema):
    sql: str
    params: list[Any] = []
    use_cache: bool = True


class QueryOut(Schema):
    rows: list[dict[str, Any]]
    row_count: int
    cached: bool = False
