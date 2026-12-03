"""Tester av «Lag tekst» og steg 3 gjennom HTTP (story 3.1–3.2 og 3.4, issue #34).

«Lager tekst …» og sperren mot dobbelttrykk skjer i nettleseren og dekkes ikke her. Redigering og
lagring av teksten (story 3.3) testes i `test_tekstlagring.py`. Testene sender skjemaet slik
serveren viser det.
"""

import json
import logging
from threading import Event

import pytest
from fastapi.testclient import TestClient
from styrt_modell import TIMEOUT, StyrtModelloppgave, i_tradd

from app import application, documents
from app.config import Settings
from app.main import create_app
from app.models.contracts import Mockscenario, Modellkonfigurasjonsfeil, Modellresultat
from app.models.mock import EKSEMPELMERKNAD, MockAdapter
from app.sessions import UTLOPSTID
from app.soknadstekst import TEKSTFEIL, TEKSTVALG
from tests.test_documents import T9, T9_FASIT, TESTPAR
from tests.test_maler import Element, les
from tests.test_okter import MINUTT, Klokke, logg_inn_som_testbruker
from tests.test_steg_1 import (
    ANNONSE,
    CV,
    SCENARIOER,
    analyser,
    arbeid,
    csrf,
    fokusert,
    knapper,
    okt,
    send,
    steg_2,
    stilling,
    til_steg_2,
    vis,
)

HELT, FORSLAG = TEKSTVALG
FORERKORT = "Førerkort klasse B"
OPPGITT = "Oppgitt av deg. Supersøker har ikke kontrollert det."
GRUNNLAGSMERKE = (
    "Grunnlag for den genererte teksten. Egne redigeringer kontrolleres ikke automatisk."
)
VEILEDNING = "Veiledning – ikke del av søknaden"
UTDATERT = "Siden er utdatert."
INGEN_SVAR = "Vi fikk ikke svar. Inndataene dine er beholdt. Du kan prøve igjen."
UTELATT = (
    f"{FORERKORT} er et krav i annonsen. CV-en dokumenterer det ikke. "
    "Kravet er utelatt fra teksten."
)
T9_RETTING = T9_FASIT["retting_av_funnet_stilling"]


@pytest.fixture
def klokke() -> Klokke:
    return Klokke()


@pytest.fixture
def klient(klokke) -> TestClient:
    app = create_app(Settings(mode="mock", _env_file=None), klokke)
    klient = TestClient(app, follow_redirects=False)
    logg_inn_som_testbruker(klient)
    return klient


class Tekstmodell:
    """Teller kallene til `lag_tekst`. Uten noe annet i køen svarer den som mock."""

    def __init__(self) -> None:
        self.mock = MockAdapter()
        self.kall = []
        self.neste: list = []  # unntak som kastes, eller ferdige resultater, i rekkefølge

    def analyser(self, grunnlag):
        return self.mock.analyser(grunnlag)

    def lag_tekst(self, grunnlag, analyse, svar, resultattype):
        self.kall.append((grunnlag, analyse, svar, resultattype))
        if self.neste:
            neste = self.neste.pop(0)
            if isinstance(neste, Exception):
                raise neste
            return neste
        return self.mock.lag_tekst(grunnlag, analyse, svar, resultattype)


@pytest.fixture
def modell(klient) -> Tekstmodell:
    klient.app.state.modell = Tekstmodell()
    return klient.app.state.modell


def les_par(scenario_id: str) -> tuple[str, str, dict]:
    mappe = TESTPAR / scenario_id
    cv, annonse, fasit = (
        (mappe / fil).read_text(encoding="utf-8") for fil in ("cv.txt", "annonse.txt", "fasit.json")
    )
    return cv, annonse, json.loads(fasit)


def skjema(klient: TestClient, svar: str | None = None, valg: str = HELT) -> dict[str, str]:
    """Skjemaet i steg 2 slik nettleseren sender det. `svar` fylles i det første svarfeltet."""
    form = steg_2(klient).med_id("gap-svar")
    data = {
        felt.attributter["name"]: felt.attributter["value"]
        for felt in form.finn("input")
        if felt.attributter["type"] == "hidden"
    }
    felter = form.finn("textarea")
    for felt in felter:
        data[felt.attributter["name"]] = felt.raatekst.removeprefix("\n")
    if svar is not None:
        data[felter[0].attributter["name"]] = svar
    return {**data, "tekstvalg": valg}


def lag(klient: TestClient, data: dict | None = None, **valg):
    respons = klient.post("/tekst", data=skjema(klient, **valg) if data is None else data)
    assert respons.headers["cache-control"] == "no-store"
    return respons


def assert_laget(respons) -> None:
    assert (respons.status_code, respons.headers.get("location")) == (303, "/tekst")


def steg_3(klient: TestClient) -> Element:
    respons = klient.get("/tekst")
    assert respons.status_code == 200
    assert respons.headers["cache-control"] == "no-store"
    return les(respons.text)


def brevtekst(side: Element) -> str:
    return side.med_id("brev").raatekst.removeprefix("\n")


def kildeliste(side: Element) -> list[list[str]]:
    return [
        [span.tekst for span in punkt.finn("span")]
        for punkt in side.en("ul", "kildeliste").finn("li")
    ]


def veiledning(side: Element) -> list[str]:
    bokser = [
        boks for boks in side.en("main").finn("div", "melding-info") if VEILEDNING in boks.tekst
    ]
    return [punkt.tekst for boks in bokser for punkt in boks.finn("li")]


def modellfeil(respons) -> str:
    boks = les(respons.text).en("div", "modellfeil").en("div", "melding-feil")
    assert boks.attributter["role"] == "alert"
    return boks.en(klasse="melding-tekst").tekst


def forsok_id(respons) -> str:
    knapp = knapper(les(respons.text))["Prøv igjen"]
    assert knapp.attributter["formaction"] == "/tekst"
    return knapp.attributter["value"]


def tell_aktivitet(klient, monkeypatch) -> list:
    aktivitet = []
    opprinnelig = klient.app.state.okter.registrer_aktivitet

    def registrer(sesjon):
        aktivitet.append(sesjon)
        opprinnelig(sesjon)

    monkeypatch.setattr(klient.app.state.okter, "registrer_aktivitet", registrer)
    return aktivitet


