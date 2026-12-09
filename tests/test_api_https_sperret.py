"""Offline-kontroller før eventuell autorisert HTTPS-integrasjon i #38.

Dette er bare tester. Ingen kode kobler nettverkstransport til normal appoppstart.
Alle nøkler og dokumenter i testene er fiktive.
"""

from decimal import Decimal

import pytest

from app.config import Settings
from app.main import create_app
from app.models import https_prosess
from app.models.api import ApiAdapter
from app.models.budget import Budsjett, Kostnadssperre, Kostnadstak
from app.models.contracts import Modellgrunnlag, ModelltransportDeaktivert

FAKE_CV = Modellgrunnlag(
    "Python 3, 2020 Oslo kommune",
    "Stillingsannonse med krav om Python",
    "Utvikler",
    "Eksempel AS",
)
# Bevisst fiktive priser. Må aldri brukes til ekte modellkjøring.
FAKE_COST = Kostnadstak(
    input_tokens=200_000,
    output_tokens=2_000,
    input_usd_per_million=Decimal("0.01"),
    output_usd_per_million=Decimal("0.01"),
    nok_per_usd=Decimal("10"),
    avgiftsfaktor=Decimal("1.25"),
)


def test_vanlig_api_app_har_ingen_aktiv_https_transport(tmp_path):
    """Vanlig API-modus er sperret selv med fiktiv nøkkel."""
    settings = Settings(
        mode="api",
        openai_api_key="fiktiv-testnokkel",
        database=tmp_path / "test.db",
        _env_file=None,
    )
    app = create_app(settings=settings)
    assert isinstance(app.state.modell, ApiAdapter)
    assert app.state.modell._transport is None
    assert app.state.modell._kostnadstak is None


@pytest.mark.parametrize("med_fiktivt_pristak", [False, True])
def test_https_transport_kan_ikke_kalles_uten_godkjent_budsjett(monkeypatch, med_fiktivt_pristak):
    """Selv eksplisitt kobling i en test må stanse før DNS/HTTPS."""
    antall = []

    def uventet_nettverksstart(*_args, **_kwargs):
        antall.append(1)
        pytest.fail("HTTPS/DNS ble startet uten budsjettgodkjenning")

    monkeypatch.setattr(https_prosess, "_kjor_i_prosess", uventet_nettverksstart)
    adapter = ApiAdapter(
        "fiktiv-testnokkel",
        "fiktiv-modell",
        Budsjett(),  # Bevisst ikke tildelt; virkelig saldo er ikke tilgjengelig her.
        kostnadstak=FAKE_COST if med_fiktivt_pristak else None,
        transport=https_prosess.send_https,
    )
    with pytest.raises(Kostnadssperre):
        adapter.analyser(FAKE_CV)
    assert not antall


def test_tildelt_budsjett_uten_pris_stopper_for_https(monkeypatch):
    """Tildelte øre alene må aldri kunne åpne en ekte transport."""
    antall = []

    def uventet_nettverksstart(*_args, **_kwargs):
        antall.append(1)
        pytest.fail("HTTPS/DNS ble startet uten verifisert pris")

    monkeypatch.setattr(https_prosess, "_kjor_i_prosess", uventet_nettverksstart)
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    adapter = ApiAdapter(
        "fiktiv-testnokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=None,
        transport=https_prosess.send_https,
    )
    with pytest.raises(Kostnadssperre):
        adapter.analyser(FAKE_CV)
    assert not antall


def test_tildelt_budsjett_med_pris_uten_transport_stopper():
    """Budjsett og fiktivt pristak er heller ingen nettverkstillatelse."""
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    adapter = ApiAdapter(
        "fiktiv-testnokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=FAKE_COST,
        transport=None,
    )
    with pytest.raises(ModelltransportDeaktivert):
        adapter.analyser(FAKE_CV)
