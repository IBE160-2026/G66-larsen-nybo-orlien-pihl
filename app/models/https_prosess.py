"""Isolert HTTPS-transport for senere #38, ikke aktivert fra appoppstart.

Nettverk/DNS kjøres i en avgrenset underprosess. Tidsavbrudd dreper prosessen,
slik at et blokkerende getaddrinfo ikke etterlater en arbeidstråd i appserveren.
"""

import multiprocessing
import ssl
import time
from collections.abc import Callable
from http.client import HTTPSConnection
from multiprocessing.connection import Connection

from app.models.contracts import Modellresponsfeil

_VERT = "api.openai.com"
_STI = "/v1/responses"
_MAKS_SVAR_BYTES = 100_000
_OPPRYDDING_SEKUNDER = 1.0


def _post_https(kropp: bytes, nokkel: str, tidsfrist: float) -> tuple[int, bytes]:
    """Én HTTPS POST til fast vert og sti; ingen omdirigering eller automatisk retry."""
    forbindelsen = HTTPSConnection(
        _VERT, timeout=tidsfrist, context=ssl.create_default_context()
    )
    try:
        forbindelsen.request(
            "POST",
            _STI,
            body=kropp,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {nokkel}",
                "Accept": "application/json",
            },
        )
        svar = forbindelsen.getresponse()
        innhold = svar.read(_MAKS_SVAR_BYTES + 1)
        if len(innhold) > _MAKS_SVAR_BYTES:
            raise Modellresponsfeil
        return svar.status, innhold
    finally:
        forbindelsen.close()


def _barn(
    sender: Connection,
    arbeidsfunksjon: Callable[[bytes, str, float], tuple[int, bytes]],
    kropp: bytes,
    nokkel: str,
    frist: float,
) -> None:
    """Ingen feiltekster eller dokumentinnhold sendes til forelderen ved feil."""
    try:
        try:
            status, innhold = arbeidsfunksjon(kropp, nokkel, frist)
            if (
                type(status) is not int
                or type(innhold) is not bytes
                or len(innhold) > _MAKS_SVAR_BYTES
            ):
                sender.send(("responsfeil", None))
            else:
                sender.send(("ok", (status, innhold)))
        except TimeoutError:
            sender.send(("timeout", None))
        except Modellresponsfeil:
            sender.send(("responsfeil", None))
        except Exception:
            sender.send(("transportfeil", None))
    finally:
        sender.close()


def _stopp_prosess(prosess: multiprocessing.Process) -> None:
    """Stopp også en DNS-blokkert prosess; slipp ikke en levende worker videre."""
    if prosess.is_alive():
        prosess.terminate()
    prosess.join(_OPPRYDDING_SEKUNDER)
    if prosess.is_alive():
        prosess.kill()
        prosess.join(_OPPRYDDING_SEKUNDER)
    if prosess.is_alive():
        raise RuntimeError("HTTPS-prosessen kunne ikke stanses.")


def _kjor_i_prosess(
    arbeid: Callable[[bytes, str, float], tuple[int, bytes]],
    kropp: bytes,
    nokkel: str,
    frist: float,
) -> tuple[int, bytes]:
    """Hard frist også for DNS: child kan termineres uten å stanse serveren."""
    if not isinstance(kropp, bytes) or not isinstance(nokkel, str) or not 0 < frist <= 30:
        raise ValueError("Ugyldig argument til isolert transport.")
    ctx = multiprocessing.get_context("spawn")
    mottaker, sender = ctx.Pipe(duplex=False)
    prosess = ctx.Process(target=_barn, args=(sender, arbeid, kropp, nokkel, frist))
    prosess.daemon = True
    startet = time.monotonic()
    try:
        prosess.start()
        sender.close()
        if not mottaker.poll(max(0.0, frist - (time.monotonic() - startet))):
            raise TimeoutError
        try:
            type_svar, payload = mottaker.recv()
        except EOFError:
            raise RuntimeError("Transportprosessen feilet.") from None
        if type_svar == "timeout":
            raise TimeoutError
        if type_svar == "responsfeil":
            raise Modellresponsfeil
        if type_svar != "ok":
            raise RuntimeError("Transportprosessen feilet.")
        return payload
    finally:
        sender.close()
        mottaker.close()
        # Prosessen skal ikke være aktiv etter retur, heller ikke om DNS fortsatt henger.
        if prosess.pid is not None:
            _stopp_prosess(prosess)


def send_https(kropp: bytes, nokkel: str, frist: float) -> tuple[int, bytes]:
    """Eksplisitt transportfunksjon. Ingens standardapp har referanse til denne ennå."""
    return _kjor_i_prosess(_post_https, kropp, nokkel, frist)