# --- Steg 2 og stegbyttet ---


def test_helt_soknadsutkast_er_forhandsvalgt_og_lag_tekst_er_aktiv(klient):
    til_steg_2(klient)
    side = steg_2(klient)
    gruppe = side.en("fieldset", "valggruppe")
    assert gruppe.en("legend").tekst == "Hva slags tekst vil du ha?"
    radioer = gruppe.finn("input")
    assert [r.attributter["value"] for r in radioer] == [HELT, FORSLAG]
    assert ["checked" in r.attributter for r in radioer] == [True, False]
    knapp = knapper(side)["Lag tekst →"]
    assert "disabled" not in knapp.attributter
    assert (knapp.attributter["form"], knapp.attributter["formaction"]) == ("gap-svar", "/tekst")
    assert "data-lag-tekst" in knapp.attributter
    # Enter på et valgkort bruker skjemaets første knapp. Den er deaktivert, så ingenting sendes.
    forste = side.med_id("gap-svar").finn("button")[0]
    assert {"disabled", "hidden"} <= set(forste.attributter)
    assert side.med_id("tekststatus").attributter["role"] == "status"
    assert not side.en("nav").finn("a")[1:]  # steg 3 er ikke fullført før første tekst


def test_lag_tekst_gir_steg_3_med_overskriftsfokus_en_gang(klient, modell):
    til_steg_2(klient)
    assert_laget(lag(klient))
    side = steg_3(klient)
    assert side.en("title").tekst == "Teksten – Supersøker"
    assert side.en("h1").tekst == "Steg 3 av 3 Nå gjør du teksten til din."
    assert [e.tag for e in side.alle() if "autofocus" in e.attributter] == ["h1"]
    assert fokusert(steg_3(klient)) == []  # sideoppdatering
    assert len(modell.kall) == 1
    brev = side.med_id("brev")
    assert brev.tag == "textarea" and "readonly" not in brev.attributter
    assert brev.forelder.forelder.klasser == ["brev-ark"]
    assert [a.attributter["href"] for a in side.en("nav").finn("a")] == [
        "/?via=steg",
        "/gap-analyse?via=steg",
    ]
    linje = side.en("div", "handlingslinje")
    assert [a.tekst for a in linje.finn("a")] == ["← Endre svar eller tekstvalg"]
    assert linje.en("a").attributter["href"] == "/gap-analyse?via=steg"
    assert [s.attributter["src"] for s in side.finn("script")] == [
        "/static/handlingslinje.js",
        "/static/lagring.js",
        "/static/steg_3.js",
    ]
    # Etter første tekst lenker de andre stegene til steg 3
    for annen_side in (steg_2(klient), vis(klient)):
        assert "/tekst?via=steg" in [a.attributter["href"] for a in annen_side.en("nav").finn("a")]


@pytest.mark.parametrize("valg", TEKSTVALG)
@pytest.mark.parametrize("scenario_id", SCENARIOER)
def test_testparene_gir_tekst_og_kildegrunnlag_i_begge_typer(klient, scenario_id, valg):
    cv, annonse, fasit = les_par(scenario_id)
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_laget(lag(klient, valg=valg))
    side = steg_3(klient)
    tekst = brevtekst(side)
    stillingen = fasit["stilling"]
    innledning = f"Jeg søker stillingen «{stillingen['tittel']}» hos {stillingen['arbeidsgiver']}."
    assert innledning in tekst
    linjer = tekst.split("\n")
    if valg == HELT:
        etikett = "Søknadsbrev"
        assert tekst.startswith("Hei,\n\n")
        assert linjer[-2:] == ["Vennlig hilsen", cv.splitlines()[0]]
    else:
        etikett = "Forslag til formuleringer"
        assert all(linje.startswith("- ") for linje in linjer)
        assert len(linjer) >= 2  # innledningen og minst ett eksempel fra CV-en
    assert side.en("label", "felt-etikett").tekst == etikett
    assert EKSEMPELMERKNAD not in side.tekst

    dekket = [k for k in fasit["krav"] if k["status"] == "dekket"]
    mangler = [k for k in fasit["krav"] if k["status"] == "mangler"]
    assert kildeliste(side) == [
        ["Stilling og arbeidsgiver", f"{stillingen['tittel']}, {stillingen['arbeidsgiver']}"],
        *[["Fra CV-en din", f"«{krav['kilde']}»"] for krav in dekket],
        *[[krav["krav"], "Ikke nevnt i teksten"] for krav in mangler],
    ]
    overskrifter = [h2.tekst for h2 in side.en("aside").finn("h2")]
    assert overskrifter == ["Før du sender", "Teksten bygger på"]
    assert GRUNNLAGSMERKE in side.en("aside").tekst
    assert veiledning(side) == [
        f"{krav['krav']} er et krav i annonsen. CV-en dokumenterer det ikke. "
        "Kravet er utelatt fra teksten."
        for krav in mangler
    ]
    assert (VEILEDNING in side.tekst) is bool(mangler)
    for krav in mangler:
        assert krav["krav"] not in tekst
    assert VEILEDNING not in tekst


