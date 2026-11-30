"""Felles for sidene som krever innlogging."""

from fastapi import Request
from fastapi.responses import RedirectResponse

from app.sessions import OKT_COOKIE


def til_innlogging(request: Request) -> RedirectResponse:
    """Til innloggingssiden, med forklaringen når økten er utløpt."""
    utlopt = request.app.state.okter.er_utlopt(request.cookies.get(OKT_COOKIE))
    return RedirectResponse("/logg-inn?utlopt=1" if utlopt else "/logg-inn", status_code=303)
