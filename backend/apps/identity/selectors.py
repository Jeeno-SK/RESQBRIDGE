from .models import Membership, Organization


def check_access(user, org, role):
    return Membership.objects.filter(
        user=user,
        user__is_active=True,
        org_id=org,
        org__state="active",
        role=role,
        state="active",
    ).exists()


def visible_orgs(user, role=None):
    memberships = Membership.objects.filter(
        user=user, user__is_active=True, state="active"
    )
    if role:
        memberships = memberships.filter(role=role)
    return Organization.objects.filter(
        state="active", pk__in=memberships.values("org_id")
    )


def intake_organization():
    selected = list(Organization.objects.filter(intake=True, state="active")[:2])
    return selected[0] if len(selected) == 1 else None
