from uuid import uuid4

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models import Q, Value
from django.db.models.functions import Length, Trim
from django.db.models.lookups import GreaterThan


class Versioned(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True


class UserManager(BaseUserManager):
    def create_user(self, login, password, **fields):
        login = self.model.normalize_username(login).strip().casefold()
        if not login or len(login) > 120:
            raise ValueError("Invalid login.")
        user = self.model(login=login, **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, Versioned):
    login = models.CharField(max_length=120, unique=True)
    is_active = models.BooleanField(default=True)
    objects = UserManager()
    USERNAME_FIELD = "login"

    class Meta:
        db_table = "users"
        constraints = [
            models.CheckConstraint(condition=Q(version__gt=0), name="user_version"),
            models.CheckConstraint(
                condition=GreaterThan(Length(Trim("login")), Value(0)),
                name="user_login",
            ),
        ]


class Organization(Versioned):
    code = models.CharField(max_length=120, unique=True)
    display_name = models.CharField(max_length=120)
    intake = models.BooleanField(default=False)
    state = models.CharField(max_length=120, default="active")

    class Meta:
        db_table = "organizations"
        constraints = [
            models.CheckConstraint(condition=Q(version__gt=0), name="org_version"),
            models.CheckConstraint(
                condition=Q(state__in=["active", "inactive"]), name="org_state"
            ),
            models.CheckConstraint(
                condition=GreaterThan(Length(Trim("code")), Value(0)), name="org_code"
            ),
            models.CheckConstraint(
                condition=GreaterThan(Length(Trim("display_name")), Value(0)),
                name="org_name",
            ),
        ]


ROLES = (
    "reporter",
    "dispatcher",
    "responder",
    "hospital",
    "volunteer",
    "admin",
    "auditor",
    "operator",
)
TRANSITIONS = {
    "pending": {"active", "revoked"},
    "active": {"suspended", "revoked"},
    "suspended": {"active", "revoked"},
    "revoked": set(),
}


class Membership(Versioned):
    org = models.ForeignKey(Organization, on_delete=models.PROTECT)
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    role = models.CharField(max_length=120)
    state = models.CharField(max_length=120, default="pending")

    class Meta:
        db_table = "memberships"
        constraints = [
            models.CheckConstraint(
                condition=Q(version__gt=0), name="membership_version"
            ),
            models.CheckConstraint(condition=Q(role__in=ROLES), name="membership_role"),
            models.CheckConstraint(
                condition=Q(state__in=TRANSITIONS), name="membership_state"
            ),
            models.UniqueConstraint(
                fields=["org", "user", "role"], name="membership_scope_role"
            ),
        ]


class PlatformGrant(Versioned):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    provisioned_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="+")
    revoked_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="+", null=True
    )
    revoked_at = models.DateTimeField(null=True)

    class Meta:
        db_table = "identity_platform_grants"
        constraints = [
            models.CheckConstraint(
                condition=~Q(user=models.F("provisioned_by")),
                name="platform_grant_no_self",
            ),
            models.CheckConstraint(
                condition=Q(revoked_at__isnull=True, revoked_by__isnull=True)
                | Q(revoked_at__isnull=False, revoked_by__isnull=False),
                name="platform_grant_revocation",
            ),
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(revoked_at__isnull=True),
                name="platform_grant_one_active",
            ),
        ]


class Enrollment(models.Model):
    membership = models.OneToOneField(
        Membership, on_delete=models.PROTECT, primary_key=True
    )
    verified_by = models.ForeignKey(User, on_delete=models.PROTECT)
    verified_at = models.DateTimeField(auto_now_add=True)
    evidence_id = models.UUIDField()

    class Meta:
        db_table = "identity_enrollments"
