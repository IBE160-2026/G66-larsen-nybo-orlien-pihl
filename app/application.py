"""Brukstilfellene i arbeidsflyten. Rutene kaller disse, og bare her endres grunnlaget (AD-1).

Bare «Analyser kravene» med et bekreftet grunnlag kaller modellen. Brukerens tekst kuttes aldri.
"""

from dataclasses import dataclass

from app.documents import (
    CV_FOR_LANG,
    TEKSTGRENSE,
    TEKSTGRENSE_VISNING,
    LestFil,
    finn_stilling,
)
from app.gap_analyse import ANALYSEFEIL, GapAnalyse, UgyldigAnalyse, valider_analyse
from app.gap_analyse import normaliser_svarlinjer as normaliser_linjeskift
from app.models import mock
from app.models.contracts import Modelladapter, Modellgrunnlag, Modellkonfigurasjonsfeil
from app.sessions import Analysert, Arbeidsomrade, Svarlagring

CV_TOMT = "CV-feltet er tomt. Lim inn CV-teksten eller last opp en fil."
ANNONSE_TOMT = "Annonsefeltet er tomt. Lim inn teksten fra stillingsannonsen."
ANNONSE_FOR_LANG = f"Annonseteksten er over {TEKSTGRENSE_VISNING} tegn. Kort den ned."
TITTEL_TOM = "Fyll inn stillingstittelen. Vi gjetter den ikke."
ARBEIDSGIVER_TOM = "Fyll inn arbeidsgiveren. Vi gjetter den ikke."
TITTEL_IKKE_FUNNET = (
    "Vi fant ikke én tydelig stillingstittel i annonsen. Den trengs i overskriften og i teksten."
)
ARBEIDSGIVER_IKKE_FUNNET = (
    "Vi fant ikke én tydelig arbeidsgiver i annonsen. Den trengs i overskriften og i teksten."
)
MODELL_IKKE_SATT_OPP = (
    "Språkmodellen er ikke satt opp riktig. Den som kjører appen, må rette API-nøkkelen eller "
    "konfigurasjonen. Inndataene dine er beholdt."
)
STEGBYTTE = "overskrift"  # fokusverdien når neste visning er et nytt steg


class UgyldigModellresultat(Exception):
    """Modellresultatet besto ikke valideringen."""


@dataclass(frozen=True)
class Innsending:
    """Tekstfeltene i steg 1, slik nettleseren sendte dem."""

    cv: str = ""
    annonse: str = ""
    tittel: str | None = None  # None: feltet sto ikke på siden som ble sendt
    arbeidsgiver: str | None = None


def _sett_annonse(arbeid: Arbeidsomrade, annonse: str) -> None:
    """En endret annonse skjuler stillingsdelen, så feltene leses på nytt ved neste kontroll."""
    arbeid.annonse = annonse
    if annonse != arbeid.stilling_fra:
        arbeid.stilling_fra = None
        arbeid.tittel = arbeid.arbeidsgiver = ""


def grunnlag(arbeid: Arbeidsomrade) -> Modellgrunnlag:
    return Modellgrunnlag(arbeid.cv, arbeid.annonse, arbeid.tittel, arbeid.arbeidsgiver)


def _forkast_utdatert_analyse(arbeid: Arbeidsomrade) -> None:
    """Steg 1 låses ikke før story 3.5 (midlertidig avvik fra AD-4). I stedet forkastes analysen
    når CV, annonse eller stilling faktisk er endret.
    """
    if arbeid.analysert and arbeid.analysert.grunnlag != grunnlag(arbeid):
        forkast_analyse(arbeid)


def forkast_analyse(arbeid: Arbeidsomrade) -> None:
    """Fjern gammel analyse og svar i samme øktmutasjon."""
    arbeid.analysert = None
    arbeid.svar.clear()
    arbeid.svarlagring.varsle()
    arbeid.svarlagring = Svarlagring()


