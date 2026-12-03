"""Steg 1: CV og annonse (story 2.2–2.5)."""

import hashlib
import json
from dataclasses import replace

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException
from starlette.requests import ClientDisconnect

from app import application, documents
from app.models.budget import Kostnadssperre, UtilstrekkeligBudsjett
from app.models.contracts import (
    Modellgrunnlag,
    Modellinndatafeil,
    Modellkonfigurasjonsfeil,
    ModelltransportDeaktivert,
)
from app.operasjoner import UgyldigForsok, UgyldigOkt
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.routes.steg_2 import TEKST_URL
from app.sessions import CSRF_COOKIE, Okt, csrf_gyldig, finn_okt, sett_cookie

router = APIRouter()

VELG_FIL = "Velg en fil før du leser den inn."
IKKE_LEST_INN = ("Du har valgt en fil, men ikke lest den inn.", "Trykk «Les inn filen» først.")
_EKSEMPELHANDLINGER = {"eksempel", "bruk-eksempel"}  # bare i mock-modus
_ANALYSER = "analyser"
_PROV_IGJEN = "prov-igjen"
_SEND_TIL_LEVERANDOR = "send-og-analyser"
_AVBRYT_LEVERANDOR = "avbryt-leverandor"
_ENDRE = "endre-grunnlag"
_FORKAST = "forkast-og-endre"
_HANDLINGER = {
    _SEND_TIL_LEVERANDOR,
    _AVBRYT_LEVERANDOR,
    _ANALYSER,
    _PROV_IGJEN,
    _ENDRE,
    _FORKAST,
    "les-fil",
    "behold",
} | _EKSEMPELHANDLINGER
_BESKYTTET = "Bekreft at analyse, svar og tekst skal forkastes før du endrer grunnlaget."
_SKJEMA_FOR_STORT = documents.Filfeil(
    "Skjemaet er for stort.",
    "Kort ned teksten, eller velg en mindre fil. CV-filer kan være opptil 2 MB.",
)
_UTDATERT = "En nyere handling er allerede lagret. Kontroller innholdet før du fortsetter."
_TIDSFRISTFEIL = "Analysen tok for lang tid. Inndataene dine er beholdt. Du kan prøve igjen."


class _ForStorForesporsel(Exception):
    """Forespørselen passerte mottaksgrensen."""


def _med_mottaksgrense(request: Request) -> Request:
    """Samme forespørsel, men mottaket stopper ved grensen, også uten Content-Length."""
    mottatt = 0

    async def receive():
        nonlocal mottatt
        melding = await request.receive()
        mottatt += len(melding.get("body", b""))
        if mottatt > documents.MOTTAKSGRENSE:
            raise _ForStorForesporsel
        return melding

    return Request(request.scope, receive)


def _vis(
    request: Request,
    okt: Okt,
    *,
    status: int = 200,
    feil: dict[str, str] | None = None,
    filfeil: documents.Filfeil | None = None,
    modellfeil: str = "",
    forsok_id: str | None = None,
    bekreft_endring: bool = False,
    leverandorvarsel: bool = False,
    fokus: str = "",
) -> HTMLResponse:
    arbeid = okt.arbeid
    token = okt.csrf
    svar = request.app.state.templates.TemplateResponse(
        request,
        "steg_1.html",
        {
            "epost": okt.konto.epost,
            "csrf_token": token,
            "cv": arbeid.cv,
            "annonse": arbeid.annonse,
            "vis_stilling": arbeid.stilling_fra is not None,
            "tittel": arbeid.tittel,
            "arbeidsgiver": arbeid.arbeidsgiver,
            "stillingshjelp": application.stillingshjelp(arbeid),
            "huskeliste": application.huskeliste(arbeid),
            "pdf_navn": arbeid.pdf_navn,
            "eksempelstatus": arbeid.eksempelstatus,
            "feil": feil or {},
            "filfeil": filfeil,
            "modellfeil": modellfeil,
            "forsok_id": forsok_id,
            "grunnlag_laast": application.er_laast(arbeid),
            "bekreft_endring": bekreft_endring,
            "leverandorvarsel": leverandorvarsel,
            "bekreft_visning": arbeid.svarlagring.visning,
            "bekreft_sekvens": arbeid.svarlagring.sist_lagret,
            "steg_2_url": "/gap-analyse" if arbeid.analysert else None,
            "steg_3_url": TEKST_URL if arbeid.tekst else None,
            # Ved feltfeil får det første ugyldige feltet fokus
            "fokus": next(iter(feil)) if feil else fokus,
            "filgrense": documents.FILGRENSE,
            "tekstgrense": documents.TEKSTGRENSE,
            "for_stor_mal": documents.for_stor("{fil}"),  # nettleseren setter inn filnavnet
            "ikke_lest_mal": documents.Filfeil(*IKKE_LEST_INN),
        },
        status_code=status,
    )
    sett_cookie(svar, request, CSRF_COOKIE, token)
    return svar


