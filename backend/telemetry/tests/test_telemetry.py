"""Unit and integration tests for telemetry API, django-q2 task hygiene, SSRF guard, and schedules."""

from unittest.mock import MagicMock, patch

from django.core.management import call_command
from django.utils import timezone
from django_q.models import Schedule
from rest_framework.test import APITestCase
from wagtail.models import Page, Site

from portfolio.models import ProjectPage, ProjectsIndexPage
from telemetry.models import ProjectTelemetry
from telemetry.tasks import is_safe_public_url, parse_github_repo, sync_projects_telemetry


class TelemetryTests(APITestCase):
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
            Site.objects.create(hostname="testserver", port=80, root_page=home, is_default_site=True)

        idx = ProjectsIndexPage(title="Projects", slug="projects")
        home.add_child(instance=idx)
        idx.save_revision().publish()

        cls.p1 = ProjectPage(
            title="BeamSync",
            slug="beamsync",
            description="P2P",
            is_live=True,
            live_url="https://pranavagarkar07.github.io/BeamSync/",
            repo_url="https://github.com/PranavAgarkar07/BeamSync",
            github_stars_seed=32,
            display_order=1,
        )
        idx.add_child(instance=cls.p1)
        cls.p1.save_revision().publish()

        cls.p2 = ProjectPage(
            title="TaskVault Lite",
            slug="taskvault-lite",
            description="Encrypted tasks",
            is_live=True,
            live_url="https://taskvault-lite.vercel.app/",
            repo_url="https://github.com/PranavAgarkar07/TaskVault-lite",
            github_stars_seed=14,
            display_order=2,
        )
        idx.add_child(instance=cls.p2)
        cls.p2.save_revision().publish()

        cls.draft = ProjectPage(
            title="Draft Project",
            slug="draft-project",
            description="Hidden",
            repo_url="https://github.com/PranavAgarkar07/Hidden",
            display_order=3,
            live=False,
        )
        idx.add_child(instance=cls.draft)
        cls.draft.save_revision()

    def test_get_projects_telemetry_schema_and_swr_headers(self):
        ProjectTelemetry.objects.create(
            project=self.p1,
            github_stars=40,
            latest_commit_sha="abc1234",
            latest_commit_message="feat: add qr pairing",
            latest_commit_at=timezone.now(),
            latest_commit_url="https://github.com/PranavAgarkar07/BeamSync/commit/abc1234",
            demo_status_code=200,
            demo_latency_ms=85,
            demo_checked_at=timezone.now(),
            extra={"forks_count": 5, "default_branch": "main"},
        )
        ProjectTelemetry.objects.create(project=self.draft, github_stars=99)

        resp = self.client.get("/api/v1/projects-telemetry/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.headers.get("Cache-Control"),
            "public, max-age=300, stale-while-revalidate=900",
        )
        items = resp.json()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["project_slug"], "beamsync")
        self.assertEqual(items[0]["github_stars"], 40)
        self.assertEqual(items[0]["demo_latency_ms"], 85)
        self.assertEqual(items[0]["extra"]["forks_count"], 5)

    def test_ssrf_guard_and_repo_parser(self):
        self.assertEqual(
            parse_github_repo("https://github.com/PranavAgarkar07/BeamSync.git"),
            ("PranavAgarkar07", "BeamSync"),
        )
        self.assertTrue(is_safe_public_url("https://taskvault-lite.vercel.app/"))
        self.assertFalse(is_safe_public_url("http://taskvault-lite.vercel.app/"))
        self.assertFalse(is_safe_public_url("https://169.254.169.254/latest/meta-data"))
        self.assertFalse(is_safe_public_url("https://127.0.0.1/health"))
        self.assertFalse(is_safe_public_url("https://localhost/admin"))

    def test_sync_projects_telemetry_calls_close_old_connections_and_isolates_errors(self):
        def fake_get(url, headers=None):
            resp = MagicMock()
            if "TaskVault-lite" in url:
                raise RuntimeError("upstream timeout")
            resp.status_code = 200
            resp.raise_for_status = MagicMock()
            if "/commits" in url:
                resp.json.return_value = [
                    {
                        "sha": "deadbeef",
                        "html_url": "https://github.com/PranavAgarkar07/BeamSync/commit/deadbeef",
                        "commit": {
                            "message": "fix: release\n\ndetails",
                            "author": {"date": "2026-12-01T12:00:00Z"},
                        },
                    }
                ]
            elif "api.github.com/repos/" in url:
                resp.json.return_value = {
                    "stargazers_count": 42,
                    "forks_count": 7,
                    "open_issues_count": 1,
                    "default_branch": "main",
                }
            else:
                resp.json.return_value = {}
            return resp

        fake_client = MagicMock()
        fake_client.get.side_effect = fake_get
        fake_client.__enter__ = MagicMock(return_value=fake_client)
        fake_client.__exit__ = MagicMock(return_value=False)

        with (
            patch("telemetry.tasks.close_old_connections") as mock_close,
            patch("telemetry.tasks.httpx.Client", return_value=fake_client),
        ):
            result = sync_projects_telemetry()

        self.assertGreaterEqual(mock_close.call_count, 2)
        self.assertEqual(result, {"synced": 1, "errors": 1})

        p1_tel = ProjectTelemetry.objects.get(project=self.p1)
        self.assertEqual(p1_tel.github_stars, 42)
        self.assertEqual(p1_tel.latest_commit_sha, "deadbeef")
        self.assertEqual(p1_tel.demo_status_code, 200)
        self.assertEqual(p1_tel.extra["forks_count"], 7)

        p2_tel = ProjectTelemetry.objects.get(project=self.p2)
        self.assertIn("upstream timeout", p2_tel.last_error)

    def test_setup_schedules_is_idempotent(self):
        call_command("setup_schedules")
        call_command("setup_schedules")
        qs = Schedule.objects.filter(name="sync-projects-telemetry")
        self.assertEqual(qs.count(), 1)
        self.assertEqual(qs.first().func, "telemetry.tasks.sync_projects_telemetry")
