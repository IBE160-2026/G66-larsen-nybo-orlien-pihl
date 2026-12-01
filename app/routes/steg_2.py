"""Steg 2: gap-analysen (story 2.6–2.8) og mottak av skjemaet derfra."""

import asyncio
import json
from collections.abc import Mapping
from urllib.parse import parse_qsl

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.requests import ClientDisconnect

from app import application
from app.gap_analyse import (
    SVAR_FOR_LANGT,
    SVARGRENSE,
    SVARGRENSE_VISNING,
    GapAnalyse,
    UgyldigSvar,
    normaliser_svarlinjer,
    valider_svar,
)
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import (
    CSRF_COOKIE,
    Okt,
    Okter,
    Svarlagring,
    csrf_gyldig,
    csrf_token,
    finn_okt,
    sett_cookie,
)
from app.soknadstekst import STANDARDVALG, TEKSTVALG

router = APIRouter()

SVAR_URL = "/gap-analyse/svar"
TEKST_URL = "/tekst"  # «Lag tekst» og steg 3
VENTER_COOKIE = "steg2_venter"
VENTETID = 3.0
LAGRINGSFEIL = (
    "Endringen er ikke lagret ennå. Vent litt før du går videre eller laster siden på nytt."
)
_UTDATERT = "Siden er utdatert. Oppdater siden før du lagrer svarene igjen."  # JSON-svaret
# HTML-svaret viser allerede gjeldende tilstand, og en oppdatering ville sendt det samme skjemaet
_UTDATERT_SIDE = (
    "Siden er utdatert. Her ser du det som er lagret. Kontroller svarene og valget før du "
    "fortsetter."
)


class UtdatertSkjema(Exception):
    """Skjemaet stammer fra en eldre visning eller innsending, eller har et ukjent tekstvalg."""


def vis_steg_2(
    request: Request,
    analyse: GapAnalyse,
    *,
    okt: Okt | None = None,
    demosvar: Mapping[str, tuple[str, ...]] | None = None,
    svar: Mapping[str, str] | None = None,
    endre_url: str | None = None,
    steg_3_url: str | None = None,
    tekstvalg: str = STANDARDVALG,
    eksempelmerknad: str | None = None,
    svarfeil: UgyldigSvar | None = None,
    fokuser_overskrift: bool = False,
    svarlagring: Svarlagring | None = None,
    neste_sekvens: int = 1,
    lagringsfeil: str = "",
    modellfeil: str = "",
    forsok_id: str | None = None,
    status: int | None = None,
) -> HTMLResponse:
    """Vis bare en godkjent analyse. Handlingsadresser kommer fra søknadsflyten."""
    normaliserte_svar = {
        krav_id: normaliser_svarlinjer(tekst) for krav_id, tekst in (svar or {}).items()
    }
    har_feltfeil = any(
        len(normaliserte_svar.get(krav.id, "")) > SVARGRENSE for krav in analyse.mangler
    )
    token = okt.csrf if okt is not None else csrf_token(request)
    respons = request.app.state.templates.TemplateResponse(
        request,
        "steg_2.html",
        {
            "analyse": analyse,
            "epost": okt.konto.epost if okt else None,
            "csrf_token": token,
            "svar": normaliserte_svar,
            "demosvar": demosvar or {},
            "fokuser_overskrift": fokuser_overskrift
            and not (svarfeil or har_feltfeil or modellfeil),
            "svargrense": SVARGRENSE,
            "svargrense_visning": SVARGRENSE_VISNING,
            "varselgrense": (SVARGRENSE * 9 + 9) // 10,
            "grensemelding": SVAR_FOR_LANGT,
            "endre_url": endre_url,
            "steg_3_url": steg_3_url,
            "tekst_url": TEKST_URL,
            "tekstvalg": tekstvalg,
            "eksempelmerknad": eksempelmerknad,
            "svarfeil": svarfeil,
            # Uten manglende krav finnes det ingen svar å lagre underveis
            "svar_url": SVAR_URL if svarlagring is not None and analyse.mangler else None,
            "svar_visning": svarlagring.visning if svarlagring is not None else None,
            "svar_sekvens": neste_sekvens,
            "lagringsfeil": lagringsfeil,
            "lagringsmelding": LAGRINGSFEIL,
            "modellfeil": modellfeil,
            "forsok_id": forsok_id,
        },
        status_code=status or (422 if svarfeil else 200),
    )
    sett_cookie(respons, request, CSRF_COOKIE, token)
    return respons


