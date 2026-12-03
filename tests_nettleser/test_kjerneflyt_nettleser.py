"""Kjerneflyten i en ekte nettleser med testpar 1 (story 5.2, #37, T-7 og T-10).

Dekker det HTTP-testene i `tests/test_kjerneflyt.py` ikke ser: fokus etter stegbytte og ved feil,
autolagringen i steg 2 og 3, kopiering av teksten og sideoppdatering mens en redigering ennå ikke
er kvittert.
"""

import json
import re

from playwright.sync_api import Page, expect

from app.models.mock import demosvar_for_krav
from tests.test_documents import TESTPAR
from tests.test_okter import TESTBRUKER

PAR = TESTPAR / "01-mangler-sertifikat"
FASIT = json.loads((PAR / "fasit.json").read_text(encoding="utf-8"))
KRAV_ID = "forerkort-b"  # det manglende kravet i testpar 1
SVAR = demosvar_for_krav(KRAV_ID)[0]  # «Jeg har førerkort klasse B»


def logg_inn(page: Page) -> None:
    page.goto("/")
    expect(page).to_have_url(re.compile(r"/logg-inn$"))
    page.locator("#epost").fill(TESTBRUKER["epost"])
    page.locator("#passord").fill(TESTBRUKER["passord"])
    page.get_by_role("button", name="Logg inn").click()
    expect(page.locator("h1")).to_contain_text("Steg 1 av 3")


def analyser(page: Page) -> None:
    page.get_by_role("button", name="Analyser kravene").click()


def analyser_testpar_1(page: Page) -> None:
    """Lim inn testpar 1 og analyser to ganger: først kontroll av stillingsfeltene, så analysen."""
    page.locator("#cv").fill((PAR / "cv.txt").read_text(encoding="utf-8"))
    page.locator("#annonse").fill((PAR / "annonse.txt").read_text(encoding="utf-8"))
    analyser(page)
    expect(page.locator("#tittel")).to_have_value(FASIT["stilling"]["tittel"])
    expect(page.locator("#arbeidsgiver")).to_have_value(FASIT["stilling"]["arbeidsgiver"])
    analyser(page)
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")


def svarfelt(page: Page):
    return page.locator(f'textarea[name="svar[{KRAV_ID}]"]')


def lag_tekst(page: Page) -> None:
    page.get_by_role("button", name="Lag tekst").click()
    expect(page.locator("h1")).to_contain_text("Steg 3 av 3")


def test_hele_flyten_fra_innlogging_til_tekst(side):
    page = side.page
    logg_inn(page)
    analyser_testpar_1(page)
    expect(page.get_by_role("heading", name=FASIT["krav"][0]["krav"])).to_be_visible()

    svarfelt(page).fill(SVAR)
    lag_tekst(page)

    tittel, arbeidsgiver = FASIT["stilling"]["tittel"], FASIT["stilling"]["arbeidsgiver"]
    tekst = page.locator("#brev").input_value()
    assert f"Jeg søker stillingen «{tittel}» hos {arbeidsgiver}." in tekst
    assert f"{SVAR}." in tekst
    expect(page.locator(".kildeliste")).to_contain_text(f"«{SVAR}»")
    assert side.server.kall == (1, 1)


def test_fokus_pa_overskriften_ved_stegbytte(side):
    page = side.page
    logg_inn(page)
    analyser_testpar_1(page)
    expect(page.locator("h1")).to_be_focused()

    lag_tekst(page)
    expect(page.locator("h1")).to_be_focused()

    stegindikator = page.get_by_role("navigation", name="Steg")
    stegindikator.get_by_role("link", name="Gap-analyse").click()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")
    expect(page.locator("h1")).to_be_focused()

    stegindikator.get_by_role("link", name="CV og annonse").click()
    expect(page.locator("h1")).to_contain_text("Steg 1 av 3")
    expect(page.locator("h1")).to_be_focused()
    assert side.server.kall == (1, 1)


def test_fokus_pa_forste_ugyldige_felt_i_steg_1(side):
    page = side.page
    logg_inn(page)

    analyser(page)  # tom CV og tom annonse
    expect(page.locator("#cv")).to_be_focused()
    expect(page.locator("#cv")).to_have_attribute("aria-invalid", "true")

    page.locator("#cv").fill((PAR / "cv.txt").read_text(encoding="utf-8"))
    analyser(page)  # gyldig CV, tom annonse
    expect(page.locator("#annonse")).to_be_focused()
    expect(page.locator("#annonse")).to_have_attribute("aria-invalid", "true")
    expect(page.locator("#cv")).not_to_have_attribute("aria-invalid", "true")
    assert side.server.kall == (0, 0)


