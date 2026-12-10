"""Kostnadssperre i hele øre. Teams-avstemming ligger utenfor appen."""

import os
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from math import ceil
from pathlib import Path
from threading import Lock

from app.models.contracts import Modellkonfigurasjonsfeil

GRUPPE_GRENSE = 10_000
_LOKAL_LAS = Lock()


class Kostnadssperre(Modellkonfigurasjonsfeil):
    """Utsendingen har ikke verifisert kostnadsdekning."""


class UtilstrekkeligBudsjett(Kostnadssperre):
    """Bekreftet restbeløp dekker ikke reservasjonen."""


@dataclass(frozen=True)
class Kostnadstak:
    """Verifiserte maksverdier, inklusive alle fakturerbare tokenkategorier."""

    input_tokens: int
    output_tokens: int
    input_usd_per_million: Decimal
    output_usd_per_million: Decimal
    nok_per_usd: Decimal
    avgiftsfaktor: Decimal

    def ore(self, foresporselsbytes: int, output_tokens: int) -> int:
        priser = (self.input_usd_per_million, self.output_usd_per_million, self.nok_per_usd)
        if (
            not all(isinstance(p, Decimal) and p.is_finite() and p > 0 for p in priser)
            or not isinstance(self.avgiftsfaktor, Decimal)
            or not self.avgiftsfaktor.is_finite()
            or self.avgiftsfaktor < 1
            or type(self.input_tokens) is not int
            or type(self.output_tokens) is not int
            or not 0 < foresporselsbytes <= self.input_tokens
            or not 0 < output_tokens <= self.output_tokens
        ):
            raise Kostnadssperre
        # Bruk hele det verifiserte inputtaket, også for små forespørsler.
        usd = (
            self.input_tokens * Fraction(self.input_usd_per_million)
            + output_tokens * Fraction(self.output_usd_per_million)
        ) / 1_000_000
        return ceil(usd * Fraction(self.nok_per_usd) * Fraction(self.avgiftsfaktor) * 100)


class Budsjett:
    """En fersk prosess starter sperret. Reservasjoner kan ikke flyttes mellom kjøringer."""

    def __init__(self):
        self._las = Lock()
        self._rest: int | None = None
        self._tildelt = False
        self._reservert: dict[object, int] = {}

    def _tildel(self, belop: int, brukt: int, uavklart: int) -> None:
        with self._las:
            if (
                self._tildelt
                or any(type(tall) is not int or tall < 0 for tall in (belop, brukt, uavklart))
                or not 0 < belop <= GRUPPE_GRENSE - brukt - uavklart
            ):
                raise Kostnadssperre
            self._rest = belop
            self._tildelt = True

    def _steng(self) -> None:
        with self._las:
            self._rest = None

    def reserver(self, belop: int) -> object:
        with self._las:
            if self._rest is None or type(belop) is not int or belop <= 0:
                raise Kostnadssperre
            if belop > self._rest:
                raise UtilstrekkeligBudsjett
            referanse = object()
            self._rest -= belop
            self._reservert[referanse] = belop
            return referanse

    def avstem_dokumentert(self, referanse: object, kostnad: int) -> None:
        """Frigi ubrukt reservasjon bare mot dokumentert leverandørkostnad.

        Foreløpig prøvd i enhetstester; appen har ikke automatisk
        leverandøravstemming. Verken HTTP-status eller estimerte tokens
        er dokumentasjon som tillater frigivelse.
        """
        with self._las:
            reservert = self._reservert.get(referanse)
            if (
                self._rest is None
                or reservert is None
                or type(kostnad) is not int
                or not 0 <= kostnad <= reservert
            ):
                raise Kostnadssperre
            del self._reservert[referanse]
            self._rest += reservert - kostnad


def _unix_laskatalog() -> Path:
    """Stabil katalog for alle prosesser til den samme Unix-brukeren, uavhengig av TMPDIR."""
    import pwd

    return Path(pwd.getpwuid(os.geteuid()).pw_dir) / ".supersoker-ad6"


