"""Management command to refresh GitHub and live demo telemetry."""

from django.core.management.base import BaseCommand

from telemetry.tasks import sync_projects_telemetry


class Command(BaseCommand):
    help = "Poll GitHub stars/latest commits and live demo latency for published projects."

    def handle(self, *args, **options):
        result = sync_projects_telemetry()
        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {result['synced']} project(s) with {result['errors']} error(s)"
            )
        )
