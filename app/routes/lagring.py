"""Det steg 2 og 3 har felles når nettleseren lagrer underveis (story 1.8, AD-4).

Hver visning har en stigende sekvens. Serveren tar bare imot en innsending for gjeldende visning
og med høyere sekvens enn sist mottatt, så en sen eller utdatert lagring aldri overskriver en
nyere. En omlasting rett etter siste redigering venter kort på kvitteringen.
"""

import asyncio
import json
from collections.abc import Callable
from urllib.parse import parse_qsl

from fastapi import Request
from fastapi.responses import Response
from starlette.requests import ClientDisconnect

from app.routes.pages import til_innlogging
from app.sessions import Okt, Okter, Sekvenslagring, finn_okt

VENTETID = 3.0
MAKS_KROPP = 200_000  # byte
LAGRINGSFEIL = (
    "Endringen er ikke lagret ennå. Vent litt før du går videre eller laster siden på nytt."
)
# Det nettleseren kan ha feil i, så den kan velge mellom 400 og en melding om innholdet
LESEFEIL = (ValueError, RecursionError, ClientDisconnect)


class UtdatertSkjema(Exception):
    """Innsendingen stammer fra en eldre visning eller sekvens, eller passer ikke til tilstanden."""


def er_json(request: Request) -> bool:
    return request.headers.get("content-type", "").split(";")[0] == "application/json"


def les_sekvens(verdi: object) -> int:
    if isinstance(verdi, str) and len(verdi) <= 12 and verdi.isascii() and verdi.isdecimal():
        return int(verdi)
    return 0


async def les_innsending(request: Request, som_json: bool) -> dict:
    """Mottar en begrenset innsending som JSON, eller som ordinært HTML-skjema.

    Skjemafeltene gis som de er. Feltene `svar[<krav>]` samles i `svar`, så JSON og skjema får
    samme form.
    """
    kropp = bytearray()
    async for delkropp in request.stream():
        kropp.extend(delkropp)
        if len(kropp) > MAKS_KROPP:
            raise ValueError
    if som_json:
        data = json.loads(kropp)
        if not isinstance(data, dict):
            raise ValueError
        return data
    felter = dict(
        parse_qsl(kropp.decode(), keep_blank_values=True, max_num_fields=512, errors="strict")
    )
    return {
        **felter,
        "svar": {
            navn[5:-1]: verdi
            for navn, verdi in felter.items()
            if navn.startswith("svar[") and navn.endswith("]")
        },
    }


def motta[T](
    okter: Okter,
    okt: Okt,
    lagring: Sekvenslagring,
    data: dict,
    innhold: object,
    *,
    gyldig_naa: bool,
    valider: Callable[[], T],
    bruk: Callable[[T], None],
) -> None:
    """Sekvenskontrollen for en lagring. Kalles med øktlåsen holdt.

    En gyldig innsending lagres. Samme sekvens med likt innhold er et duplikat, f.eks. et
    dobbeltklikk uten JavaScript: det endrer ingenting og teller ikke som aktivitet. En ugyldig
    innsending lagres ikke, men tar likevel sekvensen, så en eldre innsending ikke kommer etter.
    """
    sekvens = les_sekvens(data.get("sekvens"))
    duplikat = sekvens == lagring.sist_mottatt and innhold == lagring.sist_innhold
    if (
        not gyldig_naa
        or data.get("visning") != lagring.visning
        or not (duplikat or sekvens > lagring.sist_mottatt)
    ):
        raise UtdatertSkjema()

    lagring.sist_mottatt = sekvens
    lagring.sist_innhold = innhold
    try:
        verdi = valider()
    except ValueError:
        lagring.varsle()
        raise
    if duplikat:
        return
    bruk(verdi)
    okter.registrer_aktivitet(okt)
    lagring.sist_lagret = sekvens
    lagring.varsle()


async def vis_etter_lagring(
    request: Request,
    *,
    cookie: str,
    sti: str,
    hent: Callable[[Okt], Sekvenslagring | Response],
    vis: Callable[[Okt, int, str], Response],
) -> Response:
    """Vent kort på en innsending som nettleseren markerte før omlastingen, og vis siden.

    `hent` gir lagringen siden hører til, eller et svar hvis siden ikke kan vises. `vis` får
    neste sekvens og en eventuell lagringsfeil. Er ikke innsendingen mottatt innen fristen, vises
    det som er lagret, med feilen.
    """
    okter = request.app.state.okter
    visning, _, tall = request.cookies.get(cookie, "").partition(".")
    ventet_sekvens = les_sekvens(tall)
    loop = asyncio.get_running_loop()
    frist = loop.time() + VENTETID
    while True:
        with okter.las:
            okt = finn_okt(request)
            if okt is None:
                return til_innlogging()
            lagring = hent(okt)
            if isinstance(lagring, Response):
                return lagring
            gjenstar = frist - loop.time()
            venter = visning == lagring.visning and ventet_sekvens > lagring.sist_mottatt
            if not venter or gjenstar <= 0:
                uavklart = visning == lagring.visning and ventet_sekvens > lagring.sist_lagret
                svar = vis(
                    okt,
                    max(lagring.sist_mottatt, ventet_sekvens if venter else 0) + 1,
                    LAGRINGSFEIL if uavklart else "",
                )
                if not venter:
                    svar.delete_cookie(cookie, path=sti)
                return svar
            endret = lagring.endret
        try:
            await asyncio.wait_for(asyncio.shield(asyncio.wrap_future(endret)), gjenstar)
        except TimeoutError:
            pass
