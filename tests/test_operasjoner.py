"""Tester av dupliserte kall og sene svar (story 1.9, FR-23, FR-30, T-4, T-6, T-10)."""

from threading import Barrier, Event

import pytest
from styrt_modell import TIMEOUT, StyrtModelloppgave, i_tradd

from app.accounts import Konto
from app.operasjoner import Operasjoner, UgyldigForsok, UgyldigOkt
from app.sessions import UTLOPSTID, Okter


class Klokke:
    def __init__(self) -> None:
        self.na = 1000.0

    def __call__(self) -> float:
        return self.na


@pytest.fixture
def klokke() -> Klokke:
    return Klokke()


@pytest.fixture
def okter(klokke) -> Okter:
    return Okter(klokke)


@pytest.fixture
def okt(okter):
    return okter.ny(Konto(id=1, epost="ida@eksempel.no"))


@pytest.fixture
def operasjoner(okter) -> Operasjoner:
    return Operasjoner(okter, tidsavbrudd=60)


def start_og_vent(operasjoner, okt, modell, handling="analyse", noekkel="v1"):
    """Starter første forespørsel i en tråd og venter til modellkallet faktisk pågår."""
    traad, resultat = i_tradd(operasjoner.kjor, okt, handling, noekkel, modell)
    modell.vent_til_startet()
    return traad, resultat


def observer_venting(okt, monkeypatch):
    venter = Event()
    ferdig = okt.operasjoner["analyse"]._ferdig
    vent = ferdig.wait

    def registrer_venting(tidsavbrudd):
        venter.set()
        return vent(tidsavbrudd)

    monkeypatch.setattr(ferdig, "wait", registrer_venting)
    return venter


# --- Duplikater ---


def test_samme_handling_to_ganger_mens_den_pagar_gir_ett_modellkall(operasjoner, okt):
    modell = StyrtModelloppgave("analysen")
    forste, r1 = start_og_vent(operasjoner, okt, modell)
    andre, r2 = i_tradd(operasjoner.kjor, okt, "analyse", "v1", modell)
    modell.slipp()
    forste.join(TIMEOUT)
    andre.join(TIMEOUT)
    assert modell.antall_kall == 1
    assert r1[0] is r2[0]
    assert r2[0].status == "ferdig"
    assert r2[0].resultat == "analysen"


def test_uendret_inndata_gjenbruker_gyldig_resultat_uten_nytt_kall(operasjoner, okt):
    modell = StyrtModelloppgave("analysen")
    modell.slipp()
    forste = operasjoner.kjor(okt, "analyse", "v1", modell)
    andre = operasjoner.kjor(okt, "analyse", "v1", modell)
    assert andre is forste
    assert modell.antall_kall == 1


def test_endret_inndata_starter_ny_operasjon_og_gjor_den_gamle_ugyldig(operasjoner, okt):
    gammel_modell = StyrtModelloppgave("gammel")
    traad, resultat = start_og_vent(operasjoner, okt, gammel_modell, noekkel="v1")
    ny_modell = StyrtModelloppgave("ny")
    ny_modell.slipp()
    ny = operasjoner.kjor(okt, "analyse", "v2", ny_modell)
    gammel_modell.slipp()
    traad.join(TIMEOUT)
    assert ny.status == "ferdig"
    assert resultat[0].status == "ugyldig"
    assert resultat[0].resultat is None
    assert okt.operasjoner["analyse"] is ny


def test_ulike_handlinger_i_samme_okt_blokkerer_ikke_hverandre(operasjoner, okt):
    """Låsen holdes ikke mens modellen svarer."""
    treg = StyrtModelloppgave("treg")
    traad, _ = start_og_vent(operasjoner, okt, treg, handling="analyse")
    rask = StyrtModelloppgave("rask")
    rask.slipp()
    andre, r2 = i_tradd(operasjoner.kjor, okt, "tekst", "v1", rask)
    andre.join(TIMEOUT)
    assert not andre.is_alive()
    assert r2[0].status == "ferdig"
    treg.slipp()
    traad.join(TIMEOUT)


# --- Sene svar ---


def test_svar_etter_utlop_publiseres_ikke(okter, okt, klokke):
    # Langt tidsavbrudd, så det er utløpet av økten som stopper svaret og ikke tidsavbruddet
    operasjoner = Operasjoner(okter, tidsavbrudd=10 * UTLOPSTID)
    modell = StyrtModelloppgave("hemmelig analyse")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    klokke.na += UTLOPSTID
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "ugyldig"
    assert resultat[0].resultat is None


def test_svar_etter_utlogging_publiseres_ikke(operasjoner, okter, okt):
    modell = StyrtModelloppgave("hemmelig analyse")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    okter.slett(okt.id)
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "ugyldig"
    assert resultat[0].resultat is None
    assert okt.operasjoner == {}


