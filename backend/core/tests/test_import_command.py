"""Integration tests for idempotent import_portfolio_content command."""

from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from rest_framework.test import APITestCase
from wagtail.documents import get_document_model
from wagtail.images import get_image_model

from core.models import ResumeSettings
from portfolio.models import BlogPostPage, CertificationPage, ProjectGalleryImage, ProjectPage

WagtailImage = get_image_model()
WagtailDocument = get_document_model()


class ImportPortfolioCommandTests(APITestCase):
    def test_import_portfolio_content_is_idempotent_and_serves_apis(self):
        call_command("import_portfolio_content")

        self.assertEqual(ProjectPage.objects.live().count(), 4)
        self.assertEqual(ProjectGalleryImage.objects.count(), 16)
        self.assertEqual(CertificationPage.objects.live().count(), 33)
        self.assertEqual(
            CertificationPage.objects.filter(
                bundle_id="datacamp-github-foundations", bundle_master=True
            ).count(),
            1,
        )
        self.assertEqual(
            CertificationPage.objects.filter(
                bundle_id="mongodb-python-developer-path", bundle_master=True
            ).count(),
            1,
        )
        self.assertEqual(BlogPostPage.objects.live().count(), 2)

        resume_settings = ResumeSettings.objects.first()
        self.assertIsNotNone(resume_settings)
        self.assertIsNotNone(resume_settings.active_resume)

        first_image_pks = list(WagtailImage.objects.order_by("id").values_list("id", flat=True))
        first_doc_pks = list(WagtailDocument.objects.order_by("id").values_list("id", flat=True))

        # Second run must update in place without creating duplicates
        call_command("import_portfolio_content")

        # --reupload must refresh files in storage without creating duplicates
        call_command("import_portfolio_content", reupload=True)

        self.assertEqual(ProjectPage.objects.live().count(), 4)
        self.assertEqual(ProjectGalleryImage.objects.count(), 16)
        self.assertEqual(CertificationPage.objects.live().count(), 33)
        self.assertEqual(BlogPostPage.objects.live().count(), 2)
        self.assertEqual(
            list(WagtailImage.objects.order_by("id").values_list("id", flat=True)),
            first_image_pks,
        )
        self.assertEqual(
            list(WagtailDocument.objects.order_by("id").values_list("id", flat=True)),
            first_doc_pks,
        )

        certs_resp = self.client.get("/api/v2/certifications/?limit=100")
        self.assertEqual(certs_resp.status_code, 200)
        self.assertEqual(len(certs_resp.json()["items"]), 33)

        proj_resp = self.client.get("/api/v2/projects/")
        self.assertEqual(proj_resp.status_code, 200)
        self.assertEqual(len(proj_resp.json()["items"]), 4)
        self.assertGreater(len(proj_resp.json()["items"][0]["details"]), 0)

        blog_resp = self.client.get("/api/v2/blog/")
        self.assertEqual(blog_resp.status_code, 200)
        self.assertEqual(len(blog_resp.json()["items"]), 2)

        resume_resp = self.client.get("/api/v1/resume/?source=github")
        self.assertEqual(resume_resp.status_code, 302)
        self.assertEqual(resume_resp.headers.get("Cache-Control"), "no-store")
        self.assertFalse((Path(settings.BASE_DIR) / "media").exists())
