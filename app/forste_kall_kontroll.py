"""Ren forhåndskontroll for et eventuelt første ekte modellkall (#38).

Ingen nøkkel, server, budsjettildeling eller transport startes her. Godkjennings-
feltene er manuelle opplysninger, ikke teknisk bevis eller live-autorisering.
"""

from dataclasses import dataclass

from app.manuell_avstemming import ManuellAvstemming
from app.models.api import INNDATABYTES, UTDATA_TOKENS
from app.models.budget import Kostnadssperre, Kostnadstak

VEDTATT_MODELL = "gpt-6.1-terra"


@dataclass(frozen=True)
class ManuelleKontrollpunkter:
    """Bekreftelser som må være etterprøvd utenfor appen før vurdering av #38."""

    modelltilgang_kontrollert: bool
    makspriser_kontrollert: bool
    teams_og_faktura_avstemt: bool
    testdata_personvernkontrollert: bool
    gammel_prosess_stengt: bool
    gruppe_godkjent_forste_kall: bool


@dataclass(frozen=True)
class ForsteKallPlan:
    """Kun en beregning – inneholder ikke en brukbar API-tilkobling."""

    modell: str
    maks_reservasjon_ore: int
    tildeling_ore: int
    forventet_rest_etter_reservasjon_ore: int


def kontroller_forste_kall(
    *,
    modell: str,
    avstemming: ManuellAvstemming,
    priser: Kostnadstak,
    kontroller: ManuelleKontrollpunkter,
) -> ForsteKallPlan:
    """Avvis ukjent pris, manglende attestasjon eller utilstrekkelig reservert beløp.

    Denne funksjonen verken autoriserer eller utfører et modellkall.
    """
    if modell != VEDTATT_MODELL:
        raise Kostnadssperre
    if type(avstemming) is not ManuellAvstemming or type(priser) is not Kostnadstak:
        raise Kostnadssperre
    if type(kontroller) is not ManuelleKontrollpunkter:
        raise Kostnadssperre
    if not all(
        getattr(kontroller, navn) is True
        for navn in (
            "modelltilgang_kontrollert",
            "makspriser_kontrollert",
            "teams_og_faktura_avstemt",
            "testdata_personvernkontrollert",
            "gammel_prosess_stengt",
            "gruppe_godkjent_forste_kall",
        )
    ):
        raise Kostnadssperre
    if priser.input_tokens < INNDATABYTES or priser.output_tokens < UTDATA_TOKENS:
        raise Kostnadssperre

    # Hele dokument-/skjemagrensen prises konservativt, også for små testfiler.
    maks_ore = priser.ore(INNDATABYTES, UTDATA_TOKENS)
    if maks_ore > avstemming.tildeling_ore:
        raise Kostnadssperre
    return ForsteKallPlan(
        modell=modell,
        maks_reservasjon_ore=maks_ore,
        tildeling_ore=avstemming.tildeling_ore,
        forventet_rest_etter_reservasjon_ore=avstemming.tildeling_ore - maks_ore,
    )
