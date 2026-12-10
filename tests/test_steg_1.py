"""Tester av steg 1 og koblingen til steg 2 gjennom HTTP (story 2.2–2.6, issue #31).

Fokus og handlingslinje i nettleseren dekkes ikke her. Testene ser bare på HTML-en
serveren sender.
"""

import asyncio
import json
import logging
import tempfile
from collections.abc import Iterable
from dataclasses import replace
from tempfile import SpooledTemporaryFile
from threading import Event

import pytest
import starlette.formparsers
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from styrt_modell import TIMEOUT, StyrtModelloppgave, i_tradd

from app import application, documents
from app.config import Settings
from app.gap_analyse import ANALYSEFEIL
from app.main import create_app
from app.models.contracts import Mockscenario, Modellkonfigurasjonsfeil, Modellresultat
from app.models.mock import EKSEMPELMERKNAD, MockAdapter
from app.operasjoner import TIDSAVBRUDD
from app.sessions import UTLOPSTID
from tests.test_documents import (
    PDF_MAPPE,
    T9,
    T9_FASIT,
    TESTPAR,
    feil_format,
    kryptert_pdf,
    pdf_bytes,
    skannet,
    tom_pdf,
    uleselig,
)
from tests.test_maler import Element, les
from tests.test_okter import MINUTT, TESTBRUKER, Klokke, logg_inn_som, logg_inn_som_testbruker

CV, ANNONSE = (
    (TESTPAR / "01-mangler-sertifikat" / fil).read_text(encoding="utf-8")
    for fil in ("cv.txt", "annonse.txt")
)
SCENARIOER = sorted(mappe.name for mappe in TESTPAR.glob("0*"))
GRENSE = "multipart-grense"
BESKYTTET = "Bekreft at analyse, svar og tekst skal forkastes før du endrer grunnlaget."


@pytest.fixture
def klokke() -> Klokke:
    return Klokke()


@pytest.fixture
def klient(klokke) -> TestClient:
    app = create_app(Settings(mode="mock", _env_file=None), klokke)
    klient = TestClient(app, follow_redirects=False)
    logg_inn_som_testbruker(klient)
    return klient


def okt(klient: TestClient):
    return klient.app.state.okter.hent(klient.cookies["okt"])


def arbeid(klient: TestClient):
    return okt(klient).arbeid


def vis(klient: TestClient) -> Element:
    svar = klient.get("/")
    assert svar.status_code == 200
    return les(svar.text)


def csrf(klient: TestClient) -> str:
    return next(
        felt.attributter["value"]
        for felt in vis(klient).finn("input")
        if felt.attributter.get("name") == "csrf"
    )


def send(klient: TestClient, handling: str, *, fil: tuple | None = None, token=None, **felter):
    data = {"csrf": token or csrf(klient), "handling": handling, **felter}
    return klient.post("/steg-1", data=data, files={"fil": fil} if fil else None)


def analyser(klient: TestClient, cv: str = CV, annonse: str = ANNONSE, **felter):
    return send(klient, "analyser", cv=cv, annonse=annonse, **felter)


def forkast(klient: TestClient, **avvik):
    """«Forkast og endre» med bekreftelsen dialogen har nå. `avvik` erstatter feltene."""
    lagring = arbeid(klient).svarlagring
    data = {
        "csrf": csrf(klient),
        "handling": "forkast-og-endre",
        "bekreft_visning": lagring.visning,
        "bekreft_sekvens": str(lagring.sist_lagret),
        **avvik,
    }
    return klient.post("/steg-1", data=data)


def fokusert(side: Element) -> list[str]:
    """ID-en eller teksten til alt som har autofocus."""
    return [e.attributter.get("id") or e.tekst for e in side.alle() if "autofocus" in e.attributter]


def feltverdi(side: Element, id_: str) -> str:
    felt = side.med_id(id_)
    return felt.raatekst.removeprefix("\n") if felt.tag == "textarea" else felt.attributter["value"]


def knapper(side: Element) -> dict[str, Element]:
    return {knapp.tekst: knapp for knapp in side.finn("button")}


def huskeliste(side: Element) -> dict[str, str]:
    return {
        punkt.en("span", "huskeliste-tekst").tekst: punkt.en("span", "skjult").tekst
        for punkt in side.en("ul", "huskeliste").barn
    }


def kropp(*deler: tuple[str, str | None, bytes]) -> bytes:
    """En multipart-kropp skrevet for hånd, til tilfellene httpx ikke kan lage."""
    ut = b""
    for navn, filnavn, innhold in deler:
        disposisjon = f'form-data; name="{navn}"'
        if filnavn is not None:
            disposisjon += f'; filename="{filnavn}"'
        ut += f"--{GRENSE}\r\nContent-Disposition: {disposisjon}\r\n\r\n".encode()
        ut += innhold + b"\r\n"
    return ut + f"--{GRENSE}--\r\n".encode()


def send_asgi(klient: TestClient, biter: Iterable[bytes], *, avbryt=False, ved_bit=None) -> tuple:
    """Sender kroppen bit for bit, uten Content-Length. Gir status, innhold og antall leste biter.

    Med avbryt kobler klienten fra etter siste bit, midt i opplastingen.
    """
    cookies = "; ".join(f"{navn}={verdi}" for navn, verdi in klient.cookies.items())
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/steg-1",
        "raw_path": b"/steg-1",
        "root_path": "",
        "query_string": b"",
        "headers": [
            (b"host", b"testserver"),
            (b"cookie", cookies.encode()),
            (b"content-type", f"multipart/form-data; boundary={GRENSE}".encode()),
        ],
        "client": ("127.0.0.1", 50000),
        "server": ("testserver", 80),
    }
    kilde = iter(biter)
    neste = next(kilde, None)
    lest = 0
    sendt = []

    async def receive():
        nonlocal neste, lest
        if neste is None:
            return {"type": "http.disconnect"}
        bit, neste = neste, next(kilde, None)
        lest += 1
        if ved_bit:
            ved_bit(lest)
        return {"type": "http.request", "body": bit, "more_body": neste is not None or avbryt}

    async def send_svar(melding):
        sendt.append(melding)

    asyncio.run(klient.app(scope, receive, send_svar))
    status = next(m["status"] for m in sendt if m["type"] == "http.response.start")
    innhold = b"".join(m.get("body", b"") for m in sendt if m["type"] == "http.response.body")
    return status, innhold.decode(), lest


def i_biter(data: bytes, storrelse: int = 100_000) -> list[bytes]:
    return [data[i : i + storrelse] for i in range(0, len(data), storrelse)]


# ---------- Siden ----------


def test_steg_1_uten_feil(klient):
    side = vis(klient)
    assert side.en("title").tekst == "CV og annonse – Supersøker"
    assert side.en("h1").tekst == "Steg 1 av 3 Legg inn CV-en og annonsen."
    assert "Lim inn teksten eller last opp en fil." in side.en("p", "ingress").tekst
    (aktivt,) = [e for e in side.finn("li") if e.attributter.get("aria-current") == "step"]
    assert "CV og annonse" in aktivt.tekst
    assert not side.en("nav").finn("a")
    assert fokusert(side) == []
    # De eneste feilboksene i HTML-en er malene JavaScript bruker
    i_maler = [boks for mal in side.finn("template") for boks in mal.finn(klasse="melding-feil")]
    assert side.finn(klasse="melding-feil") == i_maler
    assert [h.tekst for h in side.finn("h2")] == [
        "CV",
        "Stillingsannonse",
        "Før du analyserer",
        "Godt å vite",
    ]
    assert "Lim inn hele CV-en." in side.med_id("cv-hjelp").tekst
    assert side.med_id("annonse-hjelp").tekst == (
        "Kopier teksten fra annonsen, også stillingstittel, arbeidsgiver og kravene."
    )
    assert huskeliste(side) == {"CV lagt inn": "Gjenstår", "Annonse lagt inn": "Gjenstår"}
    assert "slettes når du logger ut" in side.en("aside").en(klasse="melding-info").tekst
    adresser = [s.attributter.get("src") for s in side.finn("script")]
    assert "/static/handlingslinje.js" in adresser
    assert klient.get("/static/handlingslinje.js").status_code == 200


def test_skjemaet_virker_uten_javascript(klient):
    side = vis(klient)
    skjema = next(f for f in side.finn("form") if f.attributter.get("id") == "steg-1")
    assert skjema.attributter["action"] == "/steg-1"
    assert skjema.attributter["method"] == "post"
    assert skjema.attributter["enctype"] == "multipart/form-data"
    # Veksleren er skjult uten JavaScript, så tekstfeltet og filvelgeren vises begge
    veksler = side.en("fieldset", "veksler")
    assert "hidden" in veksler.attributter
    assert veksler.attributter["role"] == "radiogroup"
    assert [e.tekst for e in veksler.finn("label")] == ["Lim inn tekst", "Last opp fil"]
    assert not [p for p in side.finn("div") if "hidden" in p.attributter]
    etiketter = {e.attributter.get("for"): e.tekst for e in skjema.finn("label")}
    assert etiketter["cv-fil"] == "Velg CV-fil (TXT eller PDF)"
    assert side.med_id("cv-fil").attributter["type"] == "file"
    # Enter i et enlinjefelt bruker skjemaets første knapp
    forste = skjema.finn("button")[0]
    assert forste.attributter["value"] == "analyser"
    assert "hidden" in forste.attributter
    linje = side.en("div", "handlingslinje").finn("button")
    assert [k.tekst for k in linje] == ["Last inn eksempel (testpar 1)", "Analyser kravene →"]
    # Pila er pynt og skal ikke leses opp (F-3 i story 5.3)
    assert linje[-1].en("span").attributter["aria-hidden"] == "true"
    assert all(k.attributter["form"] == "steg-1" for k in linje)
    assert "knapp-primar" in linje[-1].klasser and "disabled" not in linje[-1].attributter


# ---------- Filinnlesing ----------


@pytest.mark.parametrize(
    ("filnavn", "innhold"),
    [
        ("cv.txt", b"\xef\xbb\xbf" + "Åse Øvre\r\nLærling".encode()),
        ("feil-endelse.pdf", "Åse Øvre\nLærling".encode()),
    ],
)
def test_txt_havner_redigerbar_i_cv_feltet(klient, filnavn, innhold):
    svar = send(klient, "les-fil", fil=(filnavn, innhold), cv="gammel", annonse="Annonsen")
    assert (svar.status_code, svar.headers["location"]) == (303, "/")
    side = vis(klient)
    assert feltverdi(side, "cv") == "Åse Øvre\nLærling"
    assert "readonly" not in side.med_id("cv").attributter
    assert feltverdi(side, "annonse") == "Annonsen"  # resten av skjemaet følger med
    assert "rekkefølge" not in side.en("main").tekst
    assert fokusert(side) == []