def test_svar_etter_bekreftet_endring_av_inndata_publiseres_ikke(operasjoner, okter, okt):
    modell = StyrtModelloppgave("analyse av gammel CV")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    okter.bekreft_endring(okt)
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "ugyldig"
    assert okt.revisjon == 1


def test_svar_publiseres_ikke_hvis_revisjonen_har_endret_seg(operasjoner, okt):
    """Egen kontroll i tillegg til at bekreft_endring ugyldiggjør, slik spesifikasjonen krever."""
    modell = StyrtModelloppgave("analyse av gammel CV")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    okt.revisjon += 1
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "ugyldig"


def test_svar_etter_tidsavbrudd_publiseres_ikke(operasjoner, okt, klokke):
    modell = StyrtModelloppgave("for sent")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    klokke.na += 60
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "feil"
    assert isinstance(resultat[0].feil, TimeoutError)
    assert resultat[0].resultat is None
    assert resultat[0].forsok_id


def test_svar_innen_tidsavbruddet_publiseres(operasjoner, okt, klokke):
    modell = StyrtModelloppgave("i tide")
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    klokke.na += 59
    modell.slipp()
    traad.join(TIMEOUT)
    assert resultat[0].status == "ferdig"


def test_ventende_forespørsel_vekkes_nar_operasjonen_blir_ugyldig(
    operasjoner, okter, okt, monkeypatch
):
    modell = StyrtModelloppgave()
    forste, _ = start_og_vent(operasjoner, okt, modell)
    venter = observer_venting(okt, monkeypatch)
    andre, r2 = i_tradd(operasjoner.kjor, okt, "analyse", "v1", modell)
    assert venter.wait(TIMEOUT)
    okter.slett(okt.id)
    andre.join(TIMEOUT)
    assert not andre.is_alive()
    assert r2[0].status == "ugyldig"
    modell.slipp()
    forste.join(TIMEOUT)


def test_rydding_og_modellresultat_kan_fullfores_samtidig(okter, okt, klokke, monkeypatch):
    operasjoner = Operasjoner(okter, tidsavbrudd=10 * UTLOPSTID)
    klar = Barrier(2)

    modell = StyrtModelloppgave("sent resultat")

    def modellresultat():
        resultat = modell()
        klar.wait(TIMEOUT)
        return resultat

    forste, r1 = i_tradd(operasjoner.kjor, okt, "analyse", "v1", modellresultat)
    modell.vent_til_startet()
    venter = observer_venting(okt, monkeypatch)
    andre, r2 = i_tradd(operasjoner.kjor, okt, "analyse", "v1", modell)
    assert venter.wait(TIMEOUT)
    klokke.na += UTLOPSTID

    def rydd():
        klar.wait(TIMEOUT)
        return okter.rydd()

    rydder, ryddet = i_tradd(rydd)
    modell.slipp()
    for traad in (rydder, forste, andre):
        traad.join(TIMEOUT)
        assert not traad.is_alive()

    assert ryddet in ([0], [1])
    assert modell.antall_kall == 1
    assert okter.er_utlopt(okt.id)
    assert okt.operasjoner == {}
    assert r1[0] is r2[0]
    assert r1[0].status == "ugyldig"
    assert r1[0].resultat is None


# --- Prøv igjen ---


def feilet(operasjoner, okt):
    modell = StyrtModelloppgave(feil=TimeoutError("modellen svarte ikke"))
    modell.slipp()
    operasjon = operasjoner.kjor(okt, "analyse", "v1", modell)
    assert operasjon.status == "feil"
    return operasjon


def test_feilet_operasjon_gir_engangs_id_og_startes_ikke_av_ny_vanlig_foresporsel(operasjoner, okt):
    operasjon = feilet(operasjoner, okt)
    assert operasjon.forsok_id
    ny_modell = StyrtModelloppgave("ikke kalt")
    ny_modell.slipp()
    assert operasjoner.kjor(okt, "analyse", "v1", ny_modell) is operasjon
    assert ny_modell.antall_kall == 0


def test_prov_igjen_med_gyldig_id_starter_ett_nytt_kall(operasjoner, okt):
    operasjon = feilet(operasjoner, okt)
    modell = StyrtModelloppgave("lyktes")
    modell.slipp()
    ny = operasjoner.proev_igjen(okt, "analyse", operasjon.forsok_id, modell)
    assert ny.status == "ferdig"
    assert ny.resultat == "lyktes"
    assert modell.antall_kall == 1


def test_engangs_id_kan_ikke_brukes_to_ganger(operasjoner, okt):
    operasjon = feilet(operasjoner, okt)
    forste = StyrtModelloppgave("lyktes")
    forste.slipp()
    operasjoner.proev_igjen(okt, "analyse", operasjon.forsok_id, forste)
    andre = StyrtModelloppgave("skal ikke kalles")
    andre.slipp()
    with pytest.raises(UgyldigForsok):
        operasjoner.proev_igjen(okt, "analyse", operasjon.forsok_id, andre)
    assert andre.antall_kall == 0


