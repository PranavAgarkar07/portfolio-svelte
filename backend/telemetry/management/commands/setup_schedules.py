"""Idempotent command registering django-q2 periodic telemetry polling."""

from django.core.management.base import BaseCommand
from django_q.models import Schedule


class Command(BaseCommand):
    help = "Register or update periodic django-q2 schedules."

    def handle(self, *args, **options):
        schedule, created = Schedule.objects.update_or_create(
            name="sync-projects-telemetry",
            defaults={
                "func": "telemetry.tasks.sync_projects_telemetry",
                "schedule_type": Schedule.MINUTES,
                "minutes": 15,
                "repeats": -1,
            },
        )
        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action} schedule '{schedule.name}'"))