@pytest.mark.parametrize("valg", TEKSTVALG)
@pytest.mark.parametrize("scenario_id", ["t8-kompetanse-og-vilkar", "t8-bare-vilkar"])
def test_t8_vilkar_vises_separat_og_utelates_fra_teksten(klient, scenario_id, valg):
    mappe = T9.parent / scenario_id
    cv, annonse, fasit_json = (
        (mappe / fil).read_text(encoding="utf-8") for fil in ("cv.txt", "annonse.txt", "fasit.json")
    )
    fasit = json.loads(fasit_json)
    til_steg_2(klient, cv=cv, annonse=annonse)
    side = steg_2(klient)
    vilkar = side.en("section", "vilkar-boks")
    assert [punkt.tekst for punkt in vilkar.finn("li")] == [
        rad["vilkar"] for rad in fasit["ansettelsesvilkar"]
    ]
    assert not vilkar.finn(klasse="chip")
    assert not vilkar.finn("textarea")
    assert [felt.attributter["name"] for felt in side.finn("textarea")] == [
        f"svar[{krav_id}]" for krav_id in fasit["forventet"]["svarfelt_for"]
    ]
    dokumentert = [krav for krav in fasit["krav"] if krav["status"] == "dekket"]
    assert [
        (kort.en("h3").tekst, kort.en("blockquote").tekst.split("«")[1].removesuffix("»"))
        for kort in side.finn("article", "dok-flis")
    ] == [(krav["krav"], krav["kilde"]) for krav in dokumentert]
    assert all(krav["kilde"] in cv for krav in dokumentert)
    if dokumentert:
        assert side.en("p", "opptelling").tekst == "2 av 3 kompetansekrav er dokumentert i CV-en."
        assert side.en("article", "mangler-kort").en("h3").tekst == FORERKORT
    else:
        assert side.en("p", "opptelling").tekst == fasit["forventet"]["melding"]

    assert_laget(lag(klient, valg=valg))
    resultat = steg_3(klient)
    tekst = brevtekst(resultat)
    assert EKSEMPELMERKNAD not in resultat.tekst
    assert "politiattest" not in resultat.tekst.casefold()
    assert FORERKORT.casefold() not in tekst.casefold()
    assert "kundeservice ved disk" in tekst
    if dokumentert:
        assert "norsk som morsmål" in tekst
    assert veiledning(resultat) == ([UTELATT] if dokumentert else [])


@pytest.mark.parametrize("valg", TEKSTVALG)
@pytest.mark.parametrize(
    "variant",
    [
        *T9_FASIT["varianter"],
        {
            "id": "rettet-grunnscenario",
            "annonsefil": "annonse.txt",
            "brukersvar": T9_RETTING["brukerretting"],
            "stilling_etter_avklaring": T9_RETTING["forventet_stilling"],
        },
    ],
    ids=lambda v: v["id"],
)
def test_t9_tom_analyse_og_tekst_bruker_bekreftet_stilling(klient, variant, valg):
    cv = (T9 / "cv.txt").read_text(encoding="utf-8")
    annonse = (T9 / variant["annonsefil"]).read_text(encoding="utf-8")
    til_steg_2(klient, cv=cv, annonse=annonse, **variant["brukersvar"])
    tittel, arbeidsgiver = (
        variant["stilling_etter_avklaring"][felt] for felt in ("tittel", "arbeidsgiver")
    )
    side = steg_2(klient)
    assert f"{tittel} · {arbeidsgiver}" in side.tekst
    assert side.en("p", "opptelling").tekst == T9_FASIT["forventet"]["melding"]
    assert not side.finn("textarea")
    assert not side.finn("article", "dok-flis")
    assert not side.finn("section", "vilkar-boks")
    assert EKSEMPELMERKNAD not in side.tekst

    assert_laget(lag(klient, valg=valg))
    resultat = steg_3(klient)
    tekst = brevtekst(resultat)
    assert f"Jeg søker stillingen «{tittel}» hos {arbeidsgiver}." in tekst
    assert "serverte jeg kaffe og ryddet bord" in tekst
    assert kildeliste(resultat) == [["Stilling og arbeidsgiver", f"{tittel}, {arbeidsgiver}"]]
    assert not veiledning(resultat)


@pytest.mark.parametrize(
    "variant",
    [rad for rad in T9_FASIT["varianter"] if rad["etterspor"]],
    ids=lambda v: v["id"],
)
def test_t9_avviser_blanke_avklaringer_for_analyse(klient, variant, monkeypatch):
    def uventet_kall(*args, **kwargs):
        pytest.fail("T-9 kan ikke analysere før stillingsfeltene er avklart")

    monkeypatch.setattr(klient.app.state.modell, "analyser", uventet_kall)
    cv = (T9 / "cv.txt").read_text(encoding="utf-8")
    annonse = (T9 / variant["annonsefil"]).read_text(encoding="utf-8")
    assert analyser(klient, cv=cv, annonse=annonse).status_code == 303
    for felt in variant["etterspor"]:
        for blankt in T9_FASIT["avklaringsregler"]["blanke_svar"]:
            felter = {**variant["stilling_etter_avklaring"], felt: blankt}
            svar = analyser(klient, cv=cv, annonse=annonse, **felter)
            assert svar.status_code == 422
            assert fokusert(les(svar.text)) == [felt]
    svar = klient.get("/gap-analyse")
    assert (svar.status_code, svar.headers["location"]) == (303, "/")


@pytest.mark.parametrize("scenario_id", SCENARIOER)
def test_begge_teksttyper_har_samme_faktagrunnlag(klient, scenario_id):
    cv, annonse, _ = les_par(scenario_id)
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_laget(lag(klient, valg=HELT))
    brev, kilder = brevtekst(steg_3(klient)), kildeliste(steg_3(klient))
    assert_laget(lag(klient, valg=FORSLAG))
    side = steg_3(klient)
    for linje in brevtekst(side).split("\n"):
        assert linje.removeprefix("- ") in brev
    assert kildeliste(side) == kilder


@pytest.mark.parametrize("valg", TEKSTVALG)
@pytest.mark.parametrize("svar", ["Jeg har ikke førerkort", "Jeg øvelseskjører til klasse B"])
def test_forerkortsvarene_star_ordrett_med_negasjon_og_niva(klient, svar, valg):
    til_steg_2(klient)
    assert_laget(lag(klient, svar=svar, valg=valg))
    side = steg_3(klient)
    tekst = brevtekst(side)
    assert f"{svar}." in tekst
    assert "Jeg har førerkort" not in tekst
    assert tekst.count("førerkort") + tekst.count("klasse B") == 1  # ingenting er lagt til
    assert kildeliste(side)[-1] == [FORERKORT, "Besvart", OPPGITT, f"«{svar}»"]
    assert veiledning(side) == []
    assert VEILEDNING not in side.tekst