def vis_utdatert(request: Request, okt: Okt) -> HTMLResponse:
    """Svaret på en handling som en nyere handling har gjort utdatert."""
    return _vis(request, okt, status=409, modellfeil=_UTDATERT)


@router.get("/", response_class=HTMLResponse)
def steg_1_side(request: Request) -> Response:
    """Forsiden. Viser økten slik den er, og teller ikke som aktivitet."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging()
        # Spørsmålet om eksempelet får fokus så lenge det vises
        fokus = "eksempel" if okt.arbeid.eksempelstatus == "spor" else okt.arbeid.fokus
        okt.arbeid.fokus = ""
        # Dialogen får fokus, og å vise den endrer ingenting
        endre = "endre" in request.query_params and application.er_laast(okt.arbeid)
        return _vis(request, okt, bekreft_endring=endre, fokus="" if endre else fokus)


@router.post("/steg-1", response_class=HTMLResponse)
async def steg_1_handling(request: Request) -> Response:
    """Alle knappene i steg 1 sender hele skjemaet hit. Økten sjekkes før noe mottas."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging()
        # Mottaksrekkefølgen måles før skjemaet lastes opp.
        okt.mottatte_steg_1_post += 1
        post_nr = okt.mottatte_steg_1_post
    try:
        skjema = await _med_mottaksgrense(request).form(
            max_files=1, max_fields=10, max_part_size=documents.MOTTAKSGRENSE
        )
    except _ForStorForesporsel:
        with request.app.state.okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging()
            return _vis(request, okt, status=413, filfeil=_SKJEMA_FOR_STORT)
    except HTTPException:  # ugyldig skjema; CSRF-tokenet kan ikke kontrolleres
        return avvis_csrf(request)
    except ClientDisconnect:
        return Response(status_code=400)
    try:
        return await _utfor(request, okt, post_nr, skjema)
    finally:
        await skjema.close()  # sletter midlertidige filer, også ved feil


def _felt(skjema: FormData, navn: str) -> str:
    verdi = skjema.get(navn)
    return verdi if isinstance(verdi, str) else ""


