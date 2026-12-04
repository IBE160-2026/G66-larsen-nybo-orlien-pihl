"""Kjerneflyten i en ekte nettleser med testpar 1 (story 5.2, #37, T-7 og T-10).

Dekker det HTTP-testene i `tests/test_kjerneflyt.py` ikke ser: fokus etter stegbytte og ved feil,
autolagringen i steg 2, sideoppdatering mens en redigering ennå ikke er kvittert, og den modale
dialogene «Erstatt teksten» (story 3.4) og «Endre CV eller annonse» (story 3.5).
"""

import json
import re
import time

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


def apne_erstatt_dialogen(page: Page):
    """«Lag tekst» over egen tekst med endret grunnlag gir steg 2 med dialogen åpen."""
    page.locator("#lag-tekst").click()
    dialog = page.locator("dialog#erstatt")
    expect(dialog).to_be_visible()
    assert dialog.evaluate("dialog => dialog.matches(':modal')")
    return dialog


def test_dialogen_erstatt_teksten(side):
    """Story 3.4: fokus, Escape, «Behold teksten», inert side og «Lag ny tekst»."""
    page, server = side.page, side.server
    logg_inn(page)
    analyser_testpar_1(page)
    lag_tekst(page)
    page.locator("#brev").fill("Redigert av meg")
    expect(page.locator("#brev-lagring")).to_have_text("Lagret i økten")
    page.get_by_role("link", name="← Endre svar eller tekstvalg").click()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")
    page.get_by_role("radio", name="Forslag til formuleringer").check()

    dialog = apne_erstatt_dialogen(page)
    behold = dialog.get_by_role("button", name="Behold teksten")
    lag_knapp = page.locator("#lag-tekst")
    expect(behold).to_be_focused()
    # Resten av siden, også «Logg ut», kan ikke brukes mens dialogen er åpen. Tab når begge
    # knappene i dialogen og aldri et element i siden bak. Nettleserens eget grensesnitt
    # (document.body) er tillatt.
    fokusert = set()
    for _ in range(6):
        page.keyboard.press("Tab")
        fokusert.add(
            page.evaluate(
                "() => document.activeElement === document.body ? 'body'"
                " : document.activeElement.closest('dialog') ? document.activeElement.textContent"
                " : 'utenfor'"
            )
        )
    assert "utenfor" not in fokusert
    assert {"Behold teksten", "Lag ny tekst"} <= fokusert
    behold.focus()
    logg_ut = page.locator("header button")
    logg_ut.evaluate("knapp => knapp.focus()")
    expect(behold).to_be_focused()
    logg_ut.click(force=True)  # treffer den mørke bakgrunnen
    expect(dialog).to_be_visible()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")

    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(lag_knapp).to_be_focused()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")

    dialog = apne_erstatt_dialogen(page)
    dialog.get_by_role("button", name="Behold teksten").click()
    expect(dialog).to_be_hidden()
    expect(lag_knapp).to_be_focused()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")
    assert server.kall == (1, 1)

    # «Lag ny tekst» lukker dialogen, så «Lager tekst …» synes mens kallet pågår. Forespørselen
    # holdes igjen. Lokatorer og evaluate venter på navigasjonen, så siden melder selv fra.
    holdt, venting = [], []

    def hold_lag_tekst(route) -> None:
        if route.request.method == "POST":
            holdt.append(route)
        else:
            route.fallback()

    dialog = apne_erstatt_dialogen(page)
    page.route("**/tekst", hold_lag_tekst)
    page.expose_function("meldVenting", lambda *tilstand: venting.append(list(tilstand)))
    page.evaluate(
        """() => document.addEventListener("submit", () => setTimeout(() => meldVenting(
            document.getElementById("erstatt").open,
            document.getElementById("lag-tekst").textContent,
            document.querySelector("#erstatt [name=erstatt]").textContent,
        )))"""
    )
    dialog.get_by_role("button", name="Lag ny tekst").focus()
    page.keyboard.press("Enter")  # click() ville ventet på navigasjonen
    frist = time.monotonic() + 10
    while not (holdt and venting) and time.monotonic() < frist:
        page.wait_for_timeout(50)
    assert len(holdt) == 1
    assert venting == [[False, "Lager tekst …", "Lag ny tekst"]]
    holdt[0].fallback()
    expect(page.locator("h1")).to_contain_text("Steg 3 av 3")
    tekst = page.locator("#brev").input_value()
    assert "Redigert av meg" not in tekst
    assert all(linje.startswith("- ") for linje in tekst.split("\n"))
    assert server.kall == (1, 2)


def test_dialogen_endre_cv_eller_annonse(side):
    """Story 3.5: fra steg 2 og steg 1 er fokus på «Avbryt», Escape og «Avbryt» gir fokus tilbake
    til knappen, og «Forkast og endre» låser opp steg 1 uten at noe kalles.
    """
    page, server = side.page, side.server
    logg_inn(page)
    analyser_testpar_1(page)
    endre = page.locator("#endre-grunnlag")
    dialog = page.locator("dialog#endre")

    def apne_fra(lenke):
        lenke.click()
        expect(dialog).to_be_visible()
        assert dialog.evaluate("dialog => dialog.matches(':modal')")
        expect(dialog.get_by_role("button", name="Avbryt")).to_be_focused()

    apne_fra(endre)
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")
    # Resten av siden, også «Logg ut», kan ikke brukes mens dialogen er åpen
    for _ in range(4):
        page.keyboard.press("Tab")
        assert page.evaluate(
            "() => document.activeElement === document.body"
            " || document.activeElement.closest('dialog') !== null"
        )
    page.locator("header button").click(force=True)  # treffer den mørke bakgrunnen
    expect(dialog).to_be_visible()
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(endre).to_be_focused()
    apne_fra(endre)
    dialog.get_by_role("button", name="Avbryt").click()
    expect(dialog).to_be_hidden()
    expect(endre).to_be_focused()
    expect(page.locator("h1")).to_contain_text("Steg 2 av 3")

    # Steg 1 er låst etter analysen, og dialogen virker også derfra
    page.get_by_role("navigation", name="Steg").get_by_role("link", name="CV og annonse").click()
    expect(page.locator("h1")).to_contain_text("Steg 1 av 3")
    expect(page.locator("#cv")).to_have_attribute("readonly", "")
    expect(page.locator(".melding-info").first).to_contain_text("CV-en og annonsen er analysert.")
    apne_fra(endre)
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(endre).to_be_focused()
    expect(page.locator("#cv")).to_have_attribute("readonly", "")

    apne_fra(endre)
    dialog.get_by_role("button", name="Forkast og endre").click()
    expect(dialog).to_have_count(0)
    expect(page.locator("#cv")).not_to_have_attribute("readonly", "")
    expect(page.locator("#cv")).to_be_focused()
    expect(page.locator("#cv")).to_have_value(
        re.compile("Ida Testesen")
    )  # CV og annonse er beholdt
    analyser(page)  # uendret grunnlag
    expect(
        page.get_by_text("Endre CV-en eller annonsen før du analyserer på nytt.")
    ).to_be_visible()
    expect(page.locator("h1")).to_contain_text("Steg 1 av 3")
    assert server.kall == (1, 0)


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
