"""Tester av økter: arbeidsområde, utløp etter 30 minutter og meldingen etter utløp (story 1.6-1.7).

Tiden styres med en injisert klokke. Ingen test venter på ekte tid.
"""

import asyncio
import json
import re
from pathlib import Path
from threading import Event, Thread

import pytest
from fastapi import Request
from fastapi.testclient import TestClient

from app import main
from app.accounts import Konto
from app.config import Settings
from app.gap_analyse import GapAnalyse
from app.main import create_app
from app.models.contracts import Modellgrunnlag
from app.sessions import CSRF_COOKIE, OKT_COOKIE, UTLOPSTID, Analysert, Okter, csrf_gyldig

MINUTT = 60
TESTBRUKER = json.loads(
    (Path(__file__).parent / "fixtures" / "testbruker.json").read_text(encoding="utf-8")
)


class Klokke:
    def __init__(self) -> None:
        self.na = 1000.0

    def __call__(self) -> float:
        return self.na

    def gaa(self, sekunder: float) -> None:
        self.na += sekunder


@pytest.fixture
def klokke() -> Klokke:
    return Klokke()


@pytest.fixture
def okter(klokke) -> Okter:
    return Okter(klokke)


def konto(epost: str = "ida@eksempel.no") -> Konto:
    return Konto(id=1, epost=epost)


# --- Arbeidsområde (story 1.6) ---


def test_hver_okt_far_sitt_eget_tomme_arbeidsomrade(okter):
    a = okter.ny(konto("a@eksempel.no"))
    b = okter.ny(konto("b@eksempel.no"))
    a.arbeid.cv = "CV-markør"
    assert b.arbeid.cv == ""
    assert a.arbeid is not b.arbeid


def test_en_okt_finnes_bare_med_sin_egen_id(okter):
    a = okter.ny(konto("a@eksempel.no"))
    b = okter.ny(konto("b@eksempel.no"))
    assert okter.hent(a.id).konto.epost == "a@eksempel.no"
    assert okter.hent(b.id).konto.epost == "b@eksempel.no"
    assert okter.hent("gjettet-id") is None
    assert okter.hent(None) is None


def test_utlogging_sletter_okt_og_tommer_arbeidsomradet(okter):
    okt = okter.ny(konto())
    okt.arbeid.cv = "CV-markør"
    okter.slett(okt.id)
    assert okter.hent(okt.id) is None
    assert okt.arbeid.cv == ""
    assert not okter.er_utlopt(okt.id)


# --- Utløp (story 1.7) ---


def test_okten_lever_til_30_minutter_uten_aktivitet(okter, klokke):
    okt = okter.ny(konto())
    klokke.gaa(UTLOPSTID - 1)
    assert okter.hent(okt.id) is okt
    klokke.gaa(1)
    assert okter.hent(okt.id) is None


def test_utlopt_okt_slettes_med_data_og_huskes_som_utlopt(okter, klokke):
    okt = okter.ny(konto())
    okt.arbeid.cv = "CV-markør"
    okt.arbeid.svar["krav-1"] = "svar-markør"
    klokke.gaa(UTLOPSTID)
    assert okter.hent(okt.id) is None
    assert okter.er_utlopt(okt.id)
    assert okt.arbeid.cv == ""
    assert okt.arbeid.svar == {}


def test_aktivitet_etter_29_minutter_starter_fristen_pa_nytt(okter, klokke):
    okt = okter.ny(konto())
    klokke.gaa(29 * MINUTT)
    okter.registrer_aktivitet(okt)
    klokke.gaa(29 * MINUTT)
    assert okter.hent(okt.id) is okt


def test_oppslag_og_sideoppdatering_forlenger_ikke_okten(okter, klokke):
    okt = okter.ny(konto())
    for _ in range(3):
        klokke.gaa(9 * MINUTT)
        assert okter.hent(okt.id) is okt
    klokke.gaa(3 * MINUTT)
    assert okter.hent(okt.id) is None


def test_aktivitet_gjenoppretter_aldri_en_utlopt_okt(okter, klokke):
    okt = okter.ny(konto())
    klokke.gaa(UTLOPSTID)
    okter.registrer_aktivitet(okt)
    assert okter.hent(okt.id) is None


def test_rydderen_sletter_utlopte_okter_uten_forespørsel_og_beholder_aktive(okter, klokke):
    gammel = okter.ny(konto("gammel@eksempel.no"))
    klokke.gaa(20 * MINUTT)
    ny = okter.ny(konto("ny@eksempel.no"))
    klokke.gaa(10 * MINUTT)
    assert okter.rydd() == 1
    assert okter.er_utlopt(gammel.id)
    assert okter.hent(ny.id) is ny
    assert okter.rydd() == 0


def test_listen_over_utlopte_id_er_begrenset(okter, klokke):
    for _ in range(1100):
        okter.ny(konto())
    klokke.gaa(UTLOPSTID)
    okter.rydd()
    assert len(okter._utlopte) == 1000


# --- Gjennom HTTP ---


