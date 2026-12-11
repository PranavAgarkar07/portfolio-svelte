"""Tests for GET /api/v1/resume/ anonymized source tracking and redirect."""

from django.core.files.base import ContentFile
from django.test import override_settings
from rest_framework.test import APITestCase
from wagtail.documents import get_document_model

from core.models import ResumeClickStat, ResumeSettings

Document = get_document_model()


class ResumeEndpointTests(APITestCase):
    def test_unconfigured_resume_returns_404_no_store(self):
        resp = self.client.get("/api/v1/resume/")
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")

    @override_settings(STORAGES={
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
    })
    def test_resume_logs_anonymized_source_and_redirects(self):
        doc = Document(title="Pranav_Agarkar_Resume.pdf")
        doc.file.save("Pranav_Agarkar_Resume.pdf", ContentFile(b"%PDF-1.4\n%test\n"), save=True)
        resume_settings = ResumeSettings.objects.create(active_resume=doc)
        self.assertIsNotNone(resume_settings.pk)

        resp1 = self.client.get(
            "/api/v1/resume/?source=LinkedIn",
            REMOTE_ADDR="203.0.113.10",
            HTTP_USER_AGENT="SecretBrowser/1.0",
        )
        self.assertEqual(resp1.status_code, 302)
        self.assertEqual(resp1.headers.get("Cache-Control"), "no-store")
        self.assertIn("Pranav_Agarkar_Resume", resp1.headers.get("Location", ""))

        resp2 = self.client.get(
            "/api/v1/resume/",
            HTTP_REFERER="https://www.github.com/PranavAgarkar07/portfolio-svelte?token=secret",
        )
        self.assertEqual(resp2.status_code, 302)

        resp3 = self.client.get(
            "/api/v1/resume/",
            HTTP_REFERER="https://github.com/other",
        )
        self.assertEqual(resp3.status_code, 302)

        resp4 = self.client.get("/api/v1/resume/")
        self.assertEqual(resp4.status_code, 302)

        stats = {row.source: row.count for row in ResumeClickStat.objects.all()}
        self.assertEqual(stats, {"linkedin": 1, "github.com": 2, "direct": 1})
        field_names = {f.name for f in ResumeClickStat._meta.fields}
        self.assertEqual(field_names, {"id", "date", "source", "count"})
