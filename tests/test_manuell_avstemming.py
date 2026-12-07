"""Manuelle øregrenser testes offline uten nøkkel eller nettverk."""

import pytest

from app.manuell_avstemming import kontroller_avstemming
from app.models.budget import Kostnadssperre
from app.terminaloppstart import sperret_serverlevetid


def test_avstemming_hele_grupperammen_er_tydelig_tallkontroll():
    tall = kontroller_avstemming(2500, 5000, 2500)
    assert tall.gjenstaende_fellesramme_ore == 0
    # Tallkontrollen tildeler aldri penger eller starter et API-kall.
    with sperret_serverlevetid() as budsjett:
        with pytest.raises(Kostnadssperre):
            budsjett.reserver(1)


@pytest.mark.parametrize(
    ("tildeling", "brukt", "uavklart"),
    [
        (0, 0, 0),
        (10_001, 0, 0),
        (8_000, 1_001, 1_000),
        (-1, 0, 0),
        (1, -1, 0),
        (1, 0, -1),
        (True, 0, 0),
        (1, False, 0),
        (1, 0, 0.5),
        ("1", 0, 0),
    ],
)
def test_avstemming_avviser_ugyldig_eller_usikker_ramme(tildeling, brukt, uavklart):
    with pytest.raises(Kostnadssperre):
        kontroller_avstemming(tildeling, brukt, uavklart)


def test_avstemming_forandrer_ikke_en_allerede_sperret_server():
    tall = kontroller_avstemming(100, 900, 0)
    assert tall.gjenstaende_fellesramme_ore == 9000
    with sperret_serverlevetid() as budsjett:
        with pytest.raises(Kostnadssperre):
            budsjett.reserver(1)
        assert tall.gjenstaende_fellesramme_ore == 9000
    with pytest.raises(Kostnadssperre):
        budsjett.reserver(1)
