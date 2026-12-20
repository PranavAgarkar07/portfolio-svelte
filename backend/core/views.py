"""Health check, anonymized resume redirect, and visitor IP analytics endpoints."""

import ipaddress
import json
import re
from urllib.parse import urlparse

from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.models import Count, F, Sum
from django.http import HttpResponseRedirect
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from config.middleware import get_client_ip
from core.geoip import dispatch_ip_geo_lookup
from core.models import BlogVisit, DailyVisit, ResumeClickStat, ResumeSettings, VisitorIP

SAFE_SOURCE_RE = re.compile(r"[^a-z0-9._-]+")


def _normalize_client_ip(request) -> str | None:
    """Extract and validate client IPv4/IPv6 (stripping optional proxy :port suffix)."""
    raw = (get_client_ip(request) or "").strip()
    if not raw or raw == "unknown":
        return None

    candidate = raw
    if candidate.startswith("[") and "]" in candidate:
        candidate = candidate[1 : candidate.index("]")]
    elif candidate.count(":") == 1 and "." in candidate:
        candidate = candidate.split(":", 1)[0]

    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


def extract_anonymized_source(request) -> str:
    """Return sanitized ?source= or referrer hostname only (no IP, no PII, no paths)."""
    raw_source = (request.query_params.get("source") or "").strip().lower()
    if raw_source:
        cleaned = SAFE_SOURCE_RE.sub("-", raw_source).strip("-")[:64]
        return cleaned or "direct"

    referer = (request.META.get("HTTP_REFERER") or "").strip()
    if referer:
        host = (urlparse(referer).hostname or "").lower()
        if host.startswith("www."):
            host = host[4:]
        cleaned = SAFE_SOURCE_RE.sub("-", host).strip("-")[:64]
        if cleaned:
            return cleaned

    return "direct"


