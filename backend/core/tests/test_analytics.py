"""Tests for daily unique/non-unique visitor IP analytics endpoints."""

from datetime import timedelta
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from core.geoip import is_public_routable_ip, lookup_and_save_ip_location
from core.models import DailyVisit, VisitorIP

User = get_user_model()


class VisitorAnalyticsTests(APITestCase):
    def test_tracks_unique_and_non_unique_visits_linked_by_ip(self):
        with patch("core.views.dispatch_ip_geo_lookup") as mock_geo:
            # First visit from IP #1 -> unique_today=True (201) + dispatches geo lookup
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

            self.assertEqual(mock_geo.call_count, 3)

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

        # Once geo_looked_up is marked True, repeat hits stop dispatching lookup.
        VisitorIP.objects.filter(pk=v1.pk).update(geo_looked_up=True)
        with patch("core.views.dispatch_ip_geo_lookup") as mock_geo_repeat:
            self.client.post("/api/v1/analytics/visit/", {"path": "/"}, format="json", REMOTE_ADDR="203.0.113.10")
            mock_geo_repeat.assert_not_called()

    def test_summary_requires_admin_and_returns_daily_unique_and_total(self):
        unauth = self.client.get("/api/v1/analytics/summary/")
        self.assertIn(unauth.status_code, (401, 403))

        v1 = VisitorIP.objects.create(
            ip_address="203.0.113.10",
            city="Mumbai",
            region="Maharashtra",
            country="India",
            country_code="IN",
            latitude=19.076,
            longitude=72.8777,
            isp="Example Fiber",
            geo_looked_up=True,
            total_visits=3,
        )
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
        self.assertEqual(data["daily"][0]["ips"][0]["location"], "Mumbai, Maharashtra, India")
        self.assertEqual(data["daily"][0]["ips"][0]["latitude"], 19.076)

    def test_geoip_skips_private_ips_and_persists_public_location(self):
        self.assertFalse(is_public_routable_ip("127.0.0.1"))
        self.assertFalse(is_public_routable_ip("10.0.0.1"))
        self.assertTrue(is_public_routable_ip("8.8.8.8"))

        visitor = VisitorIP.objects.create(ip_address="8.8.8.8")
        fake_resp = MagicMock()
        fake_resp.raise_for_status = MagicMock()
        fake_resp.json.return_value = {
            "success": True,
            "country": "United States",
            "country_code": "US",
            "region": "California",
            "city": "Mountain View",
            "latitude": 37.3860517,
            "longitude": -122.0838511,
            "connection": {"isp": "Google LLC"},
        }
        fake_client = MagicMock()
        fake_client.get.return_value = fake_resp
        fake_client.__enter__ = MagicMock(return_value=fake_client)
        fake_client.__exit__ = MagicMock(return_value=False)

        with (
            patch("core.geoip.close_old_connections") as mock_close,
            patch("core.geoip.httpx.Client", return_value=fake_client),
        ):
            ok = lookup_and_save_ip_location(visitor.pk)

        self.assertTrue(ok)
        self.assertGreaterEqual(mock_close.call_count, 2)
        visitor.refresh_from_db()
        self.assertTrue(visitor.geo_looked_up)
        self.assertEqual(visitor.location_label, "Mountain View, California, United States")
        self.assertEqual(visitor.country_code, "US")
        self.assertEqual(visitor.isp, "Google LLC")

        # Already-resolved rows stop unless an explicit forced refresh is requested.
        with patch("core.geoip.httpx.Client", return_value=fake_client) as mock_client:
            self.assertFalse(lookup_and_save_ip_location(visitor.pk))
            mock_client.assert_not_called()
            fake_client.get.return_value = fake_resp
            self.assertTrue(lookup_and_save_ip_location(visitor.pk, force=True))

    def test_backfill_visitor_locations_command_updates_pending_ips(self):
        v1 = VisitorIP.objects.create(ip_address="8.8.8.8", geo_looked_up=False)
        v2 = VisitorIP.objects.create(ip_address="1.1.1.1", geo_looked_up=True)

        with patch("core.management.commands.backfill_visitor_locations.lookup_and_save_ip_location", return_value=True) as mock_lookup:
            call_command("backfill_visitor_locations")

        mock_lookup.assert_called_once_with(v1.pk)
        self.assertNotEqual(v1.pk, v2.pk)
