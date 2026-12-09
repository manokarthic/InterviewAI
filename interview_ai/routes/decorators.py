from functools import wraps

from flask import redirect, session, url_for


def login_required(view):
    """Redirect anonymous visitors to login before a protected view runs."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view
