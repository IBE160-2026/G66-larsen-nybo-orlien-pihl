"""Modelloperasjoner uten dupliserte kall og uten sene svar (story 1.9, FR-23, FR-30).

Mekanismen tar et kall som parameter og kjenner ikke modellen. Låsen holdes bare mens tilstanden
leses eller skrives, aldri mens modellen svarer. Et svar publiseres atomisk, og bare hvis økten
er aktiv, operasjonen fortsatt er den gjeldende, inndataene har samme revisjon og tidsavbruddet
ikke er gått ut.
"""

import asyncio
import secrets
import threading
from collections.abc import Callable, Hashable
from concurrent.futures import Future
from dataclasses import dataclass, field
from typing import Any, Literal

from app.models.contracts import Modellkonfigurasjonsfeil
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
    _asynkront_ferdig: Future[None] = field(default_factory=Future, repr=False)

    def varsle_ferdig(self) -> None:
        self._ferdig.set()
        self._asynkront_ferdig.set_result(None)

    def ugyldiggjor(self) -> None:
        """Kalles med låsen holdt. En pågående operasjon publiserer aldri etter dette."""
        if self.status == "pagar":
            self.status = "ugyldig"
            self._startet_med = None
            self.varsle_ferdig()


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

        Synkron variant beholdt for regresjonstest av reservasjonsreglene;
        webappen bruker `kjor_asynkront` for ikke-blokkerende operasjoner.
        """
        operasjon, ny = self._reserver(okt, handling, noekkel, forventet_revisjon)
        return self._utfor(okt, operasjon, kall) if ny else self._vent(operasjon)

    def _reserver(
        self, okt: Okt, handling: str, noekkel: Hashable, forventet_revisjon: int | None
    ) -> tuple[Operasjon, bool]:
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
                return gjeldende, False
            return self._ny(okt, handling, noekkel), True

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
        operasjon, ny = self._reserver_forsok(okt, handling, forsok_id, forventet_revisjon)
        return self._utfor(okt, operasjon, kall) if ny else self._vent(operasjon)

    def _reserver_forsok(
        self, okt: Okt, handling: str, forsok_id: str, forventet_revisjon: int | None
    ) -> tuple[Operasjon, bool]:
        with self._okter.las:
            if self._okter.hent(okt.id) is not okt or (
                forventet_revisjon is not None and forventet_revisjon != okt.revisjon
            ):
                raise UgyldigForsok(handling)
            gjeldende = self.valider_forsok(okt, handling, forsok_id)
            if gjeldende.status == "pagar":
                return gjeldende, False
            operasjon = self._ny(okt, handling, gjeldende.noekkel)
            operasjon._startet_med = forsok_id
            return operasjon, True

    async def kjor_asynkront[T](
        self,
        okt: Okt,
        handling: str,
        noekkel: Hashable,
        kall: Callable[[], T],
        *,
        forventet_revisjon: int,
        forsok_id: str | None,
    ) -> Operasjon:
        """Svar ved operasjonens frist, selv om adaptertråden fremdeles jobber."""
        if forsok_id is None:
            operasjon, ny = self._reserver(okt, handling, noekkel, forventet_revisjon)
        else:
            operasjon, ny = self._reserver_forsok(okt, handling, forsok_id, forventet_revisjon)
        if operasjon.status != "pagar":
            return operasjon

        # En løpende adapter beholder sin plass i den begrensede utføreren frem til retur.
        loop = asyncio.get_running_loop()
        jobb = loop.run_in_executor(None, self._utfor, okt, operasjon, kall) if ny else None
        ferdig = asyncio.wrap_future(operasjon._asynkront_ferdig)
        try:
            await asyncio.wait_for(asyncio.shield(ferdig), timeout=self._gjenstaende_tid(operasjon))
        except TimeoutError:
            with self._okter.las:
                if self._er_gjeldende(okt, operasjon):
                    self._fullfor(operasjon, None, TimeoutError())
            if jobb is not None:
                jobb.cancel()  # fjerner jobben hvis den fortsatt står i kø
        except asyncio.CancelledError:
            if jobb is not None:
                with self._okter.las:
                    if not operasjon._utsending_startet and self._er_gjeldende(okt, operasjon):
                        if forsok_id is None:
                            operasjon.ugyldiggjor()
                        else:
                            self._fullfor(operasjon, None, TimeoutError())
                            operasjon.forsok_id = forsok_id
                        jobb.cancel()
            raise
        return operasjon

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

    def _gjenstaende_tid(self, operasjon: Operasjon) -> float:
        return max(0.0, self._tidsavbrudd - (self._okter.klokke() - operasjon.startet))

    def _vent(self, operasjon: Operasjon) -> Operasjon:
        """Andre forespørsler venter på samme operasjon uten å holde øktlåsen."""
        if operasjon.status == "pagar":
            operasjon._ferdig.wait(self._gjenstaende_tid(operasjon))
        return operasjon

    def _utfor[T](self, okt: Okt, operasjon: Operasjon, kall: Callable[[], T]) -> Operasjon:
        with self._okter.las:
            if operasjon._utsending_startet:
                raise RuntimeError("Modellutsending er allerede startet")
            if not self._er_gjeldende(okt, operasjon):
                operasjon.ugyldiggjor()
                return operasjon
            if self._gjenstaende_tid(operasjon) == 0:
                self._fullfor(operasjon, None, TimeoutError())
                return operasjon
            # Fra dette punktet er kallet startet. Senere avbrudd sperrer publisering.
            operasjon._utsending_startet = True
        try:
            resultat, feil = kall(), None
        except Exception as unntak:
            resultat, feil = None, unntak
        with self._okter.las:
            if not self._er_gjeldende(okt, operasjon):
                operasjon.ugyldiggjor()
            elif self._gjenstaende_tid(operasjon) == 0:
                self._fullfor(operasjon, None, TimeoutError())
            else:
                self._fullfor(operasjon, resultat, feil)
        return operasjon

    @staticmethod
    def _fullfor(operasjon: Operasjon, resultat: Any, feil: Exception | None) -> None:
        operasjon.status = "ferdig" if feil is None else "feil"
        operasjon.resultat = resultat
        if feil is not None:
            feil.__traceback__ = feil.__cause__ = feil.__context__ = None
            operasjon.feil = feil
            if not isinstance(feil, Modellkonfigurasjonsfeil):
                operasjon.forsok_id = secrets.token_urlsafe(16)
        operasjon._startet_med = None
        operasjon.varsle_ferdig()

    def _er_gjeldende(self, okt: Okt, operasjon: Operasjon) -> bool:
        return (
            operasjon.status == "pagar"
            and self._okter.hent(okt.id) is okt
            and okt.operasjoner.get(operasjon.handling) is operasjon
            and operasjon.revisjon == okt.revisjon
        )
