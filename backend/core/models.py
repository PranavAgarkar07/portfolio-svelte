"""Core Wagtail settings and anonymized resume tracking models."""

from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting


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