@pytest.mark.parametrize("filnavn", ["cv.pdf", "feil-endelse.txt"])
def test_pdf_gir_pamindelse_om_rekkefolgen_til_neste_handling(klient, filnavn):
    innhold = (PDF_MAPPE / "01-mangler-sertifikat.pdf").read_bytes()
    assert send(klient, "les-fil", fil=(filnavn, innhold)).status_code == 303
    paminnelse = (
        f"Sjekk at kolonner og overskrifter fra «{filnavn}» har kommet i riktig rekkefølge."
    )
    for _ in range(2):  # sideoppdatering beholder den
        assert paminnelse in vis(klient).en("main").tekst
    cv = arbeid(klient).cv
    send(klient, "behold", cv=cv)
    assert paminnelse not in vis(klient).en("main").tekst
    assert arbeid(klient).cv == cv


@pytest.mark.parametrize(
    ("filnavn", "innhold", "melding"),
    [
        pytest.param(
            "lang.txt",
            b"a" * 10_001,
            "CV-teksten er over 10 000 tegn. Kort den ned.",
            id="lang",
        ),
        pytest.param("cv.docx", b"PK\x03\x04\x00\x00", feil_format("cv.docx"), id="format"),
        pytest.param("korrupt.pdf", b"%PDF-1.7\nrot", uleselig("korrupt.pdf"), id="korrupt"),
        pytest.param("hemmelig.pdf", kryptert_pdf("x"), uleselig("hemmelig.pdf"), id="kryptert"),
        pytest.param("tom.txt", b"", uleselig("tom.txt"), id="tom"),
        pytest.param("latin.txt", "æ".encode("latin-1"), uleselig("latin.txt"), id="latin-1"),
        pytest.param("sider.pdf", tom_pdf(21), uleselig("sider.pdf"), id="parsergrense"),
        pytest.param("skann.pdf", tom_pdf(), skannet("skann.pdf"), id="skannet"),
        pytest.param(
            "stor.txt",
            b"a" * (documents.FILGRENSE + 1),
            "«stor.txt» er større enn 2 MB. Velg en mindre fil, eller lim inn teksten.",
            id="for-stor",
        ),
    ],
)
def test_avvist_fil_gir_melding_i_cv_kortet_og_beholder_teksten(klient, filnavn, innhold, melding):
    svar = send(klient, "les-fil", fil=(filnavn, innhold), cv="Gammel CV-tekst")
    assert svar.status_code == 422
    side = les(svar.text)
    boks = side.med_id("cv-filmelding").en(klasse="melding-feil")
    assert boks.en(klasse="melding-tekst").tekst == melding
    assert boks.attributter["role"] == "alert"
    assert fokusert(side) == [boks.tekst]
    assert side.en("title").tekst == "Feil: CV og annonse – Supersøker"
    assert feltverdi(side, "cv") == arbeid(klient).cv == "Gammel CV-tekst"
    valgt = [i for i in side.en("fieldset", "veksler").finn("input") if "checked" in i.attributter]
    assert [i.attributter["value"] for i in valgt] == ["fil"]
    assert "Traceback" not in svar.text and "Error" not in svar.text


@pytest.mark.parametrize("filnavn", [None, ""], ids=["uten-felt", "tomt-filfelt"])
def test_les_inn_uten_valgt_fil(klient, filnavn):
    deler = [
        ("csrf", None, csrf(klient).encode()),
        ("handling", None, b"les-fil"),
        ("cv", None, b"Beholdes"),
    ]
    if filnavn is not None:
        deler.append(("fil", filnavn, b""))  # slik sender nettleseren et tomt filfelt
    status, html, _ = send_asgi(klient, [kropp(*deler)])
    assert status == 422
    boks = les(html).med_id("cv-filmelding").en(klasse="melding-feil")
    assert boks.en(klasse="melding-tekst").tekst == "Velg en fil før du leser den inn."
    assert arbeid(klient).cv == "Beholdes"


IKKE_LEST = "Du har valgt en fil, men ikke lest den inn. Trykk «Les inn filen» først."


@pytest.mark.parametrize("stilling_vist", [False, True], ids=["forste-gang", "stillingen-vist"])
def test_analyser_med_valgt_fil_stopper_uten_analyse(klient, modell, stilling_vist):
    felter = {}
    if stilling_vist:
        analyser(klient)
        felter = stilling(klient)
    for_ = arbeid(klient).stilling_fra
    skrevet = "Skrevet, ikke fra fila"
    svar = send(
        klient, "analyser", fil=("cv.txt", b"Fra fila"), cv=skrevet, annonse=ANNONSE, **felter
    )
    assert svar.status_code == 422
    side = les(svar.text)
    boks = side.med_id("cv-filmelding").en(klasse="melding-feil")
    assert boks.en(klasse="melding-tekst").tekst == IKKE_LEST
    assert boks.attributter["role"] == "alert"
    assert fokusert(side) == [boks.tekst]
    valgt = [i for i in side.en("fieldset", "veksler").finn("input") if "checked" in i.attributter]
    assert [i.attributter["value"] for i in valgt] == ["fil"]
    assert feltverdi(side, "cv") == arbeid(klient).cv == skrevet
    assert arbeid(klient).stilling_fra == for_  # ingen stillingskontroll
    assert modell.kall == []
    assert_ingen_analyse(klient)


def test_analyser_med_tomt_filfelt_gar_videre(klient):
    """Slik sender nettleseren skjemaet når ingen fil er valgt."""
    data = kropp(
        ("csrf", None, csrf(klient).encode()),
        ("handling", None, b"analyser"),
        ("cv", None, b"Min CV"),
        ("annonse", None, b"Annonsen"),
        ("fil", "", b""),
    )
    assert send_asgi(klient, [data])[0] == 303
    assert arbeid(klient).stilling_fra == "Annonsen"


@pytest.mark.parametrize(
    ("mal", "tittel", "tekst"),
    [
        pytest.param(
            "cv-for-stor",
            "«{fil}» er større enn 2 MB.",
            "Velg en mindre fil, eller lim inn teksten.",
            id="for-stor",
        ),
        pytest.param(
            "cv-ikke-lest",
            "Du har valgt en fil, men ikke lest den inn.",
            "Trykk «Les inn filen» først.",
            id="ikke-lest",
        ),
    ],
)
def test_malene_skriptet_bruker_for_filfeil(klient, mal, tittel, tekst):
    side = vis(klient)
    element = side.med_id(mal)
    assert element.tag == "template"
    boks = element.en(klasse="melding-feil")
    assert boks.en("strong").tekst == tittel
    assert tekst in boks.tekst
    assert f'kopi("{mal}")' in side.finn("script")[-1].raatekst


def test_filnavnet_escapes(klient):
    svar = send(klient, "les-fil", fil=("<img src=x onerror=alert(1)>.docx", b"PK\x00"))
    assert "<img" not in svar.text
    assert "&lt;img" in svar.text


@pytest.mark.parametrize("scenario_id", SCENARIOER)
def test_testparenes_pdf_gjennom_appen_treffer_hvert_sitt_scenario(klient, scenario_id):
    annonse = (TESTPAR / scenario_id / "annonse.txt").read_text(encoding="utf-8")
    pdf = (PDF_MAPPE / f"{scenario_id}.pdf").read_bytes()
    assert send(klient, "les-fil", fil=("cv.pdf", pdf), annonse=annonse).status_code == 303
    til_steg_2(klient, cv=arbeid(klient).cv, annonse=annonse)
    assert_viser_testpar(klient, scenario_id)


# ---------- Mottaksgrensen og midlertidige filer ----------

FOR_STOR_UTEN_NAVN = (
    "Skjemaet er for stort. Kort ned teksten, eller velg en mindre fil. "
    "CV-filer kan være opptil 2 MB."
)


def test_for_stor_foresporsel_gir_norsk_side_og_uendret_okt(klient):
    arbeid(klient).cv = "Lagret før"
    stor = b"a" * (documents.MOTTAKSGRENSE + 1)
    svar = send(klient, "les-fil", fil=("stor.txt", stor), cv="ny tekst")
    assert svar.status_code == 413
    assert svar.headers["content-type"].startswith("text/html")
    side = les(svar.text)
    boks = side.med_id("cv-filmelding").en(klasse="melding-feil")
    assert boks.en(klasse="melding-tekst").tekst == FOR_STOR_UTEN_NAVN
    assert fokusert(side) == [boks.tekst]
    assert feltverdi(side, "cv") == arbeid(klient).cv == "Lagret før"


def test_mottaket_stoppes_underveis_uten_content_length(klient):
    biter = i_biter(kropp(("fil", "stor.txt", b"a" * 10_000_000)))
    status, html, lest = send_asgi(klient, biter)
    assert status == 413
    assert FOR_STOR_UTEN_NAVN in les(html).en("main").tekst
    # Bare til grensen er passert, ikke hele kroppen
    assert lest == documents.MOTTAKSGRENSE // 100_000 + 1 < len(biter)


def test_innlimt_tekst_over_1_mb_gir_feltfeil_og_beholdes(klient):
    """Starlette ville ellers svart med engelsk JSON for tekstdeler over 1 MB."""
    lang = "a" * 1_500_000
    svar = analyser(klient, cv=lang)
    assert svar.status_code == 422
    assert feltverdi(les(svar.text), "cv") == lang


@pytest.fixture
def midlertidige_filer(monkeypatch, tmp_path):
    """Samler filene skjemaleseren lager, og legger dem i en egen mappe på disk."""
    mappe = tmp_path / "opplasting"
    mappe.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(mappe))
    filer = []

    class Registrert(SpooledTemporaryFile):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            filer.append(self)

    monkeypatch.setattr(starlette.formparsers, "SpooledTemporaryFile", Registrert)
    return mappe, filer


def alt_er_slettet(midlertidige_filer) -> None:
    mappe, filer = midlertidige_filer
    assert filer, "ingen midlertidig fil ble laget"
    assert all(fil._rolled for fil in filer), "fila ble aldri skrevet til disk"
    assert all(fil.closed for fil in filer)
    assert list(mappe.iterdir()) == []


def stor_pdf_med_tekst() -> bytes:
    skriver = PdfWriter(clone_from=PDF_MAPPE / "01-mangler-sertifikat.pdf")
    skriver.add_attachment("fyll.bin", bytes(1_200_000))
    return pdf_bytes(skriver)


