from django.core.management.base import BaseCommand

from apps.accounts.services import sync_permissions


class Command(BaseCommand):
    help = "Create or refresh permission codes from the navigation registry (safe to run on every deploy)."

    def handle(self, *args, **options):
        codes = sync_permissions()
        self.stdout.write(self.style.SUCCESS(f"{len(codes)} permission codes in sync."))
