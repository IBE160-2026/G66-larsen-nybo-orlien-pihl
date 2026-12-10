"""Tester av redigering og kopiering av teksten i steg 3 (story 3.3 og 1.8, issue #34), og av
dialogen «Erstatt teksten» før egen tekst erstattes (story 3.4).

Testene sender det nettleseren sender: JSON slik `steg_3.js` bygger den, og vanlig skjema uten
JavaScript. Ingen test påstår at JavaScript er kjørt. Kopiering, omlasting i nettleseren og fokus
ved stoppet stegbytte står i `deferred-work.md` som manuelle nettlesersteg.
"""

import asyncio
import json
import logging
from threading import Event
from types import SimpleNamespace
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient
from starlette.concurrency import run_in_threadpool
from styrt_modell import TIMEOUT, i_tradd

from app import application
from app.config import Settings
from app.main import create_app
from app.routes import lagring
from app.routes.steg_3 import LAGRE_URL, VENTER_COOKIE
from app.sessions import UTLOPSTID
from tests.test_maler import les
from tests.test_okter import MINUTT, Klokke, logg_inn_som_testbruker
from tests.test_steg_1 import arbeid, fokusert, knapper, okt, send, til_steg_2
from tests.test_steg_3 import (
    FORSLAG,
    HELT,
    UTDATERT,
    Tekstmodell,
    _samtidig,
    _styr_tekstkallet,
    assert_laget,
    brevtekst,
    lag,
    les_par,
    modellfeil,
    skjema,
    steg_3,
    tell_aktivitet,
    veiledning,
)

GRENSE = "Teksten er over 10 000 tegn. Kort den ned."
UGYLDIG = "Teksten inneholder tegn som ikke kan lagres. Fjern dem og prøv igjen."
UTDATERT_SIDE = (
    "Siden er utdatert. Her ser du teksten som er lagret. Kontroller den før du fortsetter."
)
SPORSMAL = "Du har redigert teksten. Lager du ny, erstattes endringene dine."
INGRESS = "Les gjennom, juster og kopier når du er fornøyd. Du kjenner erfaringen din best."
OPPBEVARING = "Teksten tas vare på mens du er innlogget, og slettes når du logger ut."
FORERKORT = "Jeg har ikke førerkort"


@pytest.fixture
def flyt():
    """En innlogget bruker med en generert tekst, og en klokke testen styrer."""
    klokke = Klokke()
    app = create_app(Settings(mode="mock", _env_file=None), klokke)
    app.state.modell = Tekstmodell()
    with TestClient(app, follow_redirects=False) as klient:
        logg_inn_som_testbruker(klient)
        til_steg_2(klient)
        assert_laget(lag(klient))
        assert klient.get("/tekst").status_code == 200
        yield klient, klokke


def innsending(klient, brev="Min egen tekst.", sekvens="1", **annet):
    """Det `steg_3.js` sender, med skjemaets feltnavn."""
    return {
        "csrf": okt(klient).csrf,
        "visning": arbeid(klient).tekstlagring.visning,
        "sekvens": sekvens,
        "brev": brev,
        **annet,
    }


def lagre(klient, data):
    respons = klient.post(LAGRE_URL, json=data)
    assert respons.headers["cache-control"] == "no-store"
    return respons


def lagre_skjema(klient, data):
    respons = klient.post(LAGRE_URL, data=data)
    assert respons.headers["cache-control"] == "no-store"
    return respons


def redigert(klient, brev="Min egen tekst.", sekvens="1"):
    assert lagre(klient, innsending(klient, brev, sekvens)).status_code == 204


def andre_svar(klient, **valg):
    """Endrer svaret slik «Lagre svar» i steg 2 gjør, uten å lage ny tekst."""
    data = skjema(klient, svar=FORERKORT, **valg)
    assert klient.post("/gap-analyse/svar", data=data).status_code == 303


# --- Lagring, JSON og vanlig skjema ---


def test_json_lagring_gir_204_og_teksten_star_ved_omlasting_med_en_aktivitet(flyt, monkeypatch):
    klient, _ = flyt
    modell = klient.app.state.modell
    aktivitet = tell_aktivitet(klient, monkeypatch)
    generert = arbeid(klient).tekst.resultat.tekst
    assert lagre(klient, innsending(klient)).status_code == 204
    assert arbeid(klient).redigert == "Min egen tekst."
    assert arbeid(klient).tekst.resultat.tekst == generert  # den genererte teksten er urørt
    for _ in range(2):
        side = steg_3(klient)
        assert brevtekst(side) == "Min egen tekst."
        assert side.med_id("brev-lagring").tekst == "Lagret i økten"
    assert (len(aktivitet), len(modell.kall)) == (1, 1)


