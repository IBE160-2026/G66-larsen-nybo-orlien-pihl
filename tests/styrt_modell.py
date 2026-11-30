"""Felles testverktøy: en modelloppgave testen styrer selv (story 1.9).

Epic 2 og Epic 4 bruker denne i stedet for å lage egne. Kallet starter, venter til testen slipper
det, og svarer eller feiler da. Ingen test bruker `sleep`.
"""

import threading

TIMEOUT = 5  # sekunder, bare for at en feilende test ikke skal henge


class StyrtModelloppgave:
    def __init__(self, resultat: object = "svar", feil: Exception | None = None) -> None:
        self.resultat = resultat
        self.feil = feil
        self.antall_kall = 0
        self._startet = threading.Event()
        self._slipp = threading.Event()
        self._las = threading.Lock()

    def __call__(self) -> object:
        with self._las:
            self.antall_kall += 1
        self._startet.set()
        assert self._slipp.wait(TIMEOUT), "testen slapp aldri kallet"
        if self.feil is not None:
            raise self.feil
        return self.resultat

    def vent_til_startet(self) -> None:
        assert self._startet.wait(TIMEOUT), "kallet startet aldri"

    def slipp(self) -> None:
        self._slipp.set()


def i_tradd(funksjon, *argumenter) -> tuple[threading.Thread, list]:
    """Kjører funksjonen i en egen tråd. Resultatet legges i listen når tråden er ferdig."""
    resultat: list = []
    traad = threading.Thread(target=lambda: resultat.append(funksjon(*argumenter)), daemon=True)
    traad.start()
    return traad, resultat
