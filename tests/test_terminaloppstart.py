"""Tester sikker serverlevetid uten ekte API-kall."""

import pytest

from app.models.budget import Kostnadssperre, prosesslas
from app.terminaloppstart import sperret_serverlevetid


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
