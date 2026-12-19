from uuid import UUID

from django.core.management import BaseCommand, CommandError

from apps.identity.models import User
from apps.identity.services import Rejected
from apps.incident_reconciliation.services import refresh_candidates


class Command(BaseCommand):
    help = "Refresh suggestions for a synthetic incident using an authorized dispatcher scope."

    def add_arguments(self, parser):
        parser.add_argument("actor_id", type=UUID)
        parser.add_argument("organization_id", type=UUID)
        parser.add_argument("incident_id", type=UUID)

    def handle(self, *args, actor_id, organization_id, incident_id, **options):
        actor = User.objects.filter(pk=actor_id, is_active=True).first()
        if actor is None:
            raise CommandError("Dispatcher scope unavailable.")
        try:
            refresh_candidates(actor, organization_id, incident_id)
        except Rejected as error:
            raise CommandError("Incident review unavailable.") from error