def test_to_samtidige_prov_igjen_gir_ett_kall_og_avviser_feil_id(operasjoner, okt, monkeypatch):
    forrige = feilet(operasjoner, okt)
    feilende_modell = StyrtModelloppgave(feil=TimeoutError())
    feilende_modell.slipp()
    operasjon = operasjoner.proev_igjen(okt, "analyse", forrige.forsok_id, feilende_modell)
    assert operasjon.status == "feil"
    assert operasjon.forsok_id != forrige.forsok_id
    modell = StyrtModelloppgave("lyktes")
    forste, r1 = i_tradd(operasjoner.proev_igjen, okt, "analyse", operasjon.forsok_id, modell)
    modell.vent_til_startet()
    venter = observer_venting(okt, monkeypatch)
    andre, r2 = i_tradd(operasjoner.proev_igjen, okt, "analyse", operasjon.forsok_id, modell)
    assert venter.wait(TIMEOUT)
    try:
        for feil_id in ("feil-ID", forrige.forsok_id):
            with pytest.raises(UgyldigForsok):
                operasjoner.proev_igjen(okt, "analyse", feil_id, modell)
    finally:
        modell.slipp()
    forste.join(TIMEOUT)
    andre.join(TIMEOUT)
    assert modell.antall_kall == 1
    assert r1[0] is r2[0]


def test_feil_engangs_id_avvises_uten_kall(operasjoner, okt):
    feilet(operasjoner, okt)
    modell = StyrtModelloppgave()
    modell.slipp()
    with pytest.raises(UgyldigForsok):
        operasjoner.proev_igjen(okt, "analyse", "gjettet", modell)
    assert modell.antall_kall == 0


def test_prov_igjen_uten_tidligere_operasjon_avvises(operasjoner, okt):
    with pytest.raises(UgyldigForsok):
        operasjoner.proev_igjen(okt, "analyse", "hva-som-helst", StyrtModelloppgave())


def test_feilmeldingen_beholdes_pa_operasjonen_for_visning(operasjoner, okt):
    operasjon = feilet(operasjoner, okt)
    assert isinstance(operasjon.feil, TimeoutError)
    assert operasjon.resultat is None


@pytest.mark.parametrize("utlopt", [True, False])
def test_inaktiv_okt_kan_ikke_starte_modellkall_eller_retry(
    operasjoner, okter, okt, klokke, utlopt
):
    operasjon = feilet(operasjoner, okt)
    if utlopt:
        klokke.na += UTLOPSTID
    else:
        okter.slett(okt.id)

    modell = StyrtModelloppgave()
    modell.slipp()
    with pytest.raises(UgyldigForsok):
        operasjoner.proev_igjen(okt, "analyse", operasjon.forsok_id, modell)
    with pytest.raises(UgyldigOkt):
        operasjoner.kjor(okt, "tekst", "v1", modell)
    assert okt.operasjoner == {}
    assert modell.antall_kall == 0


def test_utlogging_mellom_registrering_og_start_stoppa_kallet(operasjoner, okter, okt, monkeypatch):
    utfor = operasjoner._utfor

    def avbryt(okt, operasjon, kall):
        okter.slett(okt.id)
        return utfor(okt, operasjon, kall)

    monkeypatch.setattr(operasjoner, "_utfor", avbryt)
    modell = StyrtModelloppgave()
    modell.slipp()
    assert operasjoner.kjor(okt, "analyse", "v1", modell).status == "ugyldig"
    assert modell.antall_kall == 0


def test_vanlig_modellkall_kan_ikke_deles_via_retry(operasjoner, okt):
    modell = StyrtModelloppgave()
    traad, resultat = start_og_vent(operasjoner, okt, modell)
    try:
        with pytest.raises(UgyldigForsok):
            operasjoner.proev_igjen(okt, "analyse", "", modell)
    finally:
        modell.slipp()
        traad.join(TIMEOUT)
    assert resultat[0].status == "ferdig"
    assert modell.antall_kall == 1


def test_retry_avviser_id_fra_tidligere_revisjon(operasjoner, okt):
    gammel = feilet(operasjoner, okt)
    okt.revisjon += 1
    modell = StyrtModelloppgave()
    modell.slipp()
    with pytest.raises(UgyldigForsok):
        operasjoner.proev_igjen(okt, "analyse", gammel.forsok_id, modell)
    assert modell.antall_kall == 0
    assert operasjoner.kjor(okt, "analyse", "v1", modell) is not gammel
    assert modell.antall_kall == 1


def test_repr_skjuler_sensitive_operasjonsfelter(operasjoner, okt):
    operasjon = feilet(operasjoner, okt)
    operasjon.noekkel = "privat-operasjonsnokkel"
    operasjon.resultat = "privat-modellresultat"
    representasjon = repr(operasjon)
    assert operasjon.noekkel not in representasjon
    assert operasjon.resultat not in representasjon
    assert str(operasjon.feil) not in representasjon
    assert operasjon.forsok_id not in representasjon