async def _utfor(request: Request, okt: Okt, post_nr: int, skjema: FormData) -> Response:
    okter = request.app.state.okter
    handling = _felt(skjema, "handling")
    mock = request.app.state.settings.mode == "mock"
    fil = skjema.get("fil")
    modellgrunnlag = None
    forsok = _felt(skjema, "forsok_id") if handling == _PROV_IGJEN else None

    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging()
        if not csrf_gyldig(request, _felt(skjema, "csrf")):
            return avvis_csrf(request)
        if handling not in _HANDLINGER or (handling in _EKSEMPELHANDLINGER and not mock):
            return avvis_csrf(request)
        if post_nr < okt.siste_gyldige_steg_1_post:
            return vis_utdatert(request, okt)
        arbeid = okt.arbeid
        if handling == _FORKAST:
            lagring = arbeid.svarlagring
            if (
                not application.er_laast(arbeid)
                or _felt(skjema, "bekreft_visning") != lagring.visning
                or _felt(skjema, "bekreft_sekvens") != str(lagring.sist_lagret)
            ):
                return vis_utdatert(request, okt)
            okt.siste_gyldige_steg_1_post = post_nr
            application.forkast_analyse(arbeid)
            okter.bekreft_endring(okt)
            okter.registrer_aktivitet(okt)
            arbeid.fokus = "cv"
            return RedirectResponse("/", status_code=303)
        if application.er_laast(arbeid):
            return _vis(request, okt, status=409, modellfeil=_BESKYTTET)
        if handling == _ENDRE:
            return RedirectResponse("/", status_code=303)
        if handling in {_SEND_TIL_LEVERANDOR, _AVBRYT_LEVERANDOR} and mock:
            return avvis_csrf(request)
        if not mock and not okt.leverandor_bekreftet:
            if forsok is not None:
                return avvis_csrf(request)
            if handling in {_ANALYSER, _SEND_TIL_LEVERANDOR, _AVBRYT_LEVERANDOR} and (
                "tittel" in skjema and "arbeidsgiver" in skjema and not _valgt_fil(fil)
            ):
                felter = {
                    navn: _felt(skjema, navn)
                    for navn in ("cv", "annonse", "tittel", "arbeidsgiver")
                }
                normalisert = {
                    "cv": application.normaliser_linjeskift(felter["cv"]),
                    "annonse": application.normaliser_linjeskift(felter["annonse"]),
                    "tittel": felter["tittel"].strip(),
                    "arbeidsgiver": felter["arbeidsgiver"].strip(),
                }
                avtrykk = hashlib.sha256(json.dumps(normalisert).encode()).digest()
                grunnlag = (okt.revisjon, avtrykk)
                if handling in {_ANALYSER, _AVBRYT_LEVERANDOR}:
                    kopi = replace(arbeid, analysert=None, svar={}, tekst=None)
                    application.lagre_grunnlag(kopi, application.Innsending(**felter))
                    forhåndsvisning = replace(okt, arbeid=kopi)
                    if handling == _AVBRYT_LEVERANDOR:
                        if okt.leverandorgrunnlag != grunnlag:
                            return vis_utdatert(request, okt)
                        okt.leverandorgrunnlag = None
                        return _vis(request, forhåndsvisning, fokus="analyser")
                    feil, analysegrunnlag = application.forbered_analyse(kopi, stilling_sendt=True)
                    if feil:
                        return _vis(request, forhåndsvisning, status=422, feil=feil)
                    if analysegrunnlag is None:
                        okt.siste_gyldige_steg_1_post = post_nr
                        application.lagre_grunnlag(arbeid, application.Innsending(**felter))
                        application.forbered_analyse(arbeid, stilling_sendt=True)
                        okter.bekreft_endring(okt)
                        okter.registrer_aktivitet(okt)
                        return RedirectResponse("/", status_code=303)
                    okt.siste_gyldige_steg_1_post = post_nr
                    okt.leverandorgrunnlag = grunnlag
                    return _vis(request, forhåndsvisning, leverandorvarsel=True)
                if okt.leverandorgrunnlag != grunnlag:
                    return vis_utdatert(request, okt)
                okt.leverandorgrunnlag = None
                # Bekreftelsen lagres først når serveren har validert inndataene nedenfor.
            elif handling in {_SEND_TIL_LEVERANDOR, _AVBRYT_LEVERANDOR}:
                return avvis_csrf(request)
        if handling == _AVBRYT_LEVERANDOR:
            return RedirectResponse("/", status_code=303)
        bekreftet_na = handling == _SEND_TIL_LEVERANDOR
        if bekreftet_na:
            handling = _ANALYSER
        forrige_grunnlag = application.grunnlag(arbeid)
        if forsok is not None:
            try:
                request.app.state.operasjoner.valider_forsok(okt, "analyse", forsok)
            except UgyldigForsok:
                return vis_utdatert(request, okt)
            if _valgt_fil(fil):
                return _vis(request, okt, status=422, filfeil=documents.Filfeil(*IKKE_LEST_INN))
            # En retry bruker det bekreftede snapshotet. Skjemaet kan stamme fra en gammel fane.
            okt.siste_gyldige_steg_1_post = post_nr
            okter.registrer_aktivitet(okt)
            revisjon = okt.revisjon
            modellgrunnlag = forrige_grunnlag
        else:
            okt.siste_gyldige_steg_1_post = post_nr
            felter = ["cv", "annonse"] + [
                navn for navn in ("tittel", "arbeidsgiver") if navn in skjema
            ]
            application.lagre_grunnlag(
                arbeid, application.Innsending(**{navn: _felt(skjema, navn) for navn in felter})
            )
            feil, filfeil = {}, None
            if handling == _ANALYSER:
                if _valgt_fil(fil):
                    filfeil = documents.Filfeil(*IKKE_LEST_INN)
                else:
                    feil, modellgrunnlag = application.forbered_analyse(
                        arbeid, stilling_sendt="tittel" in skjema and "arbeidsgiver" in skjema
                    )
            elif handling in _EKSEMPELHANDLINGER:
                application.last_eksempel(arbeid, bekreftet=handling == "bruk-eksempel")

            if application.grunnlag(arbeid) != forrige_grunnlag:
                okter.bekreft_endring(okt)
            revisjon = okt.revisjon
            gjeldende = okt.operasjoner.get("analyse")
            duplikat = (
                handling == _ANALYSER
                and gjeldende is not None
                and gjeldende.noekkel == modellgrunnlag
                and gjeldende.status == "pagar"
            )
            if not duplikat:
                okter.registrer_aktivitet(okt)
            uendret = (
                handling == _ANALYSER
                and not feil
                and not filfeil
                and modellgrunnlag is None
                and application.er_uendret_etter_forkasting(arbeid)
            )
            if feil or filfeil or uendret:
                return _vis(
                    request,
                    okt,
                    status=422,
                    feil=feil,
                    filfeil=filfeil,
                    modellfeil=application.UENDRET_ANALYSE if uendret else "",
                )

        if bekreftet_na and modellgrunnlag is not None:
            okt.leverandor_bekreftet = True

    if handling == "les-fil":
        return await _les_fil(request, okt, post_nr, revisjon, fil)
    if modellgrunnlag is not None:
        if not mock and not okt.leverandor_bekreftet:
            return avvis_csrf(request)
        return await _analyser(request, okt, modellgrunnlag, post_nr, revisjon, forsok)
    return RedirectResponse("/", status_code=303)


