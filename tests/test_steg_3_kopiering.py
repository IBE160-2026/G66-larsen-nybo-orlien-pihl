"""«Kopier tekst» i steg 3 når utklippstavlen avviser (story 3.3, issue #34, review av PR #77).

pytest kjører ikke JavaScript, så `tests/js/kjor_steg_3.mjs` kjører `app/static/steg_3.js` mot en
falsk DOM i Node og skriver hva som skjedde. Testene hoppes over hvis `node` ikke finnes. Resten
av steg 3 testes uten JavaScript i `test_steg_3.py` og `test_tekstlagring.py`.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SELE = Path(__file__).parent / "js" / "kjor_steg_3.mjs"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js er ikke installert")


@pytest.fixture(scope="module")
def resultat():
    kjort = subprocess.run(
        ["node", str(SELE)], capture_output=True, text=True, encoding="utf-8", timeout=30
    )
    assert kjort.returncode == 0, kjort.stderr
    return json.loads(kjort.stdout)


def test_avslag_markerer_hele_teksten_og_viser_meldingen(resultat):
    assert resultat["avslag"] == {
        "hendelser": ["fokus", "marker"],
        "melding": "sperret-mal",
        "avhaket": False,
    }


def test_forsinket_avslag_etter_redigering_markerer_ikke_og_viser_ingen_melding(resultat):
    # Ellers ville neste tastetrykk overskrevet det brukeren skrev mens nettleseren ventet
    assert resultat["avslag_etter_redigering"] == {
        "hendelser": [],
        "melding": None,
        "avhaket": False,
    }


def test_vellykket_kopiering_hakes_av(resultat):
    assert resultat["suksess"] == {"hendelser": [], "melding": "kopiert-mal", "avhaket": True}


def test_vellykket_kopiering_etter_redigering_hakes_ikke_av(resultat):
    assert resultat["suksess_etter_redigering"] == {
        "hendelser": [],
        "melding": None,
        "avhaket": False,
    }