def test_uten_redigering_star_den_genererte_teksten_og_ingen_status(flyt):
    klient, _ = flyt
    side = steg_3(klient)
    assert brevtekst(side) == arbeid(klient).tekst.resultat.tekst
    assert side.med_id("brev-lagring").tekst == ""
    assert not application.er_egenredigert(arbeid(klient))


def test_vanlig_skjema_normaliserer_linjeskift_og_gar_til_teksten(flyt, monkeypatch):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    respons = lagre_skjema(klient, innsending(klient, "Første linje\r\nandre linje\r\n"))
    assert (respons.status_code, respons.headers["location"]) == (303, "/tekst")
    assert arbeid(klient).redigert == "Første linje\nandre linje\n"
    assert brevtekst(steg_3(klient)) == "Første linje\nandre linje\n"
    assert len(aktivitet) == 1


@pytest.mark.parametrize("sende", [lagre, lagre_skjema], ids=["json", "skjema"])
def test_duplikat_gir_ingen_ny_aktivitet(flyt, monkeypatch, sende):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    data = innsending(klient)
    assert sende(klient, data).status_code in (204, 303)
    assert sende(klient, data).status_code in (204, 303)
    assert sende(klient, innsending(klient, sekvens="2")).status_code in (204, 303)  # ny sekvens
    assert len(aktivitet) == 2
    assert arbeid(klient).redigert == "Min egen tekst."


def test_samme_tekst_som_den_genererte_er_ikke_egenredigert(flyt):
    klient, _ = flyt
    redigert(klient, "Endret")
    assert application.er_egenredigert(arbeid(klient))
    redigert(klient, arbeid(klient).tekst.resultat.tekst, sekvens="2")
    assert not application.er_egenredigert(arbeid(klient))


# --- Sene, utdaterte og ugyldige lagringer ---


@pytest.mark.parametrize(
    "endring",
    [
        pytest.param({"sekvens": "1"}, id="eldre-sekvens"),
        pytest.param({"sekvens": "2", "brev": "Annet innhold"}, id="samme-sekvens-annet-innhold"),
        pytest.param({"visning": "en-annen-visning", "sekvens": "9"}, id="gammel-visning"),
        pytest.param({"sekvens": "abc"}, id="ugyldig-sekvens"),
    ],
)
@pytest.mark.parametrize("sende", [lagre, lagre_skjema], ids=["json", "skjema"])
def test_sen_eller_utdatert_lagring_endrer_ingenting(flyt, monkeypatch, sende, endring):
    klient, _ = flyt
    redigert(klient, "Nyeste tekst", sekvens="2")
    aktivitet = tell_aktivitet(klient, monkeypatch)
    respons = sende(klient, {**innsending(klient, "Nyeste tekst", "2"), **endring})
    assert respons.status_code == 409
    assert arbeid(klient).redigert == "Nyeste tekst"
    assert arbeid(klient).tekstlagring.sist_mottatt == 2
    assert aktivitet == []
    if sende is lagre_skjema:
        side = les(respons.text)
        assert brevtekst(side) == "Nyeste tekst"
        assert UTDATERT_SIDE in side.tekst
        assert side.en("title").tekst == "Feil: Teksten – Supersøker"
        assert [e.tag for e in side.alle() if "autofocus" in e.attributter] == ["div"]
    else:
        assert respons.json() == {
            "melding": "Siden er utdatert. Oppdater siden før du lagrer teksten igjen."
        }


def test_sen_innsending_kan_ikke_overskrive_nyere_tekst(flyt, monkeypatch):
    klient, _ = flyt
    mottatt, fortsett = Event(), Event()
    opprinnelig = lagring.les_innsending

    async def les_styrt(request, som_json):
        data = await opprinnelig(request, som_json)
        if data.get("sekvens") == "1":
            mottatt.set()
            assert await run_in_threadpool(fortsett.wait, TIMEOUT)
        return data

    monkeypatch.setattr(lagring, "les_innsending", les_styrt)
    traad, resultat = i_tradd(lagre, klient, innsending(klient, "Eldre tekst", "1"))
    try:
        assert mottatt.wait(TIMEOUT)
        assert lagre(klient, innsending(klient, "Nyere tekst", "2")).status_code == 204
    finally:
        fortsett.set()
        traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert resultat[0].status_code == 409
    assert arbeid(klient).redigert == "Nyere tekst"


