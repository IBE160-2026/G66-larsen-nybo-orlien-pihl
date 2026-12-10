"""Steg 2: gap-analysen (story 2.6–2.8, 3.4) og mottak av skjemaet derfra."""

from collections.abc import Mapping

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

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
from app.routes import lagring
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import (
    CSRF_COOKIE,
    Okt,
    Okter,
    Sekvenslagring,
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
_UTDATERT = "Siden er utdatert. Oppdater siden før du lagrer svarene igjen."  # JSON-svaret
# HTML-svaret viser allerede gjeldende tilstand, og en oppdatering ville sendt det samme skjemaet
_UTDATERT_SIDE = (
    "Siden er utdatert. Her ser du det som er lagret. Kontroller svarene og valget før du "
    "fortsetter."
)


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
    svarlagring: Sekvenslagring | None = None,
    neste_sekvens: int = 1,
    lagringsfeil: str = "",
    modellfeil: str = "",
    forsok_id: str | None = None,
    erstatt: str = "",
    bekreftet_erstatning: str = "",
    endre: bool = False,
    bekreft_visning: str = "",
    bekreft_sekvens: int = 0,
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
            and not (svarfeil or har_feltfeil or modellfeil or erstatt or endre or lagringsfeil),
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
            "har_feltfeil": har_feltfeil,
            # Autolagringen gjelder også tekstvalget, så den er på uten svarfelt (story 3.4)
            "svar_url": SVAR_URL if svarlagring is not None else None,
            "svar_visning": svarlagring.visning if svarlagring is not None else None,
            "svar_sekvens": neste_sekvens,
            "lagringsfeil": lagringsfeil,
            "lagringsmelding": lagring.LAGRINGSFEIL,
            "modellfeil": modellfeil,
            "forsok_id": forsok_id,
            "erstatt": erstatt,
            "bekreftet_erstatning": bekreftet_erstatning,
            "endre": endre,
            "bekreft_visning": bekreft_visning,
            "bekreft_sekvens": bekreft_sekvens,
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
    erstatt: str = "",
    bekreftet_erstatning: str = "",
    endre: bool = False,
    status: int | None = None,
) -> Response:
    """Steg 2 slik økten er nå. Kalles med øktlåsen holdt. `endre` viser dialogen «Endre CV eller
    annonse», bundet til svarvisningen og sekvensen som er lagret nå.
    """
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
        erstatt=erstatt,
        bekreftet_erstatning=bekreftet_erstatning,
        endre=endre,
        bekreft_visning=okt.arbeid.svarlagring.visning,
        bekreft_sekvens=okt.arbeid.svarlagring.sist_lagret,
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


@router.get("/gap-analyse", response_class=HTMLResponse)
async def gap_analyse_side(request: Request) -> Response:
    """Vent kort på en innsending som nettleseren markerte før reload."""

    def hent(okt: Okt) -> Sekvenslagring | Response:
        if okt.arbeid.analysert is None:
            return RedirectResponse("/", status_code=303)
        return okt.arbeid.svarlagring

    return await lagring.vis_etter_lagring(
        request,
        cookie=VENTER_COOKIE,
        sti="/gap-analyse",
        hent=hent,
        vis=lambda okt, neste_sekvens, feil: vis_okt(
            request,
            okt,
            neste_sekvens=neste_sekvens,
            lagringsfeil=feil,
            endre="endre" in request.query_params,
        ),
    )


def motta_svar(okter: Okter, okt: Okt, data: dict) -> None:
    """Sekvens- og svarkontrollen for skjemaet i steg 2. Kalles med øktlåsen holdt.

    Gyldige svar og tekstvalg lagres. Uten tekstvalg i innsendingen beholdes det lagrede valget.
    """
    arbeid = okt.arbeid
    tekstvalg = data.get("tekstvalg", arbeid.tekstvalg)

    def bruk(svar: dict[str, str]) -> None:
        arbeid.svar = svar
        arbeid.tekstvalg = tekstvalg

    lagring.motta(
        okter,
        okt,
        arbeid.svarlagring,
        data,
        (data.get("svar"), data.get("tekstvalg")),
        gyldig_naa=arbeid.analysert is not None and tekstvalg in TEKSTVALG,
        valider=lambda: valider_svar(arbeid.analysert.analyse, data.get("svar")),
        bruk=bruk,
    )


@router.post(SVAR_URL)
async def lagre_svar(request: Request) -> Response:
    okter = request.app.state.okter
    som_json = lagring.er_json(request)
    okt = finn_okt(request)
    if okt is None:
        return JSONResponse({}, status_code=401) if som_json else til_innlogging()
    try:
        data = await lagring.les_innsending(request, som_json)
    except lagring.LESEFEIL:
        if som_json:
            return JSONResponse({"melding": lagring.LAGRINGSFEIL}, status_code=400)
        # For stort eller uleselig, så CSRF-tokenet kan ikke kontrolleres
        return avvis_csrf(request)

    with okter.las:
        if finn_okt(request) is not okt:
            return JSONResponse({}, status_code=401) if som_json else til_innlogging()
        token = data.get("csrf")
        if not isinstance(token, str) or not csrf_gyldig(request, token):
            return (
                JSONResponse({"melding": lagring.LAGRINGSFEIL}, status_code=403)
                if som_json
                else avvis_csrf(request)
            )
        try:
            motta_svar(okter, okt, data)
        except lagring.UtdatertSkjema:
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