@pytest.mark.parametrize(
    ("innhold", "status"),
    [
        pytest.param(stor_pdf_med_tekst(), 303, id="lykkes"),
        pytest.param(b"%PDF-1.7\n" + b"x" * 1_500_000, 422, id="parserfeil"),
    ],
)
def test_midlertidige_filer_slettes(klient, midlertidige_filer, innhold, status):
    assert len(innhold) > 1_048_576
    assert send(klient, "les-fil", fil=("cv.pdf", innhold)).status_code == status
    alt_er_slettet(midlertidige_filer)


def test_midlertidige_filer_slettes_nar_mottaket_stoppes(klient, midlertidige_filer):
    biter = i_biter(kropp(("fil", "cv.pdf", b"x" * 4_000_000)))
    assert send_asgi(klient, biter)[0] == 413
    alt_er_slettet(midlertidige_filer)


def test_midlertidige_filer_slettes_nar_opplastingen_avbrytes(klient, midlertidige_filer):
    halv = kropp(("fil", "cv.pdf", b"x" * 2_000_000))[:1_600_000]
    status, _, _ = send_asgi(klient, i_biter(halv), avbryt=True)
    assert status == 400
    alt_er_slettet(midlertidige_filer)


@pytest.mark.parametrize("token", ["feil", None], ids=["feil-csrf", "ugyldig-handling"])
def test_midlertidige_filer_slettes_nar_foresporselen_avvises(klient, midlertidige_filer, token):
    fil = ("cv.txt", b"a" * 1_500_000)
    assert send(klient, "ukjent", fil=fil, token=token).status_code == 403
    alt_er_slettet(midlertidige_filer)


def test_cv_tekst_havner_aldri_i_loggene(klient, caplog, capfd):
    markor = "HEMMELIGCVMARKOR"
    caplog.set_level(logging.DEBUG)
    til_steg_2(klient, cv=f"Ida {markor}")
    assert klient.get("/gap-analyse").status_code == 200
    assert forkast(klient).status_code == 303
    klient.app.state.modell = Fastmodell(ugyldig_analyse(f"Sitat {markor}"))
    assert analyser(klient, cv=f"Kari {markor}", **stilling(klient)).status_code == 502
    assert send(klient, "les-fil", fil=(f"{markor}.txt", markor.encode())).status_code == 303
    korrupte = [
        # Her siterer pypdf teksten fra fila i en advarsel: «Expecting a NameObject for key …»
        (PDF_MAPPE / "01-mangler-sertifikat.pdf")
        .read_bytes()
        .replace(b"/Type /Catalog", f"/Type /Catalog ({markor}) 1".encode()),
        f"%PDF-1.7\n1 0 obj\n<< /Type /{markor} >> {markor}\nendobj\n%%EOF".encode(),
        f"%PDF-1.7\n{markor}".encode(),
    ]
    for innhold in korrupte:
        send(klient, "les-fil", fil=(f"{markor}.pdf", innhold), cv=markor)
    utskrift = capfd.readouterr()
    assert markor not in caplog.text + utskrift.out + utskrift.err


# ---------- Kontroll av CV og annonse ----------


@pytest.mark.parametrize(
    ("felter", "feil"),
    [
        pytest.param(
            {"cv": ""},
            {"cv": "CV-feltet er tomt. Lim inn CV-teksten eller last opp en fil."},
            id="tom-cv",
        ),
        pytest.param(
            {"annonse": " \r\n\t "},
            {"annonse": "Annonsefeltet er tomt. Lim inn teksten fra stillingsannonsen."},
            id="blank-annonse",
        ),
        pytest.param(
            {"cv": " ", "annonse": ""},
            {
                "cv": "CV-feltet er tomt. Lim inn CV-teksten eller last opp en fil.",
                "annonse": "Annonsefeltet er tomt. Lim inn teksten fra stillingsannonsen.",
            },
            id="begge-tomme",
        ),
        pytest.param(
            {"cv": "ø" * 10_001},
            {"cv": "CV-teksten er over 10 000 tegn. Kort den ned."},
            id="lang-cv",
        ),
        pytest.param(
            {"annonse": "a" * 10_001},
            {"annonse": "Annonseteksten er over 10 000 tegn. Kort den ned."},
            id="lang-annonse",
        ),
    ],
)
def test_ugyldige_felt_stopper_med_feltfeil_og_beholder_innholdet(klient, felter, feil):
    sendt = {"cv": CV, "annonse": ANNONSE, **felter}
    svar = analyser(klient, **sendt)
    assert svar.status_code == 422
    side = les(svar.text)
    # Skjermleseren leser tittelen når siden lastes på nytt (F-2 i story 5.3)
    assert side.en("title").tekst == "Feil: CV og annonse – Supersøker"
    for navn, verdi in sendt.items():
        felt = side.med_id(navn)
        assert feltverdi(side, navn) == verdi.replace("\r\n", "\n")  # aldri kuttet
        if navn in feil:
            assert felt.attributter["aria-invalid"] == "true"
            assert f"{navn}-feil" in felt.attributter["aria-describedby"].split()
            assert side.med_id(f"{navn}-feil").tekst == f"! {feil[navn]}"
        else:
            assert "aria-invalid" not in felt.attributter
    assert fokusert(side) == [next(iter(feil))]
    assert arbeid(klient).stilling_fra is None
    assert "Stilling og arbeidsgiver" not in side.en("main").tekst


def test_10_000_tegn_godtas_og_crlf_teller_ett(klient):
    cv = "a" * 9_998 + "\r\nb"
    annonse = "b" * 10_000
    assert analyser(klient, cv=cv, annonse=annonse).status_code == 303
    assert len(arbeid(klient).cv) == len(arbeid(klient).annonse) == 10_000


def test_huskelisten_folger_gyldige_felt(klient):
    analyser(klient, cv=CV, annonse="")
    assert huskeliste(vis(klient)) == {"CV lagt inn": "Gjort", "Annonse lagt inn": "Gjenstår"}
    analyser(klient)
    assert huskeliste(vis(klient)) == {"CV lagt inn": "Gjort", "Annonse lagt inn": "Gjort"}
    analyser(klient, cv="a" * 10_001)
    assert huskeliste(vis(klient)) == {"CV lagt inn": "Gjenstår", "Annonse lagt inn": "Gjort"}


# ---------- Stillingstittel og arbeidsgiver ----------


def test_dobbelttrykk_pa_forste_analyse_viser_funnene_igjen(klient, modell):
    token = csrf(klient)
    for _ in range(2):  # det andre trykket kommer fra siden uten stillingsdelen
        svar = analyser(klient, token=token)
        assert (svar.status_code, svar.headers["location"]) == (303, "/")
    side = vis(klient)
    assert feltverdi(side, "tittel") == "Sommervikar i hjemmetjenesten"
    assert feltverdi(side, "arbeidsgiver") == "Testvik kommune"
    assert fokusert(side) == ["tittel"]
    assert modell.kall == []


@pytest.mark.parametrize("rettet", [False, True], ids=["som-funnet", "rettet-tittel"])
def test_analyse_uten_stillingsfelt_er_en_forste_kontroll_ogsa_etter_forkasting(
    klient, modell, rettet
):
    til_steg_2(klient, **({"tittel": "Kontorvikar"} if rettet else {}))
    assert forkast(klient).status_code == 303
    svar = analyser(klient)
    if rettet:
        assert (svar.status_code, svar.headers["location"]) == (303, "/")
    else:  # stillingen leses på nytt, og grunnlaget er likt det som ble forkastet
        assert svar.status_code == 422
        assert UENDRET in svar.text
    assert feltverdi(vis(klient), "tittel") == "Sommervikar i hjemmetjenesten"
    assert len(modell.kall) == 1
    assert arbeid(klient).analysert is None


def test_handling_uten_stillingsfelt_sletter_dem_ikke(klient):
    analyser(klient)
    for_ = stilling(klient)
    assert send(klient, "behold", cv=CV, annonse=ANNONSE).status_code == 303
    assert stilling(klient) == for_


@pytest.mark.parametrize("variant", T9_FASIT["varianter"], ids=lambda v: v["id"])
def test_forste_kontroll_viser_stillingsfeltene_med_funnene(klient, variant):
    annonse = (T9 / variant["annonsefil"]).read_text(encoding="utf-8")
    assert analyser(klient, annonse=annonse).status_code == 303
    side = vis(klient)
    forklaringer = {
        "tittel": "Vi fant ikke én tydelig stillingstittel i annonsen. "
        "Den trengs i overskriften og i teksten.",
        "arbeidsgiver": "Vi fant ikke én tydelig arbeidsgiver i annonsen. "
        "Den trengs i overskriften og i teksten.",
    }
    for navn, funn in variant["funnet_stilling"].items():
        felt = side.med_id(navn)
        assert felt.attributter["value"] == (funn or "")
        assert felt.attributter["aria-required"] == "true"
        if funn is None:
            assert side.med_id(f"{navn}-hjelp").tekst == forklaringer[navn]
        else:
            assert "aria-describedby" not in felt.attributter
    etiketter = {e.attributter.get("for"): e.tekst for e in side.finn("label")}
    assert (etiketter["tittel"], etiketter["arbeidsgiver"]) == ("Stillingstittel", "Arbeidsgiver")
    tomme = [navn for navn, funn in variant["funnet_stilling"].items() if funn is None]
    assert fokusert(side) == [tomme[0] if tomme else "tittel"]
    assert "Kontroller at det stemmer, og trykk «Analyser kravene» igjen." in side.tekst
    assert fokusert(vis(klient)) == []  # fokus flyttes bare én gang


def test_stillingsdelen_star_under_annonsen(klient):
    analyser(klient)
    side = vis(klient)
    assert [h.tekst for h in side.en("main").finn("h2")] == [
        "CV",
        "Stillingsannonse",
        "Stilling og arbeidsgiver",
    ]


def test_endret_annonse_leser_stillingsfeltene_pa_nytt(klient):
    analyser(klient)
    ny = "Vert – Fabel AS\nVi søker folk."
    svar = analyser(klient, annonse=ny, tittel="Rettet", arbeidsgiver="Rettet AS")
    assert svar.status_code == 303
    side = vis(klient)
    assert (feltverdi(side, "tittel"), feltverdi(side, "arbeidsgiver")) == ("Vert", "Fabel AS")
    assert fokusert(side) == ["tittel"]