def test_svar_mock_ikke_bruker_far_veiledning_og_star_i_kildelisten(klient):
    til_steg_2(klient)
    svar = "Jeg tar oppkjøringen <snart>\nog håper det går"
    assert_laget(lag(klient, svar=svar))
    side = steg_3(klient)
    assert "oppkjøringen" not in brevtekst(side)
    assert veiledning(side) == [f"Mock brukte ikke svaret ditt om {FORERKORT}."]
    punkt = side.en("ul", "kildeliste").finn("li")[-1]
    assert punkt.finn("span")[-1].raatekst == f"«{svar}»"
    assert kildeliste(side)[-1][1:3] == ["Besvart", OPPGITT]


def test_egen_tekst_i_mock_merker_tekst_og_kildeliste_med_eksempelets_stilling(klient):
    til_steg_2(klient, cv="Min helt egne CV", annonse="Vert – Fabel AS")
    assert_laget(lag(klient))
    side = steg_3(klient)
    # Merkingen står ved brevet og i kildelisten. Den andre boksen i hovedinnholdet er veiledningen.
    for merknad in (
        side.en("main").finn("div", "melding-info")[0],
        side.en("aside").en("div", "melding-info"),
    ):
        assert merknad.en(klasse="melding-tekst").tekst == EKSEMPELMERKNAD
        assert merknad.en("strong").tekst == "Teksten din er ikke analysert."
    assert "Sommervikar i hjemmetjenesten" in brevtekst(side)
    assert "Fabel AS" not in brevtekst(side)
    assert kildeliste(side)[0][1] == "Sommervikar i hjemmetjenesten, Testvik kommune"
    assert {punkt[0] for punkt in kildeliste(side)[1:-1]} == {"Fra eksempel-CV-en"}
    assert veiledning(side) == [
        UTELATT.replace("CV-en dokumenterer", "Eksempel-CV-en dokumenterer")
    ]


# --- Uendret, endret og dobbeltklikk ---


def test_uendret_gar_til_teksten_uten_nytt_kall(klient, modell):
    til_steg_2(klient)
    assert_laget(lag(klient, svar="Jeg har ikke førerkort"))
    steg_3(klient)
    tekst = arbeid(klient).tekst
    assert_laget(lag(klient))  # nytt skjema med de samme svarene og samme valg
    assert fokusert(steg_3(klient)) == ["Steg 3 av 3 Nå gjør du teksten til din."]
    assert arbeid(klient).tekst is tekst
    assert len(modell.kall) == 1


@pytest.mark.parametrize("endring", [{"svar": "Jeg har førerkort klasse B"}, {"valg": FORSLAG}])
def test_endret_svar_eller_valg_gir_nytt_kall_forst_ved_lag_tekst(klient, modell, endring):
    til_steg_2(klient)
    assert_laget(lag(klient, svar="Jeg har ikke førerkort"))
    gammel = brevtekst(steg_3(klient))
    data = skjema(klient, **endring)
    assert klient.post("/gap-analyse/svar", data=data).status_code == 303  # «Lagre svar»
    # Den gamle teksten står med sitt eget kildegrunnlag til «Lag tekst» trykkes
    side = steg_3(klient)
    assert brevtekst(side) == gammel
    assert kildeliste(side)[-1][-1] == "«Jeg har ikke førerkort»"
    assert len(modell.kall) == 1
    side = steg_2(klient)
    valgt = [r for r in side.finn("input") if "checked" in r.attributter]
    assert [r.attributter["value"] for r in valgt] == [endring.get("valg", HELT)]
    assert_laget(lag(klient, valg=endring.get("valg", HELT)))
    assert len(modell.kall) == 2
    assert brevtekst(steg_3(klient)) != gammel


def eldre_tekst(side: Element) -> Element | None:
    """«Eldre tekst»-meldingen på steg 3, eller None."""
    treff = [e for e in side.alle() if e.attributter.get("id") == "eldre-tekst"]
    return treff[0] if treff else None


@pytest.mark.parametrize("lenke", ["tilbakelenken", "stegindikatoren"])
def test_tilbake_til_steg_2_beholder_svar_og_valg_uten_kall(klient, modell, lenke):
    til_steg_2(klient)
    assert_laget(lag(klient, svar="Jeg har ikke førerkort", valg=FORSLAG))
    side = steg_3(klient)
    omrade = side.en("div", "handlingslinje") if lenke == "tilbakelenken" else side.en("nav")
    [_] = [a for a in omrade.finn("a") if a.attributter["href"] == "/gap-analyse?via=steg"]
    respons = klient.get("/gap-analyse?via=steg")
    assert (respons.status_code, respons.headers["location"]) == (303, "/gap-analyse")
    side = steg_2(klient)
    assert side.med_id("svar-1").raatekst.removeprefix("\n") == "Jeg har ikke førerkort"
    valgt = [r for r in side.finn("input") if "checked" in r.attributter]
    assert [r.attributter["value"] for r in valgt] == [FORSLAG]
    assert not side.finn("dialog")
    assert len(modell.kall) == 1


@pytest.mark.parametrize("endring", [{"svar": "Jeg har førerkort klasse B"}, {"valg": FORSLAG}])
def test_eldre_tekst_vises_til_grunnlaget_er_som_da_teksten_ble_laget(klient, modell, endring):
    til_steg_2(klient)
    assert_laget(lag(klient, svar="Jeg har ikke førerkort"))
    assert eldre_tekst(steg_3(klient)) is None
    data = skjema(klient, **{"svar": "Jeg har ikke førerkort", **endring})
    assert klient.post("/gap-analyse/svar", data=data).status_code == 303  # «Lagre svar»

    side = steg_3(klient)
    melding = eldre_tekst(side)
    assert melding is not None
    assert melding.klasser == ["melding", "melding-info"]
    assert melding.en(klasse="melding-tekst").tekst == (
        "Teksten ble laget før du endret svar eller tekstvalg. Gå til steg 2 og trykk "
        "«Lag tekst» for å oppdatere den."
    )
    # Over brevet, og ikke noe fokus eller opplesing ved vanlig visning
    rekkefolge = list(side.en("main").alle()).index
    assert rekkefolge(side.en("h1")) < rekkefolge(melding) < rekkefolge(side.med_id("brev"))
    assert "autofocus" not in melding.attributter and "role" not in melding.attributter
    assert eldre_tekst(steg_3(klient)) is not None  # sideoppdatering
    assert len(modell.kall) == 1

    # Endret tilbake: ingen melding
    tilbake = skjema(klient, svar="Jeg har ikke førerkort")
    assert klient.post("/gap-analyse/svar", data=tilbake).status_code == 303
    assert eldre_tekst(steg_3(klient)) is None

    # Etter ny «Lag tekst» bygger teksten på det nye grunnlaget
    assert klient.post("/gap-analyse/svar", data=skjema(klient, **endring)).status_code == 303
    assert eldre_tekst(steg_3(klient)) is not None
    assert_laget(lag(klient, **endring))
    assert eldre_tekst(steg_3(klient)) is None
    assert len(modell.kall) == 2


