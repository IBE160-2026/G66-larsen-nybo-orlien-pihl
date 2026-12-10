"""Brukstilfellene i arbeidsflyten. Rutene kaller disse, og bare her endres grunnlaget (AD-1).

Modellen kalles bare for «Analyser kravene» med et bekreftet grunnlag og for «Lag tekst».
Brukerens tekst kuttes aldri.
"""

from collections.abc import Callable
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
from app.models.budget import Kostnadssperre
from app.models.contracts import (
    Analyse,
    Modelladapter,
    Modellgrunnlag,
    Modellinndatafeil,
    Modellkonfigurasjonsfeil,
    Modellresponsfeil,
    Modellresultat,
    ModelltransportDeaktivert,
)
from app.sessions import Analysert, Arbeidsomrade, LagetTekst, Sekvenslagring, Tekstgrunnlag
from app.soknadstekst import STANDARDVALG, TEKSTFEIL, UgyldigTekst, bygg_soknadstekst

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
UENDRET_ANALYSE = "Endre CV-en eller annonsen før du analyserer på nytt."
INGEN_SVAR = "Vi fikk ikke svar. Inndataene dine er beholdt. Du kan prøve igjen."
API_TIDSFRISTFEIL = (
    "Språkmodellen svarte ikke innen tidsfristen. Inndataene dine er beholdt. Du kan prøve igjen."
)
STEGBYTTE = "overskrift"  # fokusverdien når neste visning er et nytt steg
BREVGRENSE = 10_000  # tegn i den redigerte teksten, der et linjeskift teller som ett
BREVGRENSE_VISNING = f"{BREVGRENSE:,}".replace(",", " ")
BREV_FOR_LANG = f"Teksten er over {BREVGRENSE_VISNING} tegn. Kort den ned."
BREV_UGYLDIG = "Teksten inneholder tegn som ikke kan lagres. Fjern dem og prøv igjen."


class UgyldigModellresultat(Exception):
    """Modellresultatet besto ikke valideringen."""


class UgyldigBrev(ValueError):
    """Den redigerte teksten kan ikke lagres. Meldingen er klar til å vises."""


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


def forkast_analyse(arbeid: Arbeidsomrade) -> None:
    """Fjern gammel analyse, svar og tekst i samme øktmutasjon og husk det forkastede grunnlaget."""
    arbeid.forkastet_grunnlag = grunnlag(arbeid)
    arbeid.analysert = None
    arbeid.svar.clear()
    arbeid.tekst = None
    arbeid.tekstvalg = STANDARDVALG
    arbeid.svarlagring.varsle()
    arbeid.svarlagring = Sekvenslagring()
    _nullstill_redigering(arbeid)


def _nullstill_redigering(arbeid: Arbeidsomrade) -> None:
    """En ny eller forkastet tekst får tom redigering og ny lagringsfølge, så sene lagringer til den
    gamle teksten avvises.
    """
    arbeid.redigert = None
    arbeid.tekstlagring.varsle()
    arbeid.tekstlagring = Sekvenslagring()


def er_laast(arbeid: Arbeidsomrade) -> bool:
    """Finnes det en analyse, må brukeren bekrefte før grunnlaget kan endres (FR-21)."""
    return arbeid.analysert is not None


def er_uendret_etter_forkasting(arbeid: Arbeidsomrade) -> bool:
    """Grunnlaget er likt det som ble forkastet, så en ny analyse ville gitt det samme."""
    return arbeid.forkastet_grunnlag == grunnlag(arbeid)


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


def _kall_modellen[T](kall: Callable[[], Modellresultat[T]]) -> Modellresultat[T]:
    """Kaller adapteren uten å slippe adapterens egne feiltekster videre."""
    try:
        return kall()
    except (Kostnadssperre, Modellinndatafeil, ModelltransportDeaktivert) as feil:
        raise type(feil)() from None
    except Modellresponsfeil:
        raise UgyldigModellresultat() from None
    except Modellkonfigurasjonsfeil:
        raise Modellkonfigurasjonsfeil() from None
    except TimeoutError:
        raise TimeoutError() from None
    except Exception:
        # Adaptertekst kan inneholde dokumentdata. Bare serverens validering gir detaljert melding.
        raise RuntimeError("Modelladapteren feilet.") from None


API_DEAKTIVERT = (
    "API-modus er ikke åpnet for betalte kall ennå. "
    "Be den som kjører appen om å kontrollere oppsettet, eller starte i mock-modus. "
    "Inndataene dine er beholdt."
)
BUDSJETT_OPPBRUKT = (
    "Det gjenstår ikke nok av budsjettet til dette kallet. "
    "Be den som kjører appen om å kontrollere budsjettet, eller starte i mock-modus. "
    "Inndataene dine er beholdt."
)
KOSTNADSFEIL = (
    "Kostnaden kunne ikke dekkes av en verifisert tildeling. "
    "Be den som kjører appen om å avstemme kostnadene, eller starte i mock-modus. "
    "Inndataene dine er beholdt."
)
MODELLINNDATAFEIL = (
    "Grunnlaget er for stort for språkmodellen. Kort ned CV-en, annonsen eller svarene."
)


def _kildegrunnlag(resultat: Modellresultat, grunnlag: Modellgrunnlag) -> Modellgrunnlag:
    """Et merket eksempel gjelder testpar 1: CV-en sitatene finnes i, og de stillingsfeltene."""
    er_eksempel = resultat.scenario is not None and resultat.scenario.merknad is not None
    return mock.eksempel() if er_eksempel else grunnlag


