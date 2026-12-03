"""Steg 3: teksten, med redigering og kopiering (story 3.1–3.4)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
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
from app.routes import lagring, steg_1, steg_2
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import (
    CSRF_COOKIE,
    Arbeidsomrade,
    Okt,
    Okter,
    Sekvenslagring,
    csrf_gyldig,
    finn_okt,
    sett_cookie,
)

router = APIRouter()

_HANDLING = "tekst"  # navnet på operasjonen
LAGRE_URL = "/tekst/lagre"
VENTER_COOKIE = "steg3_venter"
_UTDATERT = "Siden er utdatert. Oppdater siden før du lagrer teksten igjen."  # JSON-svaret
# HTML-svaret viser allerede gjeldende tekst, og en oppdatering ville sendt den samme siden
_UTDATERT_SIDE = (
    "Siden er utdatert. Her ser du teksten som er lagret. Kontroller den før du fortsetter."
)


def _vis(
    request: Request,
    okt: Okt,
    *,
    neste_sekvens: int | None = None,
    lagringsfeil: str = "",
    innsendt: str | None = None,
    brevfeil: str = "",
    utdatert: str = "",
    status: int = 200,
) -> HTMLResponse:
    """Teksten slik økten har den. `innsendt` er en tekst som ikke ble lagret, og står i feltet."""
    arbeid = okt.arbeid
    stegbytte = arbeid.fokus == application.STEGBYTTE
    arbeid.fokus = ""
    resultat = arbeid.tekst.resultat
    brev = application.tekst_i_arket(arbeid) if innsendt is None else innsendt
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
            "brev": brev,
            "lagret": arbeid.redigert is not None and not brevfeil,
            "brevgrense": application.BREVGRENSE,
            "brevgrense_visning": application.BREVGRENSE_VISNING,
            "grensemelding": application.BREV_FOR_LANG,
            "brevfeil": brevfeil,
            "utdatert": utdatert,
            "eldre_tekst": application.er_eldre_tekst(arbeid),
            "lagre_url": LAGRE_URL,
            "visning": arbeid.tekstlagring.visning,
            "sekvens": neste_sekvens or arbeid.tekstlagring.sist_mottatt + 1,
            "lagringsfeil": lagringsfeil,
            "lagringsmelding": lagring.LAGRINGSFEIL,
            "fokuser_overskrift": stegbytte and not (brevfeil or utdatert or lagringsfeil),
        },
        status_code=status,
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
async def tekst_side(request: Request) -> Response:
    """Viser teksten slik den er. Teller ikke som aktivitet og kaller aldri modellen.

    Har nettleseren markert en lagring som ikke er mottatt, venter siden kort på den.
    """

    def hent(okt: Okt) -> Sekvenslagring | Response:
        if okt.arbeid.tekst is None:
            sti = "/gap-analyse" if okt.arbeid.analysert else "/"
            return RedirectResponse(sti, status_code=303)
        return okt.arbeid.tekstlagring

    return await lagring.vis_etter_lagring(
        request,
        cookie=VENTER_COOKIE,
        sti=steg_2.TEKST_URL,
        hent=hent,
        vis=lambda okt, neste_sekvens, feil: _vis(
            request, okt, neste_sekvens=neste_sekvens, lagringsfeil=feil
        ),
    )


def motta_tekst(okter: Okter, okt: Okt, data: dict) -> None:
    """Sekvens- og lengdekontrollen for den redigerte teksten. Kalles med øktlåsen holdt."""
    arbeid = okt.arbeid
    lagring.motta(
        okter,
        okt,
        arbeid.tekstlagring,
        data,
        data.get("brev"),
        gyldig_naa=arbeid.tekst is not None,
        valider=lambda: application.valider_redigert_tekst(data.get("brev")),
        bruk=lambda tekst: application.lagre_redigert_tekst(arbeid, tekst),
    )


@router.post(LAGRE_URL)
async def lagre_tekst(request: Request) -> Response:
    """Lagrer teksten brukeren har redigert. JavaScript sender JSON, uten det sendes skjemaet."""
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
            motta_tekst(okter, okt, data)
        except lagring.UtdatertSkjema:
            if som_json:
                return JSONResponse({"melding": _UTDATERT}, status_code=409)
            if okt.arbeid.tekst is None:
                return _utdatert(request, okt)
            return _vis(request, okt, utdatert=_UTDATERT_SIDE, status=409)
        except application.UgyldigBrev as feil:
            if som_json:
                return JSONResponse({"melding": str(feil), "felt": "brev"}, status_code=422)
            innsendt = data.get("brev")
            return _vis(
                request,
                okt,
                innsendt=innsendt if isinstance(innsendt, str) else None,
                brevfeil=str(feil),
                status=422,
            )
        return (
            Response(status_code=204)
            if som_json
            else RedirectResponse(steg_2.TEKST_URL, status_code=303)
        )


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
        data = await lagring.les_innsending(request, som_json=False)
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
        except lagring.UtdatertSkjema:
            return _utdatert(request, okt)
        except UgyldigSvar as feil:
            return steg_2.vis_ugyldig_svar(request, okt, data, feil)

        grunnlag = application.tekstgrunnlag(okt.arbeid)
        if okt.arbeid.tekst is not None and okt.arbeid.tekst.grunnlag == grunnlag:
            return _til_teksten(okt.arbeid)
        # Egen tekst erstattes bare etter svar på spørsmålet, bundet til teksten brukeren så
        versjon = application.tekstversjon(okt.arbeid)
        bekreftet_erstatning = ""
        if application.er_egenredigert(okt.arbeid):
            if data.get("erstatt") != versjon:
                return steg_2.vis_okt(request, okt, erstatt=versjon)
            bekreftet_erstatning = versjon
        if modell is None:
            return steg_2.vis_okt(
                request,
                okt,
                status=502,
                modellfeil=application.MODELL_IKKE_SATT_OPP,
                bekreftet_erstatning=bekreftet_erstatning,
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
            publisert = okt.arbeid.tekst is operasjon.resultat  # en annen forespørsel var først
            if not publisert:
                # En lagring av teksten under kallet gjør resultatet utdatert: redigeringen beholdes
                if application.tekstversjon(okt.arbeid) != versjon:
                    return _utdatert(request, okt)
                application.publiser_tekst(okt.arbeid, operasjon.resultat)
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
                request,
                okt,
                status=status,
                modellfeil=melding,
                forsok_id=operasjon.forsok_id,
                bekreftet_erstatning=bekreftet_erstatning,
            )
        return _utdatert(request, okt)
