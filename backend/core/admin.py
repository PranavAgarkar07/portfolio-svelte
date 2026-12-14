from django.contrib import admin

from core.models import DailyVisit, ResumeClickStat, VisitorIP


@admin.register(VisitorIP)
class VisitorIPAdmin(admin.ModelAdmin):
    list_display = ("ip_address", "total_visits", "first_seen", "last_seen")
    search_fields = ("ip_address",)
    readonly_fields = ("ip_address", "total_visits", "first_seen", "last_seen")


@admin.register(DailyVisit)
class DailyVisitAdmin(admin.ModelAdmin):
    list_display = ("date", "visitor", "visit_count", "last_path", "last_visit_at")
    list_filter = ("date",)
    search_fields = ("visitor__ip_address", "last_path")
    readonly_fields = ("date", "visitor", "visit_count", "last_path", "first_visit_at", "last_visit_at")


@admin.register(ResumeClickStat)
class ResumeClickStatAdmin(admin.ModelAdmin):
    list_display = ("date", "source", "count")
    list_filter = ("date", "source")