@pytest.mark.parametrize(
    ("tittel", "arbeidsgiver", "feil"),
    [
        ("  ", "Fabel AS", {"tittel": "Fyll inn stillingstittelen. Vi gjetter den ikke."}),
        ("Vert", "", {"arbeidsgiver": "Fyll inn arbeidsgiveren. Vi gjetter den ikke."}),
        (
            "",
            "\t",
            {
                "tittel": "Fyll inn stillingstittelen. Vi gjetter den ikke.",
                "arbeidsgiver": "Fyll inn arbeidsgiveren. Vi gjetter den ikke.",
            },
        ),
    ],
)
def test_blanke_stillingsfelt_stopper(klient, tittel, arbeidsgiver, feil):
    analyser(klient)
    svar = analyser(klient, tittel=tittel, arbeidsgiver=arbeidsgiver)
    assert svar.status_code == 422
    side = les(svar.text)
    for navn, melding in feil.items():
        assert side.med_id(navn).attributter["aria-invalid"] == "true"
        assert side.med_id(f"{navn}-feil").tekst == f"! {melding}"
    assert fokusert(side) == [next(iter(feil))]
    assert feltverdi(side, "tittel") == tittel.strip()
    assert feltverdi(side, "arbeidsgiver") == arbeidsgiver.strip()


def test_feil_i_alle_felt_vises_samtidig_nar_delen_er_vist(klient):
    analyser(klient)
    svar = analyser(klient, cv="", tittel="", arbeidsgiver="Fabel AS")
    side = les(svar.text)
    assert fokusert(side) == ["cv"]
    assert side.med_id("tittel-feil")
    assert feltverdi(side, "arbeidsgiver") == "Fabel AS"


def test_bekreftede_og_rettede_stillingsfelt_beholdes(klient):
    analyser(klient)
    svar = analyser(klient, tittel=" Kontorvikar ", arbeidsgiver="Fabelvik Øvingskontor")
    assert (svar.status_code, svar.headers["location"]) == (303, "/gap-analyse")
    steg_2(klient)  # steg 2 bruker opp overskriftsfokuset etter analysen
    side = vis(klient)
    assert feltverdi(side, "tittel") == "Kontorvikar"
    assert feltverdi(side, "arbeidsgiver") == "Fabelvik Øvingskontor"
    assert fokusert(side) == []


def test_stillingsfelt_godtas_ikke_for_delen_er_vist(klient):
    """Delen vises alltid først, så feltene kan ikke bekreftes uten at brukeren har sett dem."""
    assert analyser(klient, tittel="Smuglet", arbeidsgiver="Smuglet AS").status_code == 303
    assert arbeid(klient).tittel == "Sommervikar i hjemmetjenesten"


def test_steg_1_kaller_aldri_modellen(klient, monkeypatch):
    def forbudt(*args, **kwargs):
        pytest.fail("Steg 1 kalte modellen")

    monkeypatch.setattr(MockAdapter, "analyser", forbudt)
    monkeypatch.setattr(MockAdapter, "lag_tekst", forbudt)
    send(klient, "eksempel")
    send(klient, "les-fil", fil=("cv.txt", CV.encode()), annonse=ANNONSE)
    analyser(klient)
    assert vis(klient)


# ---------- Eksempelet ----------

EKSEMPELSTATUS = "Eksempelet er lagt inn. Du kan trykke «Analyser kravene»."
SPORSMAL = "Feltene har allerede tekst. Eksempelet erstatter den."


@pytest.mark.parametrize(
    "felter",
    [
        {},
        {"cv": "  \r\n", "annonse": ""},
        {"cv": CV.replace("\n", "\r\n"), "annonse": ANNONSE.strip()},
        {"cv": "", "annonse": ANNONSE},
    ],
    ids=["tomme", "blanke", "eksempeltekst", "delvis-eksempel"],
)
def test_eksempelet_lastes_rett_inn_i_tomme_felt_og_over_seg_selv(klient, felter):
    assert send(klient, "eksempel", **felter).status_code == 303
    side = vis(klient)
    assert (feltverdi(side, "cv"), feltverdi(side, "annonse")) == (CV, ANNONSE)
    (status,) = [e for e in side.finn(klasse="melding") if e.attributter.get("role") == "status"]
    assert status.en(klasse="melding-tekst").tekst == EKSEMPELSTATUS
    assert SPORSMAL not in side.tekst


@pytest.mark.parametrize(
    "felter", [{"cv": "Min egen CV", "annonse": ""}, {"cv": CV, "annonse": "Min annonse"}]
)
def test_eksempelet_sporr_for_det_erstatter_egen_tekst(klient, felter):
    assert send(klient, "eksempel", **felter).status_code == 303
    for _ in range(2):  # også etter sideoppdatering
        side = vis(klient)
        assert SPORSMAL in side.en("main").tekst
        assert feltverdi(side, "cv") == felter["cv"]
        assert feltverdi(side, "annonse") == felter["annonse"]
        assert fokusert(side) == ["Behold teksten"]
    valg = knapper(side)
    skjema = next(f for f in side.finn("form") if f.attributter.get("id") == "steg-1")
    assert valg["Behold teksten"] in skjema.finn("button")
    assert valg["Behold teksten"].attributter["value"] == "behold"
    assert valg["Last inn eksempelet"].attributter["value"] == "bruk-eksempel"
    assert EKSEMPELSTATUS not in side.tekst


def test_behold_teksten_og_last_inn_eksempelet(klient):
    egne = {"cv": "Min egen CV", "annonse": "Min annonse"}
    send(klient, "eksempel", **egne)
    assert send(klient, "behold", **egne).status_code == 303
    assert (arbeid(klient).cv, arbeid(klient).annonse) == tuple(egne.values())
    assert SPORSMAL not in vis(klient).tekst
    send(klient, "eksempel", **egne)
    assert send(klient, "bruk-eksempel", **egne).status_code == 303
    side = vis(klient)
    assert (feltverdi(side, "cv"), feltverdi(side, "annonse")) == (CV, ANNONSE)
    assert EKSEMPELSTATUS in side.tekst


def test_eksempelet_skjuler_stillingsfelt_fra_en_annen_annonse(klient):
    analyser(klient, annonse="Vert – Fabel AS")
    send(klient, "bruk-eksempel", cv=CV, annonse="Vert – Fabel AS", tittel="Vert")
    assert arbeid(klient).stilling_fra is None
    assert "Stilling og arbeidsgiver" not in vis(klient).en("main").tekst


def test_eksempelet_finnes_ikke_i_api_modus(klokke):
    app = create_app(Settings(mode="api", openai_api_key="test", _env_file=None), klokke)
    app.state.kontoer.opprett(TESTBRUKER["epost"], TESTBRUKER["passord"])
    klient = TestClient(app, follow_redirects=False)
    logg_inn_som_testbruker(klient)
    side = vis(klient)
    assert "testpar" not in side.tekst
    assert [k.tekst for k in side.en("div", "handlingslinje").finn("button")] == [
        "Analyser kravene →"
    ]
    for handling in ("eksempel", "bruk-eksempel"):
        assert send(klient, handling, cv="Min CV").status_code == 403
        assert (arbeid(klient).cv, arbeid(klient).annonse) == ("", "")


# ---------- Økt, CSRF, aktivitet og eierskap ----------


@pytest.mark.parametrize("metode", ["get", "post"])
def test_uten_innlogging_sendes_man_til_innlogging(klokke, metode):
    klient = TestClient(create_app(Settings(_env_file=None), klokke), follow_redirects=False)
    svar = getattr(klient, metode)("/" if metode == "get" else "/steg-1")
    assert (svar.status_code, svar.headers["location"]) == (303, "/logg-inn")


@pytest.mark.parametrize("metode", ["get", "post"])
def test_utlopt_okt_gir_utlopsmeldingen_og_lagrer_ingenting(klient, klokke, metode):
    token = csrf(klient)
    gammel = okt(klient)
    klokke.gaa(UTLOPSTID)
    if metode == "get":
        svar = klient.get("/")
    else:
        svar = send(klient, "analyser", token=token, cv=CV, annonse=ANNONSE)
    assert (svar.status_code, svar.headers["location"]) == (303, "/logg-inn")
    assert gammel.arbeid.cv == ""
    side = klient.get(svar.headers["location"])
    assert 'id="utlopsmelding"' in side.text
    assert "Du ble logget ut etter 30 minutter uten aktivitet." in side.text


def test_okt_som_utloper_mens_skjemaet_mottas_lagrer_ingenting(klient, klokke):
    data = kropp(
        ("csrf", None, csrf(klient).encode()),
        ("handling", None, b"analyser"),
        ("cv", None, b"a" * 300_000),
    )
    gammel = okt(klient)
    status, _, _ = send_asgi(
        klient, i_biter(data), ved_bit=lambda n: klokke.gaa(UTLOPSTID) if n == 2 else None
    )
    assert status == 303
    assert gammel.arbeid.cv == ""
    assert klient.app.state.okter.er_utlopt(gammel.id)


def test_okt_som_utloper_mens_en_for_stor_foresporsel_mottas(klient, klokke):
    biter = i_biter(kropp(("fil", "stor.txt", b"a" * (documents.MOTTAKSGRENSE + 1))))
    status, html, _ = send_asgi(
        klient, biter, ved_bit=lambda n: klokke.gaa(UTLOPSTID) if n == 2 else None
    )
    assert status == 303
    assert html == ""


@pytest.mark.parametrize("lykkes", [True, False])
def test_okt_som_utloper_under_uttrekket_far_ikke_teksten(klient, klokke, monkeypatch, lykkes):
    def tregt_uttrekk(innhold, filnavn):
        klokke.gaa(UTLOPSTID)
        if lykkes:
            return documents.LestFil("Sent uttrekk")
        raise documents.Filfeil("Avvist.")

    monkeypatch.setattr(documents, "les_cv_fil", tregt_uttrekk)
    gammel = okt(klient)
    svar = send(klient, "les-fil", fil=("cv.txt", b"x"))
    assert (svar.status_code, svar.headers["location"]) == (303, "/logg-inn")
    assert 'id="utlopsmelding"' in klient.get(svar.headers["location"]).text
    assert gammel.arbeid.cv == ""


def test_forsiden_setter_csrf_cookien_skjemaet_trenger(klient):
    klient.cookies.delete("csrf")  # innloggingen satte den, så siden må sette den på nytt
    token = csrf(klient)
    assert klient.cookies["csrf"]
    assert send(klient, "behold", token=token).status_code == 303


