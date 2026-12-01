"""Oppstart av Supersøker: lager FastAPI-appen og kobler på rutene."""

import asyncio
import logging
import time
from asyncio import sleep
from collections.abc import Callable
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.accounts import Kontolager
from app.config import Settings
from app.operasjoner import Operasjoner
from app.routes import auth, pages
from app.sessions import Okter

logger = logging.getLogger(__name__)

MAL_MAPPE = Path(__file__).parent / "templates"
STATIC_MAPPE = Path(__file__).parent / "static"
RYDDEINTERVALL = 60  # sekunder mellom hver opprydding av utløpte økter


@asynccontextmanager
async def _rydd_okter_jevnlig(app: FastAPI):
    """Bakgrunnsjobben kaller bare `Okter.rydd`, så utløpte økter forsvinner uten åpen fane."""

    async def lokke() -> None:
        while True:
            await sleep(RYDDEINTERVALL)
            try:
                app.state.okter.rydd()
            except Exception:
                logger.error("Opprydding av økter feilet. Prøver igjen ved neste intervall.")

    oppgave = asyncio.create_task(lokke())
    try:
        yield
    finally:
        oppgave.cancel()
        with suppress(asyncio.CancelledError):
            await oppgave


def create_app(
    settings: Settings | None = None, klokke: Callable[[], float] = time.monotonic
) -> FastAPI:
    """Lager appen. Testene sender inn egne innstillinger og en egen klokke."""
    settings = settings or Settings()
    templates = Jinja2Templates(directory=MAL_MAPPE)
    templates.env.globals["settings"] = settings

    app = FastAPI(title="Supersøker", lifespan=_rydd_okter_jevnlig)
    app.state.templates = templates
    lager = Kontolager(settings.database, api_modus=settings.mode == "api")
    if settings.mode == "mock":
        lager.last_testbruker(settings.testbruker_fil)
    app.state.kontoer = lager
    app.state.okter = Okter(klokke)
    app.state.operasjoner = Operasjoner(app.state.okter)
    app.mount("/static", StaticFiles(directory=STATIC_MAPPE), name="static")
    app.include_router(pages.router)
    app.include_router(auth.router)
    return app
