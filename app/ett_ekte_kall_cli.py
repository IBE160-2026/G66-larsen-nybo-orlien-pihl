"""Sperret, manuell CLI for ett ekte analyseforsøk i #38.

Ingen API-nøkkel, priser eller autorisasjon er hardkodet. Uten eksplisitt --send,
privat kontrollfil utenfor Git-mappen og manuell bekreftelse brukes ikke HTTPS.
Denne modulen må uavhengig sikkerhetsreviewes FØR noen velger --send.
"""

import argparse
import json
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.config import Settings
from app.enkeltkall import ModellprisForTest, UavklartLeverandorkall, kjor_ett_analysekall
from app.forste_kall_kontroll import (
    VEDTATT_MODELL,
    ManuelleKontrollpunkter,
    kontroller_forste_kall,
)
from app.manuell_avstemming import ManuellAvstemming
from app.models.budget import Kostnadssperre, Kostnadstak

_ROTMAPPE = Path(__file__).resolve().parents[1]
_FELTER = {
    "modell",
    "input_tokens",
    "output_tokens",
    "input_usd_per_million",
    "output_usd_per_million",
    "nok_per_usd",
    "avgiftsfaktor",
    "tildeling_ore",
    "dokumentert_brukt_ore",
    "uavklart_ore",
    "kontrollpunkter",
    "gruppevedtak_ref",
}
_BEKREFTELSE = "SEND ETT BETALT TESTKALL"
_ATTESTASJONER = tuple(ManuelleKontrollpunkter.__dataclass_fields__)


def _privat_fil(fil: Path) -> Path:
    """Kontrollfil kan ikke ligge i eller peke inn i Git-arbeidstreet."""
    if fil.is_symlink() or not fil.is_file():
        raise Kostnadssperre
    bane = fil.resolve()
    if bane.is_relative_to(_ROTMAPPE):
        raise Kostnadssperre
    return bane


def _heltall(verdi: object) -> int:
    if type(verdi) is not int or verdi < 0:
        raise Kostnadssperre
    return verdi


def _desimal(verdi: object) -> Decimal:
    if not isinstance(verdi, str):
        raise Kostnadssperre
    try:
        tall = Decimal(verdi)
    except InvalidOperation:
        raise Kostnadssperre from None
    if not tall.is_finite() or tall <= 0:
        raise Kostnadssperre
    return tall


