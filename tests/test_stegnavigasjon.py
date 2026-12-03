"""Tester av stegbytte via stegindikatoren: aktivitet og fokus (AD-2, story 1.7, NFR-1)."""

import asyncio

import pytest
from fastapi.testclient import TestClient

from app import application
from app.config import Settings
from app.main import create_app
from app.sessions import UTLOPSTID
from app.stegnavigasjon import Stegnavigasjon, steglenke
from tests.test_okter import MINUTT, Klokke, logg_inn_som_testbruker
from tests.test_steg_1 import analyser, fokusert, okt, vis


@pytest.fixture
def klokke() -> Klokke:
    return Klokke()


@pytest.fixture
def klient(klokke) -> TestClient:
    app = create_app(Settings(mode="mock", _env_file=None), klokke)
    klient = TestClient(app, follow_redirects=False)
    logg_inn_som_testbruker(klient)
    return klient


def test_stegindikatoren_lenker_med_via_steg(klient):
    analyser(klient)  # første trykk henter stillingsfeltene, andre trykk analyserer
    analyser(klient, tittel="Kontorvikar", arbeidsgiver="Fabelvik Øvingskontor")
    lenker = [e for e in vis(klient).finn("a") if e.attributter.get("href", "").startswith("/gap")]
    assert [e.attributter["href"] for e in lenker] == [steglenke("/gap-analyse")]


def test_steglenke_legger_til_parameteren_riktig():
    assert steglenke("/") == "/?via=steg"
    assert steglenke("/gap-analyse?x=1") == "/gap-analyse?x=1&via=steg"


def test_stegbytte_omdirigerer_til_adressen_uten_parameter(klient):
    svar = klient.get("/gap-analyse?via=steg")
    assert svar.status_code == 303
    assert svar.headers["location"] == "/gap-analyse"
    assert svar.headers["cache-control"] == "no-store"


def test_stegbytte_starter_fristen_pa_nytt(klient, klokke):
    klokke.na += 29 * MINUTT
    assert klient.get("/?via=steg").status_code == 303
    klokke.na += 29 * MINUTT
    assert klient.get("/").status_code == 200


def test_sideoppdatering_av_adressen_etter_stegbytte_teller_ikke_som_aktivitet(klient, klokke):
    klient.get("/?via=steg")
    for _ in range(3):
        klokke.na += 9 * MINUTT
        assert klient.get("/").status_code == 200
    klokke.na += 3 * MINUTT
    assert klient.get("/").status_code == 303


def test_stegbytte_gir_overskriften_fokus_bare_en_gang(klient):
    klient.get("/?via=steg")
    forste = vis(klient)
    assert fokusert(forste) == [forste.en("h1").tekst]
    assert fokusert(vis(klient)) == []


def test_stegbytte_gjenoppretter_ikke_en_utlopt_okt(klient, klokke):
    klokke.na += UTLOPSTID
    svar = klient.get("/?via=steg")
    assert svar.status_code == 303
    assert svar.headers["location"] == "/"
    assert klient.get("/").headers["location"] == "/logg-inn"
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in klient.get("/logg-inn").text


def test_stegbytte_uten_innlogging_gir_vanlig_omdirigering(klient):
    anonym = TestClient(klient.app, follow_redirects=False)
    assert anonym.get("/?via=steg").headers["location"] == "/"
    assert anonym.get("/").headers["location"] == "/logg-inn"


@pytest.mark.parametrize("sti", ["/?via=annet", "/?via=steg&via=annet", "/?steg=1", "/?VIA=steg"])
def test_andre_parametere_er_ikke_stegbytte(klient, sti):
    assert klient.get(sti).status_code == 200


def kjor_mellomvaren(app, sti: str) -> tuple[int, dict, list]:
    """Sender en rå GET med ?via=steg rett til mellomvaren.

    httpx tolker `//vert` som en annen vert, så denne stien kan ikke sendes gjennom TestClient.
    Bak mellomvaren står en app som svarer 404 og husker stiene den fikk.
    """
    videresendt, meldinger = [], []

    async def resten_av_appen(scope, receive, send):
        videresendt.append(scope["path"])
        await send({"type": "http.response.start", "status": 404, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    async def motta():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(melding):
        meldinger.append(melding)

    scope = {
        "type": "http",
        "method": "GET",
        "path": sti,
        "query_string": b"via=steg",
        "headers": [],
        "app": app,
    }
    asyncio.run(Stegnavigasjon(resten_av_appen)(scope, motta, send))
    start = meldinger[0]
    return start["status"], dict(start["headers"]), videresendt


UTENFOR_APPEN = ["//annet.example.com", "///annet.example.com", "/\\annet.example.com"]


@pytest.mark.parametrize("sti", UTENFOR_APPEN)
def test_omdirigerer_aldri_ut_av_appen(klient, sti):
    """Helles review av #75: en protokoll-relativ adresse ga åpen omdirigering."""
    status, hoder, videresendt = kjor_mellomvaren(klient.app, sti)
    assert (status, videresendt) == (404, [sti])
    assert b"location" not in hoder


@pytest.mark.parametrize("sti", ["/logg-inn", "/static/stil.css", "/finnes-ikke", "/tekst/lagre"])
def test_andre_adresser_er_ikke_stegbytte(klient, klokke, sti):
    for_klikket = okt(klient).sist_aktiv
    klokke.na += 29 * MINUTT
    svar = klient.get(f"{sti}?via=steg")
    assert svar.headers.get("location") != sti  # mellomvaren omdirigerer ikke
    assert okt(klient).sist_aktiv == for_klikket
    assert okt(klient).arbeid.fokus != application.STEGBYTTE


@pytest.mark.parametrize("kilde", ["cross-site", "same-site"])
def test_foresporsel_fra_en_annen_side_teller_ikke(klient, klokke, kilde):
    for_klikket = okt(klient).sist_aktiv
    klokke.na += 29 * MINUTT
    svar = klient.get("/?via=steg", headers={"Sec-Fetch-Site": kilde})
    assert (svar.status_code, svar.headers["location"]) == (303, "/")
    assert okt(klient).sist_aktiv == for_klikket
    assert okt(klient).arbeid.fokus != application.STEGBYTTE


@pytest.mark.parametrize("kilde", ["same-origin", "none"])
def test_klikk_i_appen_og_egen_adresse_teller(klient, klokke, kilde):
    for_klikket = okt(klient).sist_aktiv
    klokke.na += 29 * MINUTT
    klient.get("/?via=steg", headers={"Sec-Fetch-Site": kilde})
    assert okt(klient).sist_aktiv > for_klikket


def test_andre_parametere_beholdes_ved_omdirigering(klient):
    svar = klient.get("/gap-analyse?x=1&via=steg&y=")
    assert (svar.status_code, svar.headers["location"]) == (303, "/gap-analyse?x=1&y=")


def test_bare_get_regnes_som_stegbytte(klient, klokke):
    for_posten = okt(klient).sist_aktiv
    klokke.na += 29 * MINUTT
    klient.post("/?via=steg")
    assert okt(klient).sist_aktiv == for_posten
