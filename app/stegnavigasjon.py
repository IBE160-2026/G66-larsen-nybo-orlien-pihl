"""Stegbytte via stegindikatoren teller som aktivitet og flytter fokus til overskriften (AD-2).

Lenkene til stegene bygges med `steglenke()` og har `?via=steg`. Mellomvaren registrerer aktiviteten
og omdirigerer (303) til samme steg uten parameteren. Siden ligger dermed i nettleserhistorikken
uten parameteren, så en sideoppdatering eller tilbake-knappen teller ikke som aktivitet. Dette er en
ren ASGI-mellomvare, slik at den ikke rører mottaket av opplastinger.

Bare de tre stegsidene behandles. Omdirigeringen går derfor alltid til en fast adresse i appen, og
en lenke som `//annet.nettsted?via=steg` kan ikke sende brukeren videre ut av appen.
"""

from urllib.parse import parse_qs, parse_qsl, urlencode

from fastapi.responses import RedirectResponse
from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

from app import application
from app.sessions import finn_okt

STEGSIDER = frozenset({"/", "/gap-analyse", "/tekst"})
PARAMETER = "via"
VERDI = "steg"
# Sec-Fetch-Site for et klikk i appen eller en adresse brukeren selv har skrevet inn. En lenke eller
# et bilde på en annen side skal ikke kunne holde økten i live.
_EGEN_KILDE = frozenset({"same-origin", "none"})


def steglenke(sti: str) -> str:
    """Adressen til et steg med parameteren som gjør lenken til et stegbytte."""
    skille = "&" if "?" in sti else "?"
    return f"{sti}{skille}{PARAMETER}={VERDI}"


class Stegnavigasjon:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not _er_stegbytte(scope):
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        if _fra_appen(request):
            okter = request.app.state.okter
            with okter.las:
                okt = finn_okt(request)  # en utløpt økt gir None og kan ikke gjenopprettes
                if okt is not None:
                    okter.registrer_aktivitet(okt)
                    okt.arbeid.fokus = application.STEGBYTTE
        await RedirectResponse(_uten_parameter(scope), status_code=303)(scope, receive, send)


def _er_stegbytte(scope: Scope) -> bool:
    if scope["method"] != "GET" or scope["path"] not in STEGSIDER:
        return False
    parametere = parse_qs(scope["query_string"].decode("latin-1"))
    return parametere.get(PARAMETER) == [VERDI]


def _fra_appen(request: Request) -> bool:
    """Nettlesere som ikke sender Sec-Fetch-Site, behandles som før."""
    kilde = request.headers.get("sec-fetch-site")
    return kilde is None or kilde in _EGEN_KILDE


def _uten_parameter(scope: Scope) -> str:
    """Samme steg uten `via`. Andre parametere beholdes."""
    parametere = parse_qsl(scope["query_string"].decode("latin-1"), keep_blank_values=True)
    resten = [(navn, verdi) for navn, verdi in parametere if navn != PARAMETER]
    return f"{scope['path']}?{urlencode(resten)}" if resten else scope["path"]