def test_tekstvalget_lagres_uten_svarfelt_og_gir_eldre_tekst(klient, modell):
    cv, annonse, _ = les_par("04-alle-krav-dekket")  # ingen krav mangler, så ingen svarfelt
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_laget(lag(klient))
    side = steg_2(klient)
    assert not side.finn("textarea")
    # Autolagringen er på for tekstvalget, men uten «Lagre svar» og teksten om svarene
    assert side.med_id("gap-svar").attributter["action"] == "/gap-analyse/svar"
    assert side.med_id("svar-lagringsfeil").attributter["role"] == "alert"
    skript = [s.attributter.get("src") for s in side.finn("script")]
    assert {"/static/lagring.js", "/static/steg_2-lagring.js"} <= set(skript)
    assert "Lagre svar" not in knapper(side)
    assert "Svarene lagres" not in side.tekst
    assert [a.tekst for a in side.en("div", "handlingslinje").finn("a")] == [
        "← Endre CV eller annonse"
    ]

    # Det `steg_2-lagring.js` sender når et valgkort velges
    data = skjema(klient)
    innsending = {felt: data[felt] for felt in ("csrf", "visning", "sekvens")}
    valgt_forslag = {**innsending, "svar": {}, "tekstvalg": FORSLAG}
    assert klient.post("/gap-analyse/svar", json=valgt_forslag).status_code == 204
    assert arbeid(klient).tekstvalg == FORSLAG
    assert eldre_tekst(steg_3(klient)) is not None
    valgt = [r for r in steg_2(klient).finn("input") if "checked" in r.attributter]
    assert [r.attributter["value"] for r in valgt] == [FORSLAG]
    assert len(modell.kall) == 1


def test_json_lagring_lagrer_tekstvalget_og_avviser_ukjent_valg(klient):
    til_steg_2(klient)
    data = skjema(klient)

    def lagre(sekvens: str, **felter):
        felles = {"csrf": data["csrf"], "visning": data["visning"], "svar": {}}
        return klient.post("/gap-analyse/svar", json={**felles, "sekvens": sekvens, **felter})

    assert lagre("1", tekstvalg=FORSLAG).status_code == 204
    assert arbeid(klient).tekstvalg == FORSLAG
    ukjent = lagre("2", tekstvalg="dikt")
    assert ukjent.status_code == 409
    assert ukjent.json() == {
        "melding": "Siden er utdatert. Oppdater siden før du lagrer svarene igjen."
    }
    assert arbeid(klient).tekstvalg == FORSLAG
    assert lagre("3").status_code == 204  # uten tekstvalg beholdes det lagrede valget
    assert arbeid(klient).tekstvalg == FORSLAG


def test_lag_tekst_teller_som_aktivitet_og_visning_gjor_ikke(klient, klokke, modell):
    til_steg_2(klient)
    klokke.gaa(29 * MINUTT)
    assert_laget(lag(klient))
    klokke.gaa(29 * MINUTT)
    steg_3(klient)
    assert_laget(lag(klient))  # uendret er et stegbytte og teller også
    klokke.gaa(29 * MINUTT)
    steg_3(klient)
    steg_3(klient)
    klokke.gaa(1 * MINUTT)
    assert klient.get("/tekst").headers["location"] == "/logg-inn"
    assert len(modell.kall) == 1


def test_dobbelttrykk_etter_ferdig_tekst_teller_ikke_to_ganger(klient, modell, monkeypatch):
    til_steg_2(klient)
    data = skjema(klient)
    aktivitet = tell_aktivitet(klient, monkeypatch)
    assert_laget(lag(klient, data))
    assert_laget(lag(klient, data))
    assert (len(modell.kall), len(aktivitet)) == (1, 1)


def _styr_tekstkallet(klient, monkeypatch) -> StyrtModelloppgave:
    """Det første tekstkallet venter til testen slipper det."""
    styring = StyrtModelloppgave()
    mock = MockAdapter()

    def lag_styrt(*argumenter):
        if styring.antall_kall == 0:
            styring()
        else:
            styring.antall_kall += 1
        return mock.lag_tekst(*argumenter)

    monkeypatch.setattr(klient.app.state.modell, "lag_tekst", lag_styrt)
    return styring


def _samtidig(klient) -> TestClient:
    return TestClient(klient.app, cookies=dict(klient.cookies), follow_redirects=False)


def test_dobbelttrykk_mens_kallet_pagar_gir_ett_kall_og_en_aktivitet(klient, monkeypatch):
    til_steg_2(klient)
    data = skjema(klient, svar="Jeg har ikke førerkort")
    styring = _styr_tekstkallet(klient, monkeypatch)
    aktivitet = tell_aktivitet(klient, monkeypatch)
    venter = Event()
    operasjoner = klient.app.state.operasjoner
    reserver = operasjoner._reserver

    def reserver_eller_del(*argumenter):
        operasjon, ny = reserver(*argumenter)
        if not ny and operasjon.status == "pagar":
            venter.set()
        return operasjon, ny

    monkeypatch.setattr(operasjoner, "_reserver", reserver_eller_del)
    with klient:
        forste, a = i_tradd(lag, klient, data)
        andre = None
        try:
            styring.vent_til_startet()
            andre, b = i_tradd(lag, klient, data)
            assert venter.wait(TIMEOUT)
            assert klient.get("/gap-analyse").status_code == 200  # låsen er fri under kallet
        finally:
            styring.slipp()
            forste.join(TIMEOUT)
            if andre is not None:
                andre.join(TIMEOUT)
    assert_laget(a[0])
    assert_laget(b[0])
    assert (styring.antall_kall, len(aktivitet)) == (1, 1)


