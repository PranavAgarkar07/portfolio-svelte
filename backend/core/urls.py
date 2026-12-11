from django.urls import path

from core.views import HealthCheckView, ResumeRedirectView

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("resume/", ResumeRedirectView.as_view(), name="resume-redirect"),
]
