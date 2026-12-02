"""Terminaløvelse for AD-6, uten API-nøkkel eller nettverk."""

import sys
from decimal import Decimal

from app.models.api import ApiAdapter
from app.models.budget import Kostnadssperre, Kostnadstak, simulert_tildeling
from app.models.contracts import Modellgrunnlag


class Terminal:
    def isatty(self) -> bool:
        return sys.stdin.isatty()

    def les(self, ledetekst: str) -> str:
        return input(ledetekst)


def _falsk_transport(*args):
    return 200, (
        b'{"status":"completed","output":[{"type":"message","content":[{"type":"output_text",'
        b'"text":"{\\"kompetansekrav\\":[],\\"ansettelsesvilkar\\":[]}"}]}]}'
    )


def main() -> int:
    try:
        with simulert_tildeling(Terminal()) as budsjett:
            tak = Kostnadstak(
                16_000, 2_000, Decimal("0.25"), Decimal(2), Decimal(11), Decimal("1.25")
            )
            adapter = ApiAdapter(
                "fiktiv-nokkel",
                "fiktiv-modell",
                budsjett,
                kostnadstak=tak,
                transport=_falsk_transport,
            )
            adapter.analyser(Modellgrunnlag("Fiktiv CV", "Fiktiv annonse", "Stilling", "Firma"))
            print("Simulert reservasjon og ett falskt transportkall gjennomført.")
    except (Kostnadssperre, EOFError, KeyboardInterrupt):
        print("Simulert tildeling eller reservasjon ble avvist.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
