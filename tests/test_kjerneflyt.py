"""Hele kjerneflyten (UJ-1) i mock gjennom HTTP, fra innlogging til teksten i steg 3.

Story 5.1, issue #37. Hvert testpar kjøres med innlimt CV, TXT og tekstbasert PDF og begge
teksttypene (24 kombinasjoner). Kopiering og fokus i nettleseren testes i story 5.2.
"""

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.models.mock import EKSEMPELMERKNAD, MockAdapter, demosvar_for_krav
from app.soknadstekst import TEKSTVALG
from tests.test_documents import PDF_MAPPE, TESTPAR
from tests.test_okter import Klokke, logg_inn_som_testbruker
from tests.test_steg_1 import (
    SCENARIOER,
    analyser,
    assert_viser_testpar,
    feltverdi,
    send,
    stilling,
    vis,
)
from tests.test_steg_3 import (
    HELT,
    OPPGITT,
    assert_laget,
    brevtekst,
    kildeliste,
    lag,
    les_par,
    steg_3,
)

INNDATA = ["innlimt", "txt", "pdf"]
# Alle sidene i flyten. Å vise dem, også flere ganger, skal aldri starte et modellkall.
SIDER = ["/", "/gap-analyse", "/tekst"]


class Tellemodell(MockAdapter):
    """Mock som teller analyser og tekster."""

    def __init__(self) -> None:
        self.analyser_kall = 0
        self.tekst_kall = 0

    def analyser(self, grunnlag):
        self.analyser_kall += 1
        return super().analyser(grunnlag)

    def lag_tekst(self, grunnlag, analyse, svar, resultattype):
        self.tekst_kall += 1
        return super().lag_tekst(grunnlag, analyse, svar, resultattype)


@pytest.fixture
def klient() -> TestClient:
    """En fersk app i mock-modus, uten innlogget bruker."""
    app = create_app(Settings(mode="mock", _env_file=None), Klokke())
    app.state.modell = Tellemodell()
    return TestClient(app, follow_redirects=False)


def legg_inn_cv(klient: TestClient, scenario_id: str, inndata: str, cv: str) -> str:
    """CV-teksten slik den står i skjemaet etter innliming eller «Les inn filen»."""
    if inndata == "innlimt":
        return cv
    if inndata == "txt":
        fil = ("cv.txt", (TESTPAR / scenario_id / "cv.txt").read_bytes())
    else:
        fil = ("cv.pdf", (PDF_MAPPE / f"{scenario_id}.pdf").read_bytes())
    svar = send(klient, "les-fil", fil=fil)
    assert (svar.status_code, svar.headers["location"]) == (303, "/")
    return feltverdi(vis(klient), "cv")


@pytest.mark.parametrize("valg", TEKSTVALG)
@pytest.mark.parametrize("inndata", INNDATA)
@pytest.mark.parametrize("scenario_id", SCENARIOER)
def test_kjerneflyten_fra_innlogging_til_tekst(klient, scenario_id, inndata, valg):
    cv, annonse, fasit = les_par(scenario_id)
    modell = klient.app.state.modell

    # Innlogging
    svar = klient.get("/")
    assert (svar.status_code, svar.headers["location"]) == (303, "/logg-inn")
    logg_inn_som_testbruker(klient)

    # Steg 1: CV-en fra valgt kilde, annonsen limes inn
    innlest = legg_inn_cv(klient, scenario_id, inndata, cv)
    assert innlest.split() == cv.split()  # samme ord, uansett kilde
    forste = analyser(klient, cv=innlest, annonse=annonse)
    assert (forste.status_code, forste.headers["location"]) == (303, "/")
    assert stilling(klient) == fasit["stilling"]  # stillingsfeltene er funnet i annonsen
    assert modell.analyser_kall == 0  # første trykk er bare en kontroll
    andre = analyser(klient, cv=innlest, annonse=annonse, **fasit["stilling"])
    assert (andre.status_code, andre.headers["location"]) == (303, "/gap-analyse")

    # Steg 2: gap-analysen viser testparets krav, og det manglende kravet besvares
    assert_viser_testpar(klient, scenario_id)
    # Uendret inndata før svarene finnes gir ingen ny analyse
    igjen = analyser(klient, cv=innlest, annonse=annonse, **fasit["stilling"])
    assert (igjen.status_code, igjen.headers["location"]) == (303, "/gap-analyse")
    assert modell.analyser_kall == 1
    mangler = [krav for krav in fasit["krav"] if krav["status"] == "mangler"]
    dekket = [krav for krav in fasit["krav"] if krav["status"] == "dekket"]
    egensvar = demosvar_for_krav(mangler[0]["id"])[0] if mangler else None
    assert_laget(lag(klient, svar=egensvar, valg=valg))

    # Steg 3: teksten og det den bygger på
    side = steg_3(klient)
    tekst = brevtekst(side)
    tittel, arbeidsgiver = fasit["stilling"]["tittel"], fasit["stilling"]["arbeidsgiver"]
    assert f"Jeg søker stillingen «{tittel}» hos {arbeidsgiver}." in tekst
    if valg == HELT:
        assert tekst.splitlines()[-2:] == ["Vennlig hilsen", cv.splitlines()[0]]
    else:
        assert all(linje.startswith("- ") for linje in tekst.splitlines())
    kilder = kildeliste(side)
    for krav in dekket:
        assert ["Fra CV-en din", f"«{krav['kilde']}»"] in kilder
    if egensvar:
        assert f"{egensvar}." in tekst
        assert kilder[-1] == [mangler[0]["krav"], "Besvart", OPPGITT, f"«{egensvar}»"]
    assert EKSEMPELMERKNAD not in side.tekst
    assert (modell.analyser_kall, modell.tekst_kall) == (1, 1)

    # Navigasjon og sideoppdatering starter ingen kall
    for sti in SIDER * 2:
        assert klient.get(sti).status_code == 200
    assert (modell.analyser_kall, modell.tekst_kall) == (1, 1)

    # Uendret svar og tekstvalg gir ingen ny tekst
    assert_laget(lag(klient, svar=egensvar, valg=valg))
    # Med tekst er grunnlaget låst (FR-21): ny analyse må bekreftes og starter ikke noe kall
    assert analyser(klient, cv=innlest, annonse=annonse, **fasit["stilling"]).status_code == 409
    assert brevtekst(steg_3(klient)) == tekst
    assert (modell.analyser_kall, modell.tekst_kall) == (1, 1)
