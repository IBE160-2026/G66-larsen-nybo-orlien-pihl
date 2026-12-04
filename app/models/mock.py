"""Lokale, faste demoresultater for de fiktive testscenarioene."""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Literal, NotRequired, TypedDict

from app.models.contracts import (
    Analyse,
    GenerertTekst,
    Kompetansekrav,
    Mockscenario,
    Modellgrunnlag,
    Modellresultat,
    Tekstvalg,
)

# De fiktive scenarioene under tests brukes også som appdata i mock-modus.
_TESTMAPPE = Path(__file__).resolve().parents[2] / "tests"
TESTPAR = _TESTMAPPE / "fixtures" / "job-applications"
_SUPPLERENDE_TESTPAR = _TESTMAPPE / "testgrunnlag" / "scenarioer"
# Oppdater versjonen når eksempelgrunnlaget eller dets faste svar endres.
FIXTUREVERSJON = 1
EKSEMPELMERKNAD = "Teksten din er ikke analysert. Dette er et fast eksempel med fiktivt innhold."
# Testpar 1 er både eksempelet brukeren kan laste inn og grunnlaget for egen tekst
_EKSEMPELSCENARIO = "01-mangler-sertifikat"
_SUPPLERENDE_SCENARIOER = {
    "t8-kompetanse-og-vilkar",
    "t8-bare-vilkar",
    "t9-uten-krav",
}

# Tekstene bygger på dokumenterte kvalifikasjoner i det tilhørende testparet.
_CV_FORMULERINGER = {
    "01-mangler-sertifikat": (
        "Jeg er besøksvenn i Røde Kors besøkstjeneste.",
        "Jeg har samarbeidet med medstudenter i et gruppeprosjekt i helsefremmende arbeid.",
        "Jeg har norsk som morsmål.",
    ),
    "02-mangler-verktoy": (
        "Jeg studerer flyteknikk.",
        "Jeg kjenner Word og Excel og har brukt Excel til timelister og delelister.",
        "På verkstedet fulgte jeg sjekklistene og kvitterte for utført arbeid.",
    ),
    "03-studieprosjekt-dekker-krav": (
        "Jeg har jobbet med kundeservice ved disk på kafé.",
        "I et studieprosjekt planla jeg en næringslivsdag for 80 deltakere med medstudenter.",
        "Jeg snakker og skriver flytende engelsk.",
    ),
    "04-alle-krav-dekket": (
        "Jeg studerer til barnehagelærer og har jobbet som tilkallingsvikar i barnehage.",
        "Jeg har gjennomført førstehjelpskurs for barn og unge.",
        "Som speiderleder planlegger og leder jeg helgeturer i skog og fjell for barn.",
    ),
    "t8-kompetanse-og-vilkar": (
        "Jeg har erfaring med kundeservice ved disk.",
        "Jeg har norsk som morsmål.",
    ),
    "t8-bare-vilkar": ("Jeg har erfaring med kundeservice ved disk.",),
    "t9-uten-krav": ("Som kafémedarbeider serverte jeg kaffe og ryddet bord.",),
}

# Bare disse fiktive demosvarene brukes. Tomme og andre svar utelates.
_DEMOSVAR = {
    "forerkort-b": (
        "Jeg har førerkort klasse B",
        "Jeg har ikke førerkort",
        "Jeg øvelseskjører til klasse B",
    ),
    "tig-sveising": (
        "Jeg har erfaring med TIG-sveising",
        "Jeg har ikke erfaring med TIG-sveising",
        "Jeg har prøvd TIG-sveising én gang under veiledning",
    ),
    "tysk": (
        "Jeg kan føre samtaler på tysk",
        "Jeg kan ikke tysk",
        "Jeg kan noen enkle fraser på tysk",
    ),
}


def demosvar_for_krav(krav_id: str) -> tuple[str, ...]:
    """De faste svarene mock bruker for dette kompetansekravet."""
    return _DEMOSVAR.get(krav_id, ())


class _Fasitkrav(TypedDict):
    id: str
    krav: str
    status: Literal["dekket", "mangler"]
    kilde: NotRequired[str]


class _Fasit(TypedDict):
    stilling: NotRequired[dict[str, str]]
    krav: list[_Fasitkrav]
    ansettelsesvilkar: NotRequired[list[dict[str, str]]]


def _scenariomappe(scenario_id: str) -> Path:
    rot = _SUPPLERENDE_TESTPAR if scenario_id in _SUPPLERENDE_SCENARIOER else TESTPAR
    return rot / scenario_id