@pytest.mark.parametrize("sende", [lagre, lagre_skjema], ids=["json", "skjema"])
def test_for_lang_tekst_lagres_ikke_men_blir_stående_i_feltet(flyt, monkeypatch, sende):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    langt = "å" * 10_001
    respons = sende(klient, innsending(klient, langt))
    assert respons.status_code == 422
    assert arbeid(klient).redigert is None
    assert aktivitet == []
    if sende is lagre:
        assert respons.json() == {"melding": GRENSE, "felt": "brev"}
    else:
        side = les(respons.text)
        assert brevtekst(side) == langt  # kuttes aldri
        assert side.med_id("brev").attributter["aria-invalid"] == "true"
        assert side.med_id("brev-feil").tekst == GRENSE
        assert fokusert(side) == ["brev"]
        assert side.en("title").tekst == "Feil: Teksten – Supersøker"
        assert side.med_id("brev-teller").tekst == "10 001 / 10 000 tegn"
    # Den ugyldige lagringen tok sekvensen, så en eldre innsending kommer ikke etter den
    assert lagre(klient, innsending(klient, "Eldre", "1")).status_code == 409
    assert lagre(klient, innsending(klient, "Kortet ned", "2")).status_code == 204
    assert arbeid(klient).redigert == "Kortet ned"


def test_grensen_gjelder_tegn_og_et_linjeskift_teller_som_ett(flyt):
    klient, _ = flyt
    nesten = "x\r\n" * 5000  # 10 000 tegn etter normalisering
    assert lagre(klient, innsending(klient, nesten, "1")).status_code == 204
    assert arbeid(klient).redigert == "x\n" * 5000
    assert lagre(klient, innsending(klient, "😀" * 10_000, "2")).status_code == 204
    assert lagre(klient, innsending(klient, "x" * 10_000 + "\n", "3")).status_code == 422
    assert arbeid(klient).redigert == "😀" * 10_000


def test_ugyldig_tegn_gir_422_og_viser_lagret_tekst(flyt):
    klient, _ = flyt
    redigert(klient, "Lagret", "1")
    # JSON kan ha et enslig UTF-16-par som ikke kan skrives som UTF-8
    respons = klient.post(
        LAGRE_URL,
        content=json.dumps(innsending(klient, chr(0xD800), "2")),
        headers={"Content-Type": "application/json"},
    )
    assert respons.status_code == 422
    assert respons.json() == {"melding": UGYLDIG, "felt": "brev"}
    assert arbeid(klient).redigert == "Lagret"


@pytest.mark.parametrize(
    ("innhold", "status"),
    [
        pytest.param({"brev": None}, 422, id="uten-brev"),
        pytest.param({"brev": 5}, 422, id="ikke-tekst"),
        pytest.param({"brev": ["a"]}, 422, id="liste"),
        pytest.param({"csrf": 5}, 403, id="csrf-ikke-tekst"),
    ],
)
def test_manglende_eller_ikke_tekstlige_felt_gir_aldri_500(flyt, innhold, status):
    klient, _ = flyt
    data = {k: v for k, v in {**innsending(klient), **innhold}.items() if v is not None}
    assert lagre(klient, data).status_code == status
    assert arbeid(klient).redigert is None


@pytest.mark.parametrize(
    ("kropp", "type_", "status"),
    [
        pytest.param(b"[1, 2]", "application/json", 400, id="json-som-liste"),
        pytest.param(b"{ikke json", "application/json", 400, id="ugyldig-json"),
        pytest.param(b"\xff\xfe", "application/json", 400, id="ugyldig-utf8-json"),
        pytest.param(b"csrf=\xff", "application/x-www-form-urlencoded", 403, id="ugyldig-utf8"),
        pytest.param(b"x" * 200_001, "application/json", 400, id="for-stort-json"),
        pytest.param(
            b"brev=" + b"x" * 200_001, "application/x-www-form-urlencoded", 403, id="for-stort"
        ),
    ],
)
def test_uleselig_eller_for_stor_foresporsel_endrer_ingenting(
    flyt, monkeypatch, kropp, type_, status
):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    respons = klient.post(LAGRE_URL, content=kropp, headers={"Content-Type": type_})
    assert respons.status_code == status
    if type_ == "application/json":
        assert respons.json() == {"melding": lagring.LAGRINGSFEIL}
    else:
        assert "Forespørselen kunne ikke godkjennes." in respons.text
    assert arbeid(klient).redigert is None and aktivitet == []