@pytest.mark.parametrize(
    "avbrudd", ["logget_ut", "utlopt", "endret_svar", "endret_valg", "nytt_valg", "nytt_grunnlag"]
)
def test_sent_tekstsvar_publiseres_aldri(klient, klokke, monkeypatch, avbrudd):
    til_steg_2(klient)
    data = skjema(klient)
    styring = _styr_tekstkallet(klient, monkeypatch)
    gammel = okt(klient)
    egen = _samtidig(klient)
    with egen:
        traad, svar = i_tradd(lag, egen, data)
        try:
            styring.vent_til_startet()
            if avbrudd == "logget_ut":
                assert klient.post("/logg-ut", data={"csrf": data["csrf"]}).status_code == 303
            elif avbrudd == "utlopt":
                klokke.gaa(UTLOPSTID)
                assert klient.app.state.okter.rydd() == 1
            elif avbrudd == "endret_svar":
                nytt = skjema(klient, svar="Jeg har ikke førerkort")
                assert klient.post("/gap-analyse/svar", data=nytt).status_code == 303
            elif avbrudd == "endret_valg":
                nytt = skjema(klient, valg=FORSLAG)
                assert klient.post("/gap-analyse/svar", data=nytt).status_code == 303
            elif avbrudd == "nytt_valg":
                assert_laget(lag(klient, valg=FORSLAG))
            else:  # uten svar og tekst er steg 1 ulåst
                assert send(klient, "behold", cv="Ny CV").status_code == 303
        finally:
            styring.slipp()
            traad.join(TIMEOUT)
    assert not traad.is_alive()
    if avbrudd in ("logget_ut", "utlopt"):
        assert svar[0].headers["location"] == "/logg-inn"
        assert gammel.arbeid.tekst is None
        return
    assert svar[0].status_code == 409
    if avbrudd == "nytt_grunnlag":
        assert "En nyere handling er allerede lagret." in svar[0].text
        assert gammel.arbeid.tekst is None
    else:
        assert UTDATERT in svar[0].text
        if avbrudd == "nytt_valg":
            assert gammel.arbeid.tekst.resultat.resultattype == FORSLAG
        else:
            assert gammel.arbeid.tekst is None


# --- Ugyldig, utdatert og manipulert skjema ---


@pytest.mark.parametrize("tilfelle", ["for-langt", "ukjent-krav"])
def test_ugyldig_svar_gir_422_pa_steg_2_uten_kall(klient, modell, tilfelle):
    til_steg_2(klient)
    langt = "å" * 1001
    data = skjema(klient, svar=langt if tilfelle == "for-langt" else "Beholdes", valg=FORSLAG)
    if tilfelle == "ukjent-krav":
        data["svar[ukjent]"] = "tekst"
    for _ in range(2):  # et dobbelttrykk viser den samme feilen, ikke «utdatert»
        respons = lag(klient, data)
        assert respons.status_code == 422
        side = les(respons.text)
        felt = side.med_id("svar-1")
        assert UTDATERT not in side.tekst
        if tilfelle == "for-langt":
            assert felt.raatekst.removeprefix("\n") == langt
            assert felt.attributter["aria-invalid"] == "true"
            assert side.med_id("svar-1-feil").tekst == "Svaret er over 1 000 tegn. Kort det ned."
            assert fokusert(side) == ["svar-1"]
        else:
            assert felt.raatekst.removeprefix("\n") == "Beholdes"
            assert "Du kan bare svare på krav som mangler dokumentasjon." in side.tekst
        valgt = [r for r in side.finn("input") if "checked" in r.attributter]
        assert [r.attributter["value"] for r in valgt] == [FORSLAG]
    assert modell.kall == []
    assert arbeid(klient).svar == {} and arbeid(klient).tekst is None


@pytest.mark.parametrize(
    "endring",
    [
        pytest.param({"sekvens": "1"}, id="eldre-sekvens"),
        pytest.param({"visning": "en-annen-visning"}, id="annen-visning"),
        pytest.param({"svar[forerkort-b]": "Annet innhold"}, id="annet-innhold-samme-sekvens"),
        pytest.param({"tekstvalg": FORSLAG}, id="annet-valg-samme-sekvens"),
        pytest.param({"tekstvalg": "dikt", "sekvens": "9"}, id="ukjent-teksttype"),
        pytest.param({"tekstvalg": None, "sekvens": "9"}, id="uten-teksttype"),
        pytest.param({"sekvens": "abc"}, id="ugyldig-sekvens"),
    ],
)
def test_utdatert_eller_manipulert_skjema_gir_409_uten_endring(klient, modell, endring):
    til_steg_2(klient)
    assert klient.post("/gap-analyse/svar", data=skjema(klient)).status_code == 303
    lagret = {**skjema(klient, svar="Lagret svar"), "sekvens": "2"}
    assert klient.post("/gap-analyse/svar", data=lagret).status_code == 303
    foer = (dict(arbeid(klient).svar), arbeid(klient).tekstvalg)
    data = {felt: verdi for felt, verdi in {**lagret, **endring}.items() if verdi is not None}
    respons = lag(klient, data)
    assert respons.status_code == 409
    assert (
        "Siden er utdatert. Her ser du det som er lagret. Kontroller svarene og valget før du "
        "fortsetter."
    ) in respons.text
    assert (arbeid(klient).svar, arbeid(klient).tekstvalg) == foer
    assert arbeid(klient).svarlagring.sist_mottatt == 2
    assert modell.kall == [] and arbeid(klient).tekst is None
    assert_laget(lag(klient))  # siden som vises, kan brukes videre


@pytest.mark.parametrize("token", ["feil", None])
def test_feil_csrf_avvises_uten_endring(klient, modell, token):
    til_steg_2(klient)
    data = {**skjema(klient, svar="Skal ikke lagres"), "csrf": token}
    if token is None:
        del data["csrf"]
    respons = lag(klient, data)
    assert respons.status_code == 403
    assert "Forespørselen kunne ikke godkjennes." in respons.text
    assert arbeid(klient).svar == {} and modell.kall == []


