"""Modelloperasjoner uten dupliserte kall og uten sene svar (story 1.9, FR-23, FR-30).

Mekanismen tar et kall som parameter og kjenner ikke modellen. Låsen holdes bare mens tilstanden
leses eller skrives, aldri mens modellen svarer. Et svar publiseres atomisk, og bare hvis økten
er aktiv, operasjonen fortsatt er den gjeldende, inndataene har samme revisjon og tidsavbruddet
ikke er gått ut.
"""

import secrets
import threading
from collections.abc import Callable, Hashable
from dataclasses import dataclass, field
from typing import Any, Literal

from app.sessions import Okt, Okter

TIDSAVBRUDD = 60.0  # sekunder fra start til et svar ikke lenger publiseres

type Status = Literal["pagar", "ferdig", "feil", "ugyldig"]


class UgyldigOkt(Exception):
    """Økten må være aktiv før en ny modelloperasjon kan startes."""


class UgyldigForsok(Exception):
    """Modellforsøket samsvarer ikke med gjeldende operasjon eller revisjon."""


@dataclass(eq=False, repr=False)
class Operasjon:
    handling: str
    noekkel: Hashable
    revisjon: int
    startet: float
    status: Status = "pagar"
    resultat: Any = None
    feil: Exception | None = None
    forsok_id: str | None = None  # engangs-ID for «Prøv igjen», satt når operasjonen feiler
    _startet_med: str | None = None
    _utsending_startet: bool = False
    _ferdig: threading.Event = field(default_factory=threading.Event, repr=False)

    def ugyldiggjor(self) -> None:
        """Kalles med låsen holdt. En pågående operasjon publiserer aldri etter dette."""
        if self.status == "pagar":
            self.status = "ugyldig"
            self._startet_med = None
            self._ferdig.set()


class Operasjoner:
    def __init__(self, okter: Okter, tidsavbrudd: float = TIDSAVBRUDD) -> None:
        self._okter = okter
        self._tidsavbrudd = tidsavbrudd

    def kjor[T](
        self,
        okt: Okt,
        handling: str,
        noekkel: Hashable,
        kall: Callable[[], T],
        *,
        forventet_revisjon: int | None = None,
    ) -> Operasjon:
        """Starter handlingen, eller gir den som allerede pågår eller er ferdig for samme inndata.

        Samme handling to ganger mens den første pågår gir ett modellkall. Uendret inndata etter et
        gyldig resultat gir resultatet på nytt uten nytt kall. En feilet operasjon startes ikke på
        nytt her, men bare med `proev_igjen`.
        """
        with self._okter.las:
            if self._okter.hent(okt.id) is not okt:
                raise UgyldigOkt()
            if forventet_revisjon is not None and forventet_revisjon != okt.revisjon:
                raise UgyldigForsok(handling)
            gjeldende = okt.operasjoner.get(handling)
            if (
                gjeldende is not None
                and gjeldende.noekkel == noekkel
                and gjeldende.revisjon == okt.revisjon
                and gjeldende.status != "ugyldig"
            ):
                del_kall, operasjon = True, gjeldende
            else:
                del_kall, operasjon = False, self._ny(okt, handling, noekkel)
        if del_kall:
            return self._vent(operasjon)
        return self._utfor(okt, operasjon, kall)

    def proev_igjen[T](
        self,
        okt: Okt,
        handling: str,
        forsok_id: str,
        kall: Callable[[], T],
        *,
        forventet_revisjon: int | None = None,
    ) -> Operasjon:
        """Starter høyst ett nytt kall etter en feil. Engangs-ID-en brukes opp ved første bruk."""
        with self._okter.las:
            if self._okter.hent(okt.id) is not okt or (
                forventet_revisjon is not None and forventet_revisjon != okt.revisjon
            ):
                raise UgyldigForsok(handling)
            gjeldende = self.valider_forsok(okt, handling, forsok_id)
            del_kall = gjeldende.status == "pagar"
            operasjon = gjeldende
            if not del_kall:
                operasjon = self._ny(okt, handling, gjeldende.noekkel)
                operasjon._startet_med = forsok_id
        if del_kall:
            return self._vent(operasjon)
        return self._utfor(okt, operasjon, kall)

    def valider_forsok(self, okt: Okt, handling: str, forsok_id: str) -> Operasjon:
        """Kontrollerer en retry før rutens øvrige tilstandsendringer."""
        with self._okter.las:
            gjeldende = okt.operasjoner.get(handling)
            if (
                self._okter.hent(okt.id) is not okt
                or gjeldende is None
                or gjeldende.revisjon != okt.revisjon
                or gjeldende.status not in ("feil", "pagar")
            ):
                raise UgyldigForsok(handling)
            forventet = (
                gjeldende._startet_med if gjeldende.status == "pagar" else gjeldende.forsok_id
            )
            if forventet is None or not secrets.compare_digest(
                forventet.encode(), forsok_id.encode()
            ):
                raise UgyldigForsok(handling)
            return gjeldende

    def _ny(self, okt: Okt, handling: str, noekkel: Hashable) -> Operasjon:
        forrige = okt.operasjoner.get(handling)
        if forrige is not None:
            forrige.ugyldiggjor()
        operasjon = Operasjon(
            handling=handling, noekkel=noekkel, revisjon=okt.revisjon, startet=self._okter.klokke()
        )
        okt.operasjoner[handling] = operasjon
        return operasjon

    def _vent(self, operasjon: Operasjon) -> Operasjon:
        """Andre forespørsler får den samme pågående operasjonen. Låsen slippes mens vi venter."""
        if operasjon.status == "pagar":
            operasjon._ferdig.wait(self._tidsavbrudd)
        return operasjon

    def _utfor[T](self, okt: Okt, operasjon: Operasjon, kall: Callable[[], T]) -> Operasjon:
        with self._okter.las:
            if operasjon._utsending_startet:
                raise RuntimeError("Modellutsending er allerede startet")
            if not self._kan_publiseres(okt, operasjon):
                operasjon.ugyldiggjor()
                return operasjon
            # Fra dette punktet er kallet startet. Senere avbrudd sperrer publisering.
            operasjon._utsending_startet = True
        try:
            resultat, feil = kall(), None
        except Exception as unntak:  # modellkallet kan feile på mange måter
            resultat, feil = None, unntak
        with self._okter.las:
            if self._kan_publiseres(okt, operasjon):
                if feil is None:
                    operasjon.status, operasjon.resultat = "ferdig", resultat
                else:
                    operasjon.status, operasjon.feil = "feil", feil
                    operasjon.forsok_id = secrets.token_urlsafe(16)
            else:
                operasjon.status = "ugyldig"  # det sene svaret forkastes
            operasjon._startet_med = None
            operasjon._ferdig.set()
        return operasjon

    def _kan_publiseres(self, okt: Okt, operasjon: Operasjon) -> bool:
        return (
            operasjon.status == "pagar"
            and self._okter.hent(okt.id) is okt
            and okt.operasjoner.get(operasjon.handling) is operasjon
            and operasjon.revisjon == okt.revisjon
            and self._okter.klokke() - operasjon.startet < self._tidsavbrudd
        )
