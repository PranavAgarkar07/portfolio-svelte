"""Background django-q2 task polling GitHub API and live demo latency."""

import ipaddress
import os
import re
import time
from urllib.parse import urlparse

import httpx
from django.db import close_old_connections
from django.utils import timezone

from portfolio.models import ProjectPage
from telemetry.models import ProjectTelemetry

GITHUB_REPO_RE = re.compile(r"^https?://github\.com/([^/\s]+)/([^/\s?#]+)")


def parse_github_repo(repo_url: str) -> tuple[str, str] | None:
    """Extract (owner, repo) from a GitHub repository URL."""
    if not repo_url:
        return None
    match = GITHUB_REPO_RE.match(repo_url.strip())
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    return owner, repo.removesuffix(".git")


def is_safe_public_url(url: str) -> bool:
    """Permit only public https:// hostnames (blocks SSRF to local/private/link-local IPs)."""
    if not url:
        return False
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host == "localhost" or host.endswith(".local"):
        return False
    try:
        ip_obj = ipaddress.ip_address(host)
        return not (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_reserved
            or ip_obj.is_multicast
            or ip_obj.is_unspecified
        )
    except ValueError:
        return True


def sync_projects_telemetry() -> dict[str, int]:
    """Poll GitHub stars/latest commit and live demo latency for all live ProjectPages."""
    close_old_connections()
    synced = 0
    errors = 0
    gh_headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    try:
        projects = list(ProjectPage.objects.live().order_by("display_order", "id"))
        with httpx.Client(timeout=10.0, follow_redirects=False) as client:
            for project in projects:
                defaults: dict = {"last_error": ""}
                try:
                    repo = parse_github_repo(project.repo_url)
                    if repo:
                        owner, name = repo
                        repo_resp = client.get(
                            f"https://api.github.com/repos/{owner}/{name}",
                            headers=gh_headers,
                        )
                        repo_resp.raise_for_status()
                        repo_data = repo_resp.json()
                        defaults["github_stars"] = int(repo_data.get("stargazers_count", 0))
                        defaults["extra"] = {
                            "forks_count": int(repo_data.get("forks_count", 0)),
                            "open_issues_count": int(repo_data.get("open_issues_count", 0)),
                            "default_branch": str(repo_data.get("default_branch", "")),
                        }

                        commits_resp = client.get(
                            f"https://api.github.com/repos/{owner}/{name}/commits?per_page=1",
                            headers=gh_headers,
                        )
                        commits_resp.raise_for_status()
                        commits = commits_resp.json()
                        if commits:
                            top = commits[0]
                            commit_info = top.get("commit", {})
                            msg = (commit_info.get("message") or "").splitlines()[0][:255]
                            defaults["latest_commit_sha"] = str(top.get("sha", ""))[:64]
                            defaults["latest_commit_message"] = msg
                            defaults["latest_commit_at"] = (
                                commit_info.get("author", {}).get("date") or None
                            )
                            defaults["latest_commit_url"] = str(top.get("html_url", ""))

                    if project.is_live and is_safe_public_url(project.live_url):
                        started = time.perf_counter()
                        ping_resp = client.get(project.live_url)
                        elapsed_ms = int(round((time.perf_counter() - started) * 1000))
                        defaults["demo_status_code"] = ping_resp.status_code
                        defaults["demo_latency_ms"] = max(elapsed_ms, 0)
                        defaults["demo_checked_at"] = timezone.now()

                    ProjectTelemetry.objects.update_or_create(project=project, defaults=defaults)
                    synced += 1
                except Exception as exc:
                    errors += 1
                    ProjectTelemetry.objects.update_or_create(
                        project=project,
                        defaults={"last_error": str(exc)[:500]},
                    )
        return {"synced": synced, "errors": errors}
    finally:
        close_old_connections()
