"""Oppstart av Supersøker: lager FastAPI-appen og kobler på rutene."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.accounts import Kontolager
from app.config import Settings
from app.routes import auth, pages
from app.sessions import Okter

MAL_MAPPE = Path(__file__).parent / "templates"
STATIC_MAPPE = Path(__file__).parent / "static"


def create_app(settings: Settings | None = None) -> FastAPI:
    """Lager appen. Testene sender inn egne innstillinger."""
    settings = settings or Settings()
    templates = Jinja2Templates(directory=MAL_MAPPE)
    templates.env.globals["settings"] = settings

    app = FastAPI(title="Supersøker")
    app.state.templates = templates
    lager = Kontolager(settings.database, api_modus=settings.mode == "api")
    if settings.mode == "mock":
        lager.last_testbruker(settings.testbruker_fil)
    app.state.kontoer = lager
    app.state.okter = Okter()
    app.mount("/static", StaticFiles(directory=STATIC_MAPPE), name="static")
    app.include_router(pages.router)
    app.include_router(auth.router)
    return app
