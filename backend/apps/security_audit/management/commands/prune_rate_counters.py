from django.core.management import BaseCommand
from django.utils import timezone

from ...models import RateCounter


class Command(BaseCommand):
    help = "Remove expired rate-limit counters using the migration role."

    def handle(self, *args, **options):
        deleted, _ = RateCounter.objects.filter(
            window_end__lte=int(timezone.now().timestamp())
        ).delete()
        self.stdout.write(f"Removed {deleted} expired counters.")
