"""Manuell tallkontroll før en eventuell autorisert modelltest.

Inneholder ingen API-nøkkel, transport eller automatisk serveropplåsing.
Tallene må komme fra en separat kontrollert Teams-/leverandøravstemming.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from app.models.budget import GRUPPE_GRENSE, Budsjett, Kostnadssperre
from app.terminaloppstart import sperret_serverlevetid


@dataclass(frozen=True)
class ManuellAvstemming:
    """Et eksplisitt kontrollert øyeblikksbilde i hele øre."""

    tildeling_ore: int
    dokumentert_brukt_ore: int
    uavklart_ore: int

    def __post_init__(self) -> None:
        belop = (self.tildeling_ore, self.dokumentert_brukt_ore, self.uavklart_ore)
        if (
            any(type(tall) is not int or tall < 0 for tall in belop)
            or self.tildeling_ore == 0
            or sum(belop) > GRUPPE_GRENSE
        ):
            raise Kostnadssperre

    @property
    def gjenstaende_fellesramme_ore(self) -> int:
        """Resten av gruppens ramme etter bruk, uavklart og tildeling.

        Testet rapporteringsberegning; brukes ikke til å autorisere live-kall.
        """
        return GRUPPE_GRENSE - (self.tildeling_ore + self.dokumentert_brukt_ore + self.uavklart_ore)


def kontroller_avstemming(
    tildeling_ore: int, dokumentert_brukt_ore: int, uavklart_ore: int
) -> ManuellAvstemming:
    """Offline-testhjelper for validering av hele øre; ingen live-tildeling."""
    return ManuellAvstemming(tildeling_ore, dokumentert_brukt_ore, uavklart_ore)


@contextmanager
def simulert_avstemt_serverlevetid(avstemming: ManuellAvstemming) -> Iterator[Budsjett]:
    """Kun offline-øvelse: bind testtildelingen til levetid og OS-lås.

    Beholdt som kontrollert testhjelper for #147 og budsjettregresjoner.
    Starter ingen app eller nettverk. Skal ikke brukes som live-autorisering.
    """
    if type(avstemming) is not ManuellAvstemming:
        raise Kostnadssperre
    with sperret_serverlevetid() as budsjett:
        budsjett._tildel(
            avstemming.tildeling_ore,
            avstemming.dokumentert_brukt_ore,
            avstemming.uavklart_ore,
        )
        yield budsjett
