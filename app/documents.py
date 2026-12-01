"""Innlesing av dokumenter: grenser, TXT/PDF-uttrekk og stillingsfelt (FR-4 til FR-9, AD-3).

Filnavn og innhold er brukerens data. De logges aldri, og feil fra parseren sendes ikke videre.
"""

import codecs
import io
import logging
import re
import time
from dataclasses import dataclass

from pypdf import PdfReader

from app.gap_analyse import normaliser_svarlinjer as normaliser_linjeskift

FILGRENSE = 2_000_000  # byte
# Hele forespørselen, med plass til tekstfeltene og multipart-overhead utover fila
MOTTAKSGRENSE = 2_500_000
TEKSTGRENSE = 10_000  # tegn i CV og annonse, der et linjeskift teller som ett
TEKSTGRENSE_VISNING = f"{TEKSTGRENSE:,}".replace(",", " ")

# Dekomprimeringen begrenses av pypdfs egne grenser. Tiden sjekkes mellom sidene,
# så én tung side kan ikke avbrytes.
PDF_MAKS_SIDER = 20
PDF_TIDSBUDSJETT = 10.0  # sekunder

CV_FOR_LANG = (f"CV-teksten er over {TEKSTGRENSE_VISNING} tegn.", "Kort den ned.")

# Styretegn som ikke hører hjemme i tekst. Tabulator, linje- og sideskift er med i tekst.
_STYRETEGN = re.compile(r"[\x00-\x08\x0e-\x1f]")

# pypdfs advarsler kan sitere innhold fra fila
logging.getLogger("pypdf").setLevel(logging.CRITICAL + 1)


class Filfeil(ValueError):
    """Fila kan ikke brukes. Meldingen vises i CV-kortet, med tittelen uthevet."""

    def __init__(self, tittel: str, tekst: str = "") -> None:
        super().__init__(tittel)
        self.tittel = tittel
        self.tekst = tekst


@dataclass(frozen=True)
class LestFil:
    tekst: str
    pdf_navn: str = ""  # filnavnet når teksten kommer fra en PDF


def for_stor(filnavn: str | None) -> Filfeil:
    """Uten filnavn når mottaket ble stoppet før fila var lest."""
    hvem = f"«{filnavn}»" if filnavn else "Filen"
    return Filfeil(f"{hvem} er større enn 2 MB.", "Velg en mindre fil, eller lim inn teksten.")


def _feil_format(filnavn: str) -> Filfeil:
    return Filfeil(
        f"«{filnavn}» kan ikke leses", "– Velg en TXT- eller PDF-fil, eller lim inn teksten."
    )


def _uleselig(filnavn: str) -> Filfeil:
    return Filfeil(
        f"Vi kunne ikke lese filen {filnavn}.",
        "Prøv en TXT-fil eller tekstbasert PDF, eller lim inn teksten.",
    )


def _skannet(filnavn: str) -> Filfeil:
    return Filfeil(
        f"«{filnavn}» ser ut til å være skannet som bilde, så vi finner ingen tekst.",
        "Lim inn CV-teksten i stedet.",
    )


def _les_pdf(innhold: bytes, filnavn: str) -> str:
    frist = time.monotonic() + PDF_TIDSBUDSJETT
    try:
        leser = PdfReader(io.BytesIO(innhold))
        if leser.is_encrypted or len(leser.pages) > PDF_MAKS_SIDER:
            raise _uleselig(filnavn)
        sider = []
        for side in leser.pages:
            if time.monotonic() > frist:
                raise _uleselig(filnavn)
            sider.append(side.extract_text())
            if time.monotonic() > frist:
                raise _uleselig(filnavn)
    except Filfeil:
        raise
    except Exception:  # pypdf kan feile på mange måter i ødelagte filer
        raise _uleselig(filnavn) from None
    # Ødelagte tegntabeller kan gi tegn som ikke kan sendes til nettleseren
    tekst = "\n".join(sider).encode("utf-8", errors="replace").decode("utf-8")
    return _STYRETEGN.sub("", tekst)