@pytest.mark.parametrize("token", ["feil-token", " "])
def test_feil_csrf_gir_403_uten_lagring_og_uten_aktivitet(klient, klokke, token):
    sist_aktiv = okt(klient).sist_aktiv
    csrf(klient)
    klokke.gaa(29 * MINUTT)
    svar = send(klient, "analyser", token=token, cv=CV, annonse=ANNONSE)
    assert svar.status_code == 403
    assert "Forespørselen kunne ikke godkjennes." in svar.text
    assert okt(klient).sist_aktiv == sist_aktiv
    assert okt(klient).arbeid.cv == ""


@pytest.mark.parametrize(
    ("innhold", "type_"),
    [
        (b"ikke multipart", f"multipart/form-data; boundary={GRENSE}"),
        (b"x", "multipart/form-data"),
        (kropp(("a", "1", b""), ("b", "2", b"")), f"multipart/form-data; boundary={GRENSE}"),
        (b'{"cv": "x"}', "application/json"),
    ],
    ids=["rot", "uten-grense", "to-filer", "json"],
)
def test_ugyldig_skjema_gir_norsk_side_og_ikke_json(klient, innhold, type_):
    svar = klient.post("/steg-1", content=innhold, headers={"content-type": type_})
    assert svar.status_code == 403
    assert "Forespørselen kunne ikke godkjennes." in svar.text


@pytest.mark.parametrize("cv", [CV, ""], ids=["gyldig", "med-feltfeil"])
def test_gyldig_post_teller_som_aktivitet(klient, klokke, cv):
    token = csrf(klient)
    klokke.gaa(29 * MINUTT)
    assert send(klient, "analyser", token=token, cv=cv, annonse=ANNONSE).status_code != 403
    klokke.gaa(29 * MINUTT)
    assert klient.get("/").status_code == 200


def test_get_teller_ikke_som_aktivitet(klient, klokke):
    klokke.gaa(29 * MINUTT)
    assert klient.get("/").status_code == 200
    klokke.gaa(1 * MINUTT)
    assert klient.get("/").status_code == 303


def test_en_bruker_leser_og_endrer_bare_sitt_eget_arbeidsomrade(klient):
    klient.app.state.kontoer.opprett("b@eksempel.no", "passord-for-b")
    b = TestClient(klient.app, follow_redirects=False)
    logg_inn_som(b, "b@eksempel.no", "passord-for-b")
    til_steg_2(b, cv="B-HEMMELIG", annonse="Vert – Bsen AS")
    for_a = replace(arbeid(b))
    pek_pa_b = {
        "okt": b.cookies["okt"],
        "okt_id": b.cookies["okt"],
        "bruker": "b@eksempel.no",
        "konto_id": str(okt(b).konto.id),
    }
    assert "B-HEMMELIG" not in klient.get("/", params=pek_pa_b).text
    uten_analyse = klient.get("/gap-analyse", params=pek_pa_b)
    assert (uten_analyse.status_code, uten_analyse.headers["location"]) == (303, "/")
    svar = send(klient, "analyser", cv="A-tekst", annonse="A-annonse", **pek_pa_b)
    assert svar.status_code == 303
    assert "B-HEMMELIG" not in klient.get("/", params=pek_pa_b).text
    assert arbeid(b) == for_a
    assert arbeid(klient).cv == "A-tekst"
    egne = {"cv": "A-tekst", "annonse": "A-annonse", "tittel": "A-tittel", "arbeidsgiver": "A-ASA"}
    assert send(klient, "analyser", **egne, **pek_pa_b).headers["location"] == "/gap-analyse"
    side_a = klient.get("/gap-analyse", params=pek_pa_b).text
    assert "A-tittel" not in side_a  # egen tekst gir eksempelets stilling
    assert "b@eksempel.no" not in side_a and "Bsen" not in side_a
    assert arbeid(b) == for_a


# ---------- Koblingen til steg 2 ----------


def stilling(klient: TestClient) -> dict[str, str]:
    """Stillingsfeltene slik skjemaet viser dem etter første kontroll."""
    return {"tittel": arbeid(klient).tittel, "arbeidsgiver": arbeid(klient).arbeidsgiver}


def til_steg_2(klient: TestClient, cv: str = CV, annonse: str = ANNONSE, **felter) -> None:
    """Begge trykkene på «Analyser kravene». Tomme stillingsfelt fylles ut."""
    forste = analyser(klient, cv=cv, annonse=annonse)
    assert (forste.status_code, forste.headers["location"]) == (303, "/")
    funnet = {navn: verdi or f"Utfylt {navn}" for navn, verdi in stilling(klient).items()}
    andre = analyser(klient, cv=cv, annonse=annonse, **{**funnet, **felter})
    assert (andre.status_code, andre.headers["location"]) == (303, "/gap-analyse")


def steg_2(klient: TestClient) -> Element:
    svar = klient.get("/gap-analyse")
    assert svar.status_code == 200
    assert svar.headers["cache-control"] == "no-store"
    return les(svar.text)


def assert_ingen_analyse(klient: TestClient) -> None:
    svar = klient.get("/gap-analyse")
    assert (svar.status_code, svar.headers["location"]) == (303, "/")
    assert not vis(klient).en("nav").finn("a")


def assert_viser_testpar(klient: TestClient, scenario_id: str) -> None:
    fasit = json.loads((TESTPAR / scenario_id / "fasit.json").read_text(encoding="utf-8"))
    side = steg_2(klient)
    for klasse, status in (("kravtittel", "mangler"), ("flistittel", "dekket")):
        vist = [h.tekst for h in side.finn("h3", klasse)]
        assert vist == [k["krav"] for k in fasit["krav"] if k["status"] == status]
    forventet = f"{fasit['stilling']['tittel']} · {fasit['stilling']['arbeidsgiver']}"
    assert forventet in side.en("h1").tekst
    assert EKSEMPELMERKNAD not in side.tekst
    assert {m.tekst for m in side.finn("span", "bevis-merkelapp")} == {"Fra CV-en din"}
    assert arbeid(klient).analysert.scenario == Mockscenario(scenario_id, fixtureversjon=1)


class Fastmodell:
    """Husker kallene. Uten et fast resultat svarer den som mock."""

    def __init__(self, resultat: Modellresultat | None = None) -> None:
        self.resultat = resultat
        self.kall = []

    def analyser(self, grunnlag):
        self.kall.append(grunnlag)
        return self.resultat or MockAdapter().analyser(grunnlag)


def ugyldig_analyse(sitat: str, scenario: Mockscenario | None = None) -> Modellresultat:
    """To krav, der det andre har sitatet som er oppgitt."""
    krav = [
        {"id": "a", "krav": "Førstekravet", "status": "mangler", "kilde": None},
        {"id": "b", "krav": "Andrekravet", "status": "dekket", "kilde": sitat},
    ]
    return Modellresultat({"kompetansekrav": krav, "ansettelsesvilkar": []}, scenario)


@pytest.fixture
def modell(klient) -> Fastmodell:
    klient.app.state.modell = Fastmodell()
    return klient.app.state.modell


def test_forste_kontroll_analyserer_ikke(klient, modell):
    assert analyser(klient).headers["location"] == "/"
    assert modell.kall == []
    assert_ingen_analyse(klient)


def test_bekreftet_grunnlag_gir_steg_2_med_overskriftsfokus_en_gang(klient, modell):
    til_steg_2(klient)
    side = steg_2(klient)
    assert side.en("title").tekst == "Gap-analyse – Supersøker"
    assert [e.tag for e in side.alle() if "autofocus" in e.attributter] == ["h1"]
    assert fokusert(steg_2(klient)) == []  # sideoppdatering
    assert len(modell.kall) == 1
    assert (modell.kall[0].cv, modell.kall[0].annonse) == (CV, ANNONSE)
    # Steg 2 har utlogging og vei tilbake
    assert TESTBRUKER["epost"] in side.en("header").tekst
    assert side.en("nav").en("a").attributter["href"] == "/?via=steg"
    linje = side.en("div", "handlingslinje")
    # Med svarfelt: teksten om lagringen og tilbakelenken til dialogen, som venter på lagringen
    assert linje.en("a").tekst == "← Endre CV eller annonse"
    assert linje.en("a").attributter["href"] == "/gap-analyse?endre"
    assert linje.en("a").en("span").attributter["aria-hidden"] == "true"
    assert "Svarene lagres bare i denne økten og slettes ved utlogging eller utløp." in [
        p.tekst for p in side.finn("p", "hjelpetekst")
    ]
    knapper = {knapp.tekst: knapp for knapp in linje.finn("button")}
    assert "disabled" not in knapper["Lag tekst →"].attributter
    assert knapper["Lag tekst →"].en("span").attributter["aria-hidden"] == "true"
    assert "disabled" not in knapper["Lagre svar"].attributter
    assert "«Jeg har førerkort klasse B»" in side.med_id("svar-1-demo").tekst
    assert_viser_testpar(klient, "01-mangler-sertifikat")


def test_utlogging_fra_steg_2_virker_og_sletter_analysen(klient):
    til_steg_2(klient)
    klient.cookies.delete("csrf")  # siden må selv sette tokenet skjemaet sender
    skjema = steg_2(klient).en("header").en("form")
    token = skjema.en("input").attributter["value"]
    gammel = okt(klient)
    assert klient.post("/logg-ut", data={"csrf": token}).status_code == 303
    assert gammel.arbeid.analysert is None
    assert klient.get("/gap-analyse").headers["location"] == "/logg-inn"


@pytest.mark.parametrize("scenario_id", SCENARIOER)
def test_innlimte_testpar_gir_hvert_sitt_resultat(klient, scenario_id):
    cv, annonse = (
        (TESTPAR / scenario_id / fil).read_text(encoding="utf-8").replace("\n", "\r\n")
        for fil in ("cv.txt", "annonse.txt")
    )
    til_steg_2(klient, cv=cv, annonse=annonse)
    assert_viser_testpar(klient, scenario_id)


def test_eksempelet_gir_testpar_1_uten_merknad(klient):
    send(klient, "eksempel")
    til_steg_2(klient)
    assert_viser_testpar(klient, "01-mangler-sertifikat")


def test_rettet_stilling_star_i_overskriften(klient):
    til_steg_2(klient, tittel="Kontorvikar", arbeidsgiver="Fabelvik Øvingskontor")
    assert "Kontorvikar · Fabelvik Øvingskontor" in steg_2(klient).en("h1").tekst


