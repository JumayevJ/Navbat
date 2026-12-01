from django.core.management.base import BaseCommand
from django.utils import timezone

from navbat.models import RateBucket


class Command(BaseCommand):
    help = "Remove expired rate-limit records."

    def handle(self, *args, **options):
        count, _ = RateBucket.objects.filter(expires_at__lte=timezone.now()).delete()
        self.stdout.write(f"Removed {count} expired rate-limit records.")
