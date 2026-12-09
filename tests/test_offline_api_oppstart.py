"""Integrasjon av adapter, reservasjon og OS-lås – kun fiktive data/svar.

Den frakoblede offline_api_app er en *testhjelper*, ikke app-/produksjonskode.
"""

import json
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi import FastAPI

from app.config import Settings
from app.main import create_app
from app.manuell_avstemming import (
    ManuellAvstemming,
    kontroller_avstemming,
    simulert_avstemt_serverlevetid,
)
from app.models import https_prosess
from app.models.api import INNDATABYTES, UTDATA_TOKENS, ApiAdapter
from app.models.budget import Kostnadssperre, Kostnadstak, prosesslas
from app.models.contracts import Modellgrunnlag


_FIKTIV_NOKKEL = "fiktiv-offline-nokkel"
_FIKTIV_MODELL = "fiktiv-offline-modell"
_MAKS_FIKTIVT_SVAR = 100_000

# Kun fiktive øvepriser. Verdiene er IKKE prisgrunnlag for en ekte modell.
_FIKTIV_KOSTNAD = Kostnadstak(
    input_tokens=INNDATABYTES,
    output_tokens=UTDATA_TOKENS,
    input_usd_per_million=Decimal("0.05"),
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


_GRUNNLAG = Modellgrunnlag(
    "Python 3, 2020 Oslo kommune",
    "Stillingsannonse: Python er et krav",
    "Utvikler",
    "Fiktiv AS",
)


def _fiktiv_respons() -> bytes:
    analyse = {
        "kompetansekrav": [{"id": "K1", "krav": "Python", "status": "dekket", "kilde": "Python 3"}],
        "ansettelsesvilkar": [],
    }
    data = {
        "status": "completed",
        "output": [
            {
                "type": "message",
                "content": [{"type": "output_text", "text": json.dumps(analyse)}],
            }
        ],
    }
    return json.dumps(data).encode("utf-8")


def test_offline_app_deler_samme_budsjett_og_las_og_gir_fiktivt_svar(tmp_path, monkeypatch):
    def aldri_https(*_args, **_kwargs):
        pytest.fail("Ingen DNS/HTTPS er tillatt i offline-øvelsen")

    monkeypatch.setattr(https_prosess, "send_https", aldri_https)
    with offline_api_app(
        kontroller_avstemming(20, 0, 0),
        database=tmp_path / "offline.db",
        svar=_fiktiv_respons(),
    ) as app:
        assert app.state.settings.mode == "api"
        assert app.state.settings.openai_modell == "fiktiv-offline-modell"
        assert isinstance(app.state.modell, ApiAdapter)
        assert app.state.modell._budsjett is app.state.api_budsjett
        with pytest.raises(Kostnadssperre):
            with prosesslas():
                pass

        resultat = app.state.modell.analyser(_GRUNNLAG)
        assert resultat.innhold["kompetansekrav"][0]["status"] == "dekket"

    # Reservasjon eller en gammel adapter kan ikke gjenbruke et avsluttet budsjett.
    with pytest.raises(Kostnadssperre):
        app.state.api_budsjett.reserver(1)
    with prosesslas():
        pass


def test_offline_app_avviser_svar_som_ikke_er_bytes_eller_er_for_stort(tmp_path):
    for ugyldig in ("ikke bytes", b"x" * 100_001):
        with pytest.raises(Kostnadssperre):
            with offline_api_app(
                kontroller_avstemming(10, 0, 0),
                database=tmp_path / "offline.db",
                svar=ugyldig,
            ):
                pytest.fail("Ugyldig svar ble sluppet gjennom")
    with prosesslas():
        pass


def test_offline_app_krever_manuelt_validerte_ore(tmp_path):
    with pytest.raises(Kostnadssperre):
        with offline_api_app(None, database=tmp_path / "offline.db", svar=_fiktiv_respons()):
            pytest.fail("Ugyldig budsjettgrunnlag ble sluppet gjennom")


def test_offline_app_sperrer_for_lite_fiktivt_budsjett(tmp_path):
    with offline_api_app(
        kontroller_avstemming(1, 0, 0),
        database=tmp_path / "offline.db",
        svar=_fiktiv_respons(),
    ) as app:
        with pytest.raises(Kostnadssperre):
            app.state.modell.analyser(_GRUNNLAG)


def test_offline_app_hindrer_to_servere_samtidig(tmp_path):
    with offline_api_app(
        kontroller_avstemming(10, 0, 0),
        database=tmp_path / "en.db",
        svar=_fiktiv_respons(),
    ):
        with pytest.raises(Kostnadssperre):
            with offline_api_app(
                kontroller_avstemming(10, 0, 0),
                database=tmp_path / "to.db",
                svar=_fiktiv_respons(),
            ):
                pytest.fail("To samtidige servere kom gjennom OS-låsen")


def test_offline_app_frigjor_las_og_budsjett_ved_unntak(tmp_path):
    app = None
    with pytest.raises(RuntimeError, match="fiktivt krasj"):
        with offline_api_app(
            kontroller_avstemming(10, 0, 0),
            database=tmp_path / "offline.db",
            svar=_fiktiv_respons(),
        ) as app:
            raise RuntimeError("fiktivt krasj")

    assert app is not None
    with pytest.raises(Kostnadssperre):
        app.state.api_budsjett.reserver(1)
    with prosesslas():
        pass


def test_vanlig_api_start_er_fortsatt_uten_transport_og_pristak(tmp_path):
    vanlig = create_app(
        settings=Settings(
            mode="api",
            openai_api_key="fiktiv-nokkel",
            database=tmp_path / "vanlig.db",
            _env_file=None,
        )
    )
    assert vanlig.state.modell._transport is None
    assert vanlig.state.modell._kostnadstak is None
    with pytest.raises(Kostnadssperre):
        vanlig.state.modell._budsjett.reserver(1)