def les_lokal_kontroll(
    fil: Path,
) -> tuple[ManuellAvstemming, ModellprisForTest, ManuelleKontrollpunkter]:
    """Les bare manuelle, ikke-hemmelige tall og attestasjoner fra privat JSON."""
    try:
        data = json.loads(_privat_fil(fil).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        raise Kostnadssperre from None
    if not isinstance(data, dict) or set(data) != _FELTER:
        raise Kostnadssperre
    if data["modell"] != VEDTATT_MODELL:
        raise Kostnadssperre
    referanse = data["gruppevedtak_ref"]
    if not isinstance(referanse, str) or not referanse.strip():
        raise Kostnadssperre
    felt = data["kontrollpunkter"]
    if not isinstance(felt, dict) or set(felt) != set(_ATTESTASJONER):
        raise Kostnadssperre
    if not all(type(verdi) is bool for verdi in felt.values()):
        raise Kostnadssperre

    avstemming = ManuellAvstemming(
        tildeling_ore=_heltall(data["tildeling_ore"]),
        dokumentert_brukt_ore=_heltall(data["dokumentert_brukt_ore"]),
        uavklart_ore=_heltall(data["uavklart_ore"]),
    )
    # Tidligere uavklarte leverandørkostnader må avstemmes før første kall.
    if avstemming.uavklart_ore != 0:
        raise Kostnadssperre
    priser = ModellprisForTest(
        modell=VEDTATT_MODELL,
        tak=Kostnadstak(
            input_tokens=_heltall(data["input_tokens"]),
            output_tokens=_heltall(data["output_tokens"]),
            input_usd_per_million=_desimal(data["input_usd_per_million"]),
            output_usd_per_million=_desimal(data["output_usd_per_million"]),
            nok_per_usd=_desimal(data["nok_per_usd"]),
            avgiftsfaktor=_desimal(data["avgiftsfaktor"]),
        ),
    )
    attester = ManuelleKontrollpunkter(**felt)
    # Dette kontrollerer tall og attestasjoner, men beviser ikke at de er sanne.
    kontroller_forste_kall(
        modell=priser.modell,
        avstemming=avstemming,
        priser=priser.tak,
        kontroller=attester,
    )
    return avstemming, priser, attester


def _lokale_settings() -> Settings:
    """Les nøkkel kun fra en lokal .env, aldri kommandolinjen eller kontrollfilen."""
    env_fil = _ROTMAPPE / ".env"
    if "OPENAI_API_KEY" in os.environ:
        # Må ikke overstyre den dokumenterte lokale .env med shell-variabler.
        raise Kostnadssperre
    if env_fil.is_symlink() or not env_fil.is_file():
        raise Kostnadssperre
    # .env skal være Git-ignorert. Nøkkelen leses aldri inn i logg/utskrift.
    return Settings(_env_file=env_fil)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manuell, sperret første modelltest (#38).")
    parser.add_argument(
        "--kontrollfil", type=Path, required=True, help="Privat JSON UTENFOR repoet"
    )
    valg = parser.add_mutually_exclusive_group(required=True)
    valg.add_argument("--sjekk", action="store_true", help="Kontroller kostnad, ingen nettverk")
    valg.add_argument(
        "--send", action="store_true", help="Ett ekte kall, krever ekstra bekreftelse"
    )
    args = parser.parse_args(argv)

    try:
        avstemming, priser, kontroller = les_lokal_kontroll(args.kontrollfil)
        plan = kontroller_forste_kall(
            modell=priser.modell,
            avstemming=avstemming,
            priser=priser.tak,
            kontroller=kontroller,
        )
        print(f"Modell: {plan.modell}; maks reservasjon: {plan.maks_reservasjon_ore} øre.")
        if args.sjekk:
            print("KUN KONTROLL. Ingen API-nøkkel lest og ingen HTTPS-kall utført.")
            return 0

        # Ingen automatiske/ikke-interaktive kall (for eksempel CI).
        if not sys.stdin.isatty():
            raise Kostnadssperre
        print(
            "Krever separat review og uttrykkelig gruppevedtak. "
            "Kontrollfilens avkrysninger er ikke bevis."
        )
        print("Et mislykket/avbrutt leverandørforsøk kan belastes og må avstemmes.")
        if input(f"Skriv nøyaktig '{_BEKREFTELSE}' for å fortsette: ") != _BEKREFTELSE:
            raise Kostnadssperre
        settings = _lokale_settings()
        # Ingen vanlig appoppstart får transport. Én eksplisitt kaller kobler inn HTTPS.
        from app.models.https_prosess import send_https

        resultat = kjor_ett_analysekall(
            settings=settings,
            avstemming=avstemming,
            priser=priser,
            kontrollpunkter=kontroller,
            transport=send_https,
        )
        print("Ett svar mottatt. Avstem leverandørforbruk FØR flere kall.")
        print(json.dumps(resultat.analyse.innhold, ensure_ascii=False, indent=2))
        return 0
    except KeyboardInterrupt:
        # Ctrl+C etter et eventuelt forsøk kan ikke brukes som betalingsbevis.
        print("AVBRUTT: kontroller mulig uavklart leverandørkostnad.", file=sys.stderr)
    except UavklartLeverandorkall as feil:
        print(
            f"STOPP: mulig belastning, avstem inntil {feil.maks_reservasjon_ore} øre i Teams.",
            file=sys.stderr,
        )
    except Exception:
        # Aldri skriv unntaksinnhold: det kan røpe miljødata eller leverandørsvar.
        print(
            "SPERRET/FEIL: ingen nytt kall. Kontroller krav og avstem eksponering.",
            file=sys.stderr,
        )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
