"""Tester av serverens validering av generert tekst, kildegrunnlag og veiledning (story 3.1–3.2)."""

import json
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from app import application
from app.gap_analyse import valider_analyse
from app.models import mock
from app.models.contracts import Mockscenario, Modellgrunnlag, Modellresultat
from app.sessions import Analysert, Tekstgrunnlag
from app.soknadstekst import TEKSTFEIL, TEKSTVALG, UgyldigTekst, bygg_soknadstekst

KONTRAKT = Path(__file__).parent / "fixtures" / "modellkontrakt"
HELT, FORSLAG = "helt_soknadsutkast", "forslag_til_formuleringer"
FORERKORT = "Førerkort klasse B"


@pytest.fixture
def grunnlag() -> Modellgrunnlag:
    return mock.eksempel()


@pytest.fixture
def analysert(grunnlag) -> Analysert:
    return application.analyser_grunnlag(grunnlag, mock.MockAdapter())


def bygg(analysert, raasvar, *, valg=HELT, svar=None, **annet):
    argumenter = {"cv": analysert.grunnlag.cv, "scenario": analysert.scenario, **annet}
    return bygg_soknadstekst(
        raasvar, valg=valg, analyse=analysert.analyse, svar=svar or {}, **argumenter
    )


def raa(tekst="Hei,\n\nEt brev.", valg=HELT) -> dict:
    return {"resultattype": valg, "tekst": tekst}


def kontrakt(filnavn: str) -> dict:
    return json.loads((KONTRAKT / filnavn).read_text(encoding="utf-8"))


def som_kontrakt(verdi):
    """Dataklassene har tupler der JSON-eksemplene har lister."""
    return json.loads(json.dumps(asdict(verdi)))


def test_tekstvalgene_er_de_to_i_kontrakten():
    assert TEKSTVALG == (HELT, FORSLAG)


@pytest.mark.parametrize("filnavn", ["helt-soknadsutkast.json", "forslag-til-formuleringer.json"])
def test_serveren_bygger_kildegrunnlag_og_veiledning_som_i_kontrakten(analysert, filnavn):
    fasit = kontrakt(filnavn)
    resultat = bygg(
        analysert,
        {felt: fasit[felt] for felt in ("resultattype", "tekst")},
        valg=fasit["resultattype"],
    )
    assert som_kontrakt(resultat.kildegrunnlag) == fasit["kildegrunnlag"]
    assert list(resultat.veiledning) == fasit["veiledning"]
    assert (resultat.kontraktversjon, resultat.tekst) == (1, fasit["tekst"])


def test_et_negativt_svar_gir_kontraktens_kildegrunnlag_og_ingen_utelatt_veiledning(analysert):
    fasit = kontrakt("helt-soknadsutkast-negativt-svar.json")
    resultat = bygg(
        analysert,
        {felt: fasit[felt] for felt in ("resultattype", "tekst")},
        svar={"forerkort-b": "Jeg har ikke førerkort"},
    )
    assert som_kontrakt(resultat.kildegrunnlag) == fasit["kildegrunnlag"]
    # «Du har svart at …» fra eksempelet kan ikke utledes regelbasert og bygges ikke
    assert resultat.veiledning == ()


def test_veiledningen_sier_fra_om_svar_mock_ikke_brukte(analysert):
    resultat = bygg(analysert, raa(), svar={"forerkort-b": "Snart"}, ubrukte_svar={"forerkort-b"})
    assert resultat.veiledning == (f"Mock brukte ikke svaret ditt om {FORERKORT}.",)
    assert [k.svar_gitt for k in resultat.kildegrunnlag.manglende_krav] == [True]
    assert [s.svar for s in resultat.kildegrunnlag.brukersvar] == ["Snart"]


def test_veiledningen_navngir_eksempel_cv_en_ved_fast_eksempel(analysert):
    scenario = Mockscenario("01-mangler-sertifikat", 1, mock.EKSEMPELMERKNAD)
    resultat = bygg(analysert, raa(), scenario=scenario)
    assert resultat.veiledning == (
        f"{FORERKORT} er et krav i annonsen. Eksempel-CV-en dokumenterer det ikke. "
        "Kravet er utelatt fra teksten.",
    )
    assert resultat.scenario == scenario


@pytest.mark.parametrize(
    ("valg", "raasvar"),
    [
        pytest.param(HELT, None, id="ikke-et-objekt"),
        pytest.param(HELT, "Et brev", id="bare-tekst"),
        pytest.param(HELT, {"tekst": "Et brev"}, id="mangler-type"),
        pytest.param(HELT, {"resultattype": HELT}, id="mangler-tekst"),
        pytest.param(HELT, {**raa(), "kildegrunnlag": {}}, id="modellens-kildepastand"),
        pytest.param(HELT, raa(tekst=7), id="tekst-er-tall"),
        pytest.param(HELT, raa(tekst=b"Et brev"), id="tekst-er-bytes"),
        pytest.param(HELT, raa(valg="annet"), id="ukjent-type"),
        pytest.param(HELT, raa(valg=FORSLAG, tekst="- Punkt"), id="annen-type-enn-valget"),
        pytest.param(HELT, raa(tekst=""), id="tom"),
        pytest.param(HELT, raa(tekst=" \r\n\t"), id="bare-blanktegn"),
        pytest.param(HELT, raa(tekst="Brev " + chr(0xD800)), id="ikke-utf-8"),
        pytest.param(FORSLAG, raa("Et punkt", FORSLAG), id="uten-strek"),
        pytest.param(FORSLAG, raa("- Ett\nTo", FORSLAG), id="ett-punkt-uten-strek"),
        pytest.param(FORSLAG, raa("-Ett", FORSLAG), id="uten-mellomrom"),
        pytest.param(FORSLAG, raa("- Ett\n- ", FORSLAG), id="tomt-punkt"),
        pytest.param(FORSLAG, raa("- Ett\n\n- To", FORSLAG), id="tom-linje"),
    ],
)
def test_ugyldig_tekstsvar_avvises(analysert, valg, raasvar):
    with pytest.raises(UgyldigTekst) as feil:
        bygg(analysert, raasvar, valg=valg)
    assert str(feil.value) == TEKSTFEIL


