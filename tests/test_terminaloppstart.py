"""Tester sikker serverlevetid uten ekte API-kall."""

import subprocess
import sys
from pathlib import Path

import pytest

from app.models.budget import Kostnadssperre, prosesslas
from app.terminaloppstart import main, sperret_serverlevetid


def test_serverstarter_sperret_og_holder_prosesslas():
    with sperret_serverlevetid() as budsjett:
        # Ingen penger er tildelt.
        with pytest.raises(Kostnadssperre):
            budsjett.reserver(1)

        # En annen oppstart kan ikke ta samme lås.
        with pytest.raises(Kostnadssperre):
            with prosesslas():
                pass

    # Låsen frigjøres ved normal avslutning.
    with prosesslas():
        pass


def test_budsjett_stenges_og_las_frigjores_ved_feil():
    with pytest.raises(RuntimeError, match="simulert feil"):
        with sperret_serverlevetid() as budsjett:
            budsjett._tildel(10, 0, 0)
            budsjett.reserver(1)
            raise RuntimeError("simulert feil")

    # Tidligere budsjett kan ikke brukes etter avslutning.
    with pytest.raises(Kostnadssperre):
        budsjett.reserver(1)

    # Prosesslåsen er frigjort også etter feil.
    with prosesslas():
        pass


# Underprosessen bruker samme OS-lås som simulert_tildeling og terminaloppstart.
_KONTROLLER_BARN = """
import sys
from app.models.budget import Kostnadssperre
from app.terminaloppstart import sperret_serverlevetid

try:
    with sperret_serverlevetid() as budsjett:
        try:
            budsjett.reserver(1)
        except Kostnadssperre:
            pass
        else:
            raise AssertionError("Serverbudsjettet var ikke sperret")
except Kostnadssperre:
    sys.exit(3)
sys.exit(0)
"""


def _kjor_barn(kode: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", kode],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def test_serverlevetid_sperrer_en_annen_os_prosess():
    with sperret_serverlevetid():
        barn = _kjor_barn(_KONTROLLER_BARN)
        assert barn.returncode == 3, barn.stderr

    # Når serveren er avsluttet, kan en ny prosess starte med sperret budsjett.
    barn = _kjor_barn(_KONTROLLER_BARN)
    assert barn.returncode == 0, barn.stderr


def test_serverlevetid_frigjor_os_las_ved_krasj():
    krasj = _kjor_barn(
        "import os; from app.terminaloppstart import sperret_serverlevetid; "
        "levetid = sperret_serverlevetid(); levetid.__enter__(); os._exit(17)"
    )
    assert krasj.returncode == 17, krasj.stderr
    # Operativsystemet må frigjøre låsen selv når finally aldri blir kjørt.
    with sperret_serverlevetid() as budsjett:
        with pytest.raises(Kostnadssperre):
            budsjett.reserver(1)


def test_main_starter_bare_mock_og_deler_sperret_budsjett(monkeypatch):
    """Reagerer på utilsiktet API-modus eller oppstart uten lås/budsjett."""
    import uvicorn

    kalt = []

    def falsk_run(app, **kwargs):
        assert app.state.settings.mode == "mock"
        assert kwargs == {
            "host": "127.0.0.1",
            "port": 8001,
            "reload": False,
            "workers": 1,
        }
        assert app.state.api_budsjett is not None
        with pytest.raises(Kostnadssperre):
            app.state.api_budsjett.reserver(1)
        with pytest.raises(Kostnadssperre):
            with prosesslas():
                pass
        kalt.append(app)

    monkeypatch.setattr(uvicorn, "run", falsk_run)
    assert main() == 0
    assert len(kalt) == 1
    with pytest.raises(Kostnadssperre):
        kalt[0].state.api_budsjett.reserver(1)
    with prosesslas():
        pass