def lagre_grunnlag(arbeid: Arbeidsomrade, innsendt: Innsending) -> None:
    """Hele skjemaet følger med hver handling, så ingenting går tapt. Meldingene nullstilles."""
    arbeid.cv = normaliser_linjeskift(innsendt.cv)
    _sett_annonse(arbeid, normaliser_linjeskift(innsendt.annonse))
    if arbeid.stilling_fra is not None:  # ellers vises ikke stillingsfeltene
        if innsendt.tittel is not None:
            arbeid.tittel = innsendt.tittel.strip()
        if innsendt.arbeidsgiver is not None:
            arbeid.arbeidsgiver = innsendt.arbeidsgiver.strip()
    arbeid.pdf_navn = arbeid.eksempelstatus = arbeid.fokus = ""
    _forkast_utdatert_analyse(arbeid)


def _tekstfeil(tekst: str, tom: str, for_lang: str) -> str | None:
    if not tekst.strip():
        return tom
    return for_lang if len(tekst) > TEKSTGRENSE else None


def _dokumentfeil(arbeid: Arbeidsomrade) -> dict[str, str]:
    feil = {
        "cv": _tekstfeil(arbeid.cv, CV_TOMT, " ".join(CV_FOR_LANG)),
        "annonse": _tekstfeil(arbeid.annonse, ANNONSE_TOMT, ANNONSE_FOR_LANG),
    }
    return {felt: melding for felt, melding in feil.items() if melding}


def _kontroller(arbeid: Arbeidsomrade) -> dict[str, str]:
    """Feilene per felt, i samme rekkefølge som feltene på siden.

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


def analyser_grunnlag(grunnlag: Modellgrunnlag, modell: Modelladapter) -> Analysert:
    """Analyserer et uforanderlig grunnlag og validerer svaret (AD-5)."""
    try:
        resultat = modell.analyser(grunnlag)
    except Modellkonfigurasjonsfeil:
        raise Modellkonfigurasjonsfeil() from None
    except TimeoutError:
        raise TimeoutError() from None
    except Exception:
        # Adaptertekst kan inneholde dokumentdata. Bare valideringen under får gi detaljert melding.
        raise RuntimeError("Modelladapteren feilet.") from None
    # Et merket eksempel gjelder testpar 1: den CV-en sitatene finnes i, og de stillingsfeltene
    er_eksempel = resultat.scenario is not None and resultat.scenario.merknad is not None
    kilde = mock.eksempel() if er_eksempel else grunnlag
    try:
        analyse = valider_analyse(
            resultat.innhold, cv=kilde.cv, tittel=kilde.tittel, arbeidsgiver=kilde.arbeidsgiver
        )
    except UgyldigAnalyse:
        raise UgyldigModellresultat(ANALYSEFEIL) from None
    return Analysert(grunnlag, resultat.scenario, analyse)


def forbered_analyse(
    arbeid: Arbeidsomrade, *, stilling_sendt: bool
) -> tuple[dict[str, str], Modellgrunnlag | None]:
    """Validerer innsendt grunnlag og gir et snapshot etter bekreftelse av stillingen."""
    if not stilling_sendt:  # f.eks. dobbelttrykk: siden hadde ikke stillingsdelen ennå
        arbeid.stilling_fra = None
    forste_gang = arbeid.stilling_fra is None
    feil = _kontroller(arbeid)
    _forkast_utdatert_analyse(arbeid)
    return feil, None if feil or forste_gang else grunnlag(arbeid)


def demosvar(analyse: GapAnalyse) -> dict[str, tuple[str, ...]]:
    """Svarene mock forstår, for hvert krav som mangler dokumentasjon."""
    return {krav.id: mock.demosvar_for_krav(krav.id) for krav in analyse.mangler}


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
    _forkast_utdatert_analyse(arbeid)


def last_eksempel(arbeid: Arbeidsomrade, *, bekreftet: bool = False) -> None:
    """Fyller CV og annonse med testpar 1 (FR-27). Annen tekst erstattes bare etter spørsmål."""
    eksempelet = mock.eksempel()
    if not bekreftet and any(
        felt.strip() and felt.strip() != verdi.strip()
        for felt, verdi in ((arbeid.cv, eksempelet.cv), (arbeid.annonse, eksempelet.annonse))
    ):
        arbeid.eksempelstatus = "spor"
        return
    arbeid.cv = eksempelet.cv
    _sett_annonse(arbeid, eksempelet.annonse)
    arbeid.eksempelstatus = "lagt-inn"
    _forkast_utdatert_analyse(arbeid)