def test_for_stort_skjema_avvises_uten_kall(klient, modell):
    til_steg_2(klient)
    respons = lag(klient, {**skjema(klient), "svar[forerkort-b]": "x" * 200_001})
    assert respons.status_code == 403
    assert modell.kall == []


def test_skjema_uten_analyse_gir_409_pa_steg_1(klient, modell):
    til_steg_2(klient)
    data = skjema(klient)
    assert send(klient, "behold", cv="Nytt grunnlag").status_code == 303
    respons = lag(klient, data)
    assert respons.status_code == 409
    assert "En nyere handling er allerede lagret." in respons.text
    assert modell.kall == []


def test_uinnlogget_skjema_gar_til_innlogging(klient, modell):
    til_steg_2(klient)
    data = skjema(klient)
    klient.cookies.clear()
    assert lag(klient, data).headers["location"] == "/logg-inn"
    assert modell.kall == []


# --- Feil fra modellen ---


def _resultat(valg=HELT, tekst="Et brev.", scenario="01-mangler-sertifikat", **annet):
    return Modellresultat(
        {"resultattype": valg, "tekst": tekst, **annet}, Mockscenario(scenario, 1)
    )


@pytest.mark.parametrize(
    ("valg", "svaret"),
    [
        pytest.param(HELT, Modellresultat("rot", Mockscenario("01-mangler-sertifikat", 1))),
        pytest.param(HELT, _resultat(kildegrunnlag={}), id="feil-struktur"),
        pytest.param(HELT, _resultat(valg=FORSLAG, tekst="- Punkt"), id="feil-type"),
        pytest.param(HELT, _resultat(tekst="  "), id="tom-tekst"),
        pytest.param(FORSLAG, _resultat(valg=FORSLAG, tekst="Punkt"), id="uten-strek"),
        pytest.param(HELT, _resultat(scenario="02-mangler-verktoy"), id="annet-scenario"),
    ],
)
def test_ugyldig_tekstsvar_beholder_gammel_tekst_og_tilbyr_nytt_forsok(
    klient, modell, valg, svaret
):
    til_steg_2(klient)
    assert_laget(lag(klient, valg=valg))
    gammel = arbeid(klient).tekst
    modell.neste = [svaret]
    respons = lag(klient, svar="Jeg har ikke førerkort", valg=valg)
    assert respons.status_code == 502
    assert modellfeil(respons) == TEKSTFEIL
    assert TEKSTFEIL == "Teksten kunne ikke brukes. Svarene dine er beholdt. Du kan prøve igjen."
    side = les(respons.text)
    assert side.med_id("svar-1").raatekst.removeprefix("\n") == "Jeg har ikke førerkort"
    assert [e.tag for e in side.alle() if "autofocus" in e.attributter] == ["div"]
    assert forsok_id(respons)
    assert arbeid(klient).tekst is gammel
    assert len(modell.kall) == 2


@pytest.mark.parametrize(("unntak", "status"), [(RuntimeError, 502), (TimeoutError, 503)])
def test_midlertidig_feil_gir_hoyst_ett_nytt_kall(klient, modell, caplog, unntak, status):
    caplog.set_level(logging.DEBUG)
    til_steg_2(klient)
    modell.neste = [unntak("privat-markor-fra-adapteren")]
    data = skjema(klient, svar="Jeg har ikke førerkort", valg=FORSLAG)
    feil = lag(klient, data)
    assert feil.status_code == status
    assert modellfeil(feil) == INGEN_SVAR
    assert "privat-markor-fra-adapteren" not in feil.text + caplog.text
    assert "Jeg har ikke førerkort" not in caplog.text
    assert arbeid(klient).svar == {"forerkort-b": "Jeg har ikke førerkort"}
    assert arbeid(klient).tekstvalg == FORSLAG
    # «Lag tekst» med uendret inndata gjentar meldingen uten nytt kall
    igjen = lag(klient, svar=None, valg=FORSLAG)
    assert (igjen.status_code, len(modell.kall)) == (status, 1)
    gammelt_id = forsok_id(igjen)
    nytt = {**skjema(klient, valg=FORSLAG), "forsok_id": gammelt_id}
    assert_laget(lag(klient, nytt))
    assert len(modell.kall) == 2
    assert_laget(lag(klient, nytt))  # dobbelttrykk på «Prøv igjen»
    assert len(modell.kall) == 2


def test_forsok_id_kan_bare_brukes_en_gang(klient, modell):
    til_steg_2(klient)
    modell.neste = [RuntimeError(), RuntimeError()]
    gammelt_id = forsok_id(lag(klient))
    assert lag(klient, {**skjema(klient), "forsok_id": gammelt_id}).status_code == 502
    respons = lag(klient, {**skjema(klient), "forsok_id": gammelt_id})
    assert respons.status_code == 409
    assert UTDATERT in respons.text
    assert len(modell.kall) == 2


def test_prov_igjen_med_endrede_svar_bruker_de_nye_svarene(klient, modell):
    til_steg_2(klient)
    modell.neste = [RuntimeError()]
    gammelt_id = forsok_id(lag(klient, svar="Jeg har ikke førerkort"))
    data = skjema(klient, svar="Jeg øvelseskjører til klasse B")
    assert_laget(lag(klient, {**data, "forsok_id": gammelt_id}))
    assert len(modell.kall) == 2
    assert "Jeg øvelseskjører til klasse B." in brevtekst(steg_3(klient))


@pytest.mark.parametrize("oppsett", ["uten-adapter", "konfigurasjonsfeil"])
def test_oppsettfeil_gir_trygg_melding_uten_prov_igjen(klient, modell, caplog, oppsett):
    til_steg_2(klient)
    if oppsett == "uten-adapter":
        klient.app.state.modell = None
    else:
        modell.neste = [Modellkonfigurasjonsfeil("privat-konfigurasjonsmarkor")]
    for _ in range(2):
        respons = lag(klient)
        assert respons.status_code == 502
        assert modellfeil(respons) == application.MODELL_IKKE_SATT_OPP
        assert "Prøv igjen" not in knapper(les(respons.text))
        assert "privat-konfigurasjonsmarkor" not in respons.text + caplog.text
    assert len(modell.kall) == (0 if oppsett == "uten-adapter" else 1)
    assert arbeid(klient).tekst is None