def test_egen_tekst_gir_merket_eksempel_med_eksempelets_stilling(klient, modell):
    til_steg_2(klient, cv="Min helt egne CV", annonse="Vert – Fabel AS")
    side = steg_2(klient)
    hoved = side.en("main")
    merknad = hoved.en("div", "melding-info")
    assert merknad.en(klasse="melding-tekst").tekst == EKSEMPELMERKNAD
    assert merknad.en("strong").tekst == "Teksten din er ikke analysert."
    assert {m.tekst for m in side.finn("span", "bevis-merkelapp")} == {"Fra eksempel-CV-en"}
    assert hoved.barn.index(merknad) < hoved.barn.index(hoved.en("p", "opptelling"))
    overskrift = side.en("h1").tekst
    assert "Sommervikar i hjemmetjenesten · Testvik kommune" in overskrift
    assert "Fabel AS" not in overskrift
    # Sitatene er kontrollert mot eksempel-CV-en. Modellen fikk brukerens bekreftede grunnlag.
    assert all(k.kilde in CV for k in arbeid(klient).analysert.analyse.dokumentert)
    assert (modell.kall[0].cv, modell.kall[0].arbeidsgiver) == ("Min helt egne CV", "Fabel AS")


@pytest.mark.parametrize(
    "resultat",
    [
        pytest.param(ugyldig_analyse("Dette står ikke i CV-en"), id="oppdiktet-sitat"),
        pytest.param(
            # Merket som eksempel: da gjelder eksempel-CV-en, ikke brukerens
            ugyldig_analyse("Min egen CV", Mockscenario("01-mangler-sertifikat", 1, "Merknad")),
            id="eksempel-med-sitat-fra-brukerens-cv",
        ),
        pytest.param(Modellresultat({"kompetansekrav": "rot"}), id="feil-struktur"),
    ],
)
def test_ugyldig_analyse_vises_over_handlingslinjen_uten_delresultat(klient, resultat):
    klient.app.state.modell = modell = Fastmodell(resultat)
    analyser(klient, cv="Min egen CV", annonse="Vert – Fabel AS")
    felter = {"cv": "Min egen CV", "annonse": "Vert – Fabel AS", **stilling(klient)}
    svar = analyser(klient, **felter)
    for forsok in (1, 2):
        assert svar.status_code == 502
        side = les(svar.text)
        boks = side.en("div", "modellfeil").en("div", "melding-feil")
        assert boks.en(klasse="melding-tekst").tekst == ANALYSEFEIL
        assert boks.attributter["role"] == "alert"
        assert fokusert(side) == [boks.tekst]
        assert side.en("title").tekst == "Feil: CV og annonse – Supersøker"
        assert {navn: feltverdi(side, navn) for navn in felter} == felter
        assert "Førstekravet" not in svar.text and "Andrekravet" not in svar.text
        assert "Prøv igjen" in knapper(side)
        assert len(modell.kall) == forsok
        if forsok == 1:
            token = next(
                felt.attributter["value"]
                for felt in side.finn("input")
                if felt.attributter.get("name") == "forsok_id"
            )
            svar = send(klient, "prov-igjen", forsok_id=token, **felter)
    assert_ingen_analyse(klient)


def test_api_modus_uten_tildeling_sperrer_og_bruker_aldri_mock(klokke, monkeypatch):
    monkeypatch.setattr(MockAdapter, "analyser", lambda *a: pytest.fail("Brukte mock"))
    app = create_app(Settings(mode="api", openai_api_key="test", _env_file=None), klokke)
    app.state.kontoer.opprett(TESTBRUKER["epost"], TESTBRUKER["passord"])
    klient = TestClient(app, follow_redirects=False)
    logg_inn_som_testbruker(klient)
    analyser(klient)
    felt = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    assert "Send og analyser" in analyser(klient, **stilling(klient)).text
    svar = send(klient, "send-og-analyser", **felt)
    assert svar.status_code == 503
    boks = les(svar.text).en("div", "modellfeil")
    assert boks.en(klasse="melding-tekst").tekst == application.API_DEAKTIVERT
    assert "Prøv igjen" not in svar.text
    assert application.MODELL_IKKE_SATT_OPP == (
        "Språkmodellen er ikke satt opp riktig. Den som kjører appen, må rette API-nøkkelen "
        "eller konfigurasjonen. Inndataene dine er beholdt."
    )
    assert arbeid(klient).cv == CV
    assert_ingen_analyse(klient)
    assert "Prøv igjen" not in knapper(les(svar.text))
    assert okt(klient).operasjoner["analyse"].forsok_id is None


def test_uendret_grunnlag_i_laast_steg_1_gir_409_uten_nytt_kall(klient, modell):
    til_steg_2(klient)
    steg_2(klient)
    side = vis(klient)
    assert side.en("nav").en("a").attributter["href"] == "/gap-analyse?via=steg"
    assert fokusert(steg_2(klient)) == []  # direkte adresse uten stegbytte
    # Nettleseren sender linjeskift som CRLF, og stillingsfeltene kan få mellomrom rundt
    svar = analyser(
        klient,
        cv=CV.replace("\n", "\r\n"),
        annonse=ANNONSE.replace("\n", "\r\n"),
        **{navn: f" {verdi} " for navn, verdi in stilling(klient).items()},
    )
    assert svar.status_code == 409
    assert BESKYTTET in svar.text
    assert len(modell.kall) == 1


@pytest.mark.parametrize(
    ("handling", "fil", "felter"),
    [
        pytest.param("behold", None, {}, id="behold"),
        pytest.param("eksempel", None, {}, id="eksempel-lik-grunnlaget"),
        pytest.param("bruk-eksempel", None, {}, id="bruk-eksempel-lik-grunnlaget"),
        pytest.param("bruk-eksempel", None, {"cv": "Annen CV"}, id="eksempelet-erstatter"),
        pytest.param("les-fil", ("cv.txt", CV.encode()), {}, id="samme-cv-fra-fil"),
        pytest.param("les-fil", ("ny.txt", b"En annen CV"), {}, id="ny-cv-fra-fil"),
        pytest.param("les-fil", ("cv.docx", b"PK\x00"), {}, id="avvist-fil"),
        pytest.param("les-fil", None, {}, id="ingen-fil"),
        pytest.param("analyser", None, {"cv": ""}, id="med-feltfeil"),
        pytest.param("analyser", None, {"cv": CV + " endret"}, id="endret-cv"),
    ],
)
def test_laast_grunnlag_avviser_alle_handlinger_og_beholder_analysen(
    klient, modell, handling, fil, felter
):
    til_steg_2(klient)
    analysen = arbeid(klient).analysert
    sendt = {"cv": CV, "annonse": ANNONSE, **stilling(klient), **felter}
    svar = send(klient, handling, fil=fil, **sendt)
    assert svar.status_code == 409
    assert BESKYTTET in svar.text
    assert arbeid(klient).analysert is analysen
    assert arbeid(klient).cv == CV
    assert len(modell.kall) == 1


@pytest.mark.parametrize("felt", ["cv", "annonse", "tittel", "arbeidsgiver"])
def test_endret_grunnlag_etter_forkasting_gir_ny_analyse(klient, modell, felt):
    til_steg_2(klient)
    felter = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    felter[felt] += " endret"
    assert send(klient, "behold", **felter).status_code == 409  # låst til forkastingen
    assert forkast(klient).status_code == 303
    assert arbeid(klient).analysert is None
    assert_ingen_analyse(klient)
    assert len(modell.kall) == 1

    svar = send(klient, "analyser", **felter)
    if felt == "annonse":  # endret annonse gir ny stillingskontroll først
        assert svar.headers["location"] == "/"
        assert fokusert(vis(klient)) == ["tittel"]
        assert len(modell.kall) == 1
        svar = analyser(klient, cv=CV, annonse=felter["annonse"], **stilling(klient))
    assert svar.headers["location"] == "/gap-analyse"
    assert len(modell.kall) == 2
    assert getattr(modell.kall[1], felt) == getattr(arbeid(klient), felt)


# ---------- Endre CV eller annonse (story 3.5, FR-21) ----------

LAASEMELDING = (
    "CV-en og annonsen er analysert. Trykk «Endre CV eller annonse» hvis du vil endre dem."
)
FORKLARING = "Svarene, gap-analysen og teksten, også det du har redigert, forkastes."
UENDRET = "Endre CV-en eller annonsen før du analyserer på nytt."
UTDATERT_MELDING = "En nyere handling er allerede lagret."


def assert_dialogen_endre(side: Element, klient: TestClient) -> None:
    """Dialogen står åpen i siden, har fokus på «Avbryt» og forkaster i sitt eget skjema."""
    dialog = side.med_id("endre")
    assert {"open", "data-modal", "aria-labelledby", "aria-describedby"} <= set(dialog.attributter)
    assert dialog.attributter["data-fokus-etter"] == "endre-grunnlag"
    assert dialog.med_id("endre-tittel").tekst == "Endre CV eller annonse"
    assert dialog.med_id("endre-forklaring").tekst == FORKLARING
    assert fokusert(side) == ["Avbryt"]
    avbryt = dialog.en("button", "knapp-sekundar")
    assert avbryt.forelder.attributter["method"] == "dialog"  # sender ingenting
    (skjema,) = [f for f in dialog.finn("form") if f.attributter["method"] == "post"]
    assert skjema.attributter["action"] == "/steg-1"
    lagring = arbeid(klient).svarlagring
    assert {
        felt.attributter["name"]: felt.attributter["value"] for felt in skjema.finn("input")
    } == {
        "csrf": okt(klient).csrf,
        "bekreft_visning": lagring.visning,
        "bekreft_sekvens": str(lagring.sist_lagret),
    }
    (forkast_knapp,) = skjema.finn("button")
    assert forkast_knapp.tekst == "Forkast og endre"
    assert forkast_knapp.attributter["name"] == "handling"
    assert forkast_knapp.attributter["value"] == "forkast-og-endre"
    assert "form" not in forkast_knapp.attributter  # aldri skjemaets standardknapp (Enter)


def test_analysert_steg_1_er_laast_uten_svar_og_tekst(klient, modell):
    til_steg_2(klient)
    assert arbeid(klient).svar == {} and arbeid(klient).tekst is None
    side = vis(klient)
    for felt in ("cv", "annonse", "tittel", "arbeidsgiver"):
        assert "readonly" in side.med_id(felt).attributter
        assert "disabled" not in side.med_id(felt).attributter
    assert LAASEMELDING in side.tekst
    assert side.finn("dialog") == []
    forste = side.med_id("steg-1").finn("button")[0]
    assert {"disabled", "hidden"} <= set(forste.attributter)  # Enter i feltene sender ikke
    assert "Les inn filen" not in [knapp.tekst for knapp in side.finn("button")]
    linje = side.en("div", "handlingslinje")
    assert [(a.tekst, a.attributter["href"]) for a in linje.finn("a")] == [
        ("Endre CV eller annonse", "/?endre"),
        ("Til gap-analysen →", "/gap-analyse"),
    ]
    assert linje.finn("a")[0].attributter["id"] == "endre-grunnlag"
    assert linje.finn("button") == []
    assert len(modell.kall) == 1


