"""HTTP Cache-Control and simple global rate-limit middleware."""

import logging
import time

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

logger = logging.getLogger("portfolio.ratelimit")

_PERIOD_SECONDS = {
    "s": 1,
    "sec": 1,
    "second": 1,
    "m": 60,
    "min": 60,
    "minute": 60,
    "h": 3600,
    "hr": 3600,
    "hour": 3600,
    "d": 86400,
    "day": 86400,
}


def parse_rate(rate: str | None) -> tuple[int, int] | None:
    """Parse '240/minute' or '10/m' into (max_requests, window_seconds)."""
    if not rate or "/" not in rate:
        return None
    count_raw, period_raw = rate.strip().lower().split("/", 1)
    try:
        limit = int(count_raw.strip())
    except ValueError:
        return None
    window = _PERIOD_SECONDS.get(period_raw.strip())
    if limit <= 0 or not window:
        return None
    return limit, window


def get_client_ip(request) -> str:
    """Resolve client IP respecting DRF NUM_PROXIES behind reverse proxies."""
    xff = (request.META.get("HTTP_X_FORWARDED_FOR") or "").strip()
    num_proxies = int(settings.REST_FRAMEWORK.get("NUM_PROXIES", 0) or 0)
    if xff and num_proxies > 0:
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if parts:
            idx = max(0, len(parts) - num_proxies)
            return parts[idx]
    return (request.META.get("REMOTE_ADDR") or "unknown").strip()


def _check_bucket(scope: str, ident: str, limit: int, window: int) -> tuple[bool, int, int]:
    """Increment fixed-window counter in Django cache. Returns (allowed, remaining, retry_after)."""
    now = int(time.time())
    bucket_id = now // window
    retry_after = max(1, (bucket_id + 1) * window - now)
    cache_key = f"rl:{scope}:{ident}:{bucket_id}"

    # cache.add initializes atomically on Memcached/Redis/LocMem; race fallback sets count.
    if cache.add(cache_key, 1, timeout=window + 5):
        count = 1
    else:
        try:
            count = cache.incr(cache_key)
        except ValueError:
            cache.set(cache_key, 1, timeout=window + 5)
            count = 1

    if count > limit:
        return False, 0, retry_after
    return True, limit - count, retry_after


class GlobalRateLimitMiddleware:
    """Simple IP-based rate limiter with X-RateLimit-* debug headers and env kill-switch."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not getattr(settings, "RATE_LIMIT_ENABLED", True):
            return self.get_response(request)

        # Never throttle static assets or CORS preflight checks.
        if request.method == "OPTIONS" or request.path.startswith(settings.STATIC_URL):
            return self.get_response(request)

        ip = get_client_ip(request)

        # Stricter brute-force limit on admin login POSTs.
        if request.method == "POST" and request.path in ("/admin/login/", "/django-admin/login/"):
            parsed_login = parse_rate(getattr(settings, "ADMIN_LOGIN_RATE_LIMIT", "10/minute"))
            if parsed_login:
                limit, window = parsed_login
                allowed, _, retry_after = _check_bucket("admin_login", ip, limit, window)
                if not allowed:
                    return self._throttled_response(request, "admin_login", ip, limit, retry_after)

        parsed_global = parse_rate(getattr(settings, "GLOBAL_RATE_LIMIT", "240/minute"))
        if not parsed_global:
            return self.get_response(request)

        limit, window = parsed_global
        allowed, remaining, retry_after = _check_bucket("global", ip, limit, window)
        if not allowed:
            return self._throttled_response(request, "global", ip, limit, retry_after)

        response = self.get_response(request)
        response.setdefault("X-RateLimit-Limit", str(limit))
        response.setdefault("X-RateLimit-Remaining", str(remaining))
        return response

    @staticmethod
    def _throttled_response(request, scope: str, ip: str, limit: int, retry_after: int):
        logger.warning(
            "Rate limit exceeded scope=%s ip=%s method=%s path=%s limit=%s retry_after=%ss",
            scope,
            ip,
            request.method,
            request.path,
            limit,
            retry_after,
        )
        resp = JsonResponse(
            {
                "detail": "Too many requests. Please slow down and try again.",
                "scope": scope,
                "limit": limit,
                "retry_after_seconds": retry_after,
            },
            status=429,
        )
        resp["Retry-After"] = str(retry_after)
        resp["X-RateLimit-Limit"] = str(limit)
        resp["X-RateLimit-Remaining"] = "0"
        resp["Cache-Control"] = "no-store"
        return resp


class CacheControlMiddleware:
    """Attach stale-while-revalidate headers on public reads and no-store on sensitive routes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.has_header("Cache-Control"):
            return response

        path = request.path
        if (
            path.startswith("/api/v1/resume/")
            or path.startswith("/api/v1/contact/")
            or path.startswith("/admin/")
            or path.startswith("/django-admin/")
        ):
            response["Cache-Control"] = "no-store"
            return response

        if request.method in ("GET", "HEAD") and response.status_code == 200:
            if path.startswith("/api/v2/"):
                response["Cache-Control"] = "public, max-age=60, stale-while-revalidate=300"
            elif path.startswith("/api/v1/projects-telemetry/"):
                response["Cache-Control"] = "public, max-age=300, stale-while-revalidate=900"

        return response
