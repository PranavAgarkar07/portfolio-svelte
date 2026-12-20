"""Tests for simple blog visit tracking endpoint and admin registration."""

from django.contrib import admin
from rest_framework.test import APITestCase

from core.models import BlogVisit


class BlogVisitTrackTests(APITestCase):
    def test_post_track_creates_visit_and_returns_204(self):
        resp = self.client.post(
            "/api/track/",
            {"slug": "fully-frontend-portfolio", "source": "linkedin"},
            format="json",
        )

        self.assertEqual(resp.status_code, 204)
        self.assertEqual(resp.content, b"")
        visit = BlogVisit.objects.get()
        self.assertEqual(visit.slug, "fully-frontend-portfolio")
        self.assertEqual(visit.source, "linkedin")
        self.assertIsNotNone(visit.created_at)

    def test_post_track_defaults_source_to_direct(self):
        resp = self.client.post("/api/track/", {"slug": "my-post"}, format="json")

        self.assertEqual(resp.status_code, 204)
        self.assertEqual(BlogVisit.objects.get().source, "direct")

    def test_post_track_accepts_plain_text_beacon_body(self):
        # navigator.sendBeacon(string) sends text/plain, not application/json.
        resp = self.client.post(
            "/api/track/",
            data='{"slug": "beacon-post", "source": "whatsapp"}',
            content_type="text/plain",
        )

        self.assertEqual(resp.status_code, 204)
        visit = BlogVisit.objects.get()
        self.assertEqual(visit.slug, "beacon-post")
        self.assertEqual(visit.source, "whatsapp")

    def test_post_track_requires_slug(self):
        resp = self.client.post("/api/track/", {"source": "x"}, format="json")

        self.assertEqual(resp.status_code, 400)
        self.assertEqual(BlogVisit.objects.count(), 0)

    def test_blog_visit_registered_in_admin_with_filters(self):
        self.assertIn(BlogVisit, admin.site._registry)
        model_admin = admin.site._registry[BlogVisit]
        self.assertIn("slug", model_admin.list_filter)
        self.assertIn("source", model_admin.list_filter)