def test_uten_analyse_er_steg_1_ulast_og_endre_viser_ingen_dialog(klient):
    side = les(klient.get("/?endre").text)
    assert side.finn("dialog") == []
    assert LAASEMELDING not in side.tekst
    assert "readonly" not in side.med_id("cv").attributter


def test_endre_i_steg_1_viser_dialogen_uten_a_endre_noe(klient, klokke, modell):
    til_steg_2(klient)
    for_ = (arbeid(klient).analysert, okt(klient).revisjon, okt(klient).sist_aktiv)
    klokke.gaa(MINUTT)
    svar = klient.get("/?endre")
    assert svar.status_code == 200
    assert svar.headers["cache-control"] == "no-store"
    side = les(svar.text)
    assert_dialogen_endre(side, klient)
    assert "/static/dialog.js" in svar.text
    assert (arbeid(klient).analysert, okt(klient).revisjon, okt(klient).sist_aktiv) == for_
    assert len(modell.kall) == 1
    # En vanlig visning, uten `?endre`, viser ikke dialogen
    assert vis(klient).finn("dialog") == []


def test_endre_i_steg_2_viser_dialogen_uten_a_endre_noe(klient, klokke, modell):
    til_steg_2(klient)
    steg_2(klient)
    lenke = steg_2(klient).med_id("endre-grunnlag")
    assert (lenke.tekst, lenke.attributter["href"]) == (
        "← Endre CV eller annonse",
        "/gap-analyse?endre",
    )
    assert "data-vent-pa-svar" in lenke.attributter  # venter på ventende svarlagring
    assert steg_2(klient).finn("dialog") == []
    for_ = (arbeid(klient).analysert, okt(klient).revisjon, okt(klient).sist_aktiv)
    klokke.gaa(MINUTT)
    svar = klient.get("/gap-analyse?endre")
    assert svar.status_code == 200
    assert_dialogen_endre(les(svar.text), klient)
    assert "/static/dialog.js" in svar.text
    assert (arbeid(klient).analysert, okt(klient).revisjon, okt(klient).sist_aktiv) == for_
    assert len(modell.kall) == 1


def test_forkast_og_endre_laaser_opp_steg_1_og_beholder_cv_og_annonse(klient, modell):
    til_steg_2(klient)
    svar = forkast(klient)
    assert (svar.status_code, svar.headers["location"]) == (303, "/")
    assert arbeid(klient).analysert is None
    side = vis(klient)
    assert fokusert(side) == ["cv"]
    for felt in ("cv", "annonse", "tittel", "arbeidsgiver"):
        assert "readonly" not in side.med_id(felt).attributter
    assert feltverdi(side, "cv").strip() == CV.strip()
    assert feltverdi(side, "annonse").strip() == ANNONSE.strip()
    assert side.finn("dialog") == []
    assert LAASEMELDING not in side.tekst
    assert_ingen_analyse(klient)
    assert len(modell.kall) == 1


def test_forkast_og_endre_tar_svar_og_valg_i_samme_operasjon(klient):
    til_steg_2(klient)
    arbeid(klient).svar["a"] = "Et svar"
    arbeid(klient).tekstvalg = "forslag_til_formuleringer"
    assert forkast(klient).status_code == 303
    assert arbeid(klient).svar == {}
    assert arbeid(klient).tekstvalg == application.STANDARDVALG


@pytest.mark.parametrize(
    "avvik",
    [
        pytest.param({"bekreft_visning": "gammel-visning"}, id="annen-visning"),
        pytest.param({"bekreft_sekvens": "7"}, id="annen-sekvens"),
        pytest.param({"bekreft_sekvens": ""}, id="uten-sekvens"),
        pytest.param({"bekreft_visning": ""}, id="uten-visning"),
    ],
)
def test_utdatert_bekreftelse_forkaster_ingenting(klient, avvik):
    til_steg_2(klient)
    analysen = arbeid(klient).analysert
    svar = forkast(klient, **avvik)
    assert svar.status_code == 409
    assert UTDATERT_MELDING in svar.text
    assert arbeid(klient).analysert is analysen
    assert arbeid(klient).forkastet_grunnlag is None
    assert "readonly" in les(svar.text).med_id("cv").attributter


def test_forkasting_uten_analyse_gir_409_og_husker_ingenting(klient):
    assert forkast(klient).status_code == 409
    assert arbeid(klient).forkastet_grunnlag is None
    assert analyser(klient).status_code == 303  # den første kontrollen virker som før


def test_forkasting_krever_gyldig_csrf(klient):
    til_steg_2(klient)
    assert forkast(klient, csrf="feil").status_code == 403
    assert arbeid(klient).analysert is not None


def test_uendret_ny_analyse_etter_forkasting_gir_meldingen_og_ingen_kall(klient, modell):
    til_steg_2(klient)
    assert forkast(klient).status_code == 303
    for _ in range(2):
        svar = send(klient, "analyser", cv=CV, annonse=ANNONSE, **stilling(klient))
        assert svar.status_code == 422
        side = les(svar.text)
        (melding,) = [m for m in side.finn(klasse="melding-feil") if m.forelder.tag != "template"]
        assert melding.tekst.endswith(UENDRET)
        assert arbeid(klient).analysert is None
        assert len(modell.kall) == 1
    assert "readonly" not in side.med_id("cv").attributter


def test_stilling_endret_etter_forkasting_gir_kall(klient, modell):
    til_steg_2(klient)
    assert forkast(klient).status_code == 303
    nye = {**stilling(klient), "tittel": "Kontorvikar"}
    svar = send(klient, "analyser", cv=CV, annonse=ANNONSE, **nye)
    assert svar.headers["location"] == "/gap-analyse"
    assert len(modell.kall) == 2


def test_feilet_ny_analyse_etter_forkasting_beholder_cv_og_annonse(klient, modell, monkeypatch):
    til_steg_2(klient)
    assert forkast(klient).status_code == 303

    def feiler(grunnlag):
        raise application.UgyldigModellresultat("intern feil")

    monkeypatch.setattr(modell, "analyser", feiler)
    felter = {"cv": CV + " endret", "annonse": ANNONSE, **stilling(klient)}
    svar = send(klient, "analyser", **felter)
    assert svar.status_code == 502
    assert "Inndataene dine er beholdt" in svar.text
    assert arbeid(klient).analysert is None
    assert arbeid(klient).svar == {} and arbeid(klient).tekst is None
    assert arbeid(klient).cv.endswith(" endret")
    assert arbeid(klient).annonse.strip() == ANNONSE.strip()
    side = vis(klient)
    assert "readonly" not in side.med_id("cv").attributter  # fortsatt ulåst
    assert_ingen_analyse(klient)


def test_direkte_steg_2_uten_analyse_gar_til_steg_1(klient):
    assert_ingen_analyse(klient)


@pytest.mark.parametrize("utlopt", [False, True])
def test_steg_2_krever_aktiv_okt(klient, klokke, utlopt):
    til_steg_2(klient)
    if utlopt:
        klokke.gaa(UTLOPSTID)
    else:
        klient.cookies.clear()
    svar = klient.get("/gap-analyse")
    assert (svar.status_code, svar.headers["location"]) == (303, "/logg-inn")
    assert "Sommervikar" not in svar.text
    side = klient.get(svar.headers["location"])
    assert ('id="utlopsmelding"' in side.text) is utlopt
    assert ("30 minutter uten aktivitet" in side.text) == utlopt


def test_visning_av_steg_2_teller_ikke_som_aktivitet_og_kaller_ikke_modellen(
    klient, klokke, modell
):
    til_steg_2(klient)
    klokke.gaa(29 * MINUTT)
    steg_2(klient)
    steg_2(klient)
    assert len(modell.kall) == 1
    klokke.gaa(1 * MINUTT)
    svar = klient.get("/gap-analyse")
    assert svar.headers["location"] == "/logg-inn"
    assert klient.app.state.okter.er_utlopt(klient.cookies["okt"])
    assert 'id="utlopsmelding"' in klient.get(svar.headers["location"]).text


def _samtidig_klient(klient):
    return TestClient(klient.app, cookies=dict(klient.cookies), follow_redirects=False)


def test_gammel_post_som_leses_sist_overskriver_ikke_nyere_skjema(klient):
    token = csrf(klient)
    mottatt, slipp = Event(), Event()
    data = kropp(
        ("csrf", None, token.encode()),
        ("handling", None, b"behold"),
        ("cv", None, b"Eldre CV"),
    )

    def vent(_bit):
        mottatt.set()
        assert slipp.wait(TIMEOUT)

    gammel = _samtidig_klient(klient)

    def send_gammel():
        return send_asgi(gammel, [data[:10], data[10:]], ved_bit=vent)

    traad, svar = i_tradd(send_gammel)
    try:
        assert mottatt.wait(TIMEOUT)
        assert send(klient, "behold", token=token, cv="Nyere CV").status_code == 303
    finally:
        slipp.set()
        traad.join(TIMEOUT)
        gammel.close()
    assert not traad.is_alive()
    assert svar[0][0] == 409
    assert arbeid(klient).cv == "Nyere CV"


def test_sen_filinnlesing_bevarer_nyere_cv_og_analyse(klient, monkeypatch):
    token = csrf(klient)
    uttrekk = StyrtModelloppgave(documents.LestFil("Eldre CV"))

    def lesing(*_):
        return uttrekk()

    monkeypatch.setattr(documents, "les_cv_fil", lesing)
    gammel = _samtidig_klient(klient)

    def last_opp():
        return send(gammel, "les-fil", token=token, fil=("cv.txt", b"eldre"))

    traad, svar = i_tradd(last_opp)
    try:
        uttrekk.vent_til_startet()
        til_steg_2(klient)
        analyse = arbeid(klient).analysert
        assert analyse is not None
    finally:
        uttrekk.slipp()
        traad.join(TIMEOUT)
        gammel.close()
    assert not traad.is_alive()
    assert svar[0].status_code == 409
    assert arbeid(klient).cv.strip() == CV.strip()
    assert arbeid(klient).analysert is analyse


