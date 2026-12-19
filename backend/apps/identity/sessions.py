from django.contrib.auth import authenticate, login, logout
from django.utils import timezone

IDLE_SECONDS = 30 * 60
ABSOLUTE_SECONDS = 8 * 60 * 60


def authenticate_session(request, login_name, password):
    from .models import User

    normalized = User.normalize_username(login_name).strip().casefold()
    user = authenticate(request, login=normalized, password=password)
    if user is None:
        return None
    request.session.flush()
    login(request, user)
    now = int(timezone.now().timestamp())
    request.session["issued"] = now
    request.session["seen"] = now
    request.session["account_version"] = user.version
    request.session.set_expiry(IDLE_SECONDS)
    return user


def current_user(request, *, refresh=True):
    user = request.user
    issued = request.session.get("issued")
    seen = request.session.get("seen")
    now = int(timezone.now().timestamp())
    if (
        not user.is_authenticated
        or request.session.get("account_version") != user.version
        or not isinstance(issued, int)
        or not isinstance(seen, int)
        or not issued <= seen <= now
        or now - seen >= IDLE_SECONDS
        or now - issued >= ABSOLUTE_SECONDS
    ):
        if refresh and request.session.session_key:
            logout(request)
        return None
    if refresh:
        request.session["seen"] = now
        request.session.set_expiry(min(IDLE_SECONDS, ABSOLUTE_SECONDS - (now - issued)))
    return user


def rotate_after_privilege_change(request, user):
    request.session.cycle_key()
    request.session["account_version"] = user.version
