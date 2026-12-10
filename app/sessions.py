"""Økter i RAM med arbeidsområde og utløp (story 1.6-1.7), og CSRF-vern."""

import secrets
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from concurrent.futures import Future
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from fastapi import Request, Response

from app.accounts import Konto
from app.gap_analyse import GapAnalyse
from app.models.contracts import Mockscenario, Modellgrunnlag, Tekstvalg
from app.soknadstekst import STANDARDVALG, Soknadstekst

if TYPE_CHECKING:
    from app.operasjoner import Operasjon

OKT_COOKIE = "okt"
CSRF_COOKIE = "csrf"
UTLOPSTID = 30 * 60  # sekunder uten aktivitet (FR-23)
_HUSKER_UTLOPTE = 1000  # bare økt-ID-ene, aldri data


@dataclass(frozen=True, repr=False)
class Analysert:
    """En godkjent gap-analyse og grunnlaget den ble laget av."""

    grunnlag: Modellgrunnlag
    scenario: Mockscenario | None  # eksempelgrunnlaget i mock, med merknaden (AD-5)
    analyse: GapAnalyse


@dataclass(frozen=True, repr=False)
class Tekstgrunnlag:
    """Alt en tekst lages av. Brukes som operasjonsnøkkel, så det må være uforanderlig."""

    analysert: Analysert  # har med dokumentgrunnlaget
    svar: tuple[tuple[str, str], ...]  # sortert etter krav-ID
    tekstvalg: Tekstvalg


@dataclass(frozen=True, repr=False)
class LagetTekst:
    """En godkjent tekst og grunnlaget den ble laget av."""

    grunnlag: Tekstgrunnlag
    resultat: Soknadstekst


@dataclass(repr=False)
class Sekvenslagring:
    """Ordner komplette innsendinger i én visning, for svarene og for teksten. Endres bare under
    øktlåsen.
    """

    visning: str = field(default_factory=lambda: secrets.token_urlsafe(16))
    sist_mottatt: int = 0
    sist_lagret: int = 0
    sist_innhold: object = None  # siste mottatte innsending, så et duplikat kan kjennes igjen
    endret: Future[None] = field(default_factory=Future)

    def varsle(self) -> None:
        forrige = self.endret
        self.endret = Future()
        forrige.set_result(None)


@dataclass(repr=False)
class Arbeidsomrade:
    """Brukerens data i økten. Bare i RAM, aldri på disk eller i SQLite (FR-22)."""

    cv: str = ""
    annonse: str = ""
    tittel: str = ""
    arbeidsgiver: str = ""
    stilling_fra: str | None = None  # annonsen stillingsfeltene ble lest fra; None: ikke vist
    pdf_navn: str = ""  # PDF-påminnelsen vises til neste handling
    eksempelstatus: Literal["", "spor", "lagt-inn"] = ""
    fokus: str = ""  # det som får fokus ved neste visning, én gang: et felt eller overskriften
    analysert: Analysert | None = None
    # Grunnlaget analysen ble forkastet fra. Uendret grunnlag gir ikke ny analyse (FR-21).
    forkastet_grunnlag: Modellgrunnlag | None = None
    svar: dict[str, str] = field(default_factory=dict)
    svarlagring: Sekvenslagring = field(default_factory=Sekvenslagring)
    tekstvalg: Tekstvalg = STANDARDVALG
    tekst: LagetTekst | None = None
    # Brukerens redigering av `tekst.resultat.tekst`, ellers None. Den genererte teksten er urørt.
    redigert: str | None = None
    tekstlagring: Sekvenslagring = field(default_factory=Sekvenslagring)  # ny for hver ny tekst


@dataclass(repr=False)
class Okt:
    id: str
    konto: Konto
    sist_aktiv: float
    csrf: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    arbeid: Arbeidsomrade = field(default_factory=Arbeidsomrade)
    leverandor_bekreftet: bool = False
    leverandorgrunnlag: tuple[int, bytes] | None = None
    revisjon: int = 0  # øker når inndata endres og bekreftes
    mottatte_steg_1_post: int = 0
    siste_gyldige_steg_1_post: int = 0
    operasjoner: dict[str, "Operasjon"] = field(default_factory=dict)