class HealthCheckView(APIView):
    """Verify database connectivity without exposing sensitive internals."""

    authentication_classes = []
    permission_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return Response({"status": "ok", "database": "ok"}, status=status.HTTP_200_OK)
        except DatabaseError:
            return Response(
                {"status": "error", "database": "unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class ResumeRedirectView(APIView):
    """Log anonymized source count and redirect to active resume PDF in object storage."""

    authentication_classes = []
    permission_classes = []

    def get(self, request):
        resume_settings = ResumeSettings.load(request_or_site=request)
        doc = resume_settings.active_resume
        if not doc or not doc.file:
            resp = Response(
                {"detail": "Active resume PDF is not configured."},
                status=status.HTTP_404_NOT_FOUND,
            )
            resp["Cache-Control"] = "no-store"
            return resp

        source = extract_anonymized_source(request)
        today = timezone.localdate()
        with transaction.atomic():
            stat, created = ResumeClickStat.objects.get_or_create(
                date=today,
                source=source,
                defaults={"count": 1},
            )
            if not created:
                ResumeClickStat.objects.filter(pk=stat.pk).update(count=F("count") + 1)

        response = HttpResponseRedirect(doc.file.url)
        response["Cache-Control"] = "no-store"
        return response


class BlogVisitTrackView(APIView):
    """Record a simple blog visit beacon ({slug, source}) and return 204."""

    authentication_classes = []
    permission_classes = []

    def post(self, request):
        payload = None
        raw_body = request.body
        if raw_body:
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                payload = None
        if not isinstance(payload, dict):
            payload = request.POST.dict()

        slug = str(payload.get("slug") or "").strip()[:255]
        if not slug:
            resp = Response({"detail": "slug is required."}, status=status.HTTP_400_BAD_REQUEST)
            resp["Cache-Control"] = "no-store"
            return resp

        source = str(payload.get("source") or "").strip()[:64] or "direct"
        BlogVisit.objects.create(slug=slug, source=source)

        resp = Response(status=status.HTTP_204_NO_CONTENT)
        resp["Cache-Control"] = "no-store"
        return resp


class VisitorAnalyticsTrackView(APIView):
    """Record a daily visit linked to the visitor's client IP."""

    authentication_classes = []
    permission_classes = []

    def post(self, request):
        ip = _normalize_client_ip(request)
        if not ip:
            resp = Response(
                {"recorded": False, "detail": "Unable to determine valid client IP."},
                status=status.HTTP_400_BAD_REQUEST,
            )
            resp["Cache-Control"] = "no-store"
            return resp

        raw_path = ""
        if isinstance(request.data, dict):
            raw_path = str(request.data.get("path") or "").strip()
        path = (raw_path or "/")[:255]
        today = timezone.localdate()
        now = timezone.now()

        should_lookup_geo = False
        try:
            with transaction.atomic():
                visitor, v_created = VisitorIP.objects.get_or_create(
                    ip_address=ip,
                    defaults={"total_visits": 1},
                )
                should_lookup_geo = v_created or not visitor.geo_looked_up
                if not v_created:
                    VisitorIP.objects.filter(pk=visitor.pk).update(
                        total_visits=F("total_visits") + 1,
                        last_seen=now,
                    )

                daily, d_created = DailyVisit.objects.get_or_create(
                    date=today,
                    visitor=visitor,
                    defaults={"visit_count": 1, "last_path": path},
                )
                if not d_created:
                    DailyVisit.objects.filter(pk=daily.pk).update(
                        visit_count=F("visit_count") + 1,
                        last_path=path,
                        last_visit_at=now,
                    )
        except IntegrityError:
            # Handle concurrent first-request race safely.
            visitor = VisitorIP.objects.get(ip_address=ip)
            should_lookup_geo = not visitor.geo_looked_up
            VisitorIP.objects.filter(pk=visitor.pk).update(
                total_visits=F("total_visits") + 1,
                last_seen=now,
            )
            daily, d_created = DailyVisit.objects.get_or_create(
                date=today,
                visitor=visitor,
                defaults={"visit_count": 1, "last_path": path},
            )
            if not d_created:
                DailyVisit.objects.filter(pk=daily.pk).update(
                    visit_count=F("visit_count") + 1,
                    last_path=path,
                    last_visit_at=now,
                )

        if should_lookup_geo:
            dispatch_ip_geo_lookup(visitor.pk)

        resp = Response(
            {
                "recorded": True,
                "date": today.isoformat(),
                "unique_today": d_created,
            },
            status=status.HTTP_201_CREATED if d_created else status.HTTP_200_OK,
        )
        resp["Cache-Control"] = "no-store"
        return resp


class VisitorAnalyticsSummaryView(APIView):
    """Admin-only summary of daily unique visitors, total visits, and linked IPs."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        try:
            days_limit = max(1, min(int(request.query_params.get("days", 30)), 365))
        except (TypeError, ValueError):
            days_limit = 30

        today = timezone.localdate()
        cutoff = today - timezone.timedelta(days=days_limit - 1)

        daily_agg = (
            DailyVisit.objects.filter(date__gte=cutoff)
            .values("date")
            .annotate(
                unique_visitors=Count("visitor_id"),
                total_visits=Sum("visit_count"),
            )
            .order_by("-date")
        )

        # Prefetch IP breakdown grouped by date so admins can inspect linked IPs directly.
        by_date_ips: dict[str, list[dict]] = {}
        for row in (
            DailyVisit.objects.filter(date__gte=cutoff)
            .select_related("visitor")
            .order_by("-date", "-visit_count", "-last_visit_at")
        ):
            key = row.date.isoformat()
            by_date_ips.setdefault(key, []).append(
                {
                    "ip": row.visitor.ip_address,
                    "location": row.visitor.location_label,
                    "city": row.visitor.city,
                    "region": row.visitor.region,
                    "country": row.visitor.country,
                    "country_code": row.visitor.country_code,
                    "latitude": row.visitor.latitude,
                    "longitude": row.visitor.longitude,
                    "isp": row.visitor.isp,
                    "visits": row.visit_count,
                    "last_path": row.last_path,
                    "last_visit_at": row.last_visit_at.isoformat(),
                }
            )

        daily = []
        for entry in daily_agg:
            d_key = entry["date"].isoformat()
            daily.append(
                {
                    "date": d_key,
                    "unique_visitors": entry["unique_visitors"],
                    "total_visits": entry["total_visits"] or 0,
                    "ips": by_date_ips.get(d_key, []),
                }
            )

        today_summary = next(
            (d for d in daily if d["date"] == today.isoformat()),
            {"date": today.isoformat(), "unique_visitors": 0, "total_visits": 0, "ips": []},
        )
        overall_visits = VisitorIP.objects.aggregate(total=Sum("total_visits"))["total"] or 0

        resp = Response(
            {
                "today": today_summary,
                "overall": {
                    "unique_ips": VisitorIP.objects.count(),
                    "total_visits": overall_visits,
                },
                "daily": daily,
            },
            status=status.HTTP_200_OK,
        )
        resp["Cache-Control"] = "no-store"
        return resp
