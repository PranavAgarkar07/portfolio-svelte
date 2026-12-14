from django.urls import path

from core.views import (
    HealthCheckView,
    ResumeRedirectView,
    VisitorAnalyticsSummaryView,
    VisitorAnalyticsTrackView,
)

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("resume/", ResumeRedirectView.as_view(), name="resume-redirect"),
    path("analytics/visit/", VisitorAnalyticsTrackView.as_view(), name="analytics-visit"),
    path("analytics/summary/", VisitorAnalyticsSummaryView.as_view(), name="analytics-summary"),
]
