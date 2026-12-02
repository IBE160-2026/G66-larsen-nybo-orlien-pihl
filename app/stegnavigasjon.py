"""Stegbytte via stegindikatoren teller som aktivitet og flytter fokus til overskriften (AD-2).

Lenkene i stegindikatoren har `?via=steg`. Mellomvaren registrerer aktiviteten og omdirigerer (303)
til adressen uten parameteren. Siden ligger dermed i nettleserhistorikken uten parameteren, så en
sideoppdatering eller tilbake-knappen teller ikke som aktivitet. Dette er en ren ASGI-mellomvare,
slik at den ikke rører mottaket av opplastinger.
"""

from urllib.parse import parse_qs

from fastapi.responses import RedirectResponse
from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

from app import application
from app.sessions import finn_okt

PARAMETER = "via"
VERDI = "steg"
LENKEPARAMETER = f"?{PARAMETER}={VERDI}"


class Stegnavigasjon:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not _er_stegbytte(scope):
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        okter = request.app.state.okter
        with okter.las:
            okt = finn_okt(request)  # en utløpt økt gir None og kan ikke gjenopprettes
            if okt is not None:
                okter.registrer_aktivitet(okt)
                okt.arbeid.fokus = application.STEGBYTTE
        await RedirectResponse(scope["path"], status_code=303)(scope, receive, send)


def _er_stegbytte(scope: Scope) -> bool:
    if scope["method"] != "GET":
        return False
    parametere = parse_qs(scope["query_string"].decode("latin-1"))
    return parametere.get(PARAMETER) == [VERDI]