class Okter:
    """Alle aktive økter. Serveren starter tomt, så en omstart logger alle ut.

    Klokken er injisert, slik at testene styrer tiden uten å vente. Bare `registrer_aktivitet`
    forlenger en økt: oppslag, sideoppdatering og ferdige modellsvar gjør det aldri.
    """

    def __init__(self, klokke: Callable[[], float] = time.monotonic) -> None:
        self._klokke = klokke
        self.las = threading.RLock()  # deles med modelloperasjonene
        self._okter: dict[str, Okt] = {}
        self._utlopte: OrderedDict[str, None] = OrderedDict()

    def klokke(self) -> float:
        return self._klokke()

    def bekreft_endring(self, okt: Okt) -> None:
        """Endret og bekreftet inndata gjør alle pågående operasjoner ugyldige."""
        with self.las:
            okt.revisjon += 1
            for operasjon in okt.operasjoner.values():
                operasjon.ugyldiggjor()
            okt.operasjoner.clear()

    def ny(self, konto: Konto) -> Okt:
        okt = Okt(id=secrets.token_urlsafe(32), konto=konto, sist_aktiv=self._klokke())
        with self.las:
            self._okter[okt.id] = okt
        return okt

    def hent(self, okt_id: str | None) -> Okt | None:
        """Økten hvis den er aktiv. En utløpt økt slettes før noe returneres."""
        with self.las:
            return self._hent(okt_id, self._klokke())

    def _hent(self, okt_id: str | None, naa: float) -> Okt | None:
        okt = self._okter.get(okt_id) if okt_id else None
        if okt is not None and naa - okt.sist_aktiv >= UTLOPSTID:
            self._fjern(okt.id, utlopt=True)
            return None
        return okt

    def registrer_aktivitet(self, okt: Okt) -> None:
        """Kalles av brukerutløste endringer og stegbytte, ikke av sideoppdatering."""
        with self.las:
            naa = self._klokke()
            if self._hent(okt.id, naa) is okt:
                okt.sist_aktiv = naa

    def er_utlopt(self, okt_id: str | None) -> bool:
        with self.las:
            return bool(okt_id) and okt_id in self._utlopte

    def rydd(self) -> int:
        """Sletter alle utløpte økter, også uten åpen fane. Gir antallet som ble slettet."""
        with self.las:
            naa = self._klokke()
            utlopte = [
                okt_id for okt_id, okt in self._okter.items() if naa - okt.sist_aktiv >= UTLOPSTID
            ]
            for okt_id in utlopte:
                self._fjern(okt_id, utlopt=True)
            return len(utlopte)

    def slett(self, okt_id: str | None) -> None:
        if okt_id:
            with self.las:
                self._fjern(okt_id, utlopt=False)

    def _fjern(self, okt_id: str, *, utlopt: bool) -> None:
        okt = self._okter.pop(okt_id, None)
        if okt is None:
            return
        for operasjon in okt.operasjoner.values():
            operasjon.ugyldiggjor()  # et senere svar publiseres ikke
        okt.operasjoner.clear()
        okt.arbeid.svarlagring.varsle()
        okt.arbeid.tekstlagring.varsle()
        okt.arbeid = Arbeidsomrade()  # slipp referansene til dataene
        if utlopt:
            self._utlopte[okt_id] = None
            while len(self._utlopte) > _HUSKER_UTLOPTE:
                self._utlopte.popitem(last=False)


def finn_okt(request: Request) -> Okt | None:
    """Økten som hører til forespørselen, eller None hvis ingen er innlogget."""
    return request.app.state.okter.hent(request.cookies.get(OKT_COOKIE))


def csrf_token(request: Request) -> str:
    """Tokenet som legges i skjemaet. Innloggede får økttokenet, andre cookie-tokenet."""
    okt = finn_okt(request)
    if okt is not None:
        return okt.csrf
    return request.cookies.get(CSRF_COOKIE) or secrets.token_urlsafe(32)


def csrf_gyldig(request: Request, skjemaverdi: str | None, *, bundet_til_okt: bool = True) -> bool:
    """Sammenligner skjemaverdien med tokenet i økten, som roteres ved hver innlogging.

    Skjema uten økt-handling (innlogging og registrering) sender `bundet_til_okt=False`
    og bruker double-submit-cookie, også om brukeren allerede er innlogget.
    """
    if bundet_til_okt:
        okt = finn_okt(request)
        if okt is None:
            return False
        forventet = okt.csrf
    else:
        forventet = request.cookies.get(CSRF_COOKIE)
    return bool(forventet and skjemaverdi) and secrets.compare_digest(
        forventet.encode(), skjemaverdi.encode()
    )


def sett_cookie(response: Response, request: Request, navn: str, verdi: str) -> None:
    """HttpOnly og SameSite. Secure bare over HTTPS, så den virker lokalt over HTTP."""
    response.set_cookie(
        navn,
        verdi,
        httponly=True,
        samesite="lax",
        secure=request.url.scheme == "https",
        path="/",
    )
