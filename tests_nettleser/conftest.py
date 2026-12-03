"""Oppsett for nettlesertestene (story 5.2, #37): appen i mock på loopback og headless Chromium.

Kjøres med `uv run --group nettleser pytest tests_nettleser`, se README. Appen startes i samme
prosess, så testene kan telle modellkall, styre klokken og lese økten på serveren.
"""

import asyncio
import socket
import threading
import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import uvicorn
from fastapi import FastAPI
from starlette.types import ASGIApp, Receive, Scope, Send

try:
    from playwright.sync_api import Browser, Page, Playwright, sync_playwright
except ImportError as feil:
    raise ImportError(
        "Playwright er ikke installert. Nettlesertestene trenger avhengighetsgruppen "
        "«nettleser»: kjør `uv run --group nettleser playwright install chromium` og så "
        "`uv run --group nettleser pytest tests_nettleser` (se README)."
    ) from feil

from app.config import Settings
from app.main import create_app
from app.routes.steg_2 import SVAR_URL, TEKST_URL
from app.routes.steg_3 import LAGRE_URL
from app.sessions import OKT_COOKIE
from tests.tellemodell import Tellemodell
from tests.test_okter import Klokke

TESTBRUKER_FIL = Path(__file__).parent.parent / "tests" / "fixtures" / "testbruker.json"
OPPSTARTSFRIST = 10.0  # sekunder
AVSLUTNINGSFRIST = 10.0
# Autolagringene som kan holdes igjen, og sidene som slipper dem (steg 2 og steg 3)
LAGRINGER = {SVAR_URL, LAGRE_URL}
SIDER = {"/gap-analyse", TEKST_URL}


class HoldLagring:
    """ASGI-innpakning som kan holde autolagringen igjen til siden den hører til, vises på nytt.

    Med `hold()` venter `POST /gap-analyse/svar` og `POST /tekst/lagre` til en visning av steg 2
    eller steg 3 har startet. Slik er en redigering ukvittert når nettleseren laster siden på nytt
    (T-10). Testene holder én lagring om gangen, så det spiller ingen rolle hvilket steg som
    slipper den.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.aktiv = False
        self.holdt = 0  # lagringer som måtte vente på en ny visning
        self._slipp: asyncio.Event | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

    def hold(self) -> None:
        self.aktiv = True
        self._slipp = None  # lages i serverens løkke ved neste forespørsel

    def slipp(self) -> None:
        """Slår av holdingen og slipper en lagring som venter. Kalles fra testtråden."""
        self.aktiv = False
        if self._slipp is not None and self._loop is not None:
            self._loop.call_soon_threadsafe(self._slipp.set)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and self.aktiv:
            if self._slipp is None:
                self._loop = asyncio.get_running_loop()
                self._slipp = asyncio.Event()
            if scope["method"] == "POST" and scope["path"] in LAGRINGER:
                if not self._slipp.is_set():
                    self.holdt += 1
                    await self._slipp.wait()
            elif scope["method"] == "GET" and scope["path"] in SIDER:
                self._slipp.set()
        await self.app(scope, receive, send)


class _Server(uvicorn.Server):
    """Uvicorn som sier fra når den tar imot forespørsler."""

    def __init__(self, config: uvicorn.Config) -> None:
        super().__init__(config)
        self.klar = threading.Event()

    async def startup(self, sockets: list[socket.socket] | None = None) -> None:
        await super().startup(sockets)
        self.klar.set()


@dataclass
class Testserver:
    url: str
    app: FastAPI
    modell: Tellemodell
    klokke: Klokke
    lagring: HoldLagring

    @property
    def kall(self) -> tuple[int, int]:
        """(analyser, tekster) siden serveren startet."""
        return self.modell.analyser_kall, self.modell.tekst_kall

    def sist_aktiv(self, okt_id: str) -> float:
        """Når økten sist registrerte aktivitet. Oppslaget endrer ingenting."""
        okt = self.app.state.okter.hent(okt_id)
        assert okt is not None, "Økten finnes ikke på serveren"
        return okt.sist_aktiv


@pytest.fixture
def server(tmp_path) -> Iterator[Testserver]:
    """En fersk app i mock med testbrukeren, midlertidig database og en ledig port på loopback."""
    klokke = Klokke()
    settings = Settings(
        mode="mock",
        database=tmp_path / "data" / "test.db",
        testbruker_fil=TESTBRUKER_FIL,
        _env_file=None,
    )
    app = create_app(settings, klokke)
    app.state.modell = modell = Tellemodell()
    lagring = HoldLagring(app)

    # Porten bindes før tråden starter, så den er reservert og kjent med en gang
    sokkel = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sokkel.bind(("127.0.0.1", 0))
    port = sokkel.getsockname()[1]
    uvicorn_server = _Server(
        uvicorn.Config(lagring, log_level="warning", timeout_graceful_shutdown=2)
    )
    traad = threading.Thread(target=uvicorn_server.run, kwargs={"sockets": [sokkel]}, daemon=True)
    traad.start()
    try:
        frist = time.monotonic() + OPPSTARTSFRIST
        while not uvicorn_server.klar.wait(0.1):
            if not traad.is_alive():
                pytest.fail("Testserveren stoppet under oppstarten. Se feilen over.")
            if time.monotonic() > frist:
                pytest.fail(f"Testserveren startet ikke innen {OPPSTARTSFRIST:.0f} sekunder.")
        if not uvicorn_server.started:
            pytest.fail("Testserveren stoppet under oppstarten. Se feilen over.")
        yield Testserver(f"http://127.0.0.1:{port}", app, modell, klokke, lagring)
    finally:
        uvicorn_server.should_exit = True
        traad.join(AVSLUTNINGSFRIST)
        sokkel.close()
        if traad.is_alive():
            pytest.fail(f"Testserveren stoppet ikke innen {AVSLUTNINGSFRIST:.0f} sekunder.")


@pytest.fixture(scope="session")
def playwright() -> Iterator[Playwright]:
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def nettleser(playwright: Playwright) -> Iterator[Browser]:
    nettleser = playwright.chromium.launch(headless=True)
    yield nettleser
    nettleser.close()


@dataclass
class Side:
    page: Page
    server: Testserver
    eksterne: list[str] = field(default_factory=list)

    def okt_id(self) -> str:
        cookies = {c["name"]: c["value"] for c in self.page.context.cookies(self.server.url)}
        return cookies[OKT_COOKIE]


@pytest.fixture
def side(nettleser: Browser, server: Testserver) -> Iterator[Side]:
    """En ny fane i en egen kontekst. Forespørsler utenfor testserveren stoppes og samles."""
    kontekst = nettleser.new_context(base_url=server.url)
    resultat = Side(kontekst.new_page(), server)

    def bare_testserveren(route) -> None:
        url = route.request.url
        if url == server.url or url.startswith(server.url + "/"):
            route.continue_()
        else:
            resultat.eksterne.append(url)
            route.abort()

    kontekst.route("**/*", bare_testserveren)
    yield resultat
    kontekst.close()
    assert resultat.eksterne == [], f"Forespørsler utenfor testserveren: {resultat.eksterne}"
