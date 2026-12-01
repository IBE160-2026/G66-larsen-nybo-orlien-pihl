"""Tester av filinnlesingen og gjenkjenningen av stillingsfelt (FR-4 til FR-9, T-1 og T-9)."""

import io
import json
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app import documents
from app.documents import FILGRENSE, TEKSTGRENSE, Filfeil, Stilling, finn_stilling, les_cv_fil

TESTPAR = Path(__file__).parent / "fixtures" / "job-applications"
TESTGRUNNLAG = Path(__file__).parent / "testgrunnlag"
PDF_MAPPE = TESTGRUNNLAG / "pdf"
T9 = TESTGRUNNLAG / "scenarioer" / "t9-uten-krav"
NORSK = "Blåbærsyltetøy og rømmegrøt: ÆØÅ æøå"


def pdf_bytes(skriver: PdfWriter) -> bytes:
    strom = io.BytesIO()
    skriver.write(strom)
    return strom.getvalue()


def tom_pdf(sider: int = 1) -> bytes:
    skriver = PdfWriter()
    for _ in range(sider):
        skriver.add_blank_page(200, 200)
    return pdf_bytes(skriver)


def kryptert_pdf(passord: str) -> bytes:
    skriver = PdfWriter(clone_from=PDF_MAPPE / "01-mangler-sertifikat.pdf")
    skriver.encrypt(passord, owner_password="eier")
    return pdf_bytes(skriver)


def pdf_med_stor_strom() -> bytes:
    """En liten fil der sideinnholdet pakkes ut til mer enn pypdf tillater."""
    skriver = PdfWriter()
    side = skriver.add_blank_page(200, 200)
    # Uten en skrift leter pypdf aldri etter tekst, og innholdet pakkes ikke ut
    skrift = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    side[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): skriver._add_object(skrift)})}
    )
    innhold = DecodedStreamObject()
    innhold.set_data(b"BT /F1 10 Tf (a) Tj ET" + b" " * 80_000_000)
    side[NameObject("/Contents")] = skriver._add_object(innhold.flate_encode())
    return pdf_bytes(skriver)


def feilmelding(innhold: bytes, filnavn: str) -> str:
    with pytest.raises(Filfeil) as feil:
        les_cv_fil(innhold, filnavn)
    return f"{feil.value.tittel} {feil.value.tekst}".strip()


def uleselig(filnavn: str) -> str:
    return (
        f"Vi kunne ikke lese filen {filnavn}. "
        "Prøv en TXT-fil eller tekstbasert PDF, eller lim inn teksten."
    )


def feil_format(filnavn: str) -> str:
    return f"«{filnavn}» kan ikke leses – Velg en TXT- eller PDF-fil, eller lim inn teksten."


def skannet(filnavn: str) -> str:
    return (
        f"«{filnavn}» ser ut til å være skannet som bilde, så vi finner ingen tekst. "
        "Lim inn CV-teksten i stedet."
    )


# ---------- Filer som kan leses ----------


@pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"], ids=["uten-bom", "med-bom"])
@pytest.mark.parametrize("filnavn", ["cv.txt", "cv.pdf", "cv.docx", "cv"])
def test_txt_leses_etter_innholdet_med_norske_tegn_og_lf(bom, filnavn):
    lest = les_cv_fil(bom + f"{NORSK}\r\nlinje to\r".encode(), filnavn)
    assert lest.tekst == f"{NORSK}\nlinje to\n"
    assert lest.pdf_navn == ""


@pytest.mark.parametrize("filnavn", ["cv.pdf", "cv.txt", "cv"])
def test_pdf_leses_etter_innholdet_og_husker_navnet(filnavn):
    lest = les_cv_fil((PDF_MAPPE / "01-mangler-sertifikat.pdf").read_bytes(), filnavn)
    fasit = (TESTPAR / "01-mangler-sertifikat" / "cv.txt").read_text(encoding="utf-8")
    assert lest.tekst.split() == fasit.split()
    assert lest.pdf_navn == filnavn


def test_pdf_etter_en_bom_leses_ikke_som_tekst():
    """Uten ikke-ASCII-tegn i fila ville PDF-kildekoden ellers blitt godtatt som TXT."""
    # Testsiden har ingen tekst, så en PDF gir meldingen om skanning
    innhold = b"\xef\xbb\xbf" + tom_pdf().replace(b"%\xe2\xe3\xcf\xd3\n", b"")
    assert innhold[3:].isascii()
    assert feilmelding(innhold, "cv.pdf") == skannet("cv.pdf")


