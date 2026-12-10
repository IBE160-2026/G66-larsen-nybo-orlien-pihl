import asyncio
import json
from threading import Event
from types import SimpleNamespace
from urllib.parse import quote, urlencode

import pytest
from fastapi.testclient import TestClient
from starlette.concurrency import run_in_threadpool
from styrt_modell import TIMEOUT, i_tradd

from app import application
from app.config import Settings
from app.main import create_app
from app.models.mock import MockAdapter
from app.routes import lagring, steg_2
from app.sessions import UTLOPSTID
from tests.test_maler import les
from tests.test_okter import Klokke, logg_inn_som, logg_inn_som_testbruker
from tests.test_steg_1 import arbeid, okt, send, til_steg_2


@pytest.fixture
def flyt():
    klokke = Klokke()
    app = create_app(Settings(mode="mock", _env_file=None), klokke)
    with TestClient(app, follow_redirects=False) as klient:
        logg_inn_som_testbruker(klient)
        til_steg_2(klient)
        assert klient.get("/gap-analyse").status_code == 200
        yield klient, klokke


def skjema(klient, *, sekvens="1", tekst="Jeg har relevant erfaring."):
    krav = arbeid(klient).analysert.analyse.mangler[0].id
    return {
        "visning": arbeid(klient).svarlagring.visning,
        "csrf": okt(klient).csrf,
        "sekvens": sekvens,
        "svar": {krav: tekst},
    }


def lagre(klient, data):
    respons = klient.post(steg_2.SVAR_URL, json=data)
    assert respons.headers["cache-control"] == "no-store"
    return respons


def test_svar_overlever_reload_og_stegbytte_uten_modellkall(flyt, monkeypatch):
    klient, _ = flyt

    def uventet(*args, **kwargs):
        pytest.fail("Sekvenslagring skal ikke kjøre modellen")

    monkeypatch.setattr(MockAdapter, "analyser", uventet)
    data = skjema(klient)
    assert lagre(klient, data).status_code == 204
    assert arbeid(klient).svar == data["svar"]
    tekst = next(iter(data["svar"].values()))
    for sti in ("/gap-analyse", "/", "/gap-analyse"):
        respons = klient.get(sti)
        assert respons.status_code == 200
        assert respons.headers["cache-control"] == "no-store"
        if sti == "/":
            assert "readonly" in les(respons.text).med_id("cv").attributter
            assert tekst not in respons.text
        else:
            assert tekst in respons.text
    assert lagre(klient, skjema(klient, sekvens="2", tekst="")).status_code == 204
    assert arbeid(klient).svar == {}


def test_validering_csrf_og_html_skjema(flyt):
    klient, _ = flyt
    data = skjema(klient)
    krav = next(iter(data["svar"]))
    assert lagre(klient, {**data, "csrf": "feil"}).status_code == 403
    assert lagre(klient, {**data, "svar": {"ukjent": "tekst"}}).status_code == 422
    assert arbeid(klient).svar == {}
    felter = {k: v for k, v in data.items() if k != "svar"}
    langt = "å" * 1001
    respons = klient.post(steg_2.SVAR_URL, data={**felter, "sekvens": "2", f"svar[{krav}]": langt})
    assert respons.status_code == 422
    assert langt in respons.text
    assert arbeid(klient).svar == {}
    respons = klient.post(
        steg_2.SVAR_URL, data={**felter, "sekvens": "3", f"svar[{krav}]": "Gyldig"}
    )
    assert respons.status_code == 303
    assert respons.headers["location"] == "/gap-analyse"
    assert arbeid(klient).svar == {krav: "Gyldig"}
    # JSON may carry a lone UTF-16 surrogate that cannot be rendered as UTF-8.
    ugyldig = {**data, "sekvens": "4", "svar": {krav: chr(0xD800)}}
    respons = klient.post(
        steg_2.SVAR_URL, content=json.dumps(ugyldig), headers={"Content-Type": "application/json"}
    )
    assert respons.status_code == 422
    assert "Gyldig" in klient.get("/gap-analyse").text