def _les_txt(innhold: bytes, filnavn: str) -> str:
    try:
        tekst = innhold.decode("utf-8-sig")
    except UnicodeDecodeError:
        tekst = None
    if tekst is None or _STYRETEGN.search(tekst) or tekst.startswith("{\\rtf"):
        # Endelsen avgjør ikke om fila kan leses, bare hvilken forklaring brukeren får
        raise (_uleselig if filnavn.lower().endswith(".txt") else _feil_format)(filnavn)
    if not tekst.strip():
        raise _uleselig(filnavn)
    return tekst


def les_cv_fil(innhold: bytes, filnavn: str) -> LestFil:
    """CV-teksten fra en TXT- eller PDF-fil. Innholdet avgjør formatet. Kaster `Filfeil`."""
    if len(innhold) > FILGRENSE:
        raise for_stor(filnavn)
    if not innhold:
        raise _uleselig(filnavn)
    er_pdf = innhold.removeprefix(codecs.BOM_UTF8).lstrip().startswith(b"%PDF-")
    tekst = normaliser_linjeskift((_les_pdf if er_pdf else _les_txt)(innhold, filnavn))
    if not tekst.strip():
        raise _skannet(filnavn)  # bare en PDF kommer hit uten tekst
    if len(tekst) > TEKSTGRENSE:
        raise Filfeil(*CV_FOR_LANG)
    return LestFil(tekst, filnavn if er_pdf else "")


# ---------- Stillingstittel og arbeidsgiver ----------

_MERKET_LINJE = re.compile(r"(stillingstittel|arbeidsgiver)\s*:(.*)", re.IGNORECASE)
# AS, ASA og SA som egne ord. De andre kan også stå sist i et sammensatt ord.
_VIRKSOMHETSORD = re.compile(r"(?:\b(?:AS|ASA|SA)|(?i:kommune|kontor|barnehage|skole|hotell))$")
_HOTELLNAVN = re.compile(r"Hotell(?: [A-ZÆØÅ][\w-]*)+")
_SETNINGSORD = re.compile(r"\b(?:søker|trenger|ansetter|rekrutterer)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Stilling:
    """None betyr at annonsen ikke oppgir verdien entydig."""

    tittel: str | None
    arbeidsgiver: str | None


def finn_stilling(annonse: str) -> Stilling:
    """Finner stillingsfeltene lokalt, uten modellkall. Appen gjetter aldri (FR-9).

    Merkede linjer («Stillingstittel:», «Arbeidsgiver:») går foran. Ellers deles første
    linje ved siste « – ». Siste ledd må ligne et virksomhetsnavn, for eksempel «Hotell Testvik»
    eller «Testvik kommune».
    """
    linjer = [linje.strip() for linje in annonse.splitlines() if linje.strip()]
    merket: dict[str, set[str]] = {"stillingstittel": set(), "arbeidsgiver": set()}
    for linje in linjer:
        if treff := _MERKET_LINJE.match(linje):
            if verdi := treff.group(2).strip():
                merket[treff.group(1).lower()].add(verdi)

    funn: dict[str, str | None] = {"stillingstittel": None, "arbeidsgiver": None}
    if linjer and not _MERKET_LINJE.match(linjer[0]):
        tittel, skille, sist = linjer[0].rpartition(" – ")
        sist = sist.strip()
        if (
            skille
            and sist[:1].isupper()
            and (_VIRKSOMHETSORD.search(sist) or _HOTELLNAVN.fullmatch(sist))
            and not _SETNINGSORD.search(sist)
        ):
            funn = {"stillingstittel": tittel.strip(), "arbeidsgiver": sist}
    for felt, verdier in merket.items():
        if verdier:
            funn[felt] = next(iter(verdier)) if len(verdier) == 1 else None

    tittel = funn["stillingstittel"]
    if tittel and " / " in tittel:  # to alternative titler
        tittel = None
    return Stilling(tittel, funn["arbeidsgiver"])
