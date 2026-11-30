"""Kontolager i SQLite: e-post og Argon2id-hash, ingenting annet (FR-1, AD-1, AD-2)."""

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

MIN_PASSORD = 8
MAKS_PASSORD = 256
MAKS_EPOST = 254
# SQLite-filmetadata som bare settes når kontotabellen er tom.
_KONTOLAGER_UTEN_LAGRET_TESTBRUKER = 1

MELDING_EPOST_FORMAT = "E-postadressen har feil format. Skriv den slik: navn@eksempel.no."
MELDING_EPOST_I_BRUK = (
    "Det finnes allerede en konto med denne e-postadressen. Logg inn, eller bruk en annen adresse."
)
MELDING_PASSORD_KORT = "Passordet må ha minst 8 tegn. Skriv et lengre passord."
MELDING_PASSORD_LANGT = "Passordet kan ha høyst 256 tegn. Skriv et kortere passord."

_hasher = PasswordHash((Argon2Hasher(),))
# Brukes når e-posten ikke finnes, så svartiden ikke røper om kontoen finnes
_BLINDHASH = _hasher.hash("blindpassord")


class UkjentKontoopphav(RuntimeError):
    """API-modus kan ikke verifisere opphavet til kontoene i databasen."""


class EpostIBruk(Exception):
    """E-posten har allerede en konto."""


@dataclass(frozen=True)
class Konto:
    id: int
    epost: str


def normaliser_epost(epost: str) -> str:
    return epost.strip().lower()


def epost_feil(epost: str) -> str | None:
    """Enkel regel: én @, noe før og etter, punktum i domenet, ingen mellomrom, høyst 254 tegn."""
    lokal, _, domene = epost.partition("@")
    gyldig = (
        0 < len(epost) <= MAKS_EPOST
        and epost.count("@") == 1
        and not any(tegn.isspace() for tegn in epost)
        and lokal
        and "." in domene
        and domene.strip(".") == domene
        and ".." not in domene
    )
    return None if gyldig else MELDING_EPOST_FORMAT


def passord_feil(passord: str) -> str | None:
    if len(passord) < MIN_PASSORD:
        return MELDING_PASSORD_KORT
    if len(passord) > MAKS_PASSORD:
        return MELDING_PASSORD_LANGT
    return None


class Kontolager:
    """Databasen opprettes ved første bruk. Hvert kall bruker en egen forbindelse."""

    def __init__(self, database: Path, *, api_modus: bool = False) -> None:
        self.database = database
        self._testbruker: tuple[Konto, str] | None = None
        database.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._koble_til()) as forbindelse, forbindelse:
            forbindelse.execute("BEGIN IMMEDIATE")
            forbindelse.execute(
                "CREATE TABLE IF NOT EXISTS konto ("
                "id INTEGER PRIMARY KEY, "
                "epost TEXT NOT NULL UNIQUE, "
                "passordhash TEXT NOT NULL)"
            )

            (versjon,) = forbindelse.execute("PRAGMA user_version").fetchone()
            if (
                versjon == 0
                and forbindelse.execute("SELECT 1 FROM konto LIMIT 1").fetchone() is None
            ):
                versjon = _KONTOLAGER_UTEN_LAGRET_TESTBRUKER
                forbindelse.execute(f"PRAGMA user_version = {versjon}")
            if api_modus and versjon != _KONTOLAGER_UTEN_LAGRET_TESTBRUKER:
                raise UkjentKontoopphav(
                    "API-modus kan ikke starte: kontoenes opphav i databasen kan ikke bekreftes. "
                    "Behold den gamle databasen. Sett SUPERSOKER_DATABASE til en ny fil "
                    "eller bruk mock-modus inntil databasen er gjennomgått."
                )

    def _koble_til(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database, timeout=10)

    def opprett(self, epost: str, passord: str) -> Konto:
        """Lagrer kontoen. Unikheten håndheves av databasen, også ved samtidige kall."""
        epost = normaliser_epost(epost)
        try:
            with closing(self._koble_til()) as forbindelse, forbindelse:
                markor = forbindelse.execute(
                    "INSERT INTO konto (epost, passordhash) VALUES (?, ?)",
                    (epost, _hasher.hash(passord)),
                )
        except sqlite3.IntegrityError as feil:
            raise EpostIBruk(epost) from feil
        return Konto(id=markor.lastrowid, epost=epost)

    def kontroller(self, epost: str, passord: str) -> Konto | None:
        """Gir kontoen hvis e-post og passord stemmer. Ukjent konto og feil passord er like."""
        epost = normaliser_epost(epost)
        with closing(self._koble_til()) as forbindelse:
            rad = forbindelse.execute(
                "SELECT id, passordhash FROM konto WHERE epost = ?", (epost,)
            ).fetchone()
        konto, passordhash = None, _BLINDHASH
        if rad:
            konto, passordhash = Konto(id=rad[0], epost=epost), rad[1]
        elif self._testbruker and self._testbruker[0].epost == epost:
            konto, passordhash = self._testbruker
        riktig = len(passord) <= MAKS_PASSORD and _hasher.verify(passord, passordhash)
        return konto if riktig else None

    def last_testbruker(self, fil: Path) -> None:
        """Laster demoidentiteten i RAM. Ordinære kontoer har forrang."""
        if fil.is_file():
            data = json.loads(fil.read_text(encoding="utf-8"))
            konto = Konto(id=0, epost=normaliser_epost(data["epost"]))
            self._testbruker = konto, _hasher.hash(data["passord"])

    def testbruker_tilgjengelig(self) -> bool:
        return self._testbruker is not None and not self.finnes(self._testbruker[0].epost)

    def finnes(self, epost: str) -> bool:
        with closing(self._koble_til()) as forbindelse:
            return (
                forbindelse.execute(
                    "SELECT 1 FROM konto WHERE epost = ?", (normaliser_epost(epost),)
                ).fetchone()
                is not None
            )
