"""Management command to idempotently import portfolio content into Wagtail CMS."""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from core.importers import run_portfolio_import


class Command(BaseCommand):
    help = "Idempotently import projects, certifications, blog posts, and active resume into Wagtail."

    def add_arguments(self, parser):
        parser.add_argument(
            "--repo-root",
            default=str(Path(settings.BASE_DIR).parent),
            help="Path to the portfolio-svelte repository root.",
        )
        parser.add_argument(
            "--reupload",
            action="store_true",
            help="Re-upload static images/documents to the active storage backend even if DB rows already exist.",
        )

    def handle(self, *args, **options):
        repo_root = Path(options["repo_root"])
        reupload = bool(options["reupload"])
        with transaction.atomic():
            counts = run_portfolio_import(repo_root, reupload=reupload)
        bucket = (
            settings.STORAGES.get("default", {}).get("OPTIONS", {}).get("bucket_name")
            or settings.STORAGES.get("default", {}).get("BACKEND")
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Imported projects={counts['projects']}, "
                f"certifications={counts['certifications']}, "
                f"blog_posts={counts['blog_posts']}, "
                f"resume_updated={counts['resume_updated']}, "
                f"storage={bucket}"
            )
        )
