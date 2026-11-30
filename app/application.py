"""Brukstilfellene for steg 1. Rutene kaller disse, og bare her endres grunnlaget (AD-1).

Ingen av dem kaller en modell. Brukerens tekst kuttes aldri.
"""

from dataclasses import dataclass

from app.documents import TEKSTGRENSE, TEKSTGRENSE_VISNING, LestFil, finn_stilling
from app.gap_analyse import normaliser_svarlinjer as normaliser_linjeskift
from app.models import mock
from app.sessions import Arbeidsomrade

CV_TOMT = "CV-feltet er tomt. Lim inn CV-teksten eller last opp en fil."
ANNONSE_TOMT = "Annonsefeltet er tomt. Lim inn teksten fra stillingsannonsen."
CV_FOR_LANG = f"CV-teksten er over {TEKSTGRENSE_VISNING} tegn. Kort den ned."
ANNONSE_FOR_LANG = f"Annonseteksten er over {TEKSTGRENSE_VISNING} tegn. Kort den ned."
TITTEL_TOM = "Fyll inn stillingstittelen. Vi gjetter den ikke."
ARBEIDSGIVER_TOM = "Fyll inn arbeidsgiveren. Vi gjetter den ikke."
TITTEL_IKKE_FUNNET = (
    "Vi fant ikke én tydelig stillingstittel i annonsen. Den trengs i overskriften og i teksten."
)
ARBEIDSGIVER_IKKE_FUNNET = (
    "Vi fant ikke én tydelig arbeidsgiver i annonsen. Den trengs i overskriften og i teksten."
)


@dataclass(frozen=True)
class Innsending:
    """Tekstfeltene i steg 1, slik nettleseren sendte dem."""

    cv: str = ""
    annonse: str = ""
    tittel: str = ""
    arbeidsgiver: str = ""


def _sett_annonse(arbeid: Arbeidsomrade, annonse: str) -> None:
    """En endret annonse skjuler stillingsdelen, så feltene leses på nytt ved neste kontroll."""
    arbeid.annonse = annonse
    if annonse != arbeid.stilling_fra:
        arbeid.stilling_fra = None
        arbeid.tittel = arbeid.arbeidsgiver = ""


def lagre_grunnlag(arbeid: Arbeidsomrade, innsendt: Innsending) -> None:
    """Hele skjemaet følger med hver handling, så ingenting går tapt. Meldingene nullstilles."""
    arbeid.cv = normaliser_linjeskift(innsendt.cv)
    _sett_annonse(arbeid, normaliser_linjeskift(innsendt.annonse))
    if arbeid.stilling_fra is not None:  # ellers vises ikke stillingsfeltene
        arbeid.tittel = innsendt.tittel.strip()
        arbeid.arbeidsgiver = innsendt.arbeidsgiver.strip()
    arbeid.pdf_navn = arbeid.eksempelstatus = arbeid.fokus = ""


def _tekstfeil(tekst: str, tom: str, for_lang: str) -> str | None:
    if not tekst.strip():
        return tom
    return for_lang if len(tekst) > TEKSTGRENSE else None


def _dokumentfeil(arbeid: Arbeidsomrade) -> dict[str, str]:
    feil = {
        "cv": _tekstfeil(arbeid.cv, CV_TOMT, CV_FOR_LANG),
        "annonse": _tekstfeil(arbeid.annonse, ANNONSE_TOMT, ANNONSE_FOR_LANG),
    }
    return {felt: melding for felt, melding in feil.items() if melding}


def kontroller(arbeid: Arbeidsomrade) -> dict[str, str]:
    """«Analyser kravene»: feilene per felt, i samme rekkefølge som feltene på siden.

    Uten feil vises stillingsdelen første gang, med det appen fant i annonsen (FR-9).
    """
    feil = _dokumentfeil(arbeid)
    if arbeid.stilling_fra is not None:
        if not arbeid.tittel:
            feil["tittel"] = TITTEL_TOM
        if not arbeid.arbeidsgiver:
            feil["arbeidsgiver"] = ARBEIDSGIVER_TOM
    elif not feil:
        funn = finn_stilling(arbeid.annonse)
        arbeid.tittel = funn.tittel or ""
        arbeid.arbeidsgiver = funn.arbeidsgiver or ""
        arbeid.stilling_fra = arbeid.annonse
        # Første tomme felt, ellers tittelen
        mangler_bare_arbeidsgiver = arbeid.tittel and not arbeid.arbeidsgiver
        arbeid.fokus = "arbeidsgiver" if mangler_bare_arbeidsgiver else "tittel"
    return feil


def stillingshjelp(arbeid: Arbeidsomrade) -> dict[str, str]:
    """Forklaringen ved feltene annonsen ikke ga et entydig svar på."""
    if arbeid.stilling_fra is None:
        return {}
    funn = finn_stilling(arbeid.stilling_fra)
    hjelp = {}
    if funn.tittel is None:
        hjelp["tittel"] = TITTEL_IKKE_FUNNET
    if funn.arbeidsgiver is None:
        hjelp["arbeidsgiver"] = ARBEIDSGIVER_IKKE_FUNNET
    return hjelp


def huskeliste(arbeid: Arbeidsomrade) -> list[tuple[str, bool]]:
    """Punktene i «Før du analyserer». Bare det appen vet, hakes av."""
    feil = _dokumentfeil(arbeid)
    return [("CV lagt inn", "cv" not in feil), ("Annonse lagt inn", "annonse" not in feil)]


def bruk_cv_fil(arbeid: Arbeidsomrade, lest: LestFil) -> None:
    """Godkjent tekst fra en fil erstatter CV-teksten (FR-5)."""
    arbeid.cv = lest.tekst
    arbeid.pdf_navn = lest.pdf_navn


def last_eksempel(arbeid: Arbeidsomrade, *, bekreftet: bool = False) -> None:
    """Fyller CV og annonse med testpar 1 (FR-27). Annen tekst erstattes bare etter spørsmål."""
    cv, annonse = mock.eksempel()
    if not bekreftet and any(
        felt.strip() and felt.strip() != eksempel.strip()
        for felt, eksempel in ((arbeid.cv, cv), (arbeid.annonse, annonse))
    ):
        arbeid.eksempelstatus = "spor"
        return
    arbeid.cv = cv
    _sett_annonse(arbeid, annonse)
    arbeid.eksempelstatus = "lagt-inn"
