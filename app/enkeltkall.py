"""Én kontrollert analyse mot et *fast, fiktivt* testpar for #38.

Ingen CLI eller standardoppstart kobler inn HTTPS. En eventuell kaller må eksplisitt
injisere transport etter selvstendig kontroll og review. Dette er ikke en
betalingsautorisasjon: manuelle avkrysninger er ikke dokumentasjon i seg selv.
"""

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from app.config import Settings
from app.forste_kall_kontroll import (
    ForsteKallPlan,
    ManuelleKontrollpunkter,
    VEDTATT_MODELL,
    kontroller_forste_kall,
)
from app.manuell_avstemming import ManuellAvstemming
from app.models.api import ApiAdapter, Transport
from app.models.budget import Kostnadssperre, Kostnadstak
from app.models.contracts import Analyse, Modellresultat, ModelltransportDeaktivert
from app.terminaloppstart import sperret_serverlevetid

_TESTMAPPE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "job-applications"
_PAR = _TESTMAPPE / "01-mangler-sertifikat"
# Git-blob-hasher til versjonert, fiktivt testpar 1. Avvis endrede lokale filer.
_CV_BLOB = "4f065de0fd7acfc82ae5263031a51cf8c21b9818"
_ANNONSE_BLOB = "c570ec21742dfb6c5b34ab3f45168e45536bd34f"


@dataclass(frozen=True)
class ModellprisForTest:
    """Manuelt oppgitt modellbinding. Må kontrolleres mot leverandøren før live."""

    modell: str
    tak: Kostnadstak


@dataclass(frozen=True)
class EttKallResultat:
    """En analyse med forventet maksreservasjon – ingen automatisk avstemming."""

    plan: ForsteKallPlan
    analyse: Modellresultat[Analyse]


class UavklartLeverandorkall(Exception):
    """Et transportforsøk kan ha blitt belastet, også ved timeout/ugyldig svar."""

    def __init__(self, maks_ore: int) -> None:
        self.maks_reservasjon_ore = maks_ore
        super().__init__(f"Leverandørkall uavklart; avstem inntil {maks_ore} øre i Teams.")


def _les_fast_testfil(navn: str, forventet_blob: str) -> str:
    """Les bare det fastlagte fiktive testgrunnlaget fra repoet."""
    fil = _PAR / navn
    # Normaliser CRLF fra git checkout på Windows før blobverifisering.
    innhold = fil.read_text(encoding="utf-8").replace("\r\n", "\n")
    data = innhold.encode("utf-8")
    git_blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data)
    if git_blob.hexdigest() != forventet_blob:
        raise Kostnadssperre
    return innhold


def kjor_ett_analysekall(
    *,
    settings: Settings,
    avstemming: ManuellAvstemming,
    priser: ModellprisForTest,
    kontrollpunkter: ManuelleKontrollpunkter,
    transport: Transport | None = None,
) -> EttKallResultat:
    """Høyst ett analysekall, under OS-lås og forhåndsreservert beløp.

    Med transport=None (standard) stopper funksjonen før noen utsending.
    En separat, uavhengig gjennomgått oppstart må velge eventuell HTTPS.
    """
    if (
        type(settings) is not Settings
        or settings.mode != "api"
        or settings.openai_modell != VEDTATT_MODELL
        or type(priser) is not ModellprisForTest
        or priser.modell != settings.openai_modell
        or type(priser.tak) is not Kostnadstak
        or type(settings.openai_api_key) is not str
        or not settings.openai_api_key.strip()
    ):
        raise Kostnadssperre
    # Første *ekte* kall må ikke starte med tidligere uavklarte belastninger.
    if type(avstemming) is not ManuellAvstemming or avstemming.uavklart_ore != 0:
        raise Kostnadssperre

    plan = kontroller_forste_kall(
        modell=settings.openai_modell,
        avstemming=avstemming,
        priser=priser.tak,
        kontroller=kontrollpunkter,
    )
    if transport is None:
        raise ModelltransportDeaktivert
    if not isinstance(transport, Callable):
        raise Kostnadssperre

    # Les og verifiser fiktive tekstfiler *før* vi kan reservere eller sende.
    from app.models.contracts import Modellgrunnlag

    grunnlag = Modellgrunnlag(
        cv=_les_fast_testfil("cv.txt", _CV_BLOB),
        annonse=_les_fast_testfil("annonse.txt", _ANNONSE_BLOB),
        tittel="Sommervikar i hjemmetjenesten",
        arbeidsgiver="Testvik kommune",
    )

    sendt = False

    def transport_en_gang(kropp: bytes, nokkel: str, frist: float) -> tuple[int, bytes]:
        nonlocal sendt
        if sendt:
            raise Kostnadssperre
        sendt = True  # Marker før nettverket eventuelt startes.
        return transport(kropp, nokkel, frist)

    try:
        with sperret_serverlevetid() as budsjett:
            # Den eksisterende, atomiske tildelingen er beskyttet av OS-låsen.
            budsjett._tildel(
                avstemming.tildeling_ore,
                avstemming.dokumentert_brukt_ore,
                avstemming.uavklart_ore,
            )
            adapter = ApiAdapter(
                settings.openai_api_key,
                settings.openai_modell,
                budsjett,
                kostnadstak=priser.tak,
                transport=transport_en_gang,
            )
            analyse = adapter.analyser(grunnlag)
    except Exception:
        if sendt:
            # Reservasjon skal ikke frigis ut fra HTTP-status eller estimerte tokens.
            raise UavklartLeverandorkall(plan.maks_reservasjon_ore) from None
        raise

    return EttKallResultat(plan=plan, analyse=analyse)
