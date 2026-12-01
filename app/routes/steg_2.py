"""Steg 2: gap-analysen (story 2.6–2.8)."""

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
    Svarlagring,
    csrf_gyldig,
    csrf_token,
    finn_okt,
    sett_cookie,
)

router = APIRouter()

SVAR_URL = "/gap-analyse/svar"
VENTER_COOKIE = "steg2_venter"
VENTETID = 3.0
LAGRINGSFEIL = (
    "Endringen er ikke lagret ennå. Vent litt før du går videre eller laster siden på nytt."
)
_UTDATERT = "Siden er utdatert. Oppdater siden før du lagrer svarene igjen."


def vis_steg_2(
    request: Request,
    analyse: GapAnalyse,
    *,
    okt: Okt | None = None,
    demosvar: Mapping[str, tuple[str, ...]] | None = None,
    svar: Mapping[str, str] | None = None,
    endre_url: str | None = None,
    lag_tekst_url: str | None = None,
    tekstvalg: str = "helt_soknadsutkast",
    eksempelmerknad: str | None = None,
    svarfeil: UgyldigSvar | None = None,
    fokuser_overskrift: bool = False,
    svarlagring: Svarlagring | None = None,
    neste_sekvens: int = 1,
    lagringsfeil: str = "",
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
            "fokuser_overskrift": fokuser_overskrift and svarfeil is None and not har_feltfeil,
            "svargrense": SVARGRENSE,
            "svargrense_visning": SVARGRENSE_VISNING,
            "varselgrense": (SVARGRENSE * 9 + 9) // 10,
            "grensemelding": SVAR_FOR_LANGT,
            "endre_url": endre_url,
            "lag_tekst_url": lag_tekst_url,
            "tekstvalg": tekstvalg,
            "eksempelmerknad": eksempelmerknad,
            "svarfeil": svarfeil,
            "svar_url": SVAR_URL if svarlagring is not None else None,
            "svar_visning": svarlagring.visning if svarlagring is not None else None,
            "svar_sekvens": neste_sekvens,
            "lagringsfeil": lagringsfeil,
            "lagringsmelding": LAGRINGSFEIL,
        },
        status_code=422 if svarfeil else 200,
    )
    sett_cookie(respons, request, CSRF_COOKIE, token)
    return respons


def _vis_okt(
    request: Request,
    okt: Okt,
    *,
    neste_sekvens: int = 1,
    lagringsfeil: str = "",
    svarfeil: UgyldigSvar | None = None,
    innsendt: dict[str, str] | None = None,
) -> Response:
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
        demosvar=application.demosvar(analysert.analyse),
        endre_url="/",
        eksempelmerknad=analysert.scenario.merknad if analysert.scenario else None,
        fokuser_overskrift=stegbytte,
        svarlagring=okt.arbeid.svarlagring if analysert.analyse.mangler else None,
        neste_sekvens=neste_sekvens,
        lagringsfeil=lagringsfeil,
        svarfeil=svarfeil,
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
                svar = _vis_okt(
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


async def _les_svar(request: Request, som_json: bool) -> dict:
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


@router.post(SVAR_URL)
async def lagre_svar(request: Request) -> Response:
    okter = request.app.state.okter
    som_json = request.headers.get("content-type", "").split(";")[0] == "application/json"
    okt = finn_okt(request)
    if okt is None:
        return JSONResponse({}, status_code=401) if som_json else til_innlogging()
    try:
        data = await _les_svar(request, som_json)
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
        arbeid = okt.arbeid
        lagring = arbeid.svarlagring
        sekvens = _sekvens(data.get("sekvens"))
        if (
            arbeid.analysert is None
            or data.get("visning") != lagring.visning
            or sekvens <= lagring.sist_mottatt
        ):
            if som_json:
                return JSONResponse({"melding": _UTDATERT}, status_code=409)
            return _vis_okt(
                request,
                okt,
                svarfeil=UgyldigSvar(_UTDATERT),
                neste_sekvens=lagring.sist_mottatt + 1,
            )

        innsendt = data.get("svar")
        lagring.sist_mottatt = sekvens
        try:
            svar = valider_svar(arbeid.analysert.analyse, innsendt)
        except UgyldigSvar as feil:
            lagring.varsle()
            if som_json:
                return JSONResponse(
                    {"melding": str(feil), "krav_id": feil.krav_id}, status_code=422
                )
            visbare_svar = {k: v for k, v in innsendt.items() if isinstance(v, str)}
            return _vis_okt(
                request, okt, innsendt=visbare_svar, svarfeil=feil, neste_sekvens=sekvens + 1
            )
        if svar != arbeid.svar:
            arbeid.svar = svar
            okter.registrer_aktivitet(okt)
        lagring.sist_lagret = sekvens
        lagring.varsle()
        return (
            Response(status_code=204)
            if som_json
            else RedirectResponse("/gap-analyse", status_code=303)
        )
