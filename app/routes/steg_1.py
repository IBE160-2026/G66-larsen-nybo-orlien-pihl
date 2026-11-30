"""Steg 1: CV og annonse (story 2.2–2.5)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException
from starlette.requests import ClientDisconnect

from app import application, documents
from app.routes.auth import avvis_csrf
from app.routes.pages import til_innlogging
from app.sessions import CSRF_COOKIE, Okt, csrf_gyldig, csrf_token, finn_okt, sett_cookie

router = APIRouter()

VELG_FIL = "Velg en fil før du leser den inn."
IKKE_LEST_INN = ("Du har valgt en fil, men ikke lest den inn.", "Trykk «Les inn filen» først.")
_EKSEMPELHANDLINGER = {"eksempel", "bruk-eksempel"}  # bare i mock-modus
_HANDLINGER = {"analyser", "les-fil", "behold"} | _EKSEMPELHANDLINGER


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
    fokus: str = "",
) -> HTMLResponse:
    arbeid = okt.arbeid
    token = csrf_token(request)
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
    if finn_okt(request) is None:
        return til_innlogging(request)
    try:
        skjema = await _med_mottaksgrense(request).form(
            max_files=1, max_fields=10, max_part_size=documents.MOTTAKSGRENSE
        )
    except _ForStorForesporsel:
        okt = finn_okt(request)
        if okt is None:
            return til_innlogging(request)
        # Skjemaet er ikke lest, så økten er uendret og filnavnet ukjent
        return _vis(request, okt, status=413, filfeil=documents.for_stor(None))
    except HTTPException:  # ugyldig skjema; CSRF-tokenet kan ikke kontrolleres
        return avvis_csrf(request)
    except ClientDisconnect:
        return Response(status_code=400)
    try:
        return await _utfor(request, skjema)
    finally:
        await skjema.close()  # sletter midlertidige filer, også ved feil


def _felt(skjema: FormData, navn: str) -> str:
    verdi = skjema.get(navn)
    return verdi if isinstance(verdi, str) else ""


async def _utfor(request: Request, skjema: FormData) -> Response:
    okt = finn_okt(request)  # økten kan ha utløpt mens skjemaet ble mottatt
    if okt is None:
        return til_innlogging(request)
    if not csrf_gyldig(request, _felt(skjema, "csrf")):
        return avvis_csrf(request)
    request.app.state.okter.registrer_aktivitet(okt)

    handling = _felt(skjema, "handling")
    mock = request.app.state.settings.mode == "mock"
    if handling not in _HANDLINGER or (handling in _EKSEMPELHANDLINGER and not mock):
        return avvis_csrf(request)
    # Stillingsfeltene tas bare med når siden hadde dem, så de ikke leses som tomme
    felter = ["cv", "annonse"] + [navn for navn in ("tittel", "arbeidsgiver") if navn in skjema]
    application.lagre_grunnlag(
        okt.arbeid, application.Innsending(**{navn: _felt(skjema, navn) for navn in felter})
    )

    match handling:
        case "analyser":
            if _valgt_fil(skjema.get("fil")):  # ellers ville fila blitt forkastet uten beskjed
                filfeil = documents.Filfeil(*IKKE_LEST_INN)
                return _vis(request, okt, status=422, filfeil=filfeil)
            try:
                feil = application.analyser_kravene(
                    okt.arbeid,
                    request.app.state.modell,
                    stilling_sendt="tittel" in skjema and "arbeidsgiver" in skjema,
                )
            except application.Modellfeil as avvist:
                return _vis(request, okt, status=502, modellfeil=str(avvist))
            if feil:
                return _vis(request, okt, status=422, feil=feil)
            if okt.arbeid.fokus == application.STEGBYTTE:
                return RedirectResponse("/gap-analyse", status_code=303)
        case "les-fil":
            return await _les_fil(request, okt, skjema.get("fil"))
        case "eksempel" | "bruk-eksempel":
            application.last_eksempel(okt.arbeid, bekreftet=handling == "bruk-eksempel")
    return RedirectResponse("/", status_code=303)


def _valgt_fil(fil: UploadFile | str | None) -> bool:
    """Et tomt filfelt sendes også, men uten filnavn."""
    return isinstance(fil, UploadFile) and bool(fil.filename)


async def _les_fil(request: Request, okt: Okt, fil: UploadFile | str | None) -> Response:
    if not _valgt_fil(fil):
        return _vis(request, okt, status=422, filfeil=documents.Filfeil(VELG_FIL))
    innhold = await fil.read(documents.FILGRENSE + 1)  # nok til å se at fila er for stor
    lest, filfeil = None, None
    try:
        # PDF-uttrekket kan ta tid og skal ikke blokkere andre forespørsler
        lest = await run_in_threadpool(documents.les_cv_fil, innhold, fil.filename)
    except documents.Filfeil as avvist:
        filfeil = avvist
    if finn_okt(request) is not okt:  # logget ut eller utløpt under uttrekket
        return til_innlogging(request)
    if filfeil:
        return _vis(request, okt, status=422, filfeil=filfeil)
    application.bruk_cv_fil(okt.arbeid, lest)
    return RedirectResponse("/", status_code=303)
