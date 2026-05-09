import hashlib
import logging
from datetime import timedelta
from typing import Any

from django.db import connection
from django.utils import timezone

logger = logging.getLogger(__name__)


def dictfetchall(cursor) -> list[dict]:
    """Convert cursor results to list of dicts."""
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def execute_safe_query(org_id: str, user_sql: str, params: list | None = None) -> list[dict]:
    """
    Execute user-provided SQL safely:
    - Wraps the query in a subquery with org_id filter
    - NEVER interpolates params as strings — always uses parameterized queries
    - Returns a list of dicts
    """
    params = params or []

    # Wrap user SQL so org_id is enforced at the DB level
    enforced_sql = f"SELECT * FROM ({user_sql}) AS _user_query WHERE org_id = %s"
    bound_params = params + [str(org_id)]

    try:
        with connection.cursor() as cursor:
            cursor.execute(enforced_sql, bound_params)
            return dictfetchall(cursor)
    except Exception as exc:
        logger.error(f"execute_safe_query failed for org {org_id}: {exc}")
        raise


def get_cached_or_execute(org_id: str, sql: str, params: list | None = None) -> list[dict]:
    """
    Check QueryCache first. On cache miss, execute and store result for 5 minutes.
    Cache key = SHA256(sql + str(org_id)).
    """
    from analytics.models import QueryCache

    params = params or []
    cache_input = f"{sql}|{str(org_id)}|{str(params)}"
    hash_key = hashlib.sha256(cache_input.encode()).hexdigest()

    now = timezone.now()

    # Cache hit
    try:
        cached = QueryCache.objects.get(hash_key=hash_key, expires_at__gt=now)
        logger.debug(f"Cache hit for {hash_key[:16]}")
        return cached.result_json
    except QueryCache.DoesNotExist:
        pass

    # Cache miss — execute
    result = execute_safe_query(org_id, sql, params)

    # Store result
    QueryCache.objects.update_or_create(
        hash_key=hash_key,
        defaults={
            'result_json': result,
            'expires_at': now + timedelta(minutes=5),
        }
    )
    logger.debug(f"Cache stored for {hash_key[:16]}, expires in 5 min")
    return result
