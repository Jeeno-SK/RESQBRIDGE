import os
from time import sleep
from uuid import UUID

from django.conf import settings
from django.core.management import BaseCommand, CommandError

from apps.communications.services import process_attempt
from common.outbox.dispatcher import dispatch_one
from common.outbox.profiles import validate_handlers


class Command(BaseCommand):
    help = "Run the internal synthetic communication worker."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true")
        parser.add_argument("--fail-message", type=UUID)

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "runtime":
            raise CommandError("The worker requires the isolated runtime role.")
        if options["fail_message"] and not options["once"]:
            raise CommandError(
                "Fixture failure is available only for one worker cycle."
            )
        handlers = {}
        try:
            validate_handlers(settings.OUTBOX_RELEASE_PROFILE, handlers)
        except ValueError as error:
            raise CommandError(str(error)) from error
        while True:
            processed = process_attempt(failure_id=options["fail_message"])
            dispatched = dispatch_one(handlers)
            if options["once"]:
                return
            if not (processed or dispatched):
                sleep(1)