def test_ugyldig_utf8_i_skjemaet_lagres_ikke_som_erstatningstegn(flyt, monkeypatch):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    felter = {k: v for k, v in innsending(klient).items() if k != "brev"}
    # %FF er ikke gyldig UTF-8. Uten streng dekoding ble det lagret som U+FFFD.
    respons = klient.post(
        LAGRE_URL,
        content=urlencode(felter) + "&brev=a%FFb",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert respons.status_code == 403
    assert "Forespørselen kunne ikke godkjennes." in respons.text
    assert arbeid(klient).redigert is None and aktivitet == []


def test_ugyldig_utf8_i_json_lagres_ikke_som_erstatningstegn(flyt, monkeypatch):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    # Byte-verdien 0xFF finnes ikke i UTF-8. JSON-lesingen var allerede streng, og testen låser det
    kropp = json.dumps(innsending(klient, brev="a#b")).encode().replace(b"#", bytes([0xFF]))
    respons = klient.post(LAGRE_URL, content=kropp, headers={"Content-Type": "application/json"})
    assert respons.status_code == 400
    assert respons.json() == {"melding": lagring.LAGRINGSFEIL}
    assert arbeid(klient).redigert is None and aktivitet == []


@pytest.mark.parametrize("sende", [lagre, lagre_skjema], ids=["json", "skjema"])
def test_feil_csrf_avvises_uten_endring(flyt, monkeypatch, sende):
    klient, _ = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    data = {**innsending(klient), "csrf": "feil"}
    assert sende(klient, data).status_code == 403
    del data["csrf"]
    assert sende(klient, data).status_code == 403
    assert arbeid(klient).redigert is None and aktivitet == []


def test_utlogget_og_utlopt_okt_kan_ikke_lagre(flyt, monkeypatch):
    klient, klokke = flyt
    aktivitet = tell_aktivitet(klient, monkeypatch)
    data = innsending(klient)
    sesjon = okt(klient)
    klokke.gaa(UTLOPSTID + 1)
    assert lagre(klient, data).status_code == 401
    assert lagre_skjema(klient, data).headers["location"] == "/logg-inn"
    assert sesjon.arbeid.redigert is None and aktivitet == []
    klient.cookies.clear()
    assert lagre(klient, data).status_code == 401


@pytest.fixture
def ny_klient():
    """Innlogget, men uten analyse og tekst."""
    app = create_app(Settings(mode="mock", _env_file=None), Klokke())
    with TestClient(app, follow_redirects=False) as klient:
        logg_inn_som_testbruker(klient)
        yield klient


def test_lagring_uten_tekst_gir_409(ny_klient):
    til_steg_2(ny_klient)
    data = innsending(ny_klient)
    assert lagre(ny_klient, data).status_code == 409
    assert lagre_skjema(ny_klient, data).status_code == 409
    assert arbeid(ny_klient).redigert is None


def test_ny_tekst_og_forkasting_gjor_sene_lagringer_utdaterte(flyt):
    klient, _ = flyt
    redigert(klient, "Før ny tekst")
    gammel = innsending(klient, "Sen lagring", "2")
    andre_svar(klient)
    data = skjema(klient, svar=FORERKORT)
    assert_laget(lag(klient, {**data, "erstatt": application.tekstversjon(arbeid(klient))}))
    assert arbeid(klient).redigert is None
    assert lagre(klient, gammel).status_code == 409  # visningen hører til den erstattede teksten
    assert arbeid(klient).redigert is None
    # Forkasting av analysen tar også redigeringen
    redigert(klient, "Før forkasting")
    felter = {
        felt.attributter["name"]: felt.attributter["value"]
        for felt in les(klient.get("/?endre").text).finn("input")
        if felt.attributter.get("name", "").startswith("bekreft_")
    }
    assert send(klient, "forkast-og-endre", **felter).status_code == 303
    assert arbeid(klient).redigert is None and arbeid(klient).tekst is None
    assert lagre(klient, innsending(klient, "Etter forkasting", "9")).status_code == 409


# --- Omlasting før kvittering (T-10) ---


def _observer_venting(monkeypatch) -> Event:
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
    return venter


def test_omlasting_rett_for_kvitteringen_viser_siste_redigering_uten_modellkall(flyt, monkeypatch):
    klient, klokke = flyt
    modell = klient.app.state.modell
    data = innsending(klient, "Siste redigering")
    mottatt, fortsett = Event(), Event()
    opprinnelig = lagring.les_innsending

    async def les_forsinket(request, som_json):
        innsendt = await opprinnelig(request, som_json)
        if innsendt.get("brev") == "Siste redigering":
            mottatt.set()
            assert await run_in_threadpool(fortsett.wait, TIMEOUT)
        return innsendt

    monkeypatch.setattr(lagring, "les_innsending", les_forsinket)
    venter = _observer_venting(monkeypatch)
    aktivitet = tell_aktivitet(klient, monkeypatch)
    klokke.gaa(29 * MINUTT)
    klient.cookies.set(VENTER_COOKIE, f"{data['visning']}.1", path="/tekst")
    lagrer, lagret = i_tradd(lagre, klient, data)
    assert mottatt.wait(TIMEOUT)  # lagringen er sendt, men ikke kvittert
    omlasting, side = i_tradd(klient.get, "/tekst")
    try:
        assert venter.wait(TIMEOUT)  # omlastingen venter på kvitteringen
    finally:
        fortsett.set()
        lagrer.join(TIMEOUT)
        omlasting.join(TIMEOUT)
    assert lagret[0].status_code == 204
    assert brevtekst(les(side[0].text)) == "Siste redigering"
    assert les(side[0].text).med_id("brev-lagringsfeil").tekst == ""
    assert (len(modell.kall), len(aktivitet)) == (1, 1)
    # Omlastingen forlenget ikke fristen: 29 minutter etter redigeringen gjelder økten, 30 ikke
    klokke.gaa(29 * MINUTT)
    assert klient.get("/tekst").status_code == 200
    klokke.gaa(MINUTT)
    assert klient.get("/tekst").headers["location"] == "/logg-inn"
    assert len(modell.kall) == 1


def test_omlasting_etter_fristen_viser_lagret_tekst_og_lagringsfeilen_med_fokus(flyt, monkeypatch):
    klient, _ = flyt
    redigert(klient, "Lagret før")
    monkeypatch.setattr(lagring, "VENTETID", 0.0)
    klient.cookies.set(VENTER_COOKIE, f"{arbeid(klient).tekstlagring.visning}.5", path="/tekst")
    side = steg_3(klient)
    assert brevtekst(side) == "Lagret før"
    feil = side.med_id("brev-lagringsfeil")
    assert feil.tekst == lagring.LAGRINGSFEIL
    assert feil.attributter["role"] == "alert"
    assert fokusert(side) == ["brev-lagringsfeil"]
    assert side.en("title").tekst == "Feil: Teksten – Supersøker"
    assert side.med_id("brev-lagring").tekst == "Lagret i økten"


def test_omlasting_uten_ventende_lagring_viser_ingen_feil_og_rydder_cookien(flyt):
    klient, _ = flyt
    redigert(klient)
    klient.cookies.set(VENTER_COOKIE, f"{arbeid(klient).tekstlagring.visning}.1", path="/tekst")
    respons = klient.get("/tekst")
    assert les(respons.text).med_id("brev-lagringsfeil").tekst == ""
    assert VENTER_COOKIE in respons.headers["set-cookie"]
    assert "Max-Age=0" in respons.headers["set-cookie"]


# --- «Lag tekst» over egen tekst: dialogen «Erstatt teksten» (story 3.4) ---


def test_tilbake_til_steg_2_og_lag_tekst_uten_endring_viser_redigert_tekst_uten_kall(flyt):
    klient, _ = flyt
    modell = klient.app.state.modell
    redigert(klient, "Redigert av meg")
    assert klient.get("/gap-analyse").status_code == 200
    assert_laget(lag(klient))
    assert brevtekst(steg_3(klient)) == "Redigert av meg"
    assert len(modell.kall) == 1


@pytest.mark.parametrize("endring", ["svar", "teksttype"])
def test_lag_tekst_over_egen_tekst_apner_dialogen_og_gir_intet_kall(flyt, monkeypatch, endring):
    klient, _ = flyt
    modell = klient.app.state.modell
    redigert(klient, "Redigert av meg")
    data = skjema(klient, svar=FORERKORT) if endring == "svar" else skjema(klient, valg=FORSLAG)
    aktivitet = tell_aktivitet(klient, monkeypatch)
    respons = lag(klient, data)
    assert respons.status_code == 200
    side = les(respons.text)
    assert side.en("h1").tekst.startswith("Steg 2 av 3")
    # Står åpen i siden, så den virker uten JavaScript. dialog.js åpner den modalt.
    dialog = side.en("dialog")
    assert dialog.klasser == ["dialog"]
    assert {"open", "data-modal"} <= set(dialog.attributter)
    tittel = side.med_id(dialog.attributter["aria-labelledby"])
    assert (tittel.tag, tittel.tekst) == ("h2", "Erstatt teksten")
    assert side.med_id(dialog.attributter["aria-describedby"]).tekst == SPORSMAL
    # «Behold teksten» lukker dialogen uten å sende noe, også uten JavaScript
    skjemaet = dialog.en("form")
    assert skjemaet.attributter["method"] == "dialog"
    behold = skjemaet.en("button")
    assert (behold.tekst, behold.klasser) == ("Behold teksten", ["knapp-sekundar"])
    assert [e for e in side.alle() if "autofocus" in e.attributter] == [behold]
    # Fokus går så til «Lag tekst →»
    assert side.med_id(dialog.attributter["data-fokus-etter"]).tekst == "Lag tekst →"
    [ny] = [knapp for knapp in dialog.finn("button") if knapp is not behold]
    assert (ny.tekst, ny.klasser) == ("Lag ny tekst", ["knapp-primar"])
    assert (ny.attributter["formaction"], ny.attributter["form"]) == ("/tekst", "gap-svar")
    assert ny.attributter["name"] == "erstatt"
    assert ny.attributter["value"] == application.tekstversjon(arbeid(klient))
    assert "data-lag-tekst" in ny.attributter  # får «Lager tekst …» og ny sekvens
    assert "/static/dialog.js" in [s.attributter.get("src") for s in side.finn("script")]
    # Svaret og valget er lagret, men teksten er urørt og intet kall er startet
    assert len(modell.kall) == 1
    assert arbeid(klient).redigert == "Redigert av meg"
    assert len(aktivitet) == 1  # lagringen av skjemaet, ikke noe stegbytte
    assert brevtekst(steg_3(klient)) == "Redigert av meg"


def test_uten_dialog_lastes_ikke_dialogskriptet(flyt):
    klient, _ = flyt
    side = les(klient.get("/gap-analyse").text)
    assert not side.finn("dialog")
    assert "/static/dialog.js" not in [s.attributter.get("src") for s in side.finn("script")]


@pytest.mark.parametrize("endring", ["svar", "teksttype"])
def test_lag_ny_tekst_erstatter_redigeringen_med_en_ny_tekst(flyt, endring):
    klient, _ = flyt
    modell = klient.app.state.modell
    redigert(klient, "Redigert av meg")
    data = skjema(klient, svar=FORERKORT) if endring == "svar" else skjema(klient, valg=FORSLAG)
    versjon = application.tekstversjon(arbeid(klient))
    visning = arbeid(klient).tekstlagring.visning
    assert_laget(lag(klient, {**data, "erstatt": versjon}))
    assert len(modell.kall) == 2
    assert arbeid(klient).redigert is None
    assert arbeid(klient).tekstlagring.visning != visning
    assert brevtekst(steg_3(klient)) == arbeid(klient).tekst.resultat.tekst
    assert "Redigert av meg" not in brevtekst(steg_3(klient))


def test_endres_teksten_for_svaret_spores_det_pa_nytt(flyt):
    klient, _ = flyt
    modell = klient.app.state.modell
    redigert(klient, "Første redigering")
    data = skjema(klient, svar=FORERKORT)
    gammelt_svar = application.tekstversjon(arbeid(klient))
    redigert(klient, "Andre redigering", "2")
    respons = lag(klient, {**data, "erstatt": gammelt_svar})
    assert (respons.status_code, SPORSMAL in respons.text) == (200, True)
    assert len(modell.kall) == 1
    assert arbeid(klient).redigert == "Andre redigering"


def test_uredigert_tekst_erstattes_uten_sporsmal(flyt):
    klient, _ = flyt
    modell = klient.app.state.modell
    assert_laget(lag(klient, skjema(klient, svar=FORERKORT)))
    assert len(modell.kall) == 2
    # Redigert tilbake til den genererte teksten er heller ikke egenredigert
    redigert(klient, arbeid(klient).tekst.resultat.tekst)
    assert_laget(lag(klient, skjema(klient, valg=FORSLAG)))
    assert len(modell.kall) == 3


def test_mislykket_ny_tekst_beholder_redigeringen_og_prov_igjen_spor_ikke_pa_nytt(flyt):
    klient, _ = flyt
    modell = klient.app.state.modell
    redigert(klient, "Redigert av meg")
    modell.neste = [RuntimeError()]
    data = {**skjema(klient, svar=FORERKORT), "erstatt": application.tekstversjon(arbeid(klient))}
    respons = lag(klient, data)
    assert respons.status_code == 502
    assert modellfeil(respons)
    assert arbeid(klient).redigert == "Redigert av meg"
    assert brevtekst(steg_3(klient)) == "Redigert av meg"
    # Feilsiden er skjemaet brukeren sender på nytt: bekreftelsen står i det, så «Prøv igjen» ikke
    # spør en gang til
    side = les(respons.text)
    assert not side.finn("dialog")
    bekreftelser = [
        felt.attributter["value"]
        for felt in side.med_id("gap-svar").finn("input")
        if felt.attributter.get("name") == "erstatt"
    ]
    assert bekreftelser == [data["erstatt"]]
    nytt_forsok = {
        **skjema(klient, svar=FORERKORT),
        "erstatt": bekreftelser[0],
        "forsok_id": knapper(side)["Prøv igjen"].attributter["value"],
    }
    assert_laget(lag(klient, nytt_forsok))
    assert len(modell.kall) == 3
    assert arbeid(klient).redigert is None


def test_lagring_mens_lag_tekst_pagar_publiserer_ingenting_og_beholder_redigeringen(
    flyt, monkeypatch
):
    klient, _ = flyt
    gammel = arbeid(klient).tekst
    data = skjema(klient, svar=FORERKORT)
    styring = _styr_tekstkallet(klient, monkeypatch)
    egen = _samtidig(klient)
    with egen:
        traad, svar = i_tradd(lag, egen, data)
        try:
            styring.vent_til_startet()
            redigert(klient, "Skrevet mens kallet pågikk")
        finally:
            styring.slipp()
            traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert svar[0].status_code == 409
    assert UTDATERT in svar[0].text
    assert arbeid(klient).tekst is gammel
    assert arbeid(klient).redigert == "Skrevet mens kallet pågikk"
    # Nå spørres det, og et ferdig resultat for samme grunnlag brukes uten nytt kall
    versjon = application.tekstversjon(arbeid(klient))
    assert SPORSMAL in lag(klient, data).text
    assert_laget(lag(klient, {**data, "erstatt": versjon}))
    assert styring.antall_kall == 1
    assert arbeid(klient).redigert is None
    assert arbeid(klient).tekst is not gammel


# --- Innholdet på siden ---


def test_steg_3_har_ingress_redigerbart_brev_og_teksten_under_arket(flyt):
    klient, _ = flyt
    side = steg_3(klient)
    assert side.en("p", "ingress").tekst == INGRESS
    assert side.en("h1").forelder.barn[1:2] == [side.en("p", "ingress")]  # rett under overskriften
    brev = side.med_id("brev")
    assert (brev.tag, brev.attributter["name"]) == ("textarea", "brev")
    assert "readonly" not in brev.attributter and "maxlength" not in brev.attributter
    assert side.en("label", "felt-etikett").attributter["for"] == "brev"
    assert side.en("label", "felt-etikett").tekst == "Søknadsbrev"
    assert side.med_id("brev-oppbevaring").tekst == OPPBEVARING
    skjemaet = side.med_id("brev-skjema")
    assert skjemaet.attributter["action"] == "/tekst/lagre"
    assert {e.attributter["name"] for e in skjemaet.finn("input")} == {"csrf", "visning", "sekvens"}
    assert side.med_id("brev-teller").tekst == f"{len(brevtekst(side)):,} / 10 000 tegn".replace(
        ",", " "
    )
    feil = side.med_id("brev-lagringsfeil")
    assert (feil.attributter["role"], feil.attributter["data-feilmelding"]) == (
        "alert",
        lagring.LAGRINGSFEIL,
    )


def test_forslag_til_formuleringer_far_sin_etikett(flyt):
    klient, _ = flyt
    assert_laget(lag(klient, skjema(klient, valg=FORSLAG)))
    side = steg_3(klient)
    assert side.en("label", "felt-etikett").tekst == "Forslag til formuleringer"
    assert all(linje.startswith("- ") for linje in brevtekst(side).split("\n"))


def test_for_du_sender_har_to_rad_uten_sirkler_og_kopier_teksten_som_apent_punkt(flyt):
    klient, _ = flyt
    boks = steg_3(klient).en("aside").finn("section")[0]
    assert boks.en("h2").tekst == "Før du sender"
    punkter = boks.en("ul", "huskeliste").finn("li")
    assert [p.en("span", "huskeliste-tekst").innhold[0] for p in punkter] == [
        "Les gjennom teksten",
        "Sjekk at alt stemmer med deg",
        "Kopier teksten",
    ]
    assert [p.finn("small") for p in punkter[:2]] == [[], []]
    assert punkter[2].en("small").tekst == "Gjenstår"  # skjermlesertekst, ikke synlig
    assert [bool(p.finn("span", "merke")) for p in punkter] == [False, False, True]
    kopier = punkter[2]
    assert kopier.en("span", "merke").klasser == ["merke", "merke-apen"]
    assert kopier.en("span", "merke").attributter["aria-hidden"] == "true"
    assert kopier.en("small").klasser == ["skjult"]
    assert kopier.attributter["id"] == "kopier-punkt"


def test_handlingslinjen_har_kopier_tekst_som_eneste_primarknapp_og_lagre_uten_javascript(flyt):
    klient, _ = flyt
    linje = steg_3(klient).en("div", "handlingslinje")
    primar = [k for k in linje.finn("button") if "knapp-primar" in k.klasser]
    assert [k.tekst for k in primar] == ["Kopier tekst"]
    assert primar[0].attributter["type"] == "button"
    assert "hidden" in primar[0].attributter  # skjules uten JavaScript
    assert [a.tekst for a in linje.finn("a")] == ["← Endre svar eller tekstvalg"]
    lagre_knapp = linje.en("noscript").en("button")  # vises bare uten JavaScript
    assert (lagre_knapp.tekst, lagre_knapp.attributter["form"]) == ("Lagre teksten", "brev-skjema")


def test_kopieringsmeldingene_star_klare_i_et_statusomrade(flyt):
    klient, _ = flyt
    side = steg_3(klient)
    omrade = side.med_id("kopimelding")
    assert omrade.attributter["role"] == "status" and omrade.innhold == []
    kopiert = side.med_id("kopiert-mal").en("div", "melding-bekreftelse")
    assert (
        kopiert.en(klasse="melding-tekst").tekst
        == "Kopiert. Lim inn teksten der du skriver søknaden."
    )
    sperret = side.med_id("sperret-mal").en("div", "melding-info")
    assert (
        sperret.en(klasse="melding-tekst").tekst
        == "Nettleseren tillot ikke kopiering. Teksten er markert – trykk Ctrl+C."
    )
    # Meldingene har ikke egen rolle, så de ikke ligger i et område som alt har rollen to ganger
    assert "role" not in kopiert.attributter and "role" not in sperret.attributter


def test_veiledning_star_utenfor_brevfeltet_og_skjemaet(ny_klient):
    klient = ny_klient
    cv, annonse, _ = les_par("01-mangler-sertifikat")
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_laget(lag(klient))
    side = steg_3(klient)
    rader = veiledning(side)
    assert rader  # testparet har et krav som mangler
    skjemaet = side.med_id("brev-skjema")
    for rad in rader:
        assert rad not in skjemaet.tekst
        assert rad not in brevtekst(side)
    assert "Veiledning – ikke del av søknaden" not in skjemaet.tekst


def test_redigert_tekst_havner_ikke_i_logger_cookies_eller_url(flyt, caplog, capfd):
    klient, _ = flyt
    caplog.set_level(logging.DEBUG)
    hemmelig = "HEMMELIG-REDIGERING"
    redigert(klient, hemmelig)
    respons = lagre_skjema(klient, innsending(klient, hemmelig + "2", "2"))
    steg_3(klient)
    utskrift = caplog.text + "".join(capfd.readouterr())
    assert hemmelig not in utskrift
    assert hemmelig not in repr(okt(klient)) + repr(arbeid(klient))
    assert hemmelig not in respons.headers["location"]
    assert all(hemmelig not in verdi for verdi in klient.cookies.values())
    assert all(hemmelig not in str(verdi) for verdi in respons.headers.values())


def test_begge_teksttyper_kan_redigeres(flyt):
    klient, _ = flyt
    for valg in (FORSLAG, HELT):
        data = {**skjema(klient, valg=valg), "erstatt": application.tekstversjon(arbeid(klient))}
        assert_laget(lag(klient, data))
        tekst = brevtekst(steg_3(klient)) + "\n- Lagt til av meg"
        assert lagre(klient, innsending(klient, tekst, "1")).status_code == 204
        assert brevtekst(steg_3(klient)) == tekst
        assert application.er_egenredigert(arbeid(klient))


def skjult(side, navn):
    return next(
        e.attributter["value"]
        for e in side.med_id("brev-skjema").finn("input")
        if e.attributter["name"] == navn
    )


def test_skjulte_felt_har_visning_og_neste_sekvens(flyt, monkeypatch):
    klient, _ = flyt
    redigert(klient, "Lagret", "3")
    side = steg_3(klient)
    assert skjult(side, "visning") == arbeid(klient).tekstlagring.visning
    assert skjult(side, "sekvens") == "4"  # sist_mottatt + 1
    # Omlasting som venter på ventecookien: høyeste av mottatt og ventet, pluss én
    monkeypatch.setattr(lagring, "VENTETID", 0.0)
    klient.cookies.set(VENTER_COOKIE, f"{arbeid(klient).tekstlagring.visning}.7", path="/tekst")
    side = steg_3(klient)
    assert skjult(side, "sekvens") == "8"
    assert skjult(side, "visning") == arbeid(klient).tekstlagring.visning


def test_tekst_som_begynner_med_linjeskift_kommer_uendret_tilbake(flyt):
    klient, _ = flyt
    redigert(klient, "\nStarter med linjeskift\n")
    felt = steg_3(klient).med_id("brev")
    # Malen legger et ekstra linjeskift foran, som nettleseren fjerner
    assert felt.raatekst == "\n" + "\nStarter med linjeskift\n"
    assert arbeid(klient).redigert == "\nStarter med linjeskift\n"


def test_vanlig_skjema_uten_brev_gir_422_og_viser_lagret_tekst(flyt):
    klient, _ = flyt
    redigert(klient, "Lagret før")
    data = {k: v for k, v in innsending(klient, sekvens="2").items() if k != "brev"}
    respons = lagre_skjema(klient, data)
    assert respons.status_code == 422
    side = les(respons.text)
    assert brevtekst(side) == "Lagret før"
    assert side.med_id("brev-feil").tekst == UGYLDIG
    assert arbeid(klient).redigert == "Lagret før"


def test_ukjent_modell_med_bekreftet_erstatning_gir_feilsiden_med_skjult_erstatt(flyt):
    klient, _ = flyt
    redigert(klient, "Redigert av meg")
    versjon = application.tekstversjon(arbeid(klient))
    klient.app.state.modell = None
    respons = lag(klient, {**skjema(klient, svar=FORERKORT), "erstatt": versjon})
    assert respons.status_code == 502
    side = les(respons.text)
    assert SPORSMAL not in side.tekst and not side.finn("dialog")
    skjult_erstatt = [
        e.attributter["value"]
        for e in side.med_id("gap-svar").finn("input")
        if e.attributter.get("name") == "erstatt"
    ]
    assert skjult_erstatt == [versjon]
    assert arbeid(klient).redigert == "Redigert av meg"
