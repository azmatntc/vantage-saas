# Vantage SaaS — Multi-Tenant Analytics Platform

A production-ready SaaS analytics platform scaffold. Drop in your data, build dashboards, and embed analytics anywhere.

> Built by **Malik Azmat Abbas** | [GitHub](https://github.com/azmatntc) | [LinkedIn](https://www.linkedin.com/in/malik-abbas-a682061ab)

---

## ✨ Features

### Multi-Tenancy
- **Shared DB / Shared Schema** with mandatory `org_id` on every table
- **PostgreSQL RLS** policies as a secondary safety net
- **TenantMiddleware** — reads `X-Org-ID` header on every API request
- **Audit Logs** — every POST/PUT/DELETE captured with user, IP, payload diff

### Authentication & RBAC
- Session + token auth via Django Ninja
- Google / Microsoft SSO via `django-allauth` (OAuth2)
- SAML support stub for Enterprise (Okta / Azure AD)
- 4-tier role matrix: **Owner → Admin → Analyst → Viewer**

| Permission | Owner | Admin | Analyst | Viewer |
|------------|-------|-------|---------|--------|
| Manage Billing | ✅ | ❌ | ❌ | ❌ |
| Delete Data Source | ✅ | ✅ | ❌ | ❌ |
| Create Dashboard | ✅ | ✅ | ✅ | ❌ |
| View Reports | ✅ | ✅ | ✅ | ✅ |

### Data Ingestion
- **CSV uploads** → streamed to S3, processed in 1,000-row Pandas chunks via Celery
- **Schema inference** — samples first 100 rows, guesses types (Date, Decimal, Integer, String)
- **Pydantic v2 validation** — all payloads validated before insertion
- **Webhook & API connectors** (extensible via DataSource config)

### Dashboard Builder
- JSON-config widget system: `area_chart`, `bar_chart`, `pie_chart`, `funnel_chart`, `kpi_card`, `table`
- SQL query templates with `{{filter}}` placeholder interpolation
- Query caching (SHA256 hash → PostgreSQL, 5-min TTL)
- **Embeddable SDK** — PostMessage iframe API for embedding dashboards anywhere

### Observability
- JSON-structured logging to stdout
- Sentry integration (backend + frontend)
- `/health/live` + `/health/ready` endpoints
- Celery task monitoring

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 5 + Django Ninja (type-safe REST) |
| **Task Queue** | Celery 5 + Redis |
| **Database** | PostgreSQL 16 (JSONB, GIN indexes, RLS) |
| **File Storage** | AWS S3 (boto3) |
| **Frontend** | SvelteKit 2 + Skeleton UI + Tailwind CSS |
| **Charts** | Chart.js + svelte-chartjs |
| **Auth** | django-allauth (OAuth2 + SAML stub) |
| **Validation** | Pydantic v2 |
| **DevOps** | Docker Compose, nginx, GitHub Actions |
| **Monitoring** | Sentry |

---

## 🏗 Architecture

```
vantage-saas/
├── backend/
│   ├── core/          # Settings, TenantMiddleware, Organization, AuditLog
│   ├── users/         # Custom User, RBAC, allauth integration
│   ├── ingestion/     # DataSource, RawDataEvent, Celery tasks, Pydantic validators
│   ├── analytics/     # Dashboard, Widget, QueryCache, safe SQL executor
│   ├── api/           # Django Ninja router, schemas, auth
│   └── vantage_backend/  # Django project config
├── frontend/
│   ├── src/lib/
│   │   ├── components/   # Sidebar, StatCard, AreaChart, FunnelChart, FilterBar
│   │   ├── api.js         # Typed API client (X-Org-ID aware)
│   │   └── stores.js      # Svelte stores (user, org, dashboards)
│   ├── src/routes/
│   │   ├── (auth)/       # Login, Signup
│   │   └── (app)/        # Dashboard, Data Sources, Reports, Settings
│   └── src/sdk/
│       └── embed.js       # Embeddable SDK (PostMessage API)
├── docker/
│   ├── nginx.conf
│   └── init.sql          # RLS policies, extensions
├── .github/workflows/
│   └── ci.yml            # Lint → Test → Security → Build → Deploy
└── docker-compose.yml    # 6 services: backend, celery, frontend, postgres, redis, nginx
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.12+

### With Docker (recommended)

```bash
git clone https://github.com/azmatntc/vantage-saas.git
cd vantage-saas
cp .env.example .env

docker-compose up --build

# First-time setup (in another terminal)
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

Open: http://localhost (nginx), http://localhost:3000 (frontend direct), http://localhost:8000/api/docs (Ninja Swagger)

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # edit with your DB credentials
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

# Celery worker (separate terminal)
celery -A vantage_backend worker --loglevel=info
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 🔌 API Quick Reference

All API requests require `X-Org-ID: <uuid>` header (except auth endpoints).

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/login` | None | Login, returns session token |
| GET | `/api/auth/me` | Token | Current user + org |
| GET | `/api/data-sources` | Token | List org data sources |
| POST | `/api/data-sources` | Token | Create data source |
| GET | `/api/dashboards` | Token | List dashboards |
| POST | `/api/dashboards` | Token | Create dashboard |
| GET | `/api/dashboards/{id}` | Token | Dashboard + widgets |
| POST | `/api/dashboards/{id}/widgets` | Token | Add widget |
| POST | `/api/analytics/execute-query` | Token | Run safe SQL query |
| GET | `/health/live` | None | Liveness probe |
| GET | `/health/ready` | None | Readiness probe (DB + Redis) |

Full interactive docs at `/api/docs` (Swagger UI via Django Ninja).

---

## 🔒 Security

- **SQL Injection prevention** — user SQL wrapped in subquery, params always bound (never interpolated)
- **Tenant isolation** — every query filtered by `org_id` at ORM level + RLS policies at DB level
- **CSRF** — Django CSRF middleware active on all state-changing endpoints
- **Audit trail** — all mutations logged to `AuditLog` with IP + payload diff

---

## 📦 Embed SDK

```html
<div id="my-dashboard"></div>
<script src="https://app.vantage.io/sdk/embed.js"></script>
<script>
  VantageSDK.init({
    embedToken: 'your-embed-token-uuid',
    container: '#my-dashboard',
    theme: { primaryColor: '#4F46E5' }
  });
</script>
```

---

## 🌐 Deployment

### Railway / Coolify
Set the env vars from `.env.example` and connect the GitHub repo. The `CI/CD` pipeline builds and pushes images to GHCR automatically on `main` merges.

### AWS (EC2 + RDS + ElastiCache)
1. RDS PostgreSQL 16 for database
2. ElastiCache Redis for Celery broker
3. S3 bucket for CSV uploads
4. EC2 instance running Docker Compose (or ECS for auto-scaling)
5. CloudFront in front of nginx for CDN

---

**Available for freelance/contract work** — Django, PostgreSQL, Svelte, AWS  
📍 Lahore, Pakistan (UTC+5) | [GitHub](https://github.com/azmatntc) | [LinkedIn](https://www.linkedin.com/in/malik-abbas-a682061ab)