def test_ugyldig_utf8_i_skjemaet_lagres_ikke_som_erstatningstegn(flyt):
    klient, _ = flyt
    data = skjema(klient)
    krav = next(iter(data["svar"]))
    felter = {k: v for k, v in data.items() if k != "svar"}
    # %FF er ikke gyldig UTF-8. Uten streng dekoding ble det lagret som U+FFFD.
    respons = klient.post(
        steg_2.SVAR_URL,
        content=urlencode(felter) + "&" + quote(f"svar[{krav}]") + "=a%FFb",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Skjemaet uten JavaScript skal få en side, ikke rå JSON (#164)
    assert respons.status_code == 403
    assert respons.headers["content-type"].startswith("text/html")
    assert "Forespørselen kunne ikke godkjennes." in respons.text
    assert arbeid(klient).svar == {}


@pytest.mark.parametrize(
    ("kropp", "type_", "status", "html"),
    [
        pytest.param(b"\xff\xfe", "application/json", 400, False, id="ugyldig-utf8-json"),
        pytest.param(b"x" * 200_001, "application/json", 400, False, id="for-stort-json"),
        pytest.param(
            b"csrf=\xff", "application/x-www-form-urlencoded", 403, True, id="ugyldig-utf8"
        ),
        pytest.param(
            b"svar=" + b"x" * 200_001,
            "application/x-www-form-urlencoded",
            403,
            True,
            id="for-stort",
        ),
    ],
)
def test_uleselig_innsending_gir_json_eller_side_etter_type(flyt, kropp, type_, status, html):
    klient, _ = flyt
    respons = klient.post(steg_2.SVAR_URL, content=kropp, headers={"Content-Type": type_})
    assert respons.status_code == status
    if html:
        assert "Forespørselen kunne ikke godkjennes." in respons.text
    else:
        assert respons.json() == {"melding": lagring.LAGRINGSFEIL}
    assert arbeid(klient).svar == {}


def test_utlopt_okt_kan_ikke_lagre(flyt):
    klient, klokke = flyt
    data = skjema(klient)
    sesjon = okt(klient)
    assert lagre(klient, data).status_code == 204
    klokke.gaa(UTLOPSTID + 1)
    assert lagre(klient, {**data, "sekvens": "2"}).status_code == 401
    assert sesjon.arbeid.svar == {}
    assert klient.get("/gap-analyse").status_code == 303


def test_hver_bruker_beholder_sine_egne_svar(flyt):
    klient_a, _ = flyt
    data_a = skjema(klient_a, tekst="Svar som bare A skal ha")
    assert lagre(klient_a, data_a).status_code == 204
    klient_a.app.state.kontoer.opprett("brukerb@example.com", "Et-testpassord-2026")
    klient_b = TestClient(klient_a.app, follow_redirects=False)
    logg_inn_som(klient_b, "brukerb@example.com", "Et-testpassord-2026")
    til_steg_2(klient_b)
    assert "Svar som bare A skal ha" not in klient_b.get("/gap-analyse").text
    data_b = skjema(klient_b, tekst="Svar som bare B skal ha")
    assert lagre(klient_b, {**data_a, "csrf": data_b["csrf"]}).status_code == 409
    assert lagre(klient_b, data_b).status_code == 204
    assert arbeid(klient_a).svar == data_a["svar"]
    assert arbeid(klient_b).svar == data_b["svar"]


def test_sen_innsending_kan_ikke_overskrive_nyere_svar(flyt, monkeypatch):
    klient, _ = flyt
    mottatt, fortsett = Event(), Event()
    opprinnelig = lagring.les_innsending

    async def les_styrt(request, som_json):
        data = await opprinnelig(request, som_json)
        if data["sekvens"] == "1":
            mottatt.set()
            assert await run_in_threadpool(fortsett.wait, TIMEOUT)
        return data

    monkeypatch.setattr(lagring, "les_innsending", les_styrt)
    traad, resultat = i_tradd(lagre, klient, skjema(klient, tekst="Eldre svar"))
    try:
        assert mottatt.wait(TIMEOUT)
        assert klient.get("/gap-analyse").status_code == 200
        ny = skjema(klient, sekvens="2", tekst="Nyere svar")
        assert lagre(klient, ny).status_code == 204
    finally:
        fortsett.set()
        traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert resultat[0].status_code == 409
    assert arbeid(klient).svar == ny["svar"]


def test_forkast_krever_bekreftelse_og_gjor_svarvisning_utdatert(flyt):
    klient, _ = flyt
    data = skjema(klient)
    assert lagre(klient, data).status_code == 204
    assert send(klient, "behold", cv="Nytt grunnlag").status_code == 409
    respons = klient.get("/?endre")
    assert respons.status_code == 200
    assert arbeid(klient).svar == data["svar"]
    felter = {
        felt.attributter["name"]: felt.attributter["value"]
        for felt in les(respons.text).finn("input")
        if felt.attributter.get("name", "").startswith("bekreft_")
    }
    assert len(felter) == 2
    assert send(klient, "forkast-og-endre", **felter).status_code == 303
    assert arbeid(klient).analysert is None
    assert arbeid(klient).svar == {}
    til_steg_2(klient, cv="Nytt grunnlag")
    klient.get("/gap-analyse")
    assert lagre(klient, {**data, "sekvens": "2"}).status_code == 409


def test_dialogen_fra_steg_2_er_utdatert_etter_en_nyere_lagring(flyt):
    klient, _ = flyt
    data = skjema(klient)
    dialog = les(klient.get("/gap-analyse?endre").text).med_id("endre")
    felter = {
        felt.attributter["name"]: felt.attributter["value"]
        for felt in dialog.finn("input")
        if felt.attributter["name"].startswith("bekreft_")
    }
    assert lagre(klient, data).status_code == 204  # en nyere lagring, f.eks. fra en annen fane
    respons = send(klient, "forkast-og-endre", **felter)
    assert respons.status_code == 409
    assert arbeid(klient).analysert is not None
    assert arbeid(klient).svar == data["svar"]


def test_reload_venter_pa_pagaende_lagring(flyt, monkeypatch):
    klient, _ = flyt
    data = skjema(klient, tekst="Synlig etter venting")
    venter = Event()

    def observer(framtid):
        venter.set()
        return asyncio.wrap_future(framtid)

    monkeypatch.setattr(
        lagring,
        "asyncio",
        SimpleNamespace(
            get_running_loop=asyncio.get_running_loop,
            wrap_future=observer,
            shield=asyncio.shield,
            wait_for=asyncio.wait_for,
        ),
    )
    klient.cookies.set(steg_2.VENTER_COOKIE, f"{data['visning']}.1", path="/gap-analyse")
    traad, resultat = i_tradd(klient.get, "/gap-analyse")
    try:
        assert venter.wait(TIMEOUT)
        assert lagre(klient, data).status_code == 204
    finally:
        traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert "Synlig etter venting" in resultat[0].text


def test_omlasting_etter_fristen_viser_lagringsfeilen_med_fokus(flyt, monkeypatch):
    klient, _ = flyt
    data = skjema(klient, tekst="Lagret før")
    assert lagre(klient, data).status_code == 204
    monkeypatch.setattr(lagring, "VENTETID", 0.0)
    klient.cookies.set(steg_2.VENTER_COOKIE, f"{data['visning']}.5", path="/gap-analyse")
    side = les(klient.get("/gap-analyse").text)
    feil = side.med_id("svar-lagringsfeil")
    assert feil.tekst == lagring.LAGRINGSFEIL
    assert side.en("title").tekst == "Feil: Gap-analyse – Supersøker"
    assert [e.attributter.get("id") for e in side.alle() if "autofocus" in e.attributter] == [
        "svar-lagringsfeil"
    ]
    assert "Lagret før" in side.med_id("svar-1").raatekst


def test_vanlig_omlasting_flytter_ikke_fokus(flyt):
    klient, _ = flyt
    side = les(klient.get("/gap-analyse").text)
    assert side.med_id("svar-lagringsfeil").tekst == ""
    assert [e for e in side.alle() if "autofocus" in e.attributter] == []
    assert side.en("title").tekst == "Gap-analyse – Supersøker"


def test_lagringsfeil_og_stegbytte_gir_bare_ett_autofokus(flyt, monkeypatch):
    klient, _ = flyt
    data = skjema(klient)
    monkeypatch.setattr(lagring, "VENTETID", 0.0)
    klient.cookies.set(steg_2.VENTER_COOKIE, f"{data['visning']}.5", path="/gap-analyse")
    arbeid(klient).fokus = application.STEGBYTTE
    side = les(klient.get("/gap-analyse").text)
    assert [e.attributter.get("id") for e in side.alle() if "autofocus" in e.attributter] == [
        "svar-lagringsfeil"
    ]


def test_reload_som_venter_til_fristen_forlenger_ikke_okten(flyt, monkeypatch):
    """T-10: en omlasting som venter på en lagring som aldri kommer, er ikke aktivitet."""
    klient, klokke = flyt
    data = skjema(klient)
    monkeypatch.setattr(lagring, "VENTETID", 0.0)
    sist_aktiv = okt(klient).sist_aktiv
    klokke.gaa(60)
    klient.cookies.set(steg_2.VENTER_COOKIE, f"{data['visning']}.1", path="/gap-analyse")
    respons = klient.get("/gap-analyse")
    assert respons.status_code == 200
    assert lagring.LAGRINGSFEIL in respons.text  # ventet til fristen uten å få lagringen
    assert okt(klient).sist_aktiv == sist_aktiv
