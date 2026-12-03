"""Lagring underveis i nettleseren når nettverket svikter (`lagring.js`, review av PR #77).

pytest kjører ikke JavaScript, så `tests/js/kjor_lagring.mjs` kjører `lagring.js` mot falske
nettleserobjekter i Node og skriver hva som skjedde. Testene hoppes over hvis `node` ikke finnes.
Serversiden av sekvensene testes i `test_steg_2_lagring.py` og `test_tekstlagring.py`.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SELE = Path(__file__).parent / "js" / "kjor_lagring.mjs"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js er ikke installert")


@pytest.fixture(scope="module")
def resultat():
    kjort = subprocess.run(
        ["node", str(SELE)], capture_output=True, text=True, encoding="utf-8", timeout=30
    )
    assert kjort.returncode == 0, kjort.stderr
    return json.loads(kjort.stdout)


def test_innsending_uten_svar_avbrytes_etter_tidsgrensen_og_stegbyttet_prover_igjen(resultat):
    funn = resultat["tidsavbrudd"]
    assert funn["tidsgrense"] == 10_000
    assert funn["etterAvbrudd"]["statuser"][-1] == "Ikke lagret"
    assert funn["etterAvbrudd"]["feil"]
    assert funn["sekvenser"] == ["1", "1"]
    assert funn["navigert"] == ["/neste"]


def test_stegbytte_etter_nettverksfeil_sender_samme_innsending_pa_nytt(resultat):
    funn = resultat["nettverksfeil_og_vellykket_retry"]
    # Samme sekvens, så serveren tar den som duplikat hvis første kom fram
    assert funn["sekvenser"] == ["1", "1"]
    assert funn["navigert"] == ["/neste"]
    assert funn["feil"] == ""


def test_feiler_forsoket_igjen_stopper_stegbyttet_uten_flere_forsok(resultat):
    funn = resultat["nettverksfeil_to_ganger"]
    assert funn["sekvenser"] == ["1", "1"]
    assert funn["navigert"] == []
    assert funn["fokus"] == ["feil"]
    assert funn["feil"]


def test_svar_med_feilmelding_sendes_ikke_pa_nytt(resultat):
    funn = resultat["svar_med_feilmelding"]
    assert funn["sekvenser"] == ["1"]
    assert funn["navigert"] == []
    assert funn["fokus"] == ["felt"]


def test_liten_innsending_og_ekstrakallet_ved_pagehide_far_plass_i_keepalive_kvoten(resultat):
    funn = resultat["pagehide_liten"]
    assert funn["kall"] == [
        {"sekvens": "1", "keepalive": True},
        {"sekvens": "2", "keepalive": True},
    ]
    assert funn["kvoteavvist"] == 0


def test_stor_innsending_sendes_uten_keepalive_i_stedet_for_a_sprenge_kvoten(resultat):
    # To keepalive-kall på 40 000 byte ville gitt 80 000 byte, over nettleserens 64 KiB
    funn = resultat["pagehide_stor"]
    assert [k["keepalive"] for k in funn["kall"]] == [False, False]
    assert funn["kvoteavvist"] == 0
