"""Steg 1: CV og annonse (story 2.2–2.5)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException
from starlette.requests import ClientDisconnect

from app import application, documents
from app.models.contracts import Modellgrunnlag
from app.operasjoner import UgyldigForsok, UgyldigOkt
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import CSRF_COOKIE, Okt, csrf_gyldig, finn_okt, sett_cookie

router = APIRouter()

VELG_FIL = "Velg en fil før du leser den inn."
IKKE_LEST_INN = ("Du har valgt en fil, men ikke lest den inn.", "Trykk «Les inn filen» først.")
_EKSEMPELHANDLINGER = {"eksempel", "bruk-eksempel"}  # bare i mock-modus
_ANALYSER = "analyser"
_PROV_IGJEN = "prov-igjen"
_HANDLINGER = {_ANALYSER, _PROV_IGJEN, "les-fil", "behold"} | _EKSEMPELHANDLINGER
_SKJEMA_FOR_STORT = documents.Filfeil(
    "Skjemaet er for stort.",
    "Kort ned teksten, eller velg en mindre fil. CV-filer kan være opptil 2 MB.",
)
_UTDATERT = "En nyere handling er allerede lagret. Kontroller innholdet før du fortsetter."
_ADAPTERFEIL = "Vi fikk ikke svar. Inndataene dine er beholdt. Prøv igjen."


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
            "steg_2_url": "/gap-analyse" if arbeid.analysert else None,
            # Ved feltfeil får det første ugyldige feltet fokus
            "fokus": next(iter(feil)) if feil else fokus,
            "filgrense": documents.FILGRENSE,
            "for_stor_mal": documents.for_stor("{fil}"),  # nettleseren setter inn filnavnet
            "ikke_lest_mal": documents.Filfeil(*IKKE_LEST_INN),
        },
        status_code=status,
    )
    sett_cookie(svar, request, CSRF_COOKIE, token)
    return svar


@router.get("/", response_class=HTMLResponse)
def steg_1_side(request: Request) -> Response:
    """Forsiden. Viser økten slik den er, og teller ikke som aktivitet."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging(request)
        # Spørsmålet om eksempelet får fokus så lenge det vises
        fokus = "eksempel" if okt.arbeid.eksempelstatus == "spor" else okt.arbeid.fokus
        okt.arbeid.fokus = ""
        return _vis(request, okt, fokus=fokus)


@router.post("/steg-1", response_class=HTMLResponse)
async def steg_1_handling(request: Request) -> Response:
    """Alle knappene i steg 1 sender hele skjemaet hit. Økten sjekkes før noe mottas."""
    with request.app.state.okter.las:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging(request)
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
                return til_innlogging(request)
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
            return til_innlogging(request)
        if not csrf_gyldig(request, _felt(skjema, "csrf")):
            return avvis_csrf(request)
        if handling not in _HANDLINGER or (handling in _EKSEMPELHANDLINGER and not mock):
            return avvis_csrf(request)
        if post_nr < okt.siste_gyldige_steg_1_post:
            return _vis(request, okt, status=409, modellfeil=_UTDATERT)
        arbeid = okt.arbeid
        forrige_grunnlag = application.grunnlag(arbeid)
        if forsok is not None:
            try:
                request.app.state.operasjoner.valider_forsok(okt, "analyse", forsok)
            except UgyldigForsok:
                return _vis(request, okt, status=409, modellfeil=_UTDATERT)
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
            if feil or filfeil:
                return _vis(request, okt, status=422, feil=feil, filfeil=filfeil)

    if handling == "les-fil":
        return await _les_fil(request, okt, post_nr, revisjon, fil)
    if modellgrunnlag is not None:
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
                    return til_innlogging(request)
                return _vis(request, okt, status=502, modellfeil=application.MODELL_IKKE_SATT_OPP)
        if forsok_id is None:
            operasjon = await run_in_threadpool(
                operasjoner.kjor, okt, "analyse", grunnlag, kall, forventet_revisjon=revisjon
            )
        else:
            operasjon = await run_in_threadpool(
                operasjoner.proev_igjen,
                okt,
                "analyse",
                forsok_id,
                kall,
                forventet_revisjon=revisjon,
            )
    except (UgyldigOkt, UgyldigForsok):
        with okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging(request)
            return _vis(request, okt, status=409, modellfeil=_UTDATERT)

    with okter.las:
        if finn_okt(request) is not okt:
            return til_innlogging(request)
        if okt.revisjon != revisjon or okt.operasjoner.get("analyse") is not operasjon:
            return _vis(request, okt, status=409, modellfeil=_UTDATERT)
        if operasjon.status == "ferdig":
            okt.arbeid.analysert = operasjon.resultat
            if okt.siste_gyldige_steg_1_post == post_nr:
                okt.arbeid.fokus = application.STEGBYTTE
            return RedirectResponse("/gap-analyse", status_code=303)
        if operasjon.status == "feil":
            melding = (
                application.ANALYSEFEIL
                if type(operasjon.feil) is application.UgyldigModellresultat
                else _ADAPTERFEIL
            )
            return _vis(request, okt, status=502, modellfeil=melding, forsok_id=operasjon.forsok_id)
        if operasjon.status == "pagar":
            return _vis(request, okt, status=503, modellfeil="Analysen pågår fortsatt.")
        return _vis(
            request, okt, status=503, modellfeil="Analysen tok for lang tid. Analyser på nytt."
        )


def _valgt_fil(fil: UploadFile | str | None) -> bool:
    """Et tomt filfelt sendes også, men uten filnavn."""
    return isinstance(fil, UploadFile) and bool(fil.filename)


async def _les_fil(
    request: Request, okt: Okt, post_nr: int, revisjon: int, fil: UploadFile | str | None
) -> Response:
    if not _valgt_fil(fil):
        with request.app.state.okter.las:
            if finn_okt(request) is not okt:
                return til_innlogging(request)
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
            return til_innlogging(request)
        if okt.revisjon != revisjon or okt.siste_gyldige_steg_1_post != post_nr:
            return _vis(request, okt, status=409, modellfeil=_UTDATERT)
        if filfeil:
            return _vis(request, okt, status=422, filfeil=filfeil)
        forrige_grunnlag = application.grunnlag(okt.arbeid)
        application.bruk_cv_fil(okt.arbeid, lest)
        if application.grunnlag(okt.arbeid) != forrige_grunnlag:
            okter.bekreft_endring(okt)
        return RedirectResponse("/", status_code=303)
