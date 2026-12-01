"""Steg 2: gap-analysen (story 2.6–2.8)."""

from collections.abc import Mapping

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app import application
from app.gap_analyse import (
    SVAR_FOR_LANGT,
    SVARGRENSE,
    SVARGRENSE_VISNING,
    GapAnalyse,
    UgyldigSvar,
    normaliser_svarlinjer,
)
from app.routes.pages import til_innlogging
from app.sessions import CSRF_COOKIE, Okt, csrf_token, finn_okt, sett_cookie

router = APIRouter()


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
        },
        status_code=422 if svarfeil else 200,
    )
    sett_cookie(respons, request, CSRF_COOKIE, token)
    return respons


@router.get("/gap-analyse", response_class=HTMLResponse)
def gap_analyse_side(request: Request) -> Response:
    """Analysen som ligger i økten. Ingen modellkall, og visningen teller ikke som aktivitet."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging(request)
        analysert = okt.arbeid.analysert
        if analysert is None:
            return RedirectResponse("/", status_code=303)
        # Bruk fokus bare ved stegbytte, ikke ved sideoppdatering.
        stegbytte = okt.arbeid.fokus == application.STEGBYTTE
        okt.arbeid.fokus = ""
        return vis_steg_2(
            request,
            analysert.analyse,
            okt=okt,
            demosvar=application.demosvar(analysert.analyse),
            endre_url="/",
            eksempelmerknad=analysert.scenario.merknad if analysert.scenario else None,
            fokuser_overskrift=stegbytte,
        )
