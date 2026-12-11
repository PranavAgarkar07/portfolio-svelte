"""Cached GitHub & live-demo telemetry model linked to portfolio.ProjectPage."""

from django.db import models


class ProjectTelemetry(models.Model):
    """Persisted telemetry snapshot updated by django-q2 worker tasks."""

    project = models.OneToOneField(
        "portfolio.ProjectPage",
        on_delete=models.CASCADE,
        related_name="telemetry",
    )
    github_stars = models.PositiveIntegerField(default=0)
    latest_commit_sha = models.CharField(max_length=64, blank=True)
    latest_commit_message = models.CharField(max_length=255, blank=True)
    latest_commit_at = models.DateTimeField(null=True, blank=True)
    latest_commit_url = models.URLField(blank=True)
    demo_status_code = models.PositiveSmallIntegerField(null=True, blank=True)
    demo_latency_ms = models.PositiveIntegerField(null=True, blank=True)
    demo_checked_at = models.DateTimeField(null=True, blank=True)
    extra = models.JSONField(default=dict, blank=True)
    last_error = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["project__display_order", "project_id"]

    def __str__(self) -> str:
        return f"Telemetry({self.project.title}: {self.github_stars}★)"
