from rest_framework.generics import ListAPIView

from telemetry.models import ProjectTelemetry
from telemetry.serializers import ProjectTelemetrySerializer


class ProjectTelemetryListView(ListAPIView):
    """Serve cached GitHub and live demo telemetry for published projects."""

    authentication_classes = []
    permission_classes = []
    serializer_class = ProjectTelemetrySerializer
    queryset = (
        ProjectTelemetry.objects.select_related("project")
        .filter(project__live=True)
        .order_by("project__display_order", "project_id")
    )