def test_hengende_tekstkall_svarer_ved_fristen_og_publiserer_ikke_senere(klient, monkeypatch):
    til_steg_2(klient)
    data = skjema(klient)
    styring = _styr_tekstkallet(klient, monkeypatch)
    operasjoner = klient.app.state.operasjoner
    utfor = operasjoner._utfor
    ferdig = Event()

    def observer_avslutning(*argumenter):
        try:
            return utfor(*argumenter)
        finally:
            ferdig.set()

    monkeypatch.setattr(operasjoner, "_utfor", observer_avslutning)
    monkeypatch.setattr(operasjoner, "_tidsavbrudd", 0.5)
    with klient:
        traad, svar = i_tradd(lag, klient, data)
        try:
            styring.vent_til_startet()
            traad.join(TIMEOUT)
            assert not traad.is_alive() and not ferdig.is_set()
        finally:
            styring.slipp()
        assert ferdig.wait(TIMEOUT)
    assert svar[0].status_code == 503
    assert modellfeil(svar[0]) == INGEN_SVAR
    assert forsok_id(svar[0])
    assert arbeid(klient).tekst is None


def test_svar_og_tekst_havner_aldri_i_loggene(klient, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    til_steg_2(klient)
    assert_laget(lag(klient, svar="HEMMELIG-SVARMARKOR"))
    steg_3(klient)
    utskrift = caplog.text + "".join(capfd.readouterr())
    assert "HEMMELIG-SVARMARKOR" not in utskrift
    assert "Vennlig hilsen" not in utskrift
    assert "HEMMELIG" not in repr(okt(klient)) + repr(arbeid(klient).tekst)


# --- GET /tekst, lås og sletting ---


@pytest.mark.parametrize(
    ("tilstand", "mal"),
    [("uten-analyse", "/"), ("uten-tekst", "/gap-analyse"), ("uinnlogget", "/logg-inn")],
)
def test_tekst_uten_tekst_sender_brukeren_videre(klient, modell, tilstand, mal):
    if tilstand != "uten-analyse":
        til_steg_2(klient)
    if tilstand == "uinnlogget":
        klient.cookies.clear()
    respons = klient.get("/tekst")
    assert (respons.status_code, respons.headers["location"]) == (303, mal)
    assert respons.headers["cache-control"] == "no-store"
    assert modell.kall == []


@pytest.mark.parametrize("under_lesingen", ["tekst-uten-svar", "lagret-svar"])
def test_sen_filinnlesing_sletter_ikke_tekst_eller_svar_fra_mens_filen_ble_lest(
    klient, monkeypatch, under_lesingen
):
    til_steg_2(klient)
    token = csrf(klient)
    # Samme grunnlag som analysen, så den første lagringen i «les-fil» beholder den
    felter = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    uttrekk = StyrtModelloppgave(documents.LestFil("CV fra filen"))
    monkeypatch.setattr(documents, "les_cv_fil", lambda *_: uttrekk())

    def last_opp():
        return send(egen, "les-fil", token=token, fil=("ny.txt", b"ny"), **felter)

    with _samtidig(klient) as egen:
        traad, svar = i_tradd(last_opp)
        try:
            uttrekk.vent_til_startet()
            if under_lesingen == "tekst-uten-svar":
                assert_laget(lag(klient))
            else:
                data = skjema(klient, svar="Jeg har ikke førerkort")
                assert klient.post("/gap-analyse/svar", data=data).status_code == 303
            cv, analysert = arbeid(klient).cv, arbeid(klient).analysert
            tekst, lagret_svar = arbeid(klient).tekst, dict(arbeid(klient).svar)
        finally:
            uttrekk.slipp()
            traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert (tekst is not None, bool(lagret_svar)) == (
        under_lesingen == "tekst-uten-svar",
        under_lesingen == "lagret-svar",
    )
    assert svar[0].status_code == 409
    assert "Bekreft at analyse, svar og tekst skal forkastes" in svar[0].text
    assert analysert is not None
    assert (arbeid(klient).cv, arbeid(klient).svar) == (cv, lagret_svar)
    assert arbeid(klient).analysert is analysert
    assert arbeid(klient).tekst is tekst


def test_utlogging_fra_steg_3_sletter_teksten(klient):
    til_steg_2(klient)
    assert_laget(lag(klient))
    token = steg_3(klient).en("header").en("input").attributter["value"]
    gammel = okt(klient)
    assert klient.post("/logg-ut", data={"csrf": token}).status_code == 303
    assert gammel.arbeid.tekst is None
    assert klient.get("/tekst").headers["location"] == "/logg-inn"


def test_en_tekst_uten_svar_laser_steg_1_til_grunnlaget_forkastes(klient, modell):
    cv, annonse, _ = les_par("04-alle-krav-dekket")  # ingen svarfelt, så bare teksten låser
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_laget(lag(klient, valg=FORSLAG))
    assert arbeid(klient).svar == {}
    side = vis(klient)
    assert "readonly" in side.med_id("cv").attributter
    assert "Du har lagrede svar eller en tekst til denne analysen." in side.tekst
    avvist = analyser(klient, cv=CV, annonse=annonse, **stilling(klient))
    assert avvist.status_code == 409
    assert "Bekreft at analyse, svar og tekst skal forkastes" in avvist.text
    for handling, fil in (("les-fil", ("ny.txt", b"Ny CV")), ("eksempel", None)):
        assert send(klient, handling, fil=fil, cv=cv, annonse=annonse).status_code == 409
    assert arbeid(klient).tekst is not None

    bekreft = send(klient, "endre-grunnlag")
    assert "Analysen, svarene og teksten slettes" in bekreft.text
    felter = {
        felt.attributter["name"]: felt.attributter["value"]
        for felt in les(bekreft.text).finn("input")
        if felt.attributter.get("name", "").startswith("bekreft_")
    }
    assert send(klient, "forkast-og-endre", **felter).status_code == 303
    assert arbeid(klient).analysert is None and arbeid(klient).tekst is None
    assert arbeid(klient).tekstvalg == HELT
    assert klient.get("/tekst").headers["location"] == "/"
    assert not vis(klient).en("nav").finn("a")