def vis_okt(
    request: Request,
    okt: Okt,
    *,
    neste_sekvens: int | None = None,
    lagringsfeil: str = "",
    svarfeil: UgyldigSvar | None = None,
    innsendt: dict[str, str] | None = None,
    tekstvalg: str | None = None,
    modellfeil: str = "",
    forsok_id: str | None = None,
    status: int | None = None,
) -> Response:
    """Steg 2 slik økten er nå. Kalles med øktlåsen holdt."""
    analysert = okt.arbeid.analysert
    if analysert is None:
        return RedirectResponse("/", status_code=303)
    stegbytte = okt.arbeid.fokus == application.STEGBYTTE
    okt.arbeid.fokus = ""
    return vis_steg_2(
        request,
        analysert.analyse,
        okt=okt,
        svar=okt.arbeid.svar if innsendt is None else innsendt,
        tekstvalg=tekstvalg or okt.arbeid.tekstvalg,
        steg_3_url=TEKST_URL if okt.arbeid.tekst else None,
        demosvar=application.demosvar(analysert.analyse),
        endre_url="/",
        eksempelmerknad=analysert.scenario.merknad if analysert.scenario else None,
        fokuser_overskrift=stegbytte,
        svarlagring=okt.arbeid.svarlagring,
        neste_sekvens=neste_sekvens or okt.arbeid.svarlagring.sist_mottatt + 1,
        lagringsfeil=lagringsfeil,
        svarfeil=svarfeil,
        modellfeil=modellfeil,
        forsok_id=forsok_id,
        status=status,
    )


def vis_utdatert(request: Request, okt: Okt) -> Response:
    return vis_okt(request, okt, svarfeil=UgyldigSvar(_UTDATERT_SIDE), status=409)


def vis_ugyldig_svar(request: Request, okt: Okt, data: dict, feil: UgyldigSvar) -> Response:
    """Det brukeren skrev og valgte, står igjen i skjemaet."""
    visbare_svar = {k: v for k, v in data["svar"].items() if isinstance(v, str)}
    return vis_okt(
        request, okt, innsendt=visbare_svar, tekstvalg=data.get("tekstvalg"), svarfeil=feil
    )


def _sekvens(verdi: object) -> int:
    if isinstance(verdi, str) and len(verdi) <= 12 and verdi.isascii() and verdi.isdecimal():
        return int(verdi)
    return 0


@router.get("/gap-analyse", response_class=HTMLResponse)
async def gap_analyse_side(request: Request) -> Response:
    """Vent kort på en innsending som nettleseren markerte før reload."""
    okter = request.app.state.okter
    visning, _, tall = request.cookies.get(VENTER_COOKIE, "").partition(".")
    ventet_sekvens = _sekvens(tall)
    loop = asyncio.get_running_loop()
    frist = loop.time() + VENTETID
    while True:
        with okter.las:
            okt = finn_okt(request)
            if okt is None:
                return til_innlogging()
            if okt.arbeid.analysert is None:
                return RedirectResponse("/", status_code=303)
            lagring = okt.arbeid.svarlagring
            gjenstar = frist - loop.time()
            venter = visning == lagring.visning and ventet_sekvens > lagring.sist_mottatt
            if not venter or gjenstar <= 0:
                uavklart = visning == lagring.visning and ventet_sekvens > lagring.sist_lagret
                svar = vis_okt(
                    request,
                    okt,
                    neste_sekvens=max(lagring.sist_mottatt, ventet_sekvens if venter else 0) + 1,
                    lagringsfeil=LAGRINGSFEIL if uavklart else "",
                )
                if not venter:
                    svar.delete_cookie(VENTER_COOKIE, path="/gap-analyse")
                return svar
            endret = lagring.endret
        try:
            await asyncio.wait_for(asyncio.shield(asyncio.wrap_future(endret)), gjenstar)
        except TimeoutError:
            pass