def test_crlf_blir_til_lf_for_punktene_kontrolleres(analysert):
    resultat = bygg(analysert, raa("- Ett\r\n- To", FORSLAG), valg=FORSLAG)
    assert resultat.tekst == "- Ett\n- To"


def test_linjeskift_foran_og_etter_forslagene_fjernes(analysert):
    resultat = bygg(analysert, raa("\r\n- Ett\r\n- To\r\n\r\n", FORSLAG), valg=FORSLAG)
    assert resultat.tekst == "- Ett\n- To"


def test_sitat_som_ikke_star_i_grunnlagets_cv_avviser_teksten(analysert):
    with pytest.raises(UgyldigTekst):
        bygg(analysert, raa(), cv="En CV uten sitatene")


def test_svar_og_tekst_vises_aldri_i_repr(analysert):
    resultat = bygg(analysert, raa("HEMMELIG-TEKST"), svar={"forerkort-b": "HEMMELIG-SVAR"})
    tekstgrunnlag = Tekstgrunnlag(analysert, (("forerkort-b", "HEMMELIG-SVAR"),), HELT)
    for objekt in (resultat, resultat.kildegrunnlag, *resultat.kildegrunnlag.brukersvar):
        assert "HEMMELIG" not in repr(objekt)
    assert "HEMMELIG" not in repr(tekstgrunnlag)


# --- Brukstilfellet ---


class Fastadapter:
    """Svarer med en fast tekst og husker hva den fikk."""

    def __init__(self, scenario: Mockscenario | None = None, tekst: str = "Et brev.") -> None:
        self.scenario = scenario
        self.tekst = tekst
        self.kall = []

    def lag_tekst(self, grunnlag, analyse, svar, resultattype):
        self.kall.append((grunnlag, analyse, svar, resultattype))
        return Modellresultat({"resultattype": resultattype, "tekst": self.tekst}, self.scenario)


def test_lag_tekst_sender_det_uforanderlige_grunnlaget_til_adapteren(analysert):
    grunnlag = Tekstgrunnlag(analysert, (("forerkort-b", "Svaret"),), HELT)
    adapter = Fastadapter(analysert.scenario)
    laget = application.lag_tekst(grunnlag, adapter)
    ((sendt, analyse, svar, valg),) = adapter.kall
    assert (sendt, svar, valg) == (analysert.grunnlag, {"forerkort-b": "Svaret"}, HELT)
    assert [k["id"] for k in analyse["kompetansekrav"]] == [
        k.id for k in (*analysert.analyse.mangler, *analysert.analyse.dokumentert)
    ]
    assert analyse["ansettelsesvilkar"] == []
    assert laget.grunnlag is grunnlag
    assert hash(laget.grunnlag) == hash(replace(grunnlag))


def test_en_modell_uten_scenario_far_ingen_veiledning_om_mock(analysert):
    uten_scenario = replace(analysert, scenario=None)
    grunnlag = Tekstgrunnlag(uten_scenario, (("forerkort-b", "Et eget svar"),), HELT)
    assert application.lag_tekst(grunnlag, Fastadapter()).resultat.veiledning == ()


def test_annet_scenario_enn_analysen_avvises(analysert):
    annet = Mockscenario("02-mangler-verktoy", 1)
    with pytest.raises(application.UgyldigModellresultat) as feil:
        application.lag_tekst(Tekstgrunnlag(analysert, (), HELT), Fastadapter(annet))
    assert str(feil.value) == TEKSTFEIL


@pytest.mark.parametrize("eksempel", [True, False], ids=["fast-eksempel", "egen-cv"])
def test_sitatene_kontrolleres_mot_testpar_1_bare_ved_merknad(analysert, eksempel):
    """Brukerens CV har ikke sitatene. Ved fast eksempel er det eksempel-CV-en som gjelder."""
    scenario = Mockscenario("01-mangler-sertifikat", 1, mock.EKSEMPELMERKNAD if eksempel else None)
    egen = replace(analysert.grunnlag, cv="Min helt egne CV")
    grunnlag = Tekstgrunnlag(replace(analysert, grunnlag=egen, scenario=scenario), (), HELT)
    if eksempel:
        assert application.lag_tekst(grunnlag, Fastadapter(scenario)).resultat.tekst
    else:
        with pytest.raises(application.UgyldigModellresultat):
            application.lag_tekst(grunnlag, Fastadapter(scenario))


def test_sitat_utenfor_eksempel_cv_en_avvises_ogsa_ved_merknad(analysert):
    scenario = Mockscenario("01-mangler-sertifikat", 1, mock.EKSEMPELMERKNAD)
    raasvar = {
        "kompetansekrav": [
            {"id": "a", "krav": "Krav", "status": "dekket", "kilde": "Bare i min CV"}
        ],
        "ansettelsesvilkar": [],
    }
    analyse = valider_analyse(raasvar, cv="Bare i min CV", tittel="T", arbeidsgiver="A")
    grunnlag = Modellgrunnlag("Bare i min CV", "Annonse", "T", "A")
    tekstgrunnlag = Tekstgrunnlag(Analysert(grunnlag, scenario, analyse), (), HELT)
    with pytest.raises(application.UgyldigModellresultat):
        application.lag_tekst(tekstgrunnlag, Fastadapter(scenario))
