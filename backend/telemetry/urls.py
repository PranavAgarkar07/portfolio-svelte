from django.urls import path

from telemetry.views import ProjectTelemetryListView

urlpatterns = [
    path("projects-telemetry/", ProjectTelemetryListView.as_view(), name="projects-telemetry"),
]
