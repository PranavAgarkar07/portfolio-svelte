"""Core Wagtail settings, resume tracking, and daily IP visitor analytics models."""

from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting
from wagtail.snippets.models import register_snippet


@register_setting
class ResumeSettings(BaseGenericSetting):
    """Singleton Wagtail admin setting selecting the active resume PDF Document."""

    active_resume = models.ForeignKey(
        "wagtaildocs.Document",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("active_resume"),
    ]

    class Meta:
        verbose_name = "Resume Settings"


class ResumeClickStat(models.Model):
    """Daily anonymized source/referrer click counts for /api/v1/resume/."""

    date = models.DateField()
    source = models.CharField(max_length=64, default="direct")
    count = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-date", "-count", "source"]
        constraints = [
            models.UniqueConstraint(
                fields=["date", "source"],
                name="uniq_resume_click_date_source",
            )
        ]

    def __str__(self) -> str:
        return f"{self.date} [{self.source}] = {self.count}"


@register_snippet
class VisitorIP(models.Model):
    """Unique visitor IP record linked to per-day visit counts."""

    ip_address = models.GenericIPAddressField(unique=True)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    total_visits = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-last_seen", "-total_visits"]
        verbose_name = "Visitor IP"
        verbose_name_plural = "Visitor IPs"

    def __str__(self) -> str:
        return f"{self.ip_address} ({self.total_visits} visits)"


@register_snippet
class DailyVisit(models.Model):
    """Daily visit counter linked to a VisitorIP (row count = unique, sum = total)."""

    date = models.DateField(db_index=True)
    visitor = models.ForeignKey(
        VisitorIP,
        on_delete=models.CASCADE,
        related_name="daily_visits",
    )
    visit_count = models.PositiveIntegerField(default=1)
    last_path = models.CharField(max_length=255, blank=True, default="/")
    first_visit_at = models.DateTimeField(auto_now_add=True)
    last_visit_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-visit_count", "-last_visit_at"]
        verbose_name = "Daily Visit"
        verbose_name_plural = "Daily Visits"
        constraints = [
            models.UniqueConstraint(
                fields=["date", "visitor"],
                name="uniq_daily_visit_date_visitor",
            )
        ]

    def __str__(self) -> str:
        return f"{self.date} | {self.visitor.ip_address} ({self.visit_count})"