def analyser_grunnlag(grunnlag: Modellgrunnlag, modell: Modelladapter) -> Analysert:
    """Analyserer et uforanderlig grunnlag og validerer svaret (AD-5)."""
    resultat = _kall_modellen(lambda: modell.analyser(grunnlag))
    kilde = _kildegrunnlag(resultat, grunnlag)
    try:
        analyse = valider_analyse(
            resultat.innhold, cv=kilde.cv, tittel=kilde.tittel, arbeidsgiver=kilde.arbeidsgiver
        )
    except UgyldigAnalyse:
        raise UgyldigModellresultat(ANALYSEFEIL) from None
    return Analysert(grunnlag, resultat.scenario, analyse)


def tekstgrunnlag(arbeid: Arbeidsomrade) -> Tekstgrunnlag | None:
    """Et uforanderlig bilde av det en tekst lages av nå, eller None uten analyse."""
    if arbeid.analysert is None:
        return None
    return Tekstgrunnlag(arbeid.analysert, tuple(sorted(arbeid.svar.items())), arbeid.tekstvalg)


def lag_tekst(grunnlag: Tekstgrunnlag, modell: Modelladapter) -> LagetTekst:
    """Lager teksten av et uforanderlig grunnlag og validerer svaret (AD-5)."""
    analysert = grunnlag.analysert
    analyse = analysert.analyse
    svar = dict(grunnlag.svar)
    kontraktanalyse: Analyse = {
        "kompetansekrav": [krav.model_dump() for krav in (*analyse.mangler, *analyse.dokumentert)],
        "ansettelsesvilkar": list(analyse.ansettelsesvilkar),
    }
    resultat = _kall_modellen(
        lambda: modell.lag_tekst(analysert.grunnlag, kontraktanalyse, svar, grunnlag.tekstvalg)
    )
    if resultat.scenario != analysert.scenario:
        raise UgyldigModellresultat(TEKSTFEIL)
    # Bare mock har et scenario. Mock bruker bare demosvarene sine, og det skal brukeren få vite.
    ubrukte_svar = {
        krav_id
        for krav_id, tekst in grunnlag.svar
        if resultat.scenario is not None and mock.brukt_demosvar(krav_id, tekst) is None
    }
    try:
        soknadstekst = bygg_soknadstekst(
            resultat.innhold,
            valg=grunnlag.tekstvalg,
            analyse=analyse,
            svar=dict(grunnlag.svar),
            cv=_kildegrunnlag(resultat, analysert.grunnlag).cv,
            scenario=resultat.scenario,
            ubrukte_svar=ubrukte_svar,
        )
    except UgyldigTekst:
        raise UgyldigModellresultat(TEKSTFEIL) from None
    return LagetTekst(grunnlag, soknadstekst)


def forbered_analyse(
    arbeid: Arbeidsomrade, *, stilling_sendt: bool
) -> tuple[dict[str, str], Modellgrunnlag | None]:
    """Validerer innsendt grunnlag og gir et snapshot etter bekreftelse av stillingen. Uten
    snapshot er det intet å analysere: feil, stillingen er ikke bekreftet, eller grunnlaget er
    uendret siden analysen ble forkastet.
    """
    if not stilling_sendt:  # f.eks. dobbelttrykk: siden hadde ikke stillingsdelen ennå
        arbeid.stilling_fra = None
    forste_gang = arbeid.stilling_fra is None
    feil = _kontroller(arbeid)
    if feil or forste_gang or er_uendret_etter_forkasting(arbeid):
        return feil, None
    return feil, grunnlag(arbeid)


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


def tekst_i_arket(arbeid: Arbeidsomrade) -> str | None:
    """Teksten brukeren ser: siste redigering, ellers den genererte. None uten tekst."""
    if arbeid.tekst is None:
        return None
    return arbeid.tekst.resultat.tekst if arbeid.redigert is None else arbeid.redigert


def er_egenredigert(arbeid: Arbeidsomrade) -> bool:
    """Teksten i arket er ulik den genererte."""
    return arbeid.tekst is not None and tekst_i_arket(arbeid) != arbeid.tekst.resultat.tekst


def er_eldre_tekst(arbeid: Arbeidsomrade) -> bool:
    """Svar eller teksttype er endret etter at teksten ble laget, og ikke endret tilbake."""
    return arbeid.tekst is not None and arbeid.tekst.grunnlag != tekstgrunnlag(arbeid)


def tekstversjon(arbeid: Arbeidsomrade) -> str | None:
    """Merker teksten slik den er nå, så noe bundet til den kan avvises etter en senere lagring."""
    if arbeid.tekst is None:
        return None
    lagring = arbeid.tekstlagring
    return f"{lagring.visning}.{lagring.sist_lagret}"


def valider_redigert_tekst(tekst: object) -> str:
    """Teksten med LF som linjeskift. Den kuttes aldri: en for lang tekst avvises i sin helhet."""
    if not isinstance(tekst, str):
        raise UgyldigBrev(BREV_UGYLDIG)
    try:
        tekst.encode("utf-8")
    except UnicodeEncodeError:
        raise UgyldigBrev(BREV_UGYLDIG) from None
    tekst = normaliser_linjeskift(tekst)
    if len(tekst) > BREVGRENSE:
        raise UgyldigBrev(BREV_FOR_LANG)
    return tekst


def lagre_redigert_tekst(arbeid: Arbeidsomrade, tekst: str) -> None:
    arbeid.redigert = tekst


def publiser_tekst(arbeid: Arbeidsomrade, tekst: LagetTekst) -> None:
    """En ny generert tekst erstatter den gamle og eventuelle redigeringer."""
    arbeid.tekst = tekst
    _nullstill_redigering(arbeid)
