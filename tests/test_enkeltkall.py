"""Sikker en-kallsgrense. Ingen API-nøkkel, DNS eller ekte transport."""

import json
from dataclasses import replace
from decimal import Decimal

import pytest

from app.config import Settings
from app.enkeltkall import (
    ModellprisForTest,
    UavklartLeverandorkall,
    kjor_ett_analysekall,
)
from app.forste_kall_kontroll import ManuelleKontrollpunkter
from app.manuell_avstemming import kontroller_avstemming
from app.models.api import INNDATABYTES, UTDATA_TOKENS
from app.models.budget import Kostnadssperre, Kostnadstak, prosesslas
from app.models.contracts import ModelltransportDeaktivert


def _settings(modell="gpt-6.1-terra"):
    return Settings(
        mode="api",
        openai_api_key="fiktiv-testnokkel",
        openai_modell=modell,
        _env_file=None,
    )


def _priser(modell="gpt-6.1-terra"):
    return ModellprisForTest(
        modell=modell,
        tak=Kostnadstak(
            INNDATABYTES,
            UTDATA_TOKENS,
            Decimal("1"),
            Decimal("5"),
            Decimal("11"),
            Decimal("1.25"),
        ),
    )


def _attestasjoner():
    return ManuelleKontrollpunkter(
        modelltilgang_kontrollert=True,
        makspriser_kontrollert=True,
        teams_og_faktura_avstemt=True,
        testdata_personvernkontrollert=True,
        gammel_prosess_stengt=True,
        gruppe_godkjent_forste_kall=True,
    )


def _svar():
    analyse = {
        "kompetansekrav": [
            {
                "id": "K1",
                "krav": "førerkort klasse B",
                "status": "mangler",
                "kilde": None,
            }
        ],
        "ansettelsesvilkar": [],
    }
    return json.dumps(
        {
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": json.dumps(analyse)}],
                }
            ],
        }
    ).encode()


def _kjor(**endringer):
    args = dict(
        settings=_settings(),
        avstemming=kontroller_avstemming(500, 0, 0),
        priser=_priser(),
        kontrollpunkter=_attestasjoner(),
        transport=lambda *_args: (200, _svar()),
    )
    args.update(endringer)
    return kjor_ett_analysekall(**args)


def test_ett_fiktivt_kall_har_las_pristak_og_renset_testgrunnlag():
    sendte = []

    def falsk_transport(kropp, nokkel, frist):
        assert nokkel == "fiktiv-testnokkel"
        assert 0 < frist <= 20
        with pytest.raises(Kostnadssperre):
            with prosesslas():
                pytest.fail("OS-låsen ble sluppet under kall")
        payload = json.loads(kropp)
        assert payload["model"] == "gpt-6.1-terra"
        assert payload["store"] is False
        assert payload["tools"] == []
        innhold = json.loads(payload["input"])
        assert "Ida Testesen" not in innhold["cv"]
        assert "Testveien 1" not in innhold["cv"]
        assert "ida.testesen@example.com" not in innhold["cv"]
        assert "førerkort" in innhold["annonse"]
        sendte.append(1)
        return 200, _svar()

    resultat = _kjor(transport=falsk_transport)
    assert len(sendte) == 1
    assert resultat.plan.maks_reservasjon_ore == 366
    assert resultat.analyse.innhold["kompetansekrav"][0]["status"] == "mangler"
    with prosesslas():
        pass


def test_ingen_transport_er_trygg_standard():
    with pytest.raises(ModelltransportDeaktivert):
        _kjor(transport=None)


def test_feil_modell_eller_pris_binding_avvises_for_send():
    sent = []

    def transport(*_args):
        sent.append(1)

    with pytest.raises(Kostnadssperre):
        _kjor(settings=_settings("gpt-6-luna"), transport=transport)
    with pytest.raises(Kostnadssperre):
        _kjor(priser=_priser("gpt-6-luna"), transport=transport)
    assert sent == []


def test_uavklart_belop_ma_vaere_null_for_forste_kall():
    with pytest.raises(Kostnadssperre):
        _kjor(avstemming=kontroller_avstemming(500, 0, 1))


def test_underdimensjonert_tildeling_stopper_for_transport():
    with pytest.raises(Kostnadssperre):
        _kjor(avstemming=kontroller_avstemming(365, 0, 0))


def test_manglende_gruppegodkjenning_sperrer():
    attest = replace(_attestasjoner(), gruppe_godkjent_forste_kall=False)
    with pytest.raises(Kostnadssperre):
        _kjor(kontrollpunkter=attest)


def test_feil_i_transport_beholder_eksponeringen_uavklart():
    antall = []

    def timeout(*_args):
        antall.append(1)
        raise TimeoutError

    with pytest.raises(UavklartLeverandorkall) as exc:
        _kjor(transport=timeout)
    assert antall == [1]
    assert exc.value.maks_reservasjon_ore == 366
    assert "fiktiv-testnokkel" not in str(exc.value)
    with prosesslas():
        pass


def test_endrede_lokale_testfiler_avvises_for_transport(tmp_path, monkeypatch):
    from app import enkeltkall

    (tmp_path / "cv.txt").write_text("Ekte privat CV", encoding="utf-8")
    (tmp_path / "annonse.txt").write_text("Ekte annonse", encoding="utf-8")
    monkeypatch.setattr(enkeltkall, "_PAR", tmp_path)
    sent = []
    with pytest.raises(Kostnadssperre):
        _kjor(transport=lambda *_args: sent.append(1))
    assert sent == []


def test_prisobjektets_inputtak_ma_dekke_hele_foresporselen():
    p = _priser()
    manglende = replace(p, tak=replace(p.tak, input_tokens=INNDATABYTES - 1))
    with pytest.raises(Kostnadssperre):
        _kjor(priser=manglende)


def test_kall_i_mock_modus_er_umulig():
    mock = Settings(mode="mock", openai_api_key="fiktiv-testnokkel", _env_file=None)
    with pytest.raises(Kostnadssperre):
        _kjor(settings=mock)
