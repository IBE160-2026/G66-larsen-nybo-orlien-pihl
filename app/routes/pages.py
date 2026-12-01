"""Felles for sidene som krever innlogging."""

from fastapi import Request
from fastapi.responses import RedirectResponse


def til_innlogging(request: Request) -> RedirectResponse:
    """Innloggingssiden utleder eventuell utløpsmelding fra økt-cookien."""
    return RedirectResponse("/logg-inn", status_code=303)