@pytest.fixture
def klient(klokke) -> TestClient:
    app = create_app(Settings(_env_file=None), klokke)
    return TestClient(app, follow_redirects=False)


def logg_inn_som(klient: TestClient, epost: str, passord: str) -> None:
    token = re.search(r'name="csrf" value="([^"]+)"', klient.get("/logg-inn").text).group(1)
    svar = klient.post("/logg-inn", data={"epost": epost, "passord": passord, "csrf": token})
    assert svar.status_code == 303


def logg_inn_som_testbruker(klient: TestClient) -> None:
    logg_inn_som(klient, TESTBRUKER["epost"], TESTBRUKER["passord"])


def test_forsiden_har_no_store(klient):
    logg_inn_som_testbruker(klient)
    svar = klient.get("/")
    assert svar.status_code == 200
    assert svar.headers["cache-control"] == "no-store"


def test_utlopt_okt_sender_til_innlogging_med_melding_og_tommer_cookien(klient, klokke):
    logg_inn_som_testbruker(klient)
    klokke.gaa(UTLOPSTID)
    svar = klient.get("/")
    assert svar.status_code == 303
    assert svar.headers["location"] == "/logg-inn"
    side = klient.get("/logg-inn")
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in side.text
    assert "CV, annonse, svar og tekst er slettet." in side.text
    assert 'role="status"' in side.text
    assert "okt" not in klient.cookies
    assert "30 minutter uten aktivitet" not in klient.get("/logg-inn").text


def test_vanlig_innloggingsside_viser_ikke_utlopsmeldingen(klient):
    assert "30 minutter uten aktivitet" not in klient.get("/logg-inn").text


def test_gjentatte_sideoppdateringer_forlenger_ikke_okten(klient, klokke):
    logg_inn_som_testbruker(klient)
    for _ in range(3):
        klokke.gaa(9 * MINUTT)
        assert klient.get("/").status_code == 200
    klokke.gaa(3 * MINUTT)
    assert klient.get("/").status_code == 303


def test_ny_innlogging_etter_utlop_gir_tomt_arbeidsomrade(klient, klokke):
    logg_inn_som_testbruker(klient)
    gammel = klient.app.state.okter.hent(klient.cookies["okt"])
    gammel.arbeid.cv = "CV-markør"
    klokke.gaa(UTLOPSTID)
    assert klient.get("/").status_code == 303
    logg_inn_som_testbruker(klient)
    ny = klient.app.state.okter.hent(klient.cookies["okt"])
    assert ny is not gammel
    assert ny.arbeid.cv == ""


def test_omstart_krever_ny_innlogging(klokke):
    forste = TestClient(create_app(Settings(_env_file=None), klokke), follow_redirects=False)
    logg_inn_som_testbruker(forste)
    okt_id = forste.cookies["okt"]
    andre = TestClient(create_app(Settings(_env_file=None), klokke), follow_redirects=False)
    andre.cookies.set("okt", okt_id)
    assert andre.get("/").headers["location"] == "/logg-inn"


@pytest.mark.parametrize("parameter", ["", "?utlopt=", "?utlopt=abc", "?utlopt=1", "?utlopt=2"])
def test_url_styrer_ikke_utlopsmelding(klient, parameter):
    side = klient.get(f"/logg-inn{parameter}")
    assert side.status_code == 200
    assert side.headers["cache-control"] == "no-store"
    assert "30 minutter uten aktivitet" not in side.text


def test_utlopt_okt_viser_melding_ved_direkte_innlogging(klient, klokke):
    logg_inn_som_testbruker(klient)
    klokke.gaa(UTLOPSTID)
    side = klient.get("/logg-inn?utlopt=abc")
    assert side.status_code == 200
    assert side.headers["cache-control"] == "no-store"
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in side.text
    assert "okt" not in klient.cookies


@pytest.mark.parametrize("status", ["mangler", "ukjent", "utlopt"])
def test_oktbundet_csrf_krever_aktiv_okt_selv_med_lik_cookie_og_felt(klient, klokke, status):
    token = "skjematoken"
    cookies = [f"{CSRF_COOKIE}={token}"]
    if status == "ukjent":
        cookies.append(f"{OKT_COOKIE}=ukjent")
    elif status == "utlopt":
        okt = klient.app.state.okter.ny(konto())
        cookies.append(f"{OKT_COOKIE}={okt.id}")
        klokke.gaa(UTLOPSTID)
    request = Request(
        {
            "type": "http",
            "app": klient.app,
            "headers": [(b"cookie", "; ".join(cookies).encode())],
        }
    )

    assert not csrf_gyldig(request, token, bundet_til_okt=True)
    assert csrf_gyldig(request, token, bundet_til_okt=False)


