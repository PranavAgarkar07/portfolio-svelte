"""Health check and anonymized resume redirect endpoints."""

import re
from urllib.parse import urlparse

from django.db import DatabaseError, connection, transaction
from django.db.models import F
from django.http import HttpResponseRedirect
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import ResumeClickStat, ResumeSettings

SAFE_SOURCE_RE = re.compile(r"[^a-z0-9._-]+")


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
