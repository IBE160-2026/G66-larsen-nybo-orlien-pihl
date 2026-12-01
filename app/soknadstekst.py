"""Serverens validering av en generert tekst, med kildegrunnlag og veiledning (AD-5).

Adapteren leverer bare `resultattype` og `tekst`. Alt annet bygges her av den godkjente analysen
og brukerens faktiske svar. Formen følger tests/fixtures/modellkontrakt/.
"""

from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, ValidationError

from app.gap_analyse import GapAnalyse, normaliser_svarlinjer
from app.models.contracts import Mockscenario, Tekstvalg

TEKSTVALG: tuple[Tekstvalg, ...] = get_args(Tekstvalg.__value__)
STANDARDVALG: Tekstvalg = "helt_soknadsutkast"
TEKSTFEIL = "Teksten kunne ikke brukes. Svarene dine er beholdt. Du kan prøve igjen."
_UTELATT = (
    "{krav} er et krav i annonsen. {cv} dokumenterer det ikke. Kravet er utelatt fra teksten."
)
_IKKE_BRUKT_I_MOCK = "Mock brukte ikke svaret ditt om {krav}."


class UgyldigTekst(ValueError):
    """Teksten kan ikke brukes eller vises."""


class _Raatekst(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    resultattype: Tekstvalg
    tekst: str


@dataclass(frozen=True)
class Stilling:
    tittel: str
    arbeidsgiver: str


@dataclass(frozen=True, repr=False)
class CvSitat:
    krav_id: str
    krav: str
    sitat: str


@dataclass(frozen=True, repr=False)
class Brukersvar:
    krav_id: str
    krav: str
    svar: str


@dataclass(frozen=True)
class ManglendeKrav:
    krav_id: str
    krav: str
    svar_gitt: bool


@dataclass(frozen=True, repr=False)
class Kildegrunnlag:
    stilling: Stilling
    cv_sitater: tuple[CvSitat, ...]
    brukersvar: tuple[Brukersvar, ...]
    manglende_krav: tuple[ManglendeKrav, ...]


@dataclass(frozen=True, repr=False)
class Soknadstekst:
    resultattype: Tekstvalg
    tekst: str
    kildegrunnlag: Kildegrunnlag
    veiledning: tuple[str, ...]
    scenario: Mockscenario | None  # eksempelgrunnlaget i mock, med merknaden
    kontraktversjon: Literal[1] = field(init=False, default=1)


def _valider_raatekst(raasvar: object, valg: Tekstvalg) -> str:
    try:
        raa = _Raatekst.model_validate(raasvar)
        raa.tekst.encode("utf-8")
    except (ValidationError, UnicodeEncodeError):
        raise UgyldigTekst(TEKSTFEIL) from None
    tekst = normaliser_svarlinjer(raa.tekst).strip("\n")  # tomme linjer rundt teksten telles ikke
    if raa.resultattype != valg or not tekst.strip():
        raise UgyldigTekst(TEKSTFEIL)
    if valg == "forslag_til_formuleringer" and not all(
        linje.startswith("- ") and linje[2:].strip() for linje in tekst.split("\n")
    ):
        raise UgyldigTekst(TEKSTFEIL)
    return tekst


def bygg_soknadstekst(
    raasvar: object,
    *,
    valg: Tekstvalg,
    analyse: GapAnalyse,
    svar: Mapping[str, str],
    cv: str,
    scenario: Mockscenario | None,
    ubrukte_svar: Collection[str] = (),
) -> Soknadstekst:
    """Validerer råsvaret og setter sammen resultatet.

    `cv` er CV-en sitatene skal stå ordrett i. `svar` er allerede validert mot analysen.
    `ubrukte_svar` er krav-ID-ene til svar mock ikke brukte. En ekte modell gir ingen slik liste.
    """
    tekst = _valider_raatekst(raasvar, valg)
    if any(krav.kilde not in cv for krav in analyse.dokumentert):
        raise UgyldigTekst(TEKSTFEIL)

    cv_navn = "Eksempel-CV-en" if scenario and scenario.merknad else "CV-en"
    veiledning = []
    for krav in analyse.mangler:
        if krav.id not in svar:
            veiledning.append(_UTELATT.format(krav=krav.krav, cv=cv_navn))
        elif krav.id in ubrukte_svar:
            veiledning.append(_IKKE_BRUKT_I_MOCK.format(krav=krav.krav))

    kildegrunnlag = Kildegrunnlag(
        Stilling(analyse.tittel, analyse.arbeidsgiver),
        tuple(CvSitat(krav.id, krav.krav, krav.kilde) for krav in analyse.dokumentert),
        tuple(
            Brukersvar(krav.id, krav.krav, svar[krav.id])
            for krav in analyse.mangler
            if krav.id in svar
        ),
        tuple(ManglendeKrav(krav.id, krav.krav, krav.id in svar) for krav in analyse.mangler),
    )
    return Soknadstekst(valg, tekst, kildegrunnlag, tuple(veiledning), scenario)