def _velg_scenario(grunnlag: Modellgrunnlag) -> Mockscenario:
    cv = grunnlag.cv.split()
    annonse = grunnlag.annonse.split()
    for scenario_id in _CV_FORMULERINGER:
        mappe = _scenariomappe(scenario_id)
        if cv != (mappe / "cv.txt").read_text(encoding="utf-8").split():
            continue
        annonser = (mappe / "annonse.txt", *(mappe / "varianter").glob("*.txt"))
        if any(annonse == fil.read_text(encoding="utf-8").split() for fil in annonser):
            scenario = Mockscenario(scenario_id, FIXTUREVERSJON)
            if all(
                rad.get("kilde") and rad["kilde"] in grunnlag.cv
                for rad in _les_fasit(scenario)["krav"]
                if rad["status"] == "dekket"
            ):
                return scenario
    return Mockscenario(_EKSEMPELSCENARIO, FIXTUREVERSJON, EKSEMPELMERKNAD)


def _les_fasit(scenario: Mockscenario) -> _Fasit:
    fil = _scenariomappe(scenario.scenario_id) / "fasit.json"
    return json.loads(fil.read_text(encoding="utf-8"))


def eksempel() -> Modellgrunnlag:
    """Testpar 1: eksempelet brukeren kan laste inn (FR-27), og grunnlaget for egen tekst."""
    mappe = TESTPAR / _EKSEMPELSCENARIO
    cv, annonse = ((mappe / fil).read_text(encoding="utf-8") for fil in ("cv.txt", "annonse.txt"))
    stilling = _les_fasit(Mockscenario(_EKSEMPELSCENARIO, FIXTUREVERSJON))["stilling"]
    return Modellgrunnlag(cv, annonse, stilling["tittel"], stilling["arbeidsgiver"])


def _normaliser_svar(svar: str) -> str:
    return " ".join(svar.casefold().split()).rstrip(" .!")


def brukt_demosvar(krav_id: str, svar: str) -> str | None:
    """Demosvaret mock skriver inn i teksten for dette svaret, eller None hvis svaret utelates."""
    svartekst = _normaliser_svar(svar)
    return next(
        (
            demosvar
            for demosvar in demosvar_for_krav(krav_id)
            if svartekst == _normaliser_svar(demosvar)
        ),
        None,
    )


class MockAdapter:
    """Kjøres lokalt i mock-modus."""

    def analyser(self, grunnlag: Modellgrunnlag) -> Modellresultat[Analyse]:
        scenario = _velg_scenario(grunnlag)
        fasit = _les_fasit(scenario)
        krav: list[Kompetansekrav] = [
            {
                "id": rad["id"],
                "krav": rad["krav"],
                "status": rad["status"],
                "kilde": rad.get("kilde"),
            }
            for rad in fasit["krav"]
        ]
        krav.sort(key=lambda rad: rad["status"] != "mangler")
        vilkar = [rad["vilkar"] for rad in fasit.get("ansettelsesvilkar", [])]
        return Modellresultat({"kompetansekrav": krav, "ansettelsesvilkar": vilkar}, scenario)

    def lag_tekst(
        self,
        grunnlag: Modellgrunnlag,
        analyse: Analyse,
        svar: Mapping[str, str],
        resultattype: Tekstvalg,
    ) -> Modellresultat[GenerertTekst]:
        scenario = _velg_scenario(grunnlag)
        formuleringer = list(_CV_FORMULERINGER[scenario.scenario_id])
        tittel, arbeidsgiver = grunnlag.tittel, grunnlag.arbeidsgiver

        if scenario.merknad:
            stilling = _les_fasit(scenario)["stilling"]
            tittel, arbeidsgiver = stilling["tittel"], stilling["arbeidsgiver"]

        for krav in analyse["kompetansekrav"]:
            if krav["status"] != "mangler":
                continue
            demosvar = brukt_demosvar(krav["id"], svar.get(krav["id"], ""))
            if demosvar is not None:
                formuleringer.append(f"{demosvar}.")

        innledning = f"Jeg søker stillingen «{tittel}» hos {arbeidsgiver}."
        match resultattype:
            case "helt_soknadsutkast":
                navn = (_scenariomappe(scenario.scenario_id) / "cv.txt").read_text(encoding="utf-8")
                tekst = "\n\n".join(
                    ("Hei,", innledning, *formuleringer, f"Vennlig hilsen\n{navn.splitlines()[0]}")
                )
            case "forslag_til_formuleringer":
                tekst = "\n".join(f"- {linje}" for linje in (innledning, *formuleringer))
            case _:
                raise ValueError("Ukjent tekstvalg.")

        return Modellresultat({"resultattype": resultattype, "tekst": tekst}, scenario)
