"""Kun frakoblede tester for den eksplisitte CLI-inngangen i #38."""

import json
import sys
from dataclasses import replace

import pytest

from app import ett_ekte_kall_cli as cli
from app.forste_kall_kontroll import VEDTATT_MODELL
from app.models.api import INNDATABYTES, UTDATA_TOKENS
from app.models.budget import Kostnadssperre

_FLAGG = {
    navn: True for navn in cli.ManuelleKontrollpunkter.__dataclass_fields__
}


def _data():
    # Fiktive tall/attestasjoner: dette er IKKE en ekte autorisasjon.
    return {
        "modell": VEDTATT_MODELL,
        "input_tokens": INNDATABYTES,
        "output_tokens": UTDATA_TOKENS,
        "input_usd_per_million": "1",
        "output_usd_per_million": "5",
        "nok_per_usd": "11",
        "avgiftsfaktor": "1.25",
        "tildeling_ore": 366,
        "dokumentert_brukt_ore": 6340,
        "uavklart_ore": 0,
        "kontrollpunkter": dict(_FLAGG),
        "gruppevedtak_ref": "kun-fiktiv-testverdi",
    }


def _skriv(tmp_path, data=None):
    fil = tmp_path / "kontroll.json"
    fil.write_text(json.dumps(_data() if data is None else data), encoding="utf-8")
    return fil


def test_sjekk_henter_ikke_nokkel_og_sender_ikke(tmp_path, monkeypatch, capsys):
    fil = _skriv(tmp_path)
    monkeypatch.setattr(cli, "_lokale_settings", lambda: pytest.fail("Nøkkel ble forsøkt lest"))
    monkeypatch.setattr(
        "app.models.https_prosess.send_https", lambda *_: pytest.fail("Nettverk ble aktivert")
    )
    assert cli.main(["--sjekk", "--kontrollfil", str(fil)]) == 0
    utskrift = capsys.readouterr().out
    assert "366 øre" in utskrift
    assert "Ingen API-nøkkel lest" in utskrift


def test_uten_bekreftet_tty_kan_send_ikke_starte(tmp_path, monkeypatch, capsys):
    fil = _skriv(tmp_path)

    class IkkeInteraktiv:
        def isatty(self):
            return False

    monkeypatch.setattr(sys, "stdin", IkkeInteraktiv())
    monkeypatch.setattr(cli, "_lokale_settings", lambda: pytest.fail("Nøkkel ble lest"))
    assert cli.main(["--send", "--kontrollfil", str(fil)]) == 1
    assert "SPERRET" in capsys.readouterr().err


def test_feil_manuell_setning_stopper_for_nokkel(tmp_path, monkeypatch):
    fil = _skriv(tmp_path)

    class Interaktiv:
        def isatty(self):
            return True

    monkeypatch.setattr(sys, "stdin", Interaktiv())
    monkeypatch.setattr("builtins.input", lambda _: "ikke godkjent")
    monkeypatch.setattr(cli, "_lokale_settings", lambda: pytest.fail("Nøkkel ble lest"))
    assert cli.main(["--send", "--kontrollfil", str(fil)]) == 1


def test_ufullstendig_kontroll_sperrer_foer_nettverk(tmp_path, monkeypatch):
    data = _data()
    data["kontrollpunkter"]["gruppe_godkjent_forste_kall"] = False
    fil = _skriv(tmp_path, data)
    monkeypatch.setattr(cli, "_lokale_settings", lambda: pytest.fail("Nøkkel ble lest"))
    assert cli.main(["--sjekk", "--kontrollfil", str(fil)]) == 1


def test_pris_og_grense_maa_ha_gyldige_typer(tmp_path):
    for endring in (
        {"nok_per_usd": 11},
        {"avgiftsfaktor": "0"},
        {"input_tokens": INNDATABYTES - 1},
        {"tildeling_ore": 365},
        {"uavklart_ore": 1},
        {"modell": "annen-modell"},
        {"gruppevedtak_ref": ""},
    ):
        data = _data() | endring
        with pytest.raises(Kostnadssperre):
            cli.les_lokal_kontroll(_skriv(tmp_path, data))


def test_filer_inne_i_repo_eller_symlenke_avvises(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    repo.mkdir()
    fil = repo / "kontroll.json"
    fil.write_text(json.dumps(_data()), encoding="utf-8")
    monkeypatch.setattr(cli, "_ROTMAPPE", repo)
    with pytest.raises(Kostnadssperre):
        cli.les_lokal_kontroll(fil)
    utenfor = tmp_path / "utenfor.json"
    utenfor.write_text(json.dumps(_data()), encoding="utf-8")
    lenke = tmp_path / "lenke.json"
    try:
        lenke.symlink_to(utenfor)
    except (OSError, NotImplementedError):
        pytest.skip("Symlenke kan ikke opprettes i dette testmiljøet")
    with pytest.raises(Kostnadssperre):
        cli.les_lokal_kontroll(lenke)


def test_kontrollfil_skal_ikke_inneholde_noekkel_eller_ekstra_felter(tmp_path):
    data = _data()
    data["OPENAI_API_KEY"] = "fiktiv-ikke-ekte"
    with pytest.raises(Kostnadssperre):
        cli.les_lokal_kontroll(_skriv(tmp_path, data))
