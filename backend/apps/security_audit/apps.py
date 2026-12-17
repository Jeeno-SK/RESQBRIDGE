from django.apps import AppConfig


class SecurityAuditConfig(AppConfig):
    name = "apps.security_audit"

    def ready(self):
        from common.audit import register_recorder

        from .services import record_audit

        register_recorder(record_audit)
