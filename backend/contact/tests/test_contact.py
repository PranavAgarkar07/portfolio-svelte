"""Tests for POST /api/v1/contact/ throttling, honeypot, and async webhook task."""

from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from contact.models import ContactInquiry
from contact.tasks import send_contact_webhook


class ContactEndpointTests(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_valid_contact_saves_inquiry_and_enqueues_webhook(self):
        payload = {
            "name": "Alice",
            "email": "alice@example.com",
            "subject": "Internship",
            "message": "Interested in discussing backend engineering roles.",
        }
        with patch("contact.views.dispatch_contact_webhook") as mock_dispatch:
            resp = self.client.post("/api/v1/contact/", payload, format="json")

        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        self.assertEqual(ContactInquiry.objects.count(), 1)
        inquiry = ContactInquiry.objects.first()
        mock_dispatch.assert_called_once_with(inquiry.id)

    def test_honeypot_returns_202_without_saving_or_enqueuing(self):
        payload = {
            "name": "Bot",
            "email": "bot@example.com",
            "subject": "Spam",
            "message": "Buy cheap backlinks right now please.",
            "website": "https://spam.invalid",
        }
        with patch("contact.views.dispatch_contact_webhook") as mock_dispatch:
            resp = self.client.post("/api/v1/contact/", payload, format="json")

        self.assertEqual(resp.status_code, 202)
        self.assertEqual(ContactInquiry.objects.count(), 0)
        mock_dispatch.assert_not_called()

    @override_settings(
        REST_FRAMEWORK={
            "DEFAULT_THROTTLE_RATES": {"anon": "120/minute", "contact": "2/hour"},
            "NUM_PROXIES": 1,
        }
    )
    def test_anon_rate_throttle_returns_429_without_blocking_reads(self):
        # Clear throttle cache and reload rate inside ContactAnonRateThrottle
        from contact.throttles import ContactAnonRateThrottle

        ContactAnonRateThrottle.THROTTLE_RATES = {"anon": "120/minute", "contact": "2/hour"}
        payload = {
            "name": "Bob",
            "email": "bob@example.com",
            "message": "Checking rate limit enforcement cleanly.",
        }
        with patch("contact.views.dispatch_contact_webhook"):
            r1 = self.client.post("/api/v1/contact/", payload, format="json")
            r2 = self.client.post("/api/v1/contact/", payload, format="json")
            r3 = self.client.post("/api/v1/contact/", payload, format="json")

        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r2.status_code, 201)
        self.assertEqual(r3.status_code, 429)

        # Public GET endpoints stay unaffected
        health_resp = self.client.get("/api/v1/health/")
        self.assertEqual(health_resp.status_code, 200)

    def test_send_contact_webhook_calls_close_old_connections_and_posts(self):
        inquiry = ContactInquiry.objects.create(
            name="Charlie",
            email="charlie@example.com",
            subject="Hello",
            message="Testing webhook delivery and connection cleanup.",
        )
        fake_resp = MagicMock()
        fake_resp.raise_for_status = MagicMock()
        fake_client = MagicMock()
        fake_client.post.return_value = fake_resp
        fake_client.__enter__ = MagicMock(return_value=fake_client)
        fake_client.__exit__ = MagicMock(return_value=False)

        with (
            patch.dict("os.environ", {"CONTACT_WEBHOOK_URL": "https://hooks.example.com/1"}),
            patch("contact.tasks.close_old_connections") as mock_close,
            patch("contact.tasks.httpx.Client", return_value=fake_client),
        ):
            ok = send_contact_webhook(inquiry.id)

        self.assertTrue(ok)
        self.assertGreaterEqual(mock_close.call_count, 2)
        inquiry.refresh_from_db()
        self.assertTrue(inquiry.webhook_sent)
        self.assertEqual(inquiry.webhook_error, "")
