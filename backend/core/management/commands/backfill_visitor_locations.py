"""Backfill nearest IP location for existing VisitorIP rows with geo_looked_up=False."""

from django.core.management.base import BaseCommand

from core.geoip import lookup_and_save_ip_location
from core.models import VisitorIP


class Command(BaseCommand):
    help = "Populate nearest geolocation fields for existing VisitorIP records."

    def handle(self, *args, **options):
        pending_ids = list(
            VisitorIP.objects.filter(geo_looked_up=False).values_list("pk", flat=True)
        )
        updated = 0
        for visitor_id in pending_ids:
            if lookup_and_save_ip_location(visitor_id):
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Checked {len(pending_ids)} pending IP(s); updated {updated} location(s)."
            )
        )
