"""Tester av økter: arbeidsområde, utløp etter 30 minutter og meldingen etter utløp (story 1.6-1.7).

Tiden styres med en injisert klokke. Ingen test venter på ekte tid.
"""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.accounts import Konto
from app.config import Settings
from app.main import create_app
from app.sessions import UTLOPSTID, Okter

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
    assert svar.headers["location"] == "/logg-inn?utlopt=1"
    side = klient.get("/logg-inn?utlopt=1")
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in side.text
    assert "CV, annonse, svar og tekst er slettet." in side.text
    assert 'role="status"' in side.text
    assert klient.get("/").headers["location"] == "/logg-inn"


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