async def _analyser(
    request: Request,
    okt: Okt,
    grunnlag: Modellgrunnlag,
    post_nr: int,
    revisjon: int,
    forsok_id: str | None,
) -> Response:
    okter = request.app.state.okter
    operasjoner = request.app.state.operasjoner
    modell = request.app.state.modell

    def kall():
        return application.analyser_grunnlag(grunnlag, modell)

    try:
        if modell is None:
            with okter.las:
                if finn_okt(request) is not okt:
                    return til_innlogging()
                return _vis(request, okt, status=502, modellfeil=application.MODELL_IKKE_SATT_OPP)
        operasjon = await operasjoner.kjor_asynkront(
            okt, "analyse", grunnlag, kall, forventet_revisjon=revisjon, forsok_id=forsok_id
        )
    except (UgyldigOkt, UgyldigForsok):
        with okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging()
            return vis_utdatert(request, okt)

    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging()
        if okt.revisjon != revisjon or okt.operasjoner.get("analyse") is not operasjon:
            return vis_utdatert(request, okt)
        if operasjon.status == "ferdig":
            okt.arbeid.analysert = operasjon.resultat
            if okt.siste_gyldige_steg_1_post == post_nr:
                okt.arbeid.fokus = application.STEGBYTTE
            return RedirectResponse("/gap-analyse", status_code=303)
        if operasjon.status == "feil":
            match operasjon.feil:
                case TimeoutError():
                    status = 503
                    melding = (
                        _TIDSFRISTFEIL
                        if request.app.state.settings.mode == "mock"
                        else application.API_TIDSFRISTFEIL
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
                    status, melding = 502, application.ANALYSEFEIL
                case _:
                    status, melding = 502, application.INGEN_SVAR
            return _vis(
                request, okt, status=status, modellfeil=melding, forsok_id=operasjon.forsok_id
            )
        return vis_utdatert(request, okt)


def _valgt_fil(fil: UploadFile | str | None) -> bool:
    """Et tomt filfelt sendes også, men uten filnavn."""
    return isinstance(fil, UploadFile) and bool(fil.filename)


async def _les_fil(
    request: Request, okt: Okt, post_nr: int, revisjon: int, fil: UploadFile | str | None
) -> Response:
    if not _valgt_fil(fil):
        with request.app.state.okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging()
            return _vis(request, okt, status=422, filfeil=documents.Filfeil(VELG_FIL))
    innhold = await fil.read(documents.FILGRENSE + 1)  # nok til å se at fila er for stor
    lest, filfeil = None, None
    try:
        # PDF-uttrekket kan ta tid og skal ikke blokkere andre forespørsler
        lest = await run_in_threadpool(documents.les_cv_fil, innhold, fil.filename)
    except documents.Filfeil as avvist:
        filfeil = avvist
    okter = request.app.state.okter
    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging()
        if okt.revisjon != revisjon or okt.siste_gyldige_steg_1_post != post_nr:
            return vis_utdatert(request, okt)
        if application.er_laast(okt.arbeid):
            return _vis(request, okt, status=409, modellfeil=_BESKYTTET)
        if filfeil:
            return _vis(request, okt, status=422, filfeil=filfeil)
        forrige_grunnlag = application.grunnlag(okt.arbeid)
        application.bruk_cv_fil(okt.arbeid, lest)
        if application.grunnlag(okt.arbeid) != forrige_grunnlag:
            okter.bekreft_endring(okt)
        return RedirectResponse("/", status_code=303)
