import json
from django.http import JsonResponse
from .models import Organization


class TenantMiddleware:
    """
    Reads X-Org-ID header on every /api/ request.
    Attaches request.org = Organization instance.
    Returns 400 if header is missing or org not found.
    Skips /admin/, /health/, and non-/api/ paths.
    """
    SKIP_PREFIXES = ('/admin/', '/health/', '/static/', '/media/')
    AUTH_SKIP_PATHS = ('/api/auth/login', '/api/auth/register', '/api/docs', '/api/openapi.json')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info

        # Skip non-API paths entirely
        if any(path.startswith(p) for p in self.SKIP_PREFIXES):
            return self.get_response(request)

        # Only enforce on /api/ routes
        if path.startswith('/api/'):
            # Auth endpoints don't need an org header
            if not any(path.startswith(p) for p in self.AUTH_SKIP_PATHS):
                org_id = request.headers.get('X-Org-ID')
                if not org_id:
                    return JsonResponse(
                        {'error': 'Missing X-Org-ID header', 'code': 'MISSING_ORG_HEADER'},
                        status=400
                    )
                try:
                    request.org = Organization.objects.get(id=org_id, is_active=True)
                except (Organization.DoesNotExist, Exception):
                    return JsonResponse(
                        {'error': 'Organization not found or inactive', 'code': 'INVALID_ORG'},
                        status=400
                    )

        return self.get_response(request)
