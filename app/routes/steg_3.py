"""Steg 3: teksten og det den bygger på (story 3.1 og 3.2)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.requests import ClientDisconnect

from app import application
from app.gap_analyse import UgyldigSvar
from app.models.budget import Kostnadssperre, UtilstrekkeligBudsjett
from app.models.contracts import (
    Modellinndatafeil,
    Modellkonfigurasjonsfeil,
    ModelltransportDeaktivert,
)
from app.operasjoner import UgyldigForsok, UgyldigOkt
from app.routes import steg_1, steg_2
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import CSRF_COOKIE, Arbeidsomrade, Okt, csrf_gyldig, finn_okt, sett_cookie

router = APIRouter()

_HANDLING = "tekst"  # navnet på operasjonen


def _vis(request: Request, okt: Okt) -> HTMLResponse:
    arbeid = okt.arbeid
    stegbytte = arbeid.fokus == application.STEGBYTTE
    arbeid.fokus = ""
    resultat = arbeid.tekst.resultat
    respons = request.app.state.templates.TemplateResponse(
        request,
        "steg_3.html",
        {
            "epost": okt.konto.epost,
            "csrf_token": okt.csrf,
            "resultat": resultat,
            "svar_per_krav": {
                svar.krav_id: svar.svar for svar in resultat.kildegrunnlag.brukersvar
            },
            "fokuser_overskrift": stegbytte,
        },
    )
    sett_cookie(respons, request, CSRF_COOKIE, okt.csrf)
    return respons


def _til_teksten(arbeid: Arbeidsomrade) -> RedirectResponse:
    arbeid.fokus = application.STEGBYTTE
    return RedirectResponse(steg_2.TEKST_URL, status_code=303)


def _utdatert(request: Request, okt: Okt) -> Response:
    """Uten analyse finnes ikke steg 2 lenger, så meldingen vises på steg 1."""
    if okt.arbeid.analysert is None:
        return steg_1.vis_utdatert(request, okt)
    return steg_2.vis_utdatert(request, okt)


@router.get(steg_2.TEKST_URL, response_class=HTMLResponse)
def tekst_side(request: Request) -> Response:
    """Viser teksten slik den er. Teller ikke som aktivitet og kaller aldri modellen."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging()
        if okt.arbeid.tekst is None:
            sti = "/gap-analyse" if okt.arbeid.analysert else "/"
            return RedirectResponse(sti, status_code=303)
        return _vis(request, okt)


@router.post(steg_2.TEKST_URL, response_class=HTMLResponse)
async def lag_tekst(request: Request) -> Response:
    """«Lag tekst» og «Prøv igjen». Hele skjemaet følger med, så siste redigering brukes (AD-4)."""
    okter = request.app.state.okter
    operasjoner = request.app.state.operasjoner
    modell = request.app.state.modell
    okt = finn_okt(request)
    if okt is None:
        return til_innlogging()
    try:
        data = await steg_2.les_svar(request, som_json=False)
    except ValueError:  # for stort eller uleselig, så CSRF-tokenet kan ikke kontrolleres
        return avvis_csrf(request)
    except ClientDisconnect:
        return Response(status_code=400)

    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging()
        if not csrf_gyldig(request, data.get("csrf")):
            return avvis_csrf(request)
        if request.app.state.settings.mode == "api" and not okt.leverandor_bekreftet:
            return avvis_csrf(request)
        if "tekstvalg" not in data:
            return _utdatert(request, okt)
        try:
            steg_2.motta_svar(okter, okt, data)
        except steg_2.UtdatertSkjema:
            return _utdatert(request, okt)
        except UgyldigSvar as feil:
            return steg_2.vis_ugyldig_svar(request, okt, data, feil)

        grunnlag = application.tekstgrunnlag(okt.arbeid)
        if okt.arbeid.tekst is not None and okt.arbeid.tekst.grunnlag == grunnlag:
            return _til_teksten(okt.arbeid)
        if modell is None:
            return steg_2.vis_okt(
                request, okt, status=502, modellfeil=application.MODELL_IKKE_SATT_OPP
            )
        forsok_id = data.get("forsok_id")
        if forsok_id is not None:
            try:
                feilet = operasjoner.valider_forsok(okt, _HANDLING, forsok_id)
            except UgyldigForsok:
                return _utdatert(request, okt)
            if feilet.noekkel != grunnlag:
                forsok_id = None  # endrede svar eller valg er nye inndata, med sitt eget kall
        revisjon = okt.revisjon

    try:
        operasjon = await operasjoner.kjor_asynkront(
            okt,
            _HANDLING,
            grunnlag,
            lambda: application.lag_tekst(grunnlag, modell),
            forventet_revisjon=revisjon,
            forsok_id=forsok_id,
        )
    except (UgyldigOkt, UgyldigForsok):
        with okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging()
            return _utdatert(request, okt)

    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging()
        # Nye svar og nytt tekstvalg øker ikke revisjonen, så grunnlaget sammenlignes også
        if (
            okt.revisjon != revisjon
            or okt.operasjoner.get(_HANDLING) is not operasjon
            or application.tekstgrunnlag(okt.arbeid) != grunnlag
        ):
            return _utdatert(request, okt)
        if operasjon.status == "ferdig":
            okt.arbeid.tekst = operasjon.resultat
            return _til_teksten(okt.arbeid)
        if operasjon.status == "feil":
            match operasjon.feil:
                case TimeoutError():
                    status, melding = (
                        503,
                        (
                            application.INGEN_SVAR
                            if request.app.state.settings.mode == "mock"
                            else application.API_TIDSFRISTFEIL
                        ),
                    )
                case ModelltransportDeaktivert():
                    status, melding = 503, application.API_DEAKTIVERT
                case UtilstrekkeligBudsjett():
                    status, melding = 503, application.BUDSJETT_OPPBRUKT
                case Kostnadssperre():
                    status, melding = 503, application.KOSTNADSFEIL
                case Modellinndatafeil():
                    status, melding = 422, application.MODELLINNDATAFEIL
                case Modellkonfigurasjonsfeil():
                    status, melding = 502, application.MODELL_IKKE_SATT_OPP
                case application.UgyldigModellresultat():
                    status, melding = 502, application.TEKSTFEIL
                case _:
                    status, melding = 502, application.INGEN_SVAR
            return steg_2.vis_okt(
                request, okt, status=status, modellfeil=melding, forsok_id=operasjon.forsok_id
            )
        return _utdatert(request, okt)