@pytest.mark.parametrize("ryddet", [False, True])
@pytest.mark.parametrize("med_token", [False, True])
def test_utlogging_fra_utlopt_okt_viser_melding_uten_utlogging(
    klient, klokke, monkeypatch, ryddet, med_token
):
    logg_inn_som_testbruker(klient)
    okter = klient.app.state.okter
    okt_id = klient.cookies[OKT_COOKIE]
    token = okter.hent(okt_id).csrf
    klient.get("/")
    assert klient.cookies[CSRF_COOKIE] == token

    klokke.gaa(UTLOPSTID)
    if ryddet:
        assert okter.rydd() == 1

    def ikke_slett(_okt_id):
        pytest.fail("Utløpsomdirigering skal ikke kjøre utlogging")

    monkeypatch.setattr(okter, "slett", ikke_slett)
    skjemadata = {"csrf": token} if med_token else {}
    svar = klient.post("/logg-ut", data=skjemadata)
    assert svar.status_code == 303
    assert svar.headers["location"] == "/logg-inn"
    assert "set-cookie" not in svar.headers

    side = klient.get(svar.headers["location"])
    assert side.status_code == 200
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in side.text
    assert OKT_COOKIE not in klient.cookies


def test_repr_skjuler_okt_id_csrf_og_arbeidsdata(okter):
    okt = okter.ny(konto())
    okt.arbeid.cv = "privat CV-markør"
    assert okt.id not in repr(okt)
    assert okt.csrf not in repr(okt)
    assert okt.arbeid.cv not in repr(okt)
    assert okt.arbeid.cv not in repr(okt.arbeid)


def test_repr_skjuler_den_lagrede_analysen():
    grunnlag = Modellgrunnlag("privat CV-markør", "annonse-markør", "Tittel", "Arbeidsgiver AS")
    analysert = Analysert(grunnlag, None, GapAnalyse("Tittel", "Arbeidsgiver AS", (), (), ()))
    assert "markør" not in repr(analysert)


def test_rydding_holder_lasen_fra_utvalg_til_sletting(okter, klokke, monkeypatch):
    gammel = okter.ny(konto())
    klokke.gaa(UTLOPSTID)
    skanning = Event()
    fortsett = Event()
    ferdig = Event()

    def lasen_er_opptatt():
        svar = []

        def sjekk():
            fikk_las = okter.las.acquire(blocking=False)
            if fikk_las:
                okter.las.release()
            svar.append(not fikk_las)

        traad = Thread(target=sjekk, daemon=True)
        traad.start()
        traad.join(2)
        assert not traad.is_alive()
        return svar[0]

    class VentendeOkter(dict):
        def items(self):
            skanning.set()
            assert fortsett.wait(2)
            return super().items()

        def pop(self, *args):
            assert lasen_er_opptatt()
            return super().pop(*args)

    monkeypatch.setattr(okter, "_okter", VentendeOkter(okter._okter))
    antall_ryddet = []
    nye_okter = []
    rydder = Thread(target=lambda: antall_ryddet.append(okter.rydd()))

    def bytt_okt():
        okter.slett(gammel.id)
        nye_okter.append(okter.ny(konto()))
        ferdig.set()

    endrer = Thread(target=bytt_okt)
    rydder.start()
    try:
        assert skanning.wait(2)
        assert lasen_er_opptatt()
        endrer.start()
    finally:
        fortsett.set()
        rydder.join(2)
        if endrer.ident is not None:
            endrer.join(2)
    assert ferdig.is_set()
    assert antall_ryddet == [1]
    assert okter.hent(nye_okter[0].id) is nye_okter[0]
    assert okter.er_utlopt(gammel.id)


@pytest.mark.parametrize("feil_forst", [False, True])
def test_lifespan_rydder_uten_http_og_fortsetter_etter_feil(
    klokke, monkeypatch, caplog, feil_forst
):
    app = create_app(Settings(_env_file=None), klokke)
    okter = app.state.okter
    gammel = okter.ny(konto())
    gammel.arbeid.cv = "privat CV-markør"
    klokke.gaa(UTLOPSTID)
    intervaller = asyncio.Queue()
    startet = Event()
    feilet = Event()
    ryddet = Event()
    stanset = Event()
    opprinnelig_rydd = okter.rydd

    async def vent(sekunder):
        assert sekunder == main.RYDDEINTERVALL
        startet.set()
        try:
            await intervaller.get()
        except asyncio.CancelledError:
            stanset.set()
            raise

    def rydd():
        if feil_forst and not feilet.is_set():
            feilet.set()
            raise RuntimeError(gammel.id + gammel.arbeid.cv)
        assert opprinnelig_rydd() == 1
        ryddet.set()

    monkeypatch.setattr(main, "sleep", vent)
    monkeypatch.setattr(okter, "rydd", rydd)

    with TestClient(app) as klient:
        assert startet.wait(2), "FastAPI-lifespan startet ikke ryddejobben"
        klient.portal.call(intervaller.put_nowait, None)
        if feil_forst:
            assert feilet.wait(2)
            klient.portal.call(intervaller.put_nowait, None)
        assert ryddet.wait(2), "Ryddejobben slettet ikke økten uten HTTP-trafikk"
        assert okter.er_utlopt(gammel.id)
        assert gammel.arbeid.cv == ""

    assert stanset.is_set()
    if feil_forst:
        assert "Opprydding av økter feilet" in caplog.text
        assert gammel.id not in caplog.text
        assert "privat CV-markør" not in caplog.text
