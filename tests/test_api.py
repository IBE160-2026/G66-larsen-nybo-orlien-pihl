"""Simulerte Responses-kall. Ingen leverandørnøkkel eller ekstern transport."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from http.client import HTTPSConnection
from threading import Barrier, Event
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from styrt_modell import TIMEOUT, i_tradd

from app import application
from app.config import Settings
from app.main import create_app
from app.models import api, budget, simuler_budsjett
from app.models.budget import (
    Budsjett,
    Kostnadssperre,
    Kostnadstak,
    UtilstrekkeligBudsjett,
    prosesslas,
    simulert_tildeling,
)
from app.models.contracts import (
    Modellgrunnlag,
    Modellinndatafeil,
    Modellresponsfeil,
    ModelltransportDeaktivert,
)
from app.sessions import UTLOPSTID
from tests.test_maler import les
from tests.test_okter import TESTBRUKER, Klokke, logg_inn_som_testbruker
from tests.test_steg_1 import ANNONSE, CV, analyser, arbeid, okt, send, stilling

TAK = Kostnadstak(16_000, 2_000, Decimal("0.25"), Decimal("2"), Decimal("11"), Decimal("1.25"))
ANALYSE = {
    "kompetansekrav": [
        {"id": "sertifikat", "krav": "Sertifikat", "status": "mangler", "kilde": None}
    ],
    "ansettelsesvilkar": [],
}
CV_MED_KONTAKTFELT = (
    "Curriculum Vitae\nOla B. Nordmann\nTlf 91234567\n\n"
    "Arbeidserfaring\nPython 3, 2020 Oslo kommune\n\nPrøveveien 12, 0123 Testby"
)


@pytest.mark.parametrize(
    "melding",
    [
        application.API_DEAKTIVERT,
        application.BUDSJETT_OPPBRUKT,
        application.KOSTNADSFEIL,
    ],
)
def test_sperremeldinger_gir_handlingsrad_uten_nytt_modellkall(melding):
    assert "Be den som kjører appen om å" in melding
    assert "mock-modus" in melding
    assert "Inndataene dine er beholdt." in melding


def pakk(data):
    return json.dumps(
        {
            "status": "completed",
            "output": [
                {"type": "message", "content": [{"type": "output_text", "text": json.dumps(data)}]}
            ],
        }
    ).encode()


@pytest.fixture(autouse=True)
def avvis_nettverk(monkeypatch):
    monkeypatch.setattr(HTTPSConnection, "connect", lambda *a, **kw: pytest.fail("Ekte transport"))


class FalskTransport:
    def __init__(self):
        self.kall = []
        self.status = 200
        self.vent = None

    def __call__(self, kropp, nokkel, timeout):
        data = json.loads(kropp)
        self.kall.append(data)
        assert nokkel == "fiktiv-nokkel"
        assert timeout == api.TRANSPORT_TIDSAVBRUDD
        if self.vent is not None:
            self.vent()
        if self.status != 200:
            return self.status, b"FIKTIV-HEMMELIGHET"
        if data["text"]["format"]["name"] == "analyse":
            return 200, pakk(ANALYSE)
        valg = json.loads(data["input"])["resultattype"]
        tekst = "Jeg søker på stillingen.\n\nVennlig hilsen\nOppdiktet Navn"
        if valg == "forslag_til_formuleringer":
            tekst = "- Jeg søker på stillingen."
        return 200, pakk({"resultattype": valg, "tekst": tekst})


@pytest.fixture
def flyt():
    klokke = Klokke()
    transport = FalskTransport()
    budsjett = Budsjett()
    adapter = api.ApiAdapter(
        "fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK, transport=transport
    )
    settings = Settings(mode="api", openai_api_key="fiktiv-nokkel", _env_file=None)
    app = create_app(settings, klokke, api_adapter=adapter)
    app.state.kontoer.opprett(TESTBRUKER["epost"], TESTBRUKER["passord"])
    with TestClient(app, follow_redirects=False) as klient:
        logg_inn_som_testbruker(klient)
        assert analyser(klient).status_code == 303
        yield klient, klokke, transport, budsjett


def varsel(klient):
    felt = {"cv": CV, "annonse": ANNONSE, **stilling(klient)}
    respons = send(klient, "analyser", **felt)
    assert respons.status_code == 200
    assert "autofocus" in les(respons.text).med_id("leverandor-avbryt").attributter
    return felt


def test_bekreftelse_csrf_budsjett_og_ingen_mock_fallback(flyt):
    klient, _, transport, _ = flyt
    felt = varsel(klient)
    assert transport.kall == []
    assert not okt(klient).leverandor_bekreftet
    assert arbeid(klient).cv == CV
    klient.get("/")
    assert not okt(klient).leverandor_bekreftet
    nytt = {**felt, "cv": "Nye fiktive CV-opplysninger"}
    assert send(klient, "analyser", **nytt).status_code == 200
    avbrutt = send(klient, "avbryt-leverandor", **nytt)
    assert "Nye fiktive CV-opplysninger" in avbrutt.text
    assert arbeid(klient).cv == CV
    assert send(klient, "send-og-analyser", **nytt).status_code == 409
    assert not transport.kall
    varsel(klient)
    assert send(klient, "send-og-analyser", token="feil", **felt).status_code == 403
    assert send(klient, "send-og-analyser", **{**felt, "cv": "endret"}).status_code == 409
    assert transport.kall == []
    respons = send(klient, "send-og-analyser", **felt)
    assert respons.status_code == 503
    assert application.KOSTNADSFEIL in respons.text
    assert "Prøv igjen" not in respons.text
    assert okt(klient).leverandor_bekreftet
    assert transport.kall == []


@pytest.mark.parametrize(
    ("modus", "melding"),
    [
        ("deaktivert", application.API_DEAKTIVERT),
        ("oppbrukt", application.BUDSJETT_OPPBRUKT),
        ("ukjent", application.KOSTNADSFEIL),
    ],
)
@pytest.mark.parametrize("operasjon", ["analyse", "tekst"])
def test_sperrer_viser_riktig_melding_uten_kall_eller_retry(flyt, modus, melding, operasjon):
    klient, _, transport, budsjett = flyt
    budsjett._tildel(11, 0, 0)
    felt = varsel(klient)
    if operasjon == "tekst":
        assert send(klient, "send-og-analyser", **felt).status_code == 303
    elif modus == "oppbrukt":
        budsjett.reserver(11)
    antall_kall = len(transport.kall)
    klient.app.state.modell = api.ApiAdapter(
        "fiktiv-nokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=None if modus == "ukjent" else TAK,
        transport=None if modus == "deaktivert" else transport,
    )
    if operasjon == "analyse":
        respons = send(klient, "send-og-analyser", **felt)
    else:
        oktverdi = okt(klient)
        respons = klient.post(
            "/tekst",
            data={
                "csrf": oktverdi.csrf,
                "visning": oktverdi.arbeid.svarlagring.visning,
                "sekvens": "1",
                "tekstvalg": "helt_soknadsutkast",
            },
        )
    assert respons.status_code == 503
    assert melding in respons.text
    assert "Prøv igjen" not in respons.text
    assert okt(klient).operasjoner[operasjon].forsok_id is None
    assert len(transport.kall) == antall_kall
    assert arbeid(klient).cv == CV


@pytest.mark.parametrize("tekstvalg", ["helt_soknadsutkast", "forslag_til_formuleringer"])
def test_simulert_api_flyt_med_begge_operasjoner(flyt, tekstvalg):
    klient, _, transport, budsjett = flyt
    budsjett._tildel(100, 0, 0)
    felt = varsel(klient)
    assert send(klient, "send-og-analyser", **felt).status_code == 303
    assert send(klient, "analyser", **felt).status_code == 409  # FR-21: analysen er låst
    assert len(transport.kall) == 1
    data = transport.kall[0]
    assert data["tools"] == []
    assert data["store"] is False
    assert data["max_output_tokens"] == 2_000
    assert data["text"]["format"]["strict"] is True
    assert TESTBRUKER["epost"] not in json.dumps(data)
    assert "OpenAI" not in klient.get("/gap-analyse").text
    oktverdi = okt(klient)
    data = {
        "csrf": oktverdi.csrf,
        "visning": oktverdi.arbeid.svarlagring.visning,
        "sekvens": "1",
        "tekstvalg": tekstvalg,
        "svar[sertifikat]": "Fiktivt svar",
    }
    respons = klient.post("/tekst", data=data)
    assert respons.status_code == 303
    assert len(transport.kall) == 2
    tekst = arbeid(klient).tekst.resultat.tekst
    if tekstvalg == "helt_soknadsutkast":
        assert tekst.endswith("Vennlig hilsen\nIda Testesen")
    else:
        assert tekst.startswith("- ")
    assert json.loads(transport.kall[-1]["input"])["resultattype"] == tekstvalg
    assert "Fiktivt svar" in transport.kall[-1]["input"]
    assert "Ida Testesen" not in transport.kall[-1]["input"]


@pytest.mark.parametrize("status,har_retry", [(401, False), (503, True)])
def test_leverandorfeil_trygg_og_manuell_retry(flyt, caplog, status, har_retry):
    klient, _, transport, budsjett = flyt
    budsjett._tildel(100, 0, 0)
    transport.status = status
    felt = varsel(klient)
    respons = send(klient, "send-og-analyser", **felt)
    assert respons.status_code == 502
    assert ("Prøv igjen" in respons.text) == har_retry
    assert len(transport.kall) == 1
    assert arbeid(klient).cv == CV
    assert "FIKTIV-HEMMELIGHET" not in respons.text + caplog.text
    assert "fiktiv-nokkel" not in respons.text + caplog.text
    assert CV not in caplog.text
    if har_retry:
        gjeldende = okt(klient).operasjoner["analyse"]
        transport.status = 200
        assert send(klient, "prov-igjen", forsok_id=gjeldende.forsok_id, **felt).status_code == 303
        assert len(transport.kall) == 2


@pytest.mark.parametrize("operasjon", ["analyse", "tekst"])
def test_api_timeout_er_tydelig_og_beholder_inndata(flyt, operasjon):
    klient, _, transport, budsjett = flyt
    budsjett._tildel(100, 0, 0)
    felt = varsel(klient)
    if operasjon == "tekst":
        assert send(klient, "send-og-analyser", **felt).status_code == 303

    def overskredet_transportfrist():
        raise TimeoutError

    transport.vent = overskredet_transportfrist
    if operasjon == "analyse":
        respons = send(klient, "send-og-analyser", **felt)
    else:
        gjeldende = okt(klient)
        respons = klient.post(
            "/tekst",
            data={
                "csrf": gjeldende.csrf,
                "visning": gjeldende.arbeid.svarlagring.visning,
                "sekvens": "1",
                "tekstvalg": "helt_soknadsutkast",
            },
        )
    assert respons.status_code == 503
    assert application.API_TIDSFRISTFEIL in respons.text
    assert "Prøv igjen" in respons.text
    assert arbeid(klient).cv == CV
    assert len(transport.kall) == (1 if operasjon == "analyse" else 2)


def test_adapter_avviser_overskredet_transportfrist_uten_a_frigjore_reservasjon(
    monkeypatch,
):
    klokkeslett = iter((100.0, 121.0))
    monkeypatch.setattr(api, "time", SimpleNamespace(monotonic=lambda: next(klokkeslett)))
    transport = FalskTransport()
    budsjett = Budsjett()
    budsjett._tildel(11, 0, 0)
    adapter = api.ApiAdapter(
        "fiktiv-nokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=TAK,
        transport=transport,
    )
    with pytest.raises(TimeoutError):
        adapter.analyser(Modellgrunnlag("Fiktiv CV", "Annonse", "Medarbeider", "Firma"))
    assert len(transport.kall) == 1
    with pytest.raises(Kostnadssperre):
        budsjett.reserver(1)


def test_utlopt_okt_for_bekreftelse_sender_ingenting(flyt):
    klient, klokke, transport, budsjett = flyt
    budsjett._tildel(100, 0, 0)
    felt = varsel(klient)
    csrf = okt(klient).csrf
    klokke.gaa(UTLOPSTID + 1)
    assert send(klient, "send-og-analyser", token=csrf, **felt).status_code == 303
    assert transport.kall == []


def test_sen_og_duplisert_modelloperasjon(flyt):
    klient, klokke, transport, budsjett = flyt
    budsjett._tildel(11, 0, 0)
    felt = varsel(klient)
    csrf = okt(klient).csrf
    startet, avslutt = Event(), Event()

    def vent():
        startet.set()
        assert avslutt.wait(TIMEOUT)

    transport.vent = vent
    tråd, resultat = i_tradd(lambda: send(klient, "send-og-analyser", token=csrf, **felt))
    try:
        assert startet.wait(TIMEOUT)
        klokke.gaa(31)
        respons = send(klient, "analyser", token=csrf, **felt)
        assert respons.status_code == 503
    finally:
        avslutt.set()
        tråd.join(TIMEOUT)
    assert resultat[0].status_code == 503
    assert len(transport.kall) == 1
    assert arbeid(klient).analysert is None
    with pytest.raises(Kostnadssperre):
        budsjett.reserver(1)


def test_ukjent_kostnad_overskridelse_og_ekte_transport_er_sperret():
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    falsk = FalskTransport()
    grunnlag = Modellgrunnlag("CV", "Annonse", "Tittel", "Firma")
    with pytest.raises(Kostnadssperre):
        api.ApiAdapter("fiktiv-nokkel", "fiktiv-modell", budsjett, transport=falsk).analyser(
            grunnlag
        )
    with pytest.raises(ModelltransportDeaktivert):
        api.ApiAdapter("fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK).analyser(
            grunnlag
        )
    adapter = api.ApiAdapter(
        "fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK, transport=falsk
    )
    with pytest.raises(Modellinndatafeil):
        adapter.analyser(Modellgrunnlag("ø" * (api.TEKSTGRENSE + 1), "Annonse", "Tittel", "Firma"))
    # Et for lavt *verifisert kostnadstak* stopper også gyldige tekster før transport.
    with pytest.raises(Kostnadssperre):
        adapter.analyser(Modellgrunnlag("ø" * 9_000, "Annonse", "Tittel", "Firma"))
    assert not falsk.kall
    budsjett.reserver(100)


@pytest.mark.parametrize(
    ("cv", "annonse"),
    [
        ("ø" * api.TEKSTGRENSE, "漢" * api.TEKSTGRENSE),
        ('"\\' * (api.TEKSTGRENSE // 2), "A" * api.TEKSTGRENSE),
        ("B" * 8_000, "C" * 8_000),
    ],
    ids=["unicode-full-grense", "json-escaping-full-grense", "vanlig-tekst"],
)
def test_api_godtar_innenfor_begge_dokumentgrensene_med_dekkende_budsjett(cv, annonse):
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    transport = FalskTransport()
    tak = Kostnadstak(
        api.INNDATABYTES,
        api.UTDATA_TOKENS,
        Decimal("0.25"),
        Decimal("2"),
        Decimal("11"),
        Decimal("1.25"),
    )
    adapter = api.ApiAdapter(
        "fiktiv-nokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=tak,
        transport=transport,
    )
    resultat = adapter.analyser(Modellgrunnlag(cv, annonse, "Medarbeider", "Fiktivt AS"))
    assert resultat.innhold == ANALYSE
    assert len(transport.kall) == 1
    sendt = json.loads(transport.kall[0]["input"])
    assert sendt["cv"] == cv
    assert sendt["annonse"] == annonse
    assert len(json.dumps(transport.kall[0], ensure_ascii=False).encode("utf-8")) <= (
        api.INNDATABYTES
    )


def test_api_stopper_for_stor_totalforesporsel_for_budsjett_og_transport():
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    transport = FalskTransport()
    adapter = api.ApiAdapter(
        "fiktiv-nokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=TAK,
        transport=transport,
    )
    with pytest.raises(Modellinndatafeil):
        adapter._kall(
            "analyse",
            {"tittel": "A" * api.INNDATABYTES, "cv": "CV", "annonse": "annonse"},
        )
    assert transport.kall == []
    # Ingen reservasjon ble gjort av avvist forespørsel.
    budsjett.reserver(100)


def test_reservasjon_vinner_atomisk_og_bare_dokumentert_belop_frigis():
    budsjett = Budsjett()
    budsjett._tildel(11, 9_980, 9)
    assert TAK.ore(1_000, 2_000) == 11
    with pytest.raises(UtilstrekkeligBudsjett):
        budsjett.reserver(12)
    port = Barrier(2)

    def reserver():
        port.wait(TIMEOUT)
        try:
            return budsjett.reserver(11)
        except Kostnadssperre:
            return None

    with ThreadPoolExecutor(max_workers=2) as arbeidere:
        jobber = [arbeidere.submit(reserver) for _ in range(2)]
        referanser = [jobb.result(TIMEOUT) for jobb in jobber]
    assert referanser.count(None) == 1
    referanse = next(r for r in referanser if r is not None)
    budsjett.avstem_dokumentert(referanse, 8)
    budsjett.reserver(3)
    with pytest.raises(Kostnadssperre):
        Budsjett().reserver(1)


def test_terminalavstemming_og_eksklusiv_prosesslas():
    class Terminal:
        def __init__(self, *svar):
            self.svar = iter(svar)

        def isatty(self):
            return True

        def les(self, ledetekst):
            return next(self.svar)

    with pytest.raises(Kostnadssperre), simulert_tildeling(Terminal("NEI")):
        pytest.fail("Uavstemt tildeling")
    with simulert_tildeling(Terminal("AVSTEMT", "20", "9000", "980")) as budsjett:
        budsjett.reserver(20)
        with pytest.raises(Kostnadssperre), prosesslas():
            pytest.fail("Parallelle budsjetter")
    with pytest.raises(Kostnadssperre):
        budsjett.reserver(1)
    with pytest.raises(Kostnadssperre):
        budsjett._tildel(20, 9_000, 980)
    with prosesslas():
        pass


def test_prosesslas_ved_krasj_og_ny_prosess():
    kommando = [
        sys.executable,
        "-c",
        "import os; from app.models.budget import prosesslas; "
        "las = prosesslas(); las.__enter__(); os._exit(9)",
    ]
    with prosesslas():
        # En annen prosess kommer ikke til os._exit(9) mens denne kjøringen har låsen.
        resultat = subprocess.run(kommando, capture_output=True, timeout=20, check=False)
        assert resultat.returncode != 9
        assert b"Kostnadssperre" in resultat.stderr
    resultat = subprocess.run(kommando, capture_output=True, timeout=20, check=False)
    assert resultat.returncode == 9
    with prosesslas(), pytest.raises(Kostnadssperre):
        Budsjett().reserver(1)


@pytest.mark.skipif(os.name == "nt", reason="Bare Unix-låsen bruker låsfil")
def test_unix_prosesslas_bruker_priv_katalog_og_tilgangsbegrenset_fil(tmp_path, monkeypatch):
    katalog = tmp_path / "privat-ad6"
    monkeypatch.setattr(budget, "_unix_laskatalog", lambda: katalog)
    with prosesslas():
        lasfil = katalog / "leverandor.lock"
        assert katalog.is_dir() and lasfil.is_file()
        assert katalog.stat().st_uid == os.geteuid()
        assert lasfil.stat().st_uid == os.geteuid()
        assert katalog.stat().st_mode & 0o077 == 0
        assert lasfil.stat().st_mode & 0o077 == 0
        with pytest.raises(Kostnadssperre), prosesslas():
            pytest.fail("Den samme prosessen fikk låsen to ganger")
    with prosesslas():
        assert (katalog / "leverandor.lock").is_file()


@pytest.mark.skipif(os.name == "nt", reason="Bare Unix-låsen bruker låsfil")
@pytest.mark.parametrize(
    "forurensning",
    ["katalog-symlink", "fil-symlink", "katalog-apen", "fil-apen", "hardlenke", "fifo"],
)
def test_unix_prosesslas_avviser_utrygg_lasfil_uten_sideeffekter(
    tmp_path, monkeypatch, forurensning
):
    katalog = tmp_path / "privat-ad6"
    offer = tmp_path / "viktig-fil"
    offer.write_text("behold-innholdet", encoding="utf-8")
    monkeypatch.setattr(budget, "_unix_laskatalog", lambda: katalog)
    if forurensning == "katalog-symlink":
        katalog.symlink_to(tmp_path, target_is_directory=True)
    else:
        katalog.mkdir(mode=0o700)
        lasfil = katalog / "leverandor.lock"
        if forurensning == "fil-symlink":
            lasfil.symlink_to(offer)
        elif forurensning == "katalog-apen":
            katalog.chmod(0o777)
        elif forurensning == "fil-apen":
            lasfil.touch()
            lasfil.chmod(0o666)
        elif forurensning == "hardlenke":
            offer.chmod(0o600)  # Bruk trygge modus-biter, så det er linkantallet som avvises.
            os.link(offer, lasfil)
        elif forurensning == "fifo":
            os.mkfifo(lasfil, mode=0o600)
    with pytest.raises(Kostnadssperre), prosesslas():
        pytest.fail("Lås med usikkert oppsett skal ikke autoriseres")
    assert offer.read_text(encoding="utf-8") == "behold-innholdet"


@pytest.mark.skipif(os.name == "nt", reason="Bare Unix-låsen bruker låsfil")
def test_unix_prosesslas_skjuler_ikke_oserror_fra_kaller(tmp_path, monkeypatch):
    monkeypatch.setattr(budget, "_unix_laskatalog", lambda: tmp_path / "privat-ad6")
    with pytest.raises(OSError, match="feil i kaller"):
        with prosesslas():
            raise OSError("feil i kaller")
    # Kallerens unntak skal frigjøre låsen uten å gjøre feilen til kostnadssperre.
    with prosesslas():
        pass


def test_ugyldig_respons_gir_egen_feil_og_sender_bare_en_gang(flyt):
    klient, _, _, budsjett = flyt
    budsjett._tildel(11, 0, 0)
    antall = []

    def ubrukelig_respons(*args):
        antall.append(1)
        return 200, b'{"status":"incomplete"}'

    klient.app.state.modell = api.ApiAdapter(
        "fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK, transport=ubrukelig_respons
    )
    respons = send(klient, "send-og-analyser", **varsel(klient))
    assert respons.status_code == 502
    assert application.ANALYSEFEIL in respons.text
    assert arbeid(klient).analysert is None
    assert antall == [1]


def test_api_omstart_og_manglende_tall_gir_ingen_reservasjon(flyt):
    _, _, transport, budsjett = flyt
    for verdier in [(20, None, 0), (20, 9_900, 81), (True, 0, 0)]:
        with pytest.raises(Kostnadssperre):
            budsjett._tildel(*verdier)
    med_ukjent_valuta = Kostnadstak(
        16_000, 2_000, Decimal(1), Decimal(1), Decimal("NaN"), Decimal(1)
    )
    with pytest.raises(Kostnadssperre):
        med_ukjent_valuta.ore(1_000, 2_000)
    assert not transport.kall


@pytest.mark.parametrize("operasjon", ["analyse", "tekst"])
@pytest.mark.parametrize(
    "cv",
    [
        pytest.param(CV_MED_KONTAKTFELT, id="med-overskrift"),
        pytest.param(CV_MED_KONTAKTFELT.replace("Arbeidserfaring\n", ""), id="uten-overskrift"),
    ],
)
@pytest.mark.parametrize(
    ("linje", "beholdes"),
    [
        pytest.param("Ola B. Nordmann", False, id="navn-fjernes"),
        pytest.param("91234567", False, id="telefon-fjernes"),
        pytest.param("Python 3, 2020 Oslo kommune", True, id="erfaring-beholdes"),
        pytest.param("Prøveveien 12, 0123 Testby", False, id="gateadresse-fjernes"),
    ],
)
def test_cv_personvern_i_transport(operasjon, cv, linje, beholdes):
    budsjett = Budsjett()
    budsjett._tildel(11, 0, 0)
    transport = FalskTransport()
    adapter = api.ApiAdapter(
        "fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK, transport=transport
    )
    grunnlag = Modellgrunnlag(cv, "Annonse", "Stilling", "Firma")
    if operasjon == "analyse":
        adapter.analyser(grunnlag)
    else:
        adapter.lag_tekst(grunnlag, ANALYSE, {}, "helt_soknadsutkast")

    assert len(transport.kall) == 1
    kall = transport.kall[0]
    assert kall["text"]["format"]["name"] == operasjon
    sendt_cv = json.loads(kall["input"])["cv"]
    if beholdes:
        assert linje in sendt_cv.splitlines()
    else:
        assert linje not in kall["input"]


@pytest.mark.parametrize(
    "overskrift", ["Arbeidserfaring\n", ""], ids=["med-overskrift", "uten-overskrift"]
)
def test_umerket_postadresse_etter_blanklinje_fjernes(overskrift):
    cv = CV_MED_KONTAKTFELT.replace(
        "Arbeidserfaring\n", f"Solsiden 12, 0123 Testby\n\n{overskrift}"
    )
    adaptergrunnlag = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))
    assert "Solsiden 12, 0123 Testby" not in adaptergrunnlag["cv"]


@pytest.mark.parametrize(
    ("cv", "signatur"),
    [
        pytest.param(CV_MED_KONTAKTFELT, "[ditt navn]", id="telefon-alene-ikke-signatur"),
        pytest.param(
            CV_MED_KONTAKTFELT.replace("Ola B. Nordmann\n", ""),
            "[ditt navn]",
            id="usikkert-navn",
        ),
        pytest.param(
            CV_MED_KONTAKTFELT.replace("Ola B. Nordmann", "Senior utvikler"),
            "[ditt navn]",
            id="stillingstittel-med-telefon",
        ),
    ],
)
def test_cv_personvern_i_vist_brev(flyt, cv, signatur):
    klient, _, _, budsjett = flyt
    budsjett._tildel(100, 0, 0)
    felt = {"cv": cv, "annonse": ANNONSE, **stilling(klient)}
    assert send(klient, "analyser", **felt).status_code == 200
    assert send(klient, "send-og-analyser", **felt).status_code == 303
    oktverdi = okt(klient)
    respons = klient.post(
        "/tekst",
        data={
            "csrf": oktverdi.csrf,
            "visning": oktverdi.arbeid.svarlagring.visning,
            "sekvens": "1",
            "tekstvalg": "helt_soknadsutkast",
        },
    )
    assert respons.status_code == 303
    side = klient.get(respons.headers["location"])
    assert side.status_code == 200
    assert les(side.text).med_id("brev").raatekst.endswith(f"Vennlig hilsen\n{signatur}")


def test_signatur_uten_navn_ignorerer_stillingstittel_fra_cv():
    budsjett = Budsjett()
    budsjett._tildel(11, 0, 0)
    transport = FalskTransport()
    adapter = api.ApiAdapter(
        "fiktiv-nokkel", "fiktiv-modell", budsjett, kostnadstak=TAK, transport=transport
    )
    resultat = adapter.lag_tekst(
        Modellgrunnlag("Oppdiktet Navn\nErfaring: testarbeid", "Annonse", "Stilling", "Firma"),
        ANALYSE,
        {},
        "helt_soknadsutkast",
    )
    assert resultat.innhold["tekst"].endswith("Vennlig hilsen\n[ditt navn]")


@pytest.mark.parametrize(
    "avslutning",
    [
        "Vennlig hilsen\n\nOppdiktet Navn\n",
        "  vennlig  hilsen,\r\n \r\n  [Ditt navn]\r\n\r\n",
        "**Vennlig hilsen:**\n\n**Oppdiktet Navn**",
    ],
)
def test_signatur_normaliserer_avslutning_og_bruker_bare_cv_navn(avslutning):
    brev = "Jeg søker på stillingen.\n\nJeg viser til CV-en."
    assert api._signer(f"{brev}\n\n{avslutning}", "Navn: Ida Testesen") == (
        f"{brev}\n\nVennlig hilsen\nIda Testesen"
    )
    assert api._signer(f"{brev}\n\n{avslutning}", "CV uten navn").endswith(
        "Vennlig hilsen\n[ditt navn]"
    )


@pytest.mark.parametrize(
    "avslutning",
    [
        "Vennlig hilsen\nOppdiktet Navn\nJeg har truckførerbevis.",
        "Vennlig hilsen\nOppdiktet Navn, sertifisert elektriker",
        "Vennlig hilsen\n[Sic]",
        "Vennlig hilsen\nOppdiktet Navn\n\nVennlig hilsen\n[ditt navn]",
    ],
)
def test_signatur_avviser_ekstra_innhold_eller_flere_avslutninger(avslutning):
    with pytest.raises(Modellresponsfeil):
        api._signer(f"Jeg søker på stillingen.\n\n{avslutning}", "Navn: Ida Testesen")


@pytest.mark.parametrize(
    ("etikett", "navn"),
    [
        ("Navn : Anne-Marie Hansen", "Anne-Marie Hansen"),
        ("navn:\tKari O'Brien", "Kari O'Brien"),
        ("NAVN : Kari O’Brien", "Kari O’Brien"),
    ],
)
def test_navn_med_bindestrek_apostrof_og_varierende_kolon_behandles_likt(etikett, navn):
    cv = f"{etikett}\nErfaring: {navn} jobbet med fiktiv kundeservice."
    grunnlag = Modellgrunnlag(cv, "Fiktiv annonse", "Medarbeider", "Fiktivt AS")
    assert api._cv_navn(cv) == navn
    sendt = api.ApiAdapter._grunnlag(grunnlag)
    assert "navn:" not in sendt["cv"].casefold()
    assert navn not in sendt["cv"]
    assert "[navn fjernet]" in sendt["cv"]
    assert api._signer("Jeg søker på stillingen.\n\nMed vennlig hilsen\n[ditt navn]", cv).endswith(
        f"Vennlig hilsen\n{navn}"
    )


@pytest.mark.parametrize(
    ("tekstvalg", "tekst"),
    [
        (
            "helt_soknadsutkast",
            "Jeg, [navn fjernet], søker på stillingen.\n\nVennlig hilsen\n[ditt navn]",
        ),
        (
            "forslag_til_formuleringer",
            "- Kontakt meg på [e-post fjernet] om stillingen.",
        ),
    ],
)
def test_api_avviser_interne_personvernmarkorer_i_generert_tekst(tekstvalg, tekst):
    budsjett = Budsjett()
    budsjett._tildel(100, 0, 0)
    kall = []

    def falsk_transport(kropp, nokkel, tidsavbrudd):
        kall.append(json.loads(kropp))
        assert nokkel == "fiktiv-nokkel"
        return 200, pakk({"resultattype": tekstvalg, "tekst": tekst})

    adapter = api.ApiAdapter(
        "fiktiv-nokkel",
        "fiktiv-modell",
        budsjett,
        kostnadstak=TAK,
        transport=falsk_transport,
    )
    with pytest.raises(Modellresponsfeil):
        adapter.lag_tekst(
            Modellgrunnlag(
                "Navn: Ida Testesen\nKundeservice ved disk",
                "Annonse",
                "Medarbeider",
                "Fiktivt AS",
            ),
            ANALYSE,
            {},
            tekstvalg,
        )
    assert len(kall) == 1
    assert "[navn fjernet]" in kall[0]["instructions"]
    assert "[e-post fjernet]" in kall[0]["instructions"]


def test_terminalovelsen_bruker_bare_fiktiv_transport(monkeypatch, capsys):
    svar = iter(["AVSTEMT", "11", "0", "0"])
    monkeypatch.setattr(simuler_budsjett.Terminal, "isatty", lambda selv: True)
    monkeypatch.setattr(simuler_budsjett.Terminal, "les", lambda selv, ledetekst: next(svar))
    assert simuler_budsjett.main() == 0
    assert "ett falskt transportkall" in capsys.readouterr().out


@pytest.mark.parametrize(
    "adresse",
    [
        "Prøvevei 12, 0123 Testby",
        "Prøveveien 12, 0123 Testby",
        "Prøveallé 12, 0123 Testby",
        "Prøvealleen 12, 0123 Testby",
        "Storgata 5,\u00a00123 Oslo",
    ],
)
def test_cv_personvern_fjerner_gateadresser_med_vei_alle_og_nbsp(adresse):
    cv = f"Curriculum Vitae\nErfaring\n{adresse}\nPython 3, 2020 Oslo kommune"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert adresse not in sendt
    assert "Python 3, 2020 Oslo kommune" in sendt


@pytest.mark.parametrize(
    "kontaktlinje",
    [
        "Tlf\u00a0: 91234567",
        "Mobil\u00a0+47 91234567",
        "Tlf +47 91234567",
        "Mobil 91234567",
        "Telefon 91234567",
    ],
)
def test_cv_personvern_fjerner_telefon_med_nbsp_og_uten_kolon(kontaktlinje):
    cv = f"Curriculum Vitae\n{kontaktlinje}\n\nErfaring\nPython 3, 2020 Oslo kommune"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "91234567" not in sendt
    assert "Python 3, 2020 Oslo kommune" in sendt


@pytest.mark.parametrize(
    "erfaring",
    ["Mobil 2019 apputvikling", "Telefon 2 år support"],
)
def test_cv_personvern_beholder_erfaring_som_starter_med_telefonord(erfaring):
    cv = f"Curriculum Vitae\n\nErfaring\n{erfaring}"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert erfaring in sendt


@pytest.mark.parametrize(
    "cv",
    [
        "Ola Nordmann\nUtdanning\nola@x.no",
        "Ola Nordmann\nKompetanse: Python\nGateveien 3, 0123 Oslo",
    ],
)
def test_cv_personvern_navnet_fjernes_selv_med_seksjonsoverskrift_mellom(cv):
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Ola Nordmann" not in sendt
    assert "[navn fjernet]" in sendt


def test_cv_personvern_stillingstittel_med_telefon_blir_ikke_signatur():
    cv = "Curriculum Vitae\nSenior Utvikler\nTlf 91234567"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Senior Utvikler" not in sendt
    assert "91234567" not in sendt
    assert api._cv_navn(cv) is None
    assert api._signer("Jeg søker stillingen.\n\nVennlig hilsen\n[ditt navn]", cv).endswith(
        "Vennlig hilsen\n[ditt navn]"
    )


@pytest.mark.parametrize(
    "postnummer",
    ["1899", "1900", "2099", "2100", "5003"],
)
@pytest.mark.parametrize("overskrift", ["Erfaring\n", ""])
def test_cv_personvern_fjerner_tvetydig_postadresse_uansett_postnummer(postnummer, overskrift):
    adresse = f"Solsiden 12, {postnummer} Testby"
    cv = f"Curriculum Vitae\n\n{overskrift}{adresse}\nPython 3, 2020 Oslo kommune"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert adresse not in sendt
    assert "Python 3, 2020 Oslo kommune" in sendt


@pytest.mark.parametrize("overskrift", ["Arbeidserfaring\n", ""])
def test_cv_personvern_beholder_dokumentert_teknologierfaring(overskrift):
    cv = f"Curriculum Vitae\n\n{overskrift}Python 3, 2020 Oslo kommune"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Python 3, 2020 Oslo kommune" in sendt


def test_cv_personvern_stillingstittel_uten_blanklinje_blir_ikke_signatur():
    cv = "Senior Utvikler\nErfaring\nJava 17, 2021 Bekk AS"
    assert api._cv_navn(cv) is None
    assert api._signer("Jeg søker på stillingen.\n\nVennlig hilsen\n[ditt navn]", cv).endswith(
        "Vennlig hilsen\n[ditt navn]"
    )
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Java 17, 2021 Bekk AS" in sendt


@pytest.mark.parametrize(
    "telefon",
    [
        "Tlf 912 34 567 (privat)",
        "Mobil +47 912 34 567 (jobb)",
        "Tlf 91234567 (kun kvelder)",
    ],
)
def test_cv_personvern_fjerner_telefon_med_parentes_uten_kolon(telefon):
    cv = f"Curriculum Vitae\nOla Nordmann\n{telefon}\n\nErfaring\nPython"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "912" not in sendt
    assert telefon not in sendt
    assert "Ola Nordmann" not in sendt
    assert api._cv_navn(cv, til_rensing=True) == "Ola Nordmann"
    assert api._cv_navn(cv) is None


def test_cv_navn_finner_epost_femte_linjen_etter_kandidat():
    cv = "Ola Nordmann\nProfil\nMål\nSammendrag\nArbeidsgiver\nola@example.test"
    assert api._cv_navn(cv) == "Ola Nordmann"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Ola Nordmann" not in sendt


def test_cv_navn_ignorerer_to_overskrifter_foran_kontaktfelt():
    cv = "Ola Nordmann\nUtdanning\nErfaring\nProsjekter\nAnnet\nInteresser\nola@example.test"
    assert api._cv_navn(cv) == "Ola Nordmann"
    sendt = api.ApiAdapter._grunnlag(Modellgrunnlag(cv, "Annonse", "Stilling", "Firma"))["cv"]
    assert "Ola Nordmann" not in sendt
