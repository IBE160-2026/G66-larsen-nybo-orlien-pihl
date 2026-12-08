"""Frakoblet øvelse av #38: API-adapter, OS-lås og kostnadsreservasjon.

Dette er IKKE en produksjonsoppstart. Ingen ekte transport, modell eller API-nøkkel
kan sendes inn. Normal Supersøker-oppstart påvirkes ikke av denne modulen.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI

from app.config import Settings
from app.main import create_app
from app.manuell_avstemming import ManuellAvstemming, simulert_avstemt_serverlevetid
from app.models.api import INNDATABYTES, UTDATA_TOKENS, ApiAdapter
from app.models.budget import Kostnadssperre, Kostnadstak

_FIKTIV_NOKKEL = "fiktiv-offline-nokkel"
_FIKTIV_MODELL = "fiktiv-offline-modell"
_MAKS_FIKTIVT_SVAR = 100_000

# Kun fiktive øvepriser. Verdiene er IKKE prisgrunnlag for en ekte modell.
_FIKTIV_KOSTNAD = Kostnadstak(
    input_tokens=INNDATABYTES,
    output_tokens=UTDATA_TOKENS,
    input_usd_per_million=Decimal("0.01"),
    output_usd_per_million=Decimal("0.01"),
    nok_per_usd=Decimal("10"),
    avgiftsfaktor=Decimal("1.25"),
)


@contextmanager
def offline_api_app(
    avstemming: ManuellAvstemming, *, database: Path, svar: bytes
) -> Iterator[FastAPI]:
    """Prøv hele API-adapteren i en OS-låst levetid, helt uten nettverk.

    Kalleren gir bare et fiktivt svar som bytes – aldri transportfunksjon,
    API-nøkkel, modellnavn eller pris. Ingen nettverksfunksjon brukes.
    """
    if type(svar) is not bytes or len(svar) > _MAKS_FIKTIVT_SVAR:
        raise Kostnadssperre
    if not isinstance(database, Path):
        raise Kostnadssperre

    with simulert_avstemt_serverlevetid(avstemming) as budsjett:

        def falsk_transport(_kropp: bytes, _nokkel: str, _frist: float) -> tuple[int, bytes]:
            return 200, svar

        adapter = ApiAdapter(
            _FIKTIV_NOKKEL,
            _FIKTIV_MODELL,
            budsjett,
            kostnadstak=_FIKTIV_KOSTNAD,
            transport=falsk_transport,
        )
        settings = Settings(
            mode="api",
            openai_api_key=_FIKTIV_NOKKEL,
            openai_modell=_FIKTIV_MODELL,
            database=database,
            _env_file=None,
        )
        app = create_app(settings=settings, api_adapter=adapter, api_budsjett=budsjett)
        yield app
