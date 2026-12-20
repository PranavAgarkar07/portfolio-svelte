from django.contrib import admin

from core.geoip import lookup_and_save_ip_location
from core.models import BlogVisit, DailyVisit, ResumeClickStat, VisitorIP


@admin.action(description="Lookup nearest location for selected IPs")
def lookup_selected_ip_locations(modeladmin, request, queryset):
    updated = 0
    for visitor in queryset:
        if lookup_and_save_ip_location(visitor.pk, force=True):
            updated += 1
    modeladmin.message_user(request, f"Updated location for {updated} visitor IP(s).")


@admin.register(VisitorIP)
class VisitorIPAdmin(admin.ModelAdmin):
    list_display = ("ip_address", "location_label", "isp", "total_visits", "last_seen")
    list_filter = ("country", "geo_looked_up")
    search_fields = ("ip_address", "city", "region", "country", "isp")
    actions = (lookup_selected_ip_locations,)
    readonly_fields = (
        "ip_address",
        "city",
        "region",
        "country",
        "country_code",
        "latitude",
        "longitude",
        "isp",
        "geo_looked_up",
        "total_visits",
        "first_seen",
        "last_seen",
    )


@admin.register(DailyVisit)
class DailyVisitAdmin(admin.ModelAdmin):
    list_display = ("date", "visitor", "visitor_location", "visit_count", "last_path", "last_visit_at")
    list_filter = ("date", "visitor__country")
    search_fields = ("visitor__ip_address", "visitor__city", "visitor__region", "visitor__country", "last_path")
    readonly_fields = ("date", "visitor", "visit_count", "last_path", "first_visit_at", "last_visit_at")

    @admin.display(description="Location")
    def visitor_location(self, obj: DailyVisit) -> str:
        return obj.visitor.location_label or "-"


@admin.register(ResumeClickStat)
class ResumeClickStatAdmin(admin.ModelAdmin):
    list_display = ("date", "source", "count")
    list_filter = ("date", "source")


@admin.register(BlogVisit)
class BlogVisitAdmin(admin.ModelAdmin):
    list_display = ("slug", "source", "created_at")
    list_filter = ("slug", "source")
    search_fields = ("slug",)
    readonly_fields = ("slug", "source", "created_at")
