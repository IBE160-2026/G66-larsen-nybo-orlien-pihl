"""Manuell tallkontroll før en eventuell autorisert modelltest.

Inneholder ingen API-nøkkel, transport eller automatisk serveropplåsing.
Tallene må komme fra en separat kontrollert Teams-/leverandøravstemming.
"""

from dataclasses import dataclass

from app.models.budget import GRUPPE_GRENSE, Kostnadssperre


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
        """Resten av gruppens ramme etter bruk, uavklart og tildeling."""
        return GRUPPE_GRENSE - (
            self.tildeling_ore + self.dokumentert_brukt_ore + self.uavklart_ore
        )


def kontroller_avstemming(
    tildeling_ore: int, dokumentert_brukt_ore: int, uavklart_ore: int
) -> ManuellAvstemming:
    """Valider tall – ikke tildel et budsjett og ikke start en server."""
    return ManuellAvstemming(tildeling_ore, dokumentert_brukt_ore, uavklart_ore)
