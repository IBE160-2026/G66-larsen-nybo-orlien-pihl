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
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.accounts import Kontolager
from app.config import Settings
from app.models.api import TIDSAVBRUDD as API_TIDSAVBRUDD
from app.models.api import ApiAdapter
from app.models.budget import Budsjett
from app.models.contracts import Modelladapter
from app.models.mock import MockAdapter
from app.operasjoner import Operasjoner
from app.routes import auth, steg_1, steg_2, steg_3
from app.sessions import Okter
from app.stegnavigasjon import Stegnavigasjon, steglenke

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


class IngenLagring:
    """`Cache-Control: no-store` på alt utenom statiske filer, så arbeidsdata ikke mellomlagres.

    En ren ASGI-mellomvare, så den ikke rører mottaket av opplastinger.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"].startswith("/static/"):
            await self.app(scope, receive, send)
            return

        async def send_med_hode(melding: Message) -> None:
            if melding["type"] == "http.response.start":
                MutableHeaders(scope=melding)["Cache-Control"] = "no-store"
            await send(melding)

        await self.app(scope, receive, send_med_hode)


def create_app(
    settings: Settings | None = None,
    klokke: Callable[[], float] = time.monotonic,
    *,
    api_adapter: Modelladapter | None = None,
    api_budsjett: Budsjett | None = None,
) -> FastAPI:
    """Lager appen. Testene sender inn egne innstillinger og en egen klokke."""
    settings = settings or Settings()
    templates = Jinja2Templates(directory=MAL_MAPPE)
    templates.env.globals["settings"] = settings
    templates.env.globals["steglenke"] = steglenke

    # Ingen automatisk API-dokumentasjon: alle sider unntatt innlogging krever innlogging
    app = FastAPI(
        title="Supersøker",
        lifespan=_rydd_okter_jevnlig,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(Stegnavigasjon)  # innenfor IngenLagring, så også omdirigeringen får no-store
    app.add_middleware(IngenLagring)
    app.state.settings = settings
    # Samme sperrede budsjett som holdes av kontrollert serverlevetid.
    app.state.api_budsjett = api_budsjett
    if settings.mode == "mock":
        app.state.modell = MockAdapter()
    else:
        # Vanlig oppstart har ingen verifisert pris eller tildeling.
        app.state.modell = api_adapter or ApiAdapter(
            settings.openai_api_key,
            settings.openai_modell,
            api_budsjett if api_budsjett is not None else Budsjett(),
        )
    app.state.templates = templates
    lager = Kontolager(settings.database, api_modus=settings.mode == "api")
    if settings.mode == "mock":
        lager.last_testbruker(settings.testbruker_fil)
    app.state.kontoer = lager
    app.state.okter = Okter(klokke)
    app.state.operasjoner = (
        Operasjoner(app.state.okter, API_TIDSAVBRUDD)
        if settings.mode == "api"
        else Operasjoner(app.state.okter)
    )
    app.mount("/static", StaticFiles(directory=STATIC_MAPPE), name="static")
    app.include_router(steg_1.router)
    app.include_router(steg_2.router)
    app.include_router(steg_3.router)
    app.include_router(auth.router)
    return app
