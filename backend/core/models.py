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


class BlogVisit(models.Model):
    """Simple per-visit log of which platform sent a reader to a blog post."""

    slug = models.CharField(max_length=255, db_index=True)
    source = models.CharField(max_length=64, default="direct")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Blog Visit"
        verbose_name_plural = "Blog Visits"

    def __str__(self) -> str:
        return f"{self.slug} [{self.source}]"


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
    """Unique visitor IP record linked to per-day visit counts and nearest IP location."""

    ip_address = models.GenericIPAddressField(unique=True)
    country = models.CharField(max_length=100, blank=True, default="")
    country_code = models.CharField(max_length=8, blank=True, default="")
    region = models.CharField(max_length=100, blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    isp = models.CharField(max_length=160, blank=True, default="")
    geo_looked_up = models.BooleanField(default=False)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    total_visits = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-last_seen", "-total_visits"]
        verbose_name = "Visitor IP"
        verbose_name_plural = "Visitor IPs"

    @property
    def location_label(self) -> str:
        return ", ".join(part for part in (self.city, self.region, self.country) if part)

    def __str__(self) -> str:
        loc = f" · {self.location_label}" if self.location_label else ""
        return f"{self.ip_address}{loc} ({self.total_visits} visits)"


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
