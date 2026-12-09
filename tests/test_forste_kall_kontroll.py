"""Fiktiv budsjettsjekk: ingen nøkler, API-kall eller serverstart."""

from dataclasses import replace
from decimal import Decimal

import pytest

from app.forste_kall_kontroll import (
    VEDTATT_MODELL,
    ManuelleKontrollpunkter,
    kontroller_forste_kall,
)
from app.manuell_avstemming import kontroller_avstemming
from app.models.api import INNDATABYTES, UTDATA_TOKENS
from app.models.budget import Kostnadssperre, Kostnadstak


def _priser(**endringer):
    verdier = dict(
        input_tokens=INNDATABYTES,
        output_tokens=UTDATA_TOKENS,
        input_usd_per_million=Decimal("1"),
        output_usd_per_million=Decimal("5"),
        nok_per_usd=Decimal("11"),
        avgiftsfaktor=Decimal("1.25"),
    )
    verdier.update(endringer)
    return Kostnadstak(**verdier)


def _bekreftelser():
    return ManuelleKontrollpunkter(
        modelltilgang_kontrollert=True,
        makspriser_kontrollert=True,
        teams_og_faktura_avstemt=True,
        testdata_personvernkontrollert=True,
        gammel_prosess_stengt=True,
        gruppe_godkjent_forste_kall=True,
    )


def _sjekk(**endringer):
    data = dict(
        modell=VEDTATT_MODELL,
        avstemming=kontroller_avstemming(500, 6_340, 0),
        priser=_priser(),
        kontroller=_bekreftelser(),
    )
    data.update(endringer)
    return kontroller_forste_kall(**data)


def test_fiktiv_plan_priser_helt_maksimum_og_tildeler_ingenting():
    plan = _sjekk()
    # (256000*1 + 2000*5) / 1e6 USD * 11 NOK/USD * 1.25 avgift
    assert plan.maks_reservasjon_ore == 366
    assert plan.forventet_rest_etter_reservasjon_ore == 134
    assert plan.tildeling_ore == 500
    assert plan.modell == "gpt-6.1-terra"


@pytest.mark.parametrize(
    "navn",
    [
        "modelltilgang_kontrollert",
        "makspriser_kontrollert",
        "teams_og_faktura_avstemt",
        "testdata_personvernkontrollert",
        "gammel_prosess_stengt",
        "gruppe_godkjent_forste_kall",
    ],
)
def test_manglende_manuelt_kontrollpunkt_stopper(navn):
    with pytest.raises(Kostnadssperre):
        _sjekk(kontroller=replace(_bekreftelser(), **{navn: False}))


def test_en_streng_eller_tall_i_stedet_for_bekreftelse_kan_ikke_aapne():
    with pytest.raises(Kostnadssperre):
        _sjekk(kontroller=replace(_bekreftelser(), modelltilgang_kontrollert=1))


@pytest.mark.parametrize("modell", ["gpt-5-mini", "gpt-6-luna", "", "GPT-6.1-Terra"])
def test_feil_modell_stopper(modell):
    with pytest.raises(Kostnadssperre):
        _sjekk(modell=modell)


@pytest.mark.parametrize(
    "priser",
    [
        _priser(input_tokens=INNDATABYTES - 1),
        _priser(output_tokens=UTDATA_TOKENS - 1),
        _priser(nok_per_usd=Decimal("NaN")),
        _priser(input_usd_per_million=Decimal("100")),
    ],
)
def test_ukjent_eller_for_hoy_kostnad_stopper(priser):
    with pytest.raises(Kostnadssperre):
        _sjekk(priser=priser)


def test_for_liten_tildeling_stopper_selv_med_gyldig_pris():
    with pytest.raises(Kostnadssperre):
        _sjekk(avstemming=kontroller_avstemming(365, 0, 0))


def test_ugyldig_objekttype_stopper():
    with pytest.raises(Kostnadssperre):
        _sjekk(priser=None)
    with pytest.raises(Kostnadssperre):
        _sjekk(avstemming=None)
    with pytest.raises(Kostnadssperre):
        _sjekk(kontroller=None)
