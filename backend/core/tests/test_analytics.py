"""Tests for daily unique/non-unique visitor IP analytics endpoints."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from core.models import DailyVisit, VisitorIP

User = get_user_model()


class VisitorAnalyticsTests(APITestCase):
    def test_tracks_unique_and_non_unique_visits_linked_by_ip(self):
        # First visit from IP #1 -> unique_today=True (201)
        r1 = self.client.post(
            "/api/v1/analytics/visit/",
            {"path": "/"},
            format="json",
            REMOTE_ADDR="203.0.113.10",
        )
        self.assertEqual(r1.status_code, 201)
        self.assertTrue(r1.json()["recorded"])
        self.assertTrue(r1.json()["unique_today"])

        # Second visit from same IP #1 today -> unique_today=False (200)
        r2 = self.client.post(
            "/api/v1/analytics/visit/",
            {"path": "/blog/post-1/"},
            format="json",
            REMOTE_ADDR="203.0.113.10",
        )
        self.assertEqual(r2.status_code, 200)
        self.assertFalse(r2.json()["unique_today"])

        # Visit from IP #2 behind proxy with :port suffix
        r3 = self.client.post(
            "/api/v1/analytics/visit/",
            {"path": "/"},
            format="json",
            HTTP_X_FORWARDED_FOR="198.51.100.42:54321",
        )
        self.assertEqual(r3.status_code, 201)
        self.assertTrue(r3.json()["unique_today"])

        today = timezone.localdate()
        self.assertEqual(VisitorIP.objects.count(), 2)

        v1 = VisitorIP.objects.get(ip_address="203.0.113.10")
        v2 = VisitorIP.objects.get(ip_address="198.51.100.42")
        self.assertEqual(v1.total_visits, 2)
        self.assertEqual(v2.total_visits, 1)

        d1 = DailyVisit.objects.get(date=today, visitor=v1)
        d2 = DailyVisit.objects.get(date=today, visitor=v2)
        self.assertEqual(d1.visit_count, 2)
        self.assertEqual(d1.last_path, "/blog/post-1/")
        self.assertEqual(d2.visit_count, 1)

    def test_summary_requires_admin_and_returns_daily_unique_and_total(self):
        unauth = self.client.get("/api/v1/analytics/summary/")
        self.assertIn(unauth.status_code, (401, 403))

        v1 = VisitorIP.objects.create(ip_address="203.0.113.10", total_visits=3)
        v2 = VisitorIP.objects.create(ip_address="198.51.100.42", total_visits=1)
        today = timezone.localdate()
        yesterday = today - timedelta(days=1)

        DailyVisit.objects.create(date=today, visitor=v1, visit_count=2, last_path="/")
        DailyVisit.objects.create(date=today, visitor=v2, visit_count=1, last_path="/blog")
        DailyVisit.objects.create(date=yesterday, visitor=v1, visit_count=1, last_path="/")

        admin = User.objects.create_superuser("admin_test", "admin@example.com", "StrongPass123!")
        self.client.force_authenticate(user=admin)

        resp = self.client.get("/api/v1/analytics/summary/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()

        self.assertEqual(data["today"]["unique_visitors"], 2)
        self.assertEqual(data["today"]["total_visits"], 3)
        self.assertEqual(data["overall"]["unique_ips"], 2)
        self.assertEqual(data["overall"]["total_visits"], 4)
        self.assertEqual(len(data["daily"]), 2)
        self.assertEqual([item["ip"] for item in data["daily"][0]["ips"]], ["203.0.113.10", "198.51.100.42"])
