"""Transportgrunnlag for #38 uten ekte nøkkel eller nettverk."""

import multiprocessing
import ssl
import time
from http.client import HTTPException

import pytest

from app.models import https_prosess
from app.models.contracts import Modellresponsfeil


def _falsk_respons(kropp, nokkel, frist):
    assert kropp == b"fiktiv-foresporsel" and nokkel == "fiktiv-nokkel"
    return 200, b'{"fiktiv":true}'


def _falsk_heng(_kropp, _nokkel, _frist):
    time.sleep(60)
    return 200, b"skal-aldri-sendes"


def _falsk_krasj(_kropp, _nokkel, _frist):
    raise HTTPException("Ikke gi feilteksten til brukeren")


def _falsk_timeout(_kropp, _nokkel, _frist):
    raise TimeoutError


def _falsk_overstor(_kropp, _nokkel, _frist):
    return 200, b"A" * 100_001


def test_ett_kall_via_isolert_prosess_uten_nettverk():
    assert https_prosess._kjor_i_prosess(
        _falsk_respons, b"fiktiv-foresporsel", "fiktiv-nokkel", 5.0
    ) == (200, b'{"fiktiv":true}')


def test_hengende_dns_simulert_arbeider_termineres_og_etterlates_ikke():
    forste = {p.pid for p in multiprocessing.active_children()}
    start = time.monotonic()
    with pytest.raises(TimeoutError):
        https_prosess._kjor_i_prosess(_falsk_heng, b"fiktiv", "fiktiv-nokkel", 0.4)
    assert time.monotonic() - start < 3
    assert {p.pid for p in multiprocessing.active_children()} <= forste


@pytest.mark.parametrize(
    ("funksjon", "unntak"),
    [
        (_falsk_krasj, RuntimeError),
        (_falsk_timeout, TimeoutError),
        (_falsk_overstor, Modellresponsfeil),
    ],
)
def test_feil_saniteres_og_store_svar_stoppes(funksjon, unntak):
    with pytest.raises(unntak):
        https_prosess._kjor_i_prosess(funksjon, b"fiktiv", "fiktiv-nokkel", 5.0)


@pytest.mark.parametrize("frist", [0, 31, float("nan")])
def test_ugyldig_frist_avvises(frist):
    with pytest.raises(ValueError):
        https_prosess._kjor_i_prosess(_falsk_respons, b"fiktiv-foresporsel", "fiktiv-nokkel", frist)


def test_fiks_vert_og_https_uten_omdirigering(monkeypatch):
    sett = []

    class FakeResponse:
        status = 302

        def read(self, maks):
            assert maks == 100_001
            return b"omdirigeringskropp"

    class FakeConnection:
        def __init__(self, host, *, timeout, context):
            assert host == "api.openai.com"
            assert context.verify_mode == ssl.CERT_REQUIRED
            assert context.check_hostname is True
            sett.append(("init",))

        def request(self, method, path, *, body, headers):
            assert method == "POST"
            assert path == "/v1/responses"
            assert body == b"fiktiv"
            assert headers["Authorization"] == "Bearer fiktiv-nokkel"
            sett.append(("request", path))

        def getresponse(self):
            return FakeResponse()

        def close(self):
            sett.append(("close",))

    monkeypatch.setattr(https_prosess, "HTTPSConnection", FakeConnection)
    assert https_prosess._post_https(b"fiktiv", "fiktiv-nokkel", 2.0) == (
        302,
        b"omdirigeringskropp",
    )
    assert [r[0] for r in sett] == ["init", "request", "close"]
