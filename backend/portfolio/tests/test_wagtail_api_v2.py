"""Integration tests for Headless Wagtail API v2 and PostgreSQL jsonb StreamFields."""

import datetime
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.images import ImageFile
from django.db.backends.postgresql.base import DatabaseWrapper
from PIL import Image as PilImage
from rest_framework.test import APITestCase
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.models import Page, Site

from portfolio.models import (
    BlogIndexPage,
    BlogPostPage,
    CertificationPage,
    CertificationsIndexPage,
    ProjectGalleryImage,
    ProjectPage,
    ProjectsIndexPage,
)

WagtailImage = get_image_model()
WagtailDocument = get_document_model()


def _make_test_png(title: str) -> WagtailImage:
    buf = BytesIO()
    PilImage.new("RGB", (80, 60), color=(24, 120, 200)).save(buf, format="PNG")
    buf.seek(0)
    img = WagtailImage(title=title, file=ImageFile(buf, name=f"{title}.png"))
    img.save()
    return img


def _make_test_pdf(title: str) -> WagtailDocument:
    doc = WagtailDocument(title=title)
    doc.file.save(f"{title}.pdf", ContentFile(b"%PDF-1.4\n%wagtail-test\n"), save=True)
    return doc


class WagtailApiV2Tests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node() or Page.add_root(title="Root", slug="root")
        home = root.get_children().first()
        if not home:
            home = Page(title="Home", slug="home")
            root.add_child(instance=home)
            home.save_revision().publish()

        site = Site.objects.filter(is_default_site=True).first()
        if not site:
            Site.objects.create(
                hostname="testserver",
                port=80,
                root_page=home,
                is_default_site=True,
            )
        else:
            site.root_page = home
            site.save()

        cls.projects_idx = ProjectsIndexPage(title="Projects", slug="projects")
        home.add_child(instance=cls.projects_idx)
        cls.projects_idx.save_revision().publish()

        cls.certs_idx = CertificationsIndexPage(title="Certifications", slug="certifications")
        home.add_child(instance=cls.certs_idx)
        cls.certs_idx.save_revision().publish()

        cls.blog_idx = BlogIndexPage(title="Blog", slug="blog")
        home.add_child(instance=cls.blog_idx)
        cls.blog_idx.save_revision().publish()

        img_a = _make_test_png("proj-a")
        img_b = _make_test_png("proj-b")
        proj = ProjectPage(
            title="BeamSync",
            slug="beamsync",
            description="Offline P2P transfer",
            featured=True,
            series_tag="BeamSync Ecosystem",
            github_stars_seed=32,
            is_live=True,
            live_url="https://pranavagarkar07.github.io/BeamSync/",
            live_label="Website",
            repo_url="https://github.com/PranavAgarkar07/BeamSync",
            display_order=1,
            details=[
                ("metric", {"label": "Throughput", "value": "1,247 req/min", "context": "LAN"}),
                ("link", {"label": "Website", "url": "https://pranavagarkar07.github.io/BeamSync/", "icon": "external-link"}),
                ("callout", {"variant": "tip", "title": "Zero Cloud", "body": "<p>AES-256-GCM</p>"}),
            ],
        )
        cls.projects_idx.add_child(instance=proj)
        proj.tags.add("Go", "Svelte")
        proj.gallery_images.add(ProjectGalleryImage(sort_order=1, image=img_b, alt="Second"))
        proj.gallery_images.add(ProjectGalleryImage(sort_order=0, image=img_a, alt="First"))
        proj.save_revision().publish()
        cls.live_project = proj

        draft_proj = ProjectPage(
            title="Secret Draft",
            slug="secret-draft",
            description="Unpublished",
            display_order=2,
            live=False,
        )
        cls.projects_idx.add_child(instance=draft_proj)
        draft_proj.save_revision()

        pdf_doc = _make_test_pdf("cert-pdf")
        thumb_img = _make_test_png("cert-thumb")
        for idx in range(1, 23):
            if idx == 1:
                kind, doc, thumb, date_str = "pdf", pdf_doc, thumb_img, "2026-06"
            elif idx == 2:
                kind, doc, thumb, date_str = "image", None, thumb_img, ""
            elif idx == 3:
                kind, doc, thumb, date_str = "pdf", None, None, "2026"
            else:
                kind, doc, thumb, date_str = "pdf", pdf_doc, thumb_img, "2026-10-06"
            cert = CertificationPage(
                title=f"Cert {idx}",
                slug=f"cert-{idx}",
                issuer="Test Issuer",
                date=date_str,
                category="01_Internships" if idx < 5 else "05_Datacamp",
                category_label="Internships" if idx < 5 else "DataCamp",
                category_rank=1 if idx < 5 else 5,
                kind=kind,
                document=doc,
                thumbnail=thumb,
                note="AICTE ID 123" if idx == 1 else "",
                credential_url="https://example.com/verify" if idx == 1 else "",
                is_verified=idx == 1,
                display_order=idx,
                bundle_id="datacamp-track" if idx >= 20 else "",
                bundle_label="DataCamp Track" if idx >= 20 else "",
                bundle_master=(idx == 20),
                details=[("evidence", {"label": "Score", "value": "98%"})] if idx == 1 else [],
            )
            cls.certs_idx.add_child(instance=cert)
            cert.tags.add("Python", "Cloud")
            cert.save_revision().publish()

        blog_img = _make_test_png("blog-inline")
        post = BlogPostPage(
            title="Elastic StreamField Post",
            slug="elastic-streamfield-post",
            excerpt="Summary text",
            author_name="Pranav Agarkar",
            cover_image=blog_img,
            published_date=datetime.date(2026, 12, 1),
            body=[
                ("prose", "<p>Intro prose</p>"),
                ("markdown", "| Col |\n|---|\n| Val |"),
                ("code", {"language": "python", "code": "print('ok')", "caption": "demo.py"}),
                ("image", blog_img),
                ("callout", {"variant": "info", "title": "Note", "body": "<p>Tip</p>"}),
            ],
        )
        cls.blog_idx.add_child(instance=post)
        post.tags.add("django", "wagtail")
        post.save_revision().publish()

    def test_streamfield_backed_by_jsonfield_for_pgsql_jsonb(self):
        # Wagtail 8.1 StreamField stores internal type JSONField -> maps to PostgreSQL jsonb
        for model_cls, field_name in (
            (ProjectPage, "details"),
            (CertificationPage, "details"),
            (BlogPostPage, "body"),
        ):
            internal_type = model_cls._meta.get_field(field_name).get_internal_type()
            self.assertEqual(internal_type, "JSONField")
            self.assertEqual(DatabaseWrapper.data_types[internal_type], "jsonb")

    def test_projects_api_v2_gallery_order_tags_and_jsonb_details(self):
        resp = self.client.get("/api/v2/projects/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.headers.get("Cache-Control"),
            "public, max-age=60, stale-while-revalidate=300",
        )
        data = resp.json()
        self.assertEqual(data["meta"]["total_count"], 1)
        item = data["items"][0]
        self.assertEqual(item["title"], "BeamSync")
        self.assertEqual(item["tags"], ["Go", "Svelte"])
        self.assertEqual(item["live_url"], "https://pranavagarkar07.github.io/BeamSync/")
        self.assertEqual(item["repo_url"], "https://github.com/PranavAgarkar07/BeamSync")
        self.assertEqual([g["sort_order"] for g in item["gallery_images"]], [0, 1])
        self.assertEqual([g["alt"] for g in item["gallery_images"]], ["First", "Second"])
        self.assertIn("webp", item["gallery_images"][0]["image"])
        self.assertEqual([b["type"] for b in item["details"]], ["metric", "link", "callout"])

    def test_certifications_api_v2_no_truncation_and_null_media(self):
        resp = self.client.get("/api/v2/certifications/?limit=100")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["meta"]["total_count"], 22)
        self.assertEqual(len(data["items"]), 22)

        by_title = {item["title"]: item for item in data["items"]}
        self.assertTrue(by_title["Cert 1"]["file_url"].endswith(".pdf"))
        self.assertEqual(by_title["Cert 1"]["details"][0]["type"], "evidence")
        # kind == "image" falls back cleanly to thumbnail.file.url
        self.assertTrue(by_title["Cert 2"]["file_url"].endswith(".png"))
        self.assertIsNone(by_title["Cert 2"]["document"])
        # null media edge case
        self.assertEqual(by_title["Cert 3"]["file_url"], "")
        self.assertEqual(by_title["Cert 3"]["image_url"], "")
        self.assertIsNone(by_title["Cert 3"]["thumbnail"])

    def test_blog_api_v2_streamfield_blocks_and_standard_endpoints(self):
        resp = self.client.get("/api/v2/blog/")
        self.assertEqual(resp.status_code, 200)
        item = resp.json()["items"][0]
        self.assertEqual(item["tags"], ["django", "wagtail"])
        self.assertIn("webp", item["cover_image"])
        self.assertEqual(
            [b["type"] for b in item["body"]],
            ["prose", "markdown", "code", "image", "callout"],
        )
        self.assertEqual(item["body"][2]["value"]["language"], "python")
        self.assertIn("webp", item["body"][3]["value"])
        self.assertIn("last_published_at", item["meta"])

        for ep in ("/api/v2/pages/", "/api/v2/images/", "/api/v2/documents/"):
            ep_resp = self.client.get(ep)
            self.assertEqual(ep_resp.status_code, 200)
        self.assertFalse((Path(settings.BASE_DIR) / "media").exists())

    def test_headless_view_live_redirects_to_svelte_frontend(self):
        proj_resp = self.client.get("/projects/beamsync/")
        self.assertEqual(proj_resp.status_code, 302)
        self.assertEqual(proj_resp.headers["Location"], "https://agarkar.tech/#project=beamsync")

        blog_resp = self.client.get("/blog/elastic-streamfield-post/")
        self.assertEqual(blog_resp.status_code, 302)
        self.assertEqual(
            blog_resp.headers["Location"],
            "https://agarkar.tech/blog/elastic-streamfield-post/",
        )