def test_sen_filinnlesing_etter_publisert_analyse_gir_409_og_beholder_cv(klient, monkeypatch):
    """Den nyeste steg 1-posten består postnummerkontrollen, så det er låsen etter filinnlesingen
    som avviser den.
    """
    styring, felt = _styr_modellen(klient, monkeypatch)
    token = csrf(klient)
    uttrekk = StyrtModelloppgave(documents.LestFil("Eldre CV"))
    monkeypatch.setattr(documents, "les_cv_fil", lambda *_: uttrekk())
    lesende = _samtidig_klient(klient)

    def send_analyse():
        return send(klient, "analyser", token=token, cv=CV, annonse=ANNONSE, **felt)

    def last_opp():
        return send(
            lesende,
            "les-fil",
            token=token,
            fil=("cv.txt", b"eldre"),
            cv=CV,
            annonse=ANNONSE,
            **felt,
        )

    with klient:
        analysetraad, analysesvar = i_tradd(send_analyse)
        try:
            styring.vent_til_startet()
            lesetraad, lesesvar = i_tradd(last_opp)
            try:
                uttrekk.vent_til_startet()
            finally:
                styring.slipp()
                analysetraad.join(TIMEOUT)
            assert not analysetraad.is_alive()
            analyse = arbeid(klient).analysert
            assert analyse is not None  # analysen er publisert før innlesingen er ferdig
        finally:
            uttrekk.slipp()
            lesetraad.join(TIMEOUT)
            lesende.close()
    assert not lesetraad.is_alive()
    assert analysesvar[0].headers["location"] == "/gap-analyse"
    assert lesesvar[0].status_code == 409
    assert BESKYTTET in lesesvar[0].text
    assert arbeid(klient).cv.strip() == CV.strip()
    assert arbeid(klient).analysert is analyse


def _styr_modellen(klient, monkeypatch):
    modell = MockAdapter()
    styring = StyrtModelloppgave()

    def kjor(grunnlag):
        styring()
        return modell.analyser(grunnlag)

    assert analyser(klient).status_code == 303
    monkeypatch.setattr(klient.app.state.modell, "analyser", kjor)
    return styring, stilling(klient)


def test_to_samtidige_analyser_deler_modellkallet(klient, monkeypatch):
    styring, stilling = _styr_modellen(klient, monkeypatch)
    token = csrf(klient)
    venter = Event()
    operasjoner = klient.app.state.operasjoner
    reserver = operasjoner._reserver

    def reserver_eller_del(*args):
        operasjon, ny = reserver(*args)
        if not ny and operasjon.status == "pagar":
            venter.set()
        return operasjon, ny

    monkeypatch.setattr(operasjoner, "_reserver", reserver_eller_del)

    def send_analyse():
        return send(klient, "analyser", token=token, cv=CV, annonse=ANNONSE, **stilling)

    with klient:
        forste, a = i_tradd(send_analyse)
        andre = None
        try:
            styring.vent_til_startet()
            andre, b = i_tradd(send_analyse)
            assert venter.wait(TIMEOUT)
            assert klient.get("/").status_code == 200
        finally:
            styring.slipp()
            forste.join(TIMEOUT)
            if andre is not None:
                andre.join(TIMEOUT)
    assert styring.antall_kall == 1
    assert a[0].headers["location"] == b[0].headers["location"] == "/gap-analyse"


@pytest.mark.parametrize("avbrudd", ["nytt_grunnlag", "utlopt", "logget_ut", "tidsfrist"])
def test_sent_modellsvar_kan_ikke_publiseres(klient, klokke, monkeypatch, avbrudd):
    styring, stilling = _styr_modellen(klient, monkeypatch)
    token = csrf(klient)
    gammel = okt(klient)

    def send_analyse():
        return send(klient, "analyser", token=token, cv=CV, annonse=ANNONSE, **stilling)

    with klient:
        traad, svar = i_tradd(send_analyse)
        try:
            styring.vent_til_startet()
            if avbrudd == "nytt_grunnlag":
                assert send(klient, "behold", token=token, cv="Ny CV").status_code == 303
            elif avbrudd == "logget_ut":
                assert klient.post("/logg-ut", data={"csrf": token}).status_code == 303
            elif avbrudd == "tidsfrist":
                klokke.gaa(TIDSAVBRUDD)
            else:
                klokke.gaa(UTLOPSTID)
                assert klient.app.state.okter.rydd() == 1
        finally:
            styring.slipp()
            traad.join(TIMEOUT)
    assert not traad.is_alive()
    assert gammel.arbeid.analysert is None
    if avbrudd == "nytt_grunnlag":
        assert svar[0].status_code == 409
        assert gammel.arbeid.cv == "Ny CV"
    elif avbrudd == "tidsfrist":
        assert svar[0].status_code == 503
        assert "Analysen tok for lang tid." in svar[0].text
        assert "Prøv igjen" in knapper(les(svar[0].text))
    else:
        assert svar[0].headers["location"] == "/logg-inn"


def test_adapterfeil_gir_trygg_melding_og_eksplisitt_retry(klient, monkeypatch, caplog):
    modell = MockAdapter()
    kall = []

    def analyser_med_feil(grunnlag):
        kall.append(grunnlag)
        if len(kall) == 1:
            raise application.UgyldigModellresultat("privat-tekst-i-adapterfeilen")
        return modell.analyser(grunnlag)

    monkeypatch.setattr(klient.app.state.modell, "analyser", analyser_med_feil)
    assert analyser(klient).status_code == 303
    felter = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    feil = send(klient, "analyser", **felter)
    assert feil.status_code == 502
    assert feil.headers["cache-control"] == "no-store"
    assert "Inndataene dine er beholdt" in feil.text
    assert "privat-tekst-i-adapterfeilen" not in feil.text + caplog.text
    assert arbeid(klient).cv.strip() == CV.strip()
    assert send(klient, "analyser", **felter).status_code == 502
    assert len(kall) == 1
    forsok_id = next(
        felt.attributter["value"]
        for felt in les(feil.text).finn("input")
        if felt.attributter.get("name") == "forsok_id"
    )
    assert send(klient, "prov-igjen", forsok_id=forsok_id, **felter).status_code == 303
    assert forkast(klient).status_code == 303
    assert send(klient, "behold", cv="Ny CV", annonse=ANNONSE).status_code == 303
    revisjon = okt(klient).revisjon
    assert send(klient, "prov-igjen", forsok_id=forsok_id, **felter).status_code == 409
    assert len(kall) == 2
    assert arbeid(klient).cv == "Ny CV"
    assert okt(klient).revisjon == revisjon


def test_for_stort_tekstskjema_faar_melding_om_skjemaet(klient):
    svar = analyser(klient, cv="x" * (documents.MOTTAKSGRENSE + 1))
    assert svar.status_code == 413
    assert "Skjemaet er for stort." in svar.text
    assert "Filen er større" not in svar.text


def test_hengende_analyse_svarer_ved_fristen_og_krever_eksplisitt_retry(klient, monkeypatch):
    assert analyser(klient).status_code == 303
    felter = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    token = csrf(klient)
    modell = MockAdapter()
    treg = StyrtModelloppgave()
    kall = []
    ferdig = Event()
    operasjoner = klient.app.state.operasjoner
    utfor = operasjoner._utfor

    def analyser_tregt(grunnlag):
        kall.append(grunnlag)
        if len(kall) == 1:
            treg()
        return modell.analyser(grunnlag)

    def observer_avslutning(*args):
        try:
            return utfor(*args)
        finally:
            ferdig.set()

    monkeypatch.setattr(klient.app.state.modell, "analyser", analyser_tregt)
    monkeypatch.setattr(operasjoner, "_utfor", observer_avslutning)
    monkeypatch.setattr(operasjoner, "_tidsavbrudd", 0.5)

    def be_om_analyse():
        return send(klient, "analyser", token=token, **felter)

    with klient:
        traad, svar = i_tradd(be_om_analyse)
        try:
            treg.vent_til_startet()
            traad.join(TIMEOUT)
            assert not traad.is_alive()
            assert not ferdig.is_set()
            assert svar[0].status_code == 503
            assert svar[0].headers["cache-control"] == "no-store"
            assert "Analysen tok for lang tid." in svar[0].text
            assert "Prøv igjen" in knapper(les(svar[0].text))
            assert arbeid(klient).analysert is None

            repetert = be_om_analyse()
            assert repetert.status_code == 503
            assert len(kall) == 1
            forsok_id = okt(klient).operasjoner["analyse"].forsok_id
            treg.slipp()
            assert ferdig.wait(TIMEOUT)
            assert okt(klient).operasjoner["analyse"].forsok_id == forsok_id
            assert arbeid(klient).analysert is None
            nytt = send(klient, "prov-igjen", token=token, forsok_id=forsok_id, **felter)
            assert nytt.headers["location"] == "/gap-analyse"
            assert len(kall) == 2
            assert (
                send(klient, "prov-igjen", token=token, forsok_id=forsok_id, **felter).status_code
                == 409
            )
        finally:
            treg.slipp()
            traad.join(TIMEOUT)


def test_adapterens_konfigurasjonsfeil_gir_ikke_retry_eller_hemmelighet(
    klient, monkeypatch, caplog
):
    kall = []

    def feil(grunnlag):
        kall.append(grunnlag)
        raise Modellkonfigurasjonsfeil("privat-konfigurasjonsmarkor")

    monkeypatch.setattr(klient.app.state.modell, "analyser", feil)
    assert analyser(klient).status_code == 303
    felter = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    for _ in range(2):
        svar = analyser(klient, **felter)
        assert svar.status_code == 502
        assert svar.headers["cache-control"] == "no-store"
        side = les(svar.text)
        assert application.MODELL_IKKE_SATT_OPP in side.tekst
        assert "Prøv igjen" not in knapper(side)
        assert "privat-konfigurasjonsmarkor" not in svar.text + caplog.text
    assert okt(klient).operasjoner["analyse"].forsok_id is None
    assert len(kall) == 1


def test_hjelpetekstene_i_steg_2_stemmer_med_at_svarene_brukes(klient):
    til_steg_2(klient)
    side = steg_2(klient)
    assert "foreløpig" not in side.tekst
    assert "tekstfunksjonen er tilgjengelig" not in side.tekst
    assert "slettes ved utlogging eller utløp." in side.tekst
    assert side.med_id("svar-1-hjelp").tekst == (
        "Valgfritt. Skriv bare det som stemmer. Svaret brukes bare i denne søknaden."
    )
    assert "Mock bruker bare disse demosvarene i teksten:" in side.med_id("svar-1-demo").tekst
