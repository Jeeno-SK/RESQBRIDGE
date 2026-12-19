from django.apps import AppConfig


class ResourceCoordinationConfig(AppConfig):
    name = "apps.resource_coordination"

    def ready(self):
        from apps.incident_reconciliation.closure import register_assignment_check

        from .selectors import may_close_incident

        register_assignment_check(may_close_incident)