def test_ukvittert_svar_overlever_sideoppdatering(side):
    """T-10: lagringen holdes igjen på serveren til omlastingen har startet."""
    page, server = side.page, side.server
    logg_inn(page)
    analyser_testpar_1(page)
    felt = svarfelt(page)
    status = page.locator(f"#{felt.get_attribute('id')}-lagring")

    server.klokke.gaa(60)
    lagret_kl = server.klokke()
    server.lagring.hold()
    try:
        felt.fill(SVAR)
        page.reload()
    finally:
        server.lagring.slipp()

    # Lagringen måtte vente til omlastingen av steg 2 hadde startet
    assert server.lagring.holdt == 1
    expect(felt).to_have_value(SVAR)
    expect(status).to_have_text("Lagret i økten")
    expect(page.locator("#svar-lagringsfeil")).to_be_empty()
    sist_aktiv = server.sist_aktiv(side.okt_id())
    assert sist_aktiv == lagret_kl  # lagringen ble registrert som aktivitet

    # En ny sideoppdatering forlenger ikke økten og starter ingen kall
    server.klokke.gaa(60)
    page.reload()
    expect(felt).to_have_value(SVAR)
    assert server.sist_aktiv(side.okt_id()) == sist_aktiv
    assert server.kall == (1, 0)


# --- Steg 3: kopiering og sideoppdatering (story 3.3, PR #77) ---

KOPIERT = "Kopiert. Lim inn teksten der du skriver søknaden."
SPERRET = "Nettleseren tillot ikke kopiering. Teksten er markert – trykk Ctrl+C."
VEILEDNING = "Veiledning – ikke del av søknaden"


def til_steg_3_uten_svar(page: Page) -> None:
    """Testpar 1 uten svar på førerkortkravet, så steg 3 også viser veiledningen."""
    logg_inn(page)
    analyser_testpar_1(page)
    lag_tekst(page)
    expect(page.get_by_text(VEILEDNING)).to_be_visible()


def test_kopier_tekst_kopierer_bare_brevet_og_hakker_av(side):
    page = side.page
    page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=side.server.url)
    til_steg_3_uten_svar(page)
    punkt = page.locator("#kopier-punkt")
    expect(punkt).to_contain_text("Gjenstår")

    page.get_by_role("button", name="Kopier tekst").click()

    expect(page.locator("#kopimelding")).to_contain_text(KOPIERT)
    expect(punkt).to_contain_text("Gjort")
    # Windows kan legge til CR i utklippstavlen. Innholdet er det samme.
    utklipp = page.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
    assert utklipp == page.locator("#brev").input_value()
    # Veiledningen står på siden, men er ikke en del av det som kopieres
    expect(page.get_by_text("Kravet er utelatt fra teksten.")).to_be_visible()
    assert "Kravet er utelatt" not in utklipp
    assert side.server.kall == (1, 1)

    # En endring etter kopiering gjør at teksten må kopieres på nytt
    page.locator("#brev").press("End")
    page.locator("#brev").press_sequentially(" Endret.")
    expect(punkt).to_contain_text("Gjenstår")
    expect(page.locator("#kopimelding")).to_be_empty()


def test_sperret_utklippstavle_markerer_teksten_og_ber_om_ctrl_c(side):
    page = side.page
    # Slik avviser nettleseren skriving til utklippstavlen
    page.add_init_script(
        "Object.defineProperty(navigator.clipboard, 'writeText', {value: () =>"
        " Promise.reject(new DOMException('Nektet', 'NotAllowedError'))});"
    )
    til_steg_3_uten_svar(page)

    page.get_by_role("button", name="Kopier tekst").click()

    expect(page.locator("#kopimelding")).to_contain_text(SPERRET)
    brev = page.locator("#brev")
    expect(brev).to_be_focused()
    start, slutt, lengde = brev.evaluate("f => [f.selectionStart, f.selectionEnd, f.value.length]")
    assert (start, slutt) == (0, lengde) and lengde > 0  # hele teksten er markert
    expect(page.locator("#kopimelding")).not_to_contain_text("Kopiert.")
    punkt = page.locator("#kopier-punkt")
    expect(punkt).to_contain_text("Gjenstår")

    # Ctrl+C på den markerte teksten regnes som kopiering
    brev.press("Control+C")
    expect(punkt).to_contain_text("Gjort")
    assert side.server.kall == (1, 1)


def test_ukvittert_redigering_i_steg_3_overlever_sideoppdatering(side):
    """T-10 i steg 3: lagringen holdes igjen på serveren til omlastingen har startet."""
    page, server = side.page, side.server
    til_steg_3_uten_svar(page)
    brev = page.locator("#brev")
    redigert = brev.input_value() + "\nEn setning jeg har skrevet selv."

    server.klokke.gaa(60)
    lagret_kl = server.klokke()
    server.lagring.hold()
    try:
        brev.fill(redigert)
        page.reload()
    finally:
        server.lagring.slipp()

    assert server.lagring.holdt == 1  # lagringen måtte vente til omlastingen av steg 3 startet
    expect(brev).to_have_value(redigert)
    expect(page.locator("#brev-lagring")).to_have_text("Lagret i økten")
    expect(page.locator("#brev-lagringsfeil")).to_be_empty()
    sist_aktiv = server.sist_aktiv(side.okt_id())
    assert sist_aktiv == lagret_kl  # lagringen ble registrert som aktivitet

    # En ny sideoppdatering forlenger ikke økten og starter ingen kall
    server.klokke.gaa(60)
    page.reload()
    expect(brev).to_have_value(redigert)
    assert server.sist_aktiv(side.okt_id()) == sist_aktiv
    assert server.kall == (1, 1)
