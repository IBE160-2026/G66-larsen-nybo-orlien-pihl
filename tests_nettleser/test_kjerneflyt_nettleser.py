"""Kjerneflyten i en ekte nettleser med testpar 1 (story 5.2, #37, T-7 og T-10).

Dekker det HTTP-testene i `tests/test_kjerneflyt.py` ikke ser: fokus etter stegbytte og ved feil,
autolagringen i steg 2 og sideoppdatering mens en redigering ennå ikke er kvittert.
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
