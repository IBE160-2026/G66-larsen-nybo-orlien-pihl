"""Felles for sidene som krever innlogging."""

from fastapi.responses import RedirectResponse


def til_innlogging() -> RedirectResponse:
    """Til innloggingssiden, som selv ser på økt-cookien om økten er utløpt."""
    return RedirectResponse("/logg-inn", status_code=303)