async def les_svar(request: Request, som_json: bool) -> dict:
    """Motta et begrenset svarsett som JSON, eller som ordinært HTML-skjema."""
    kropp = bytearray()
    async for delkropp in request.stream():
        kropp.extend(delkropp)
        if len(kropp) > 200_000:
            raise ValueError
    if som_json:
        data = json.loads(kropp)
        if not isinstance(data, dict):
            raise ValueError
        return data
    felter = dict(parse_qsl(kropp.decode(), keep_blank_values=True, max_num_fields=512))
    return {
        **felter,
        "svar": {
            navn[5:-1]: verdi
            for navn, verdi in felter.items()
            if navn.startswith("svar[") and navn.endswith("]")
        },
    }


def motta_svar(okter: Okter, okt: Okt, data: dict) -> None:
    """Sekvens- og svarkontrollen for skjemaet i steg 2. Kalles med øktlåsen holdt.

    Gyldige svar og tekstvalg lagres. Samme sekvens med likt innhold er et duplikat, f.eks. et
    dobbeltklikk uten JavaScript: det endrer ingenting og teller ikke som aktivitet.
    """
    arbeid = okt.arbeid
    lagring = arbeid.svarlagring
    sekvens = _sekvens(data.get("sekvens"))
    # Uten tekstvalg i innsendingen beholdes det lagrede valget
    tekstvalg = data.get("tekstvalg", arbeid.tekstvalg)
    innhold = (data.get("svar"), data.get("tekstvalg"))
    duplikat = sekvens == lagring.sist_mottatt and innhold == lagring.sist_innhold
    if (
        arbeid.analysert is None
        or data.get("visning") != lagring.visning
        or tekstvalg not in TEKSTVALG
        or not (duplikat or sekvens > lagring.sist_mottatt)
    ):
        raise UtdatertSkjema()

    lagring.sist_mottatt = sekvens
    lagring.sist_innhold = innhold
    try:
        svar = valider_svar(arbeid.analysert.analyse, data.get("svar"))
    except UgyldigSvar:
        lagring.varsle()
        raise
    if duplikat:
        return
    arbeid.svar = svar
    arbeid.tekstvalg = tekstvalg
    okter.registrer_aktivitet(okt)
    lagring.sist_lagret = sekvens
    lagring.varsle()


@router.post(SVAR_URL)
async def lagre_svar(request: Request) -> Response:
    okter = request.app.state.okter
    som_json = request.headers.get("content-type", "").split(";")[0] == "application/json"
    okt = finn_okt(request)
    if okt is None:
        return JSONResponse({}, status_code=401) if som_json else til_innlogging()
    try:
        data = await les_svar(request, som_json)
    except (ValueError, RecursionError, ClientDisconnect):
        return JSONResponse({"melding": LAGRINGSFEIL}, status_code=400)

    with okter.las:
        if finn_okt(request) is not okt:
            return JSONResponse({}, status_code=401) if som_json else til_innlogging()
        token = data.get("csrf")
        if not isinstance(token, str) or not csrf_gyldig(request, token):
            return (
                JSONResponse({"melding": LAGRINGSFEIL}, status_code=403)
                if som_json
                else avvis_csrf(request)
            )
        try:
            motta_svar(okter, okt, data)
        except UtdatertSkjema:
            if som_json:
                return JSONResponse({"melding": _UTDATERT}, status_code=409)
            return vis_utdatert(request, okt)
        except UgyldigSvar as feil:
            if som_json:
                return JSONResponse(
                    {"melding": str(feil), "krav_id": feil.krav_id}, status_code=422
                )
            return vis_ugyldig_svar(request, okt, data, feil)
        return (
            Response(status_code=204)
            if som_json
            else RedirectResponse("/gap-analyse", status_code=303)
        )