def _ta_unixlas() -> int:
    """Åpne og lås en privat, vanlig fil. Returner fd som holder låsen aktiv."""
    import fcntl
    import stat

    # Manglende NOFOLLOW eller DIRECTORY skal stoppe trygg tildeling, ikke svekke vernet.
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
        raise Kostnadssperre
    try:
        katalog = _unix_laskatalog()
        try:
            os.mkdir(katalog, mode=0o700)
        except FileExistsError:
            pass
        katalog_fd = os.open(
            katalog,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
        )
        try:
            info = os.fstat(katalog_fd)
            if (
                not stat.S_ISDIR(info.st_mode)
                or info.st_uid != os.geteuid()
                or info.st_mode & 0o077
            ):
                raise Kostnadssperre
            fil_fd = os.open(
                "leverandor.lock",
                os.O_RDWR
                | os.O_CREAT
                | os.O_NONBLOCK
                | os.O_NOFOLLOW
                | getattr(os, "O_CLOEXEC", 0),
                0o600,
                dir_fd=katalog_fd,
            )
            try:
                info = os.fstat(fil_fd)
                if (
                    not stat.S_ISREG(info.st_mode)
                    or info.st_uid != os.geteuid()
                    or info.st_mode & 0o077
                    or info.st_nlink != 1
                ):
                    raise Kostnadssperre
                fcntl.flock(fil_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fil_fd
            except BaseException:
                os.close(fil_fd)
                raise
        finally:
            os.close(katalog_fd)
    except (OSError, KeyError):
        raise Kostnadssperre from None


@contextmanager
def prosesslas():
    """Samme lokale lås for alle kjøringer. Operativsystemet slipper den ved prosessdød."""
    if not _LOKAL_LAS.acquire(blocking=False):
        raise Kostnadssperre
    try:
        if os.name == "nt":
            with _windowslas():
                yield
        else:
            fd = _ta_unixlas()
            try:
                yield
            finally:
                os.close(fd)
    finally:
        _LOKAL_LAS.release()


@contextmanager
def _windowslas():
    from ctypes import WinDLL
    from ctypes.wintypes import BOOL, DWORD, HANDLE, LPCWSTR, LPVOID

    kernel = WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = (LPVOID, BOOL, LPCWSTR)
    kernel.CreateMutexW.restype = HANDLE
    kernel.WaitForSingleObject.argtypes = (HANDLE, DWORD)
    kernel.WaitForSingleObject.restype = DWORD
    kernel.ReleaseMutex.argtypes = (HANDLE,)
    kernel.CloseHandle.argtypes = (HANDLE,)
    handtak = kernel.CreateMutexW(None, False, "Global\\Supersoker-Leverandor-AD6")
    if not handtak:
        raise Kostnadssperre
    try:
        if kernel.WaitForSingleObject(handtak, 0) not in (0, 0x80):
            raise Kostnadssperre
        try:
            yield
        finally:
            kernel.ReleaseMutex(handtak)
    finally:
        kernel.CloseHandle(handtak)


@contextmanager
def simulert_tildeling(terminal):
    """Terminaløvelse med fiktive øre. Leser ingen tildeling fra miljø, nett eller disk."""
    if not terminal.isatty():
        raise Kostnadssperre
    with prosesslas():
        if terminal.les("Skriv AVSTEMT etter simulert Teams-avstemming: ") != "AVSTEMT":
            raise Kostnadssperre
        ledetekster = (
            "Simulert tildeling i øre: ",
            "Simulert avstemt forbruk i øre: ",
            "Simulert uavklart eksponering i øre: ",
        )
        verdier = [terminal.les(tekst).strip() for tekst in ledetekster]
        if not all(verdi.isascii() and verdi.isdecimal() and len(verdi) <= 5 for verdi in verdier):
            raise Kostnadssperre
        budsjett = Budsjett()
        budsjett._tildel(*(int(verdi) for verdi in verdier))
        try:
            yield budsjett
        finally:
            budsjett._steng()