def test_tekst_pa_grensen_godtas_og_ett_tegn_over_avvises():
    # Et linjeskift fra Windows teller som ett tegn
    paa_grensen = "a" * (TEKSTGRENSE - 2) + "\r\nb"
    assert len(les_cv_fil(paa_grensen.encode(), "cv.txt").tekst) == TEKSTGRENSE
    assert feilmelding((paa_grensen + "c").encode(), "cv.txt") == (
        "CV-teksten er over 10 000 tegn. Kort den ned."
    )


def test_filgrensen_er_2_000_000_byte():
    stor = "«cv.txt» er større enn 2 MB. Velg en mindre fil, eller lim inn teksten."
    # På grensen slipper fila gjennom størrelseskontrollen og stoppes av tegngrensen
    assert "10 000 tegn" in feilmelding(b"a" * FILGRENSE, "cv.txt")
    assert feilmelding(b"a" * (FILGRENSE + 1), "cv.txt") == stor


def test_for_stor_uten_filnavn():
    feil = documents.for_stor(None)
    assert f"{feil.tittel} {feil.tekst}" == (
        "Filen er større enn 2 MB. Velg en mindre fil, eller lim inn teksten."
    )


# ---------- Filer som avvises ----------


@pytest.mark.parametrize(
    ("innhold", "filnavn"),
    [
        (b"PK\x03\x04\x14\x00\x06\x00\x08\x00\x00\x00!\x00", "cv.docx"),
        (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "bilde.pdf"),
        (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1\x00\x00", "gammel.doc"),
        (b"{\\rtf1\\ansi Ida Testesen}", "cv.rtf"),
        ("blåbær".encode("latin-1"), "cv.csv"),
    ],
)
def test_binaerfil_og_annet_format_gir_feil_filformat(innhold, filnavn):
    assert feilmelding(innhold, filnavn) == feil_format(filnavn)


@pytest.mark.parametrize(
    ("innhold", "filnavn"),
    [
        pytest.param(b"", "tom.pdf", id="tom-fil"),
        pytest.param(b"  \r\n\t\n", "blank.txt", id="bare-blanktegn"),
        pytest.param("blåbær".encode("latin-1"), "latin1.TXT", id="ikke-utf-8"),
        pytest.param("blåbær".encode("utf-16"), "utf16.txt", id="utf-16"),
        pytest.param(b"%PDF-1.7\ndette er ikke en PDF", "korrupt.pdf", id="korrupt"),
        pytest.param(
            (PDF_MAPPE / "01-mangler-sertifikat.pdf").read_bytes()[:300],
            "avkuttet.pdf",
            id="avkuttet",
        ),
        pytest.param(kryptert_pdf("hemmelig"), "passord.pdf", id="passord"),
        pytest.param(kryptert_pdf(""), "kryptert.pdf", id="kryptert-uten-passord"),
        pytest.param(tom_pdf(documents.PDF_MAKS_SIDER + 1), "lang.pdf", id="for-mange-sider"),
        pytest.param(pdf_med_stor_strom(), "bombe.pdf", id="over-pypdfs-grense"),
    ],
)
def test_uleselig_fil_gir_en_melding_uten_feildump(innhold, filnavn):
    with pytest.raises(Filfeil) as feil:
        les_cv_fil(innhold, filnavn)
    assert f"{feil.value.tittel} {feil.value.tekst}" == uleselig(filnavn)
    assert feil.value.__suppress_context__ or feil.value.__context__ is None


def test_pdf_uten_tekst_regnes_som_skannet():
    # Grensen for sidetallet går mellom 20 og 21 sider
    assert feilmelding(tom_pdf(documents.PDF_MAKS_SIDER), "skann.pdf") == skannet("skann.pdf")


def test_tidsbudsjettet_stopper_uttrekket_mellom_sidene(monkeypatch):
    monkeypatch.setattr(documents, "PDF_TIDSBUDSJETT", -1)
    innhold = (PDF_MAPPE / "01-mangler-sertifikat.pdf").read_bytes()
    assert feilmelding(innhold, "treg.pdf") == uleselig("treg.pdf")


def test_uventet_parserfeil_blir_til_uleselig_uten_arsaken(monkeypatch):
    def knekk(*args, **kwargs):
        raise RecursionError("MARKØR fra parseren")

    monkeypatch.setattr(documents, "PdfReader", knekk)
    with pytest.raises(Filfeil) as feil:
        les_cv_fil(b"%PDF-1.7", "rar.pdf")
    assert feil.value.__cause__ is None and feil.value.__suppress_context__


def test_tegn_nettleseren_ikke_kan_fa_fjernes_fra_pdf_uttrekk(monkeypatch):
    monkeypatch.setattr(
        documents.PdfReader,
        "pages",
        property(lambda leser: [type("S", (), {"extract_text": lambda s: "a\ud800b\x00c"})()]),
    )
    pdf = (PDF_MAPPE / "01-mangler-sertifikat.pdf").read_bytes()
    assert les_cv_fil(pdf, "rar.pdf").tekst == "a?bc"


def test_testgrunnlagets_pdf_er_ikke_kryptert():
    """Kontrollerer at krypteringstestene over faktisk tester krypteringen."""
    assert not PdfReader(PDF_MAPPE / "01-mangler-sertifikat.pdf").is_encrypted
    assert PdfReader(io.BytesIO(kryptert_pdf(""))).is_encrypted


# ---------- Stillingstittel og arbeidsgiver ----------

T9_FASIT = json.loads((T9 / "fasit.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("variant", T9_FASIT["varianter"], ids=lambda v: v["id"])
def test_stilling_i_t9_variantene_samsvarer_med_fasit(variant):
    annonse = (T9 / variant["annonsefil"]).read_text(encoding="utf-8")
    assert finn_stilling(annonse) == Stilling(**variant["funnet_stilling"])


@pytest.mark.parametrize("mappe", sorted(TESTPAR.glob("0*")), ids=lambda m: m.name)
def test_stilling_i_testparene_samsvarer_med_fasit(mappe):
    fasit = json.loads((mappe / "fasit.json").read_text(encoding="utf-8"))
    annonse = (mappe / "annonse.txt").read_text(encoding="utf-8")
    assert finn_stilling(annonse) == Stilling(**fasit["stilling"])


@pytest.mark.parametrize(
    ("annonse", "ventet"),
    [
        # At navnet går igjen i annonsen, er ikke nok: det gjelder også steder og årstall
        pytest.param(
            "Lagermedarbeider – Fabelfrakt\nFabelfrakt søker folk.",
            Stilling(None, None),
            id="uten-virksomhetsord",
        ),
        pytest.param("Sommerjobb – Oslo\nVi holder til i Oslo.", Stilling(None, None), id="sted"),
        pytest.param("Sommerjobb – 2027\nSommeren 2027.", Stilling(None, None), id="arstall"),
        pytest.param(
            "Utvikler – hjemmekontor\nDu kan ha hjemmekontor.",
            Stilling(None, None),
            id="hjemmekontor",
        ),
        pytest.param(
            "Lærervikar – ungdomsskole\nVi er en ungdomsskole.",
            Stilling(None, None),
            id="ungdomsskole",
        ),
        pytest.param("Vikar – Fabel ASA", Stilling("Vikar", "Fabel ASA"), id="virksomhetsord-asa"),
        pytest.param("Vikar – Fabel as", Stilling(None, None), id="as-med-sma-bokstaver"),
        pytest.param(
            "Vikar – barnehageassistent", Stilling(None, None), id="barnehage-forst-i-ordet"
        ),
        pytest.param("Vikar - Testvik kommune", Stilling(None, None), id="vanlig-bindestrek"),
        pytest.param(
            "Vikar – Testvik kommune\nArbeidsgiver: Fabel AS",
            Stilling("Vikar", "Fabel AS"),
            id="merket-linje-gar-foran",
        ),
        pytest.param(
            "Stillingstittel: Vert\nStillingstittel: Kokk\nArbeidsgiver: Fabel AS",
            Stilling(None, "Fabel AS"),
            id="to-ulike-merkede",
        ),
        pytest.param(
            "arbeidsgiver : Fabel AS\nArbeidsgiver: Fabel AS\nStillingstittel:",
            Stilling(None, "Fabel AS"),
            id="like-merkede-og-tom-linje",
        ),
        pytest.param(
            "Stillingstittel: Vert / kokk\nArbeidsgiver: Fabel AS",
            Stilling(None, "Fabel AS"),
            id="to-titler",
        ),
        pytest.param(" \n\n", Stilling(None, None), id="tom"),
    ],
)
def test_reglene_for_stillingsfelt(annonse, ventet):
    assert finn_stilling(annonse) == ventet


def test_pdf_avvises_nar_siste_side_passerer_tidsbudsjettet(monkeypatch):
    from types import SimpleNamespace

    klokke = 0.0

    def trekk_ut():
        nonlocal klokke
        klokke += documents.PDF_TIDSBUDSJETT + 1
        return "Fiktiv CV"

    leser = SimpleNamespace(is_encrypted=False, pages=[SimpleNamespace(extract_text=trekk_ut)])
    monkeypatch.setattr(documents, "PdfReader", lambda _innhold: leser)
    monkeypatch.setattr(documents, "time", SimpleNamespace(monotonic=lambda: klokke))
    with pytest.raises(documents.Filfeil):
        documents.les_cv_fil(b"%PDF-1.7", "sen.pdf")


def test_arbeidsgiver_forhaandsutfylles_ikke_fra_setning():
    annonse = "Kontormedarbeider – Molde kommune søker ny kollega"
    assert documents.finn_stilling(annonse).arbeidsgiver is None
