from rest_framework import serializers

from telemetry.models import ProjectTelemetry


class ProjectTelemetrySerializer(serializers.ModelSerializer):
    project_id = serializers.IntegerField(source="project.id", read_only=True)
    project_slug = serializers.CharField(source="project.slug", read_only=True)
    project_title = serializers.CharField(source="project.title", read_only=True)
    repo_url = serializers.URLField(source="project.repo_url", read_only=True)
    live_url = serializers.URLField(source="project.live_url", read_only=True)
    is_live = serializers.BooleanField(source="project.is_live", read_only=True)
    github_stars_seed = serializers.IntegerField(
        source="project.github_stars_seed", read_only=True
    )

    class Meta:
        model = ProjectTelemetry
        fields = [
            "project_id",
            "project_slug",
            "project_title",
            "repo_url",
            "live_url",
            "is_live",
            "github_stars_seed",
            "github_stars",
            "latest_commit_sha",
            "latest_commit_message",
            "latest_commit_at",
            "latest_commit_url",
            "demo_status_code",
            "demo_latency_ms",
            "demo_checked_at",
            "extra",
            "updated_at",
        ]
