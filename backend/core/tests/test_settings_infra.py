"""Tests for Neon dual-URL database, S3/WhiteNoise storage, CORS, SWR headers, and health."""

from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.core.cache import cache
from django.core.files.storage import InMemoryStorage, default_storage
from django.db import DatabaseError
from django.test import SimpleTestCase, override_settings
from rest_framework.test import APITestCase

from config.settings import build_database_config, build_storages_config


class DatabaseAndStorageConfigTests(SimpleTestCase):
    def test_pooled_runtime_vs_direct_migration_database_config(self):
        env = {
            "DATABASE_URL": "postgresql://user:pass@ep-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require",
            "DIRECT_URL": "postgresql://user:pass@ep-direct.ap-southeast-1.aws.neon.tech/neondb?sslmode=require",
        }

        runtime_cfg = build_database_config(argv=["manage.py", "runserver"], env=env)
        self.assertEqual(runtime_cfg["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(runtime_cfg["HOST"], "ep-pooler.ap-southeast-1.aws.neon.tech")
        self.assertEqual(runtime_cfg["CONN_MAX_AGE"], 300)
        self.assertIs(runtime_cfg["CONN_HEALTH_CHECKS"], True)
        self.assertIs(runtime_cfg["DISABLE_SERVER_SIDE_CURSORS"], True)

        migrate_cfg = build_database_config(argv=["manage.py", "migrate"], env=env)
        self.assertEqual(migrate_cfg["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(migrate_cfg["HOST"], "ep-direct.ap-southeast-1.aws.neon.tech")
        self.assertEqual(migrate_cfg["CONN_MAX_AGE"], 0)
        self.assertIs(migrate_cfg["CONN_HEALTH_CHECKS"], True)

        forced_cfg = build_database_config(
            argv=["manage.py", "shell"],
            env={**env, "USE_DIRECT_URL": "true"},
        )
        self.assertEqual(forced_cfg["HOST"], "ep-direct.ap-southeast-1.aws.neon.tech")

    def test_neon_s3_and_whitenoise_storage_config(self):
        s3_env = {
            "NEON_S3_BUCKET_NAME": "agarkar-media",
            "NEON_S3_ACCESS_KEY_ID": "ak-test",
            "NEON_S3_SECRET_ACCESS_KEY": "sk-test",
            "NEON_S3_REGION": "ap-southeast-1",
            "NEON_S3_ENDPOINT_URL": "https://storage.ap-southeast-1.neon.tech",
        }
        storages_cfg = build_storages_config(env=s3_env)

        default_cfg = storages_cfg["default"]
        self.assertEqual(default_cfg["BACKEND"], "storages.backends.s3.S3Storage")
        opts = default_cfg["OPTIONS"]
        self.assertEqual(opts["addressing_style"], "path")
        self.assertIsNone(opts["default_acl"])
        self.assertIs(opts["querystring_auth"], False)
        self.assertEqual(
            opts["object_parameters"]["CacheControl"],
            "public, max-age=31536000, immutable",
        )
        self.assertEqual(opts["region_name"], "ap-southeast-1")
        self.assertEqual(opts["endpoint_url"], "https://storage.ap-southeast-1.neon.tech")

        static_cfg = storages_cfg["staticfiles"]
        self.assertEqual(
            static_cfg["BACKEND"],
            "whitenoise.storage.CompressedManifestStaticFilesStorage",
        )

    def test_offline_test_uses_in_memory_storage_not_local_disk(self):
        offline_cfg = build_storages_config(env={})
        self.assertEqual(
            offline_cfg["default"]["BACKEND"],
            "django.core.files.storage.InMemoryStorage",
        )
        self.assertIsInstance(default_storage, InMemoryStorage)
        self.assertEqual(settings.WAGTAILDOCS_SERVE_METHOD, "redirect")
        self.assertFalse((Path(settings.BASE_DIR) / "media").exists())


class CorsCacheAndHealthTests(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_health_endpoint_ok_and_error(self):
        resp = self.client.get("/api/v1/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok", "database": "ok"})

        with patch("core.views.connection.cursor", side_effect=DatabaseError("db down")):
            err_resp = self.client.get("/api/v1/health/")
        self.assertEqual(err_resp.status_code, 503)
        self.assertEqual(err_resp.json()["database"], "unavailable")

    def test_cors_allowed_and_blocked_origins(self):
        allowed = self.client.get("/api/v2/pages/", HTTP_ORIGIN="https://agarkar.tech")
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed.headers.get("Access-Control-Allow-Origin"), "https://agarkar.tech")

        local_dev = self.client.get("/api/v2/pages/", HTTP_ORIGIN="http://localhost:5173")
        self.assertEqual(local_dev.headers.get("Access-Control-Allow-Origin"), "http://localhost:5173")

        disallowed = self.client.get("/api/v2/pages/", HTTP_ORIGIN="https://evil.example")
        self.assertIsNone(disallowed.headers.get("Access-Control-Allow-Origin"))

    def test_cache_control_swr_vs_no_store(self):
        v2_resp = self.client.get("/api/v2/pages/")
        self.assertEqual(v2_resp.status_code, 200)
        self.assertEqual(
            v2_resp.headers.get("Cache-Control"),
            "public, max-age=60, stale-while-revalidate=300",
        )

        admin_resp = self.client.get("/admin/login/")
        admin_cc = admin_resp.headers.get("Cache-Control", "")
        self.assertIn("no-store", admin_cc)
        self.assertNotIn("stale-while-revalidate", admin_cc)

    @override_settings(RATE_LIMIT_ENABLED=True, GLOBAL_RATE_LIMIT="2/minute")
    def test_global_rate_limit_headers_429_cors_and_kill_switch(self):
        r1 = self.client.get("/api/v1/health/", HTTP_ORIGIN="https://agarkar.tech")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.headers.get("X-RateLimit-Limit"), "2")
        self.assertEqual(r1.headers.get("X-RateLimit-Remaining"), "1")

        r2 = self.client.get("/api/v1/health/", HTTP_ORIGIN="https://agarkar.tech")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.headers.get("X-RateLimit-Remaining"), "0")

        r3 = self.client.get("/api/v1/health/", HTTP_ORIGIN="https://agarkar.tech")
        self.assertEqual(r3.status_code, 429)
        self.assertEqual(r3.headers.get("X-RateLimit-Remaining"), "0")
        self.assertEqual(r3.headers.get("Cache-Control"), "no-store")
        self.assertTrue(int(r3.headers.get("Retry-After", "0")) >= 1)
        self.assertEqual(r3.headers.get("Access-Control-Allow-Origin"), "https://agarkar.tech")
        self.assertEqual(r3.json()["scope"], "global")

        # Kill-switch immediately allows requests through without touching cache
        with override_settings(RATE_LIMIT_ENABLED=False):
            r4 = self.client.get("/api/v1/health/")
            self.assertEqual(r4.status_code, 200)

    @override_settings(
        RATE_LIMIT_ENABLED=True,
        GLOBAL_RATE_LIMIT="100/minute",
        ADMIN_LOGIN_RATE_LIMIT="2/minute",
    )
    def test_admin_login_post_rate_limited(self):
        r1 = self.client.post("/admin/login/", {})
        r2 = self.client.post("/admin/login/", {})
        r3 = self.client.post("/admin/login/", {})
        self.assertNotEqual(r1.status_code, 429)
        self.assertNotEqual(r2.status_code, 429)
        self.assertEqual(r3.status_code, 429)
        self.assertEqual(r3.json()["scope"], "admin_login")
