---
title: 'Endre svar eller teksttype (story 3.4)'
type: 'feature'
created: '2026-12-03'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'a3cfc7e7b90e810ecd6af474846a554492f62df2'
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 3 sier ikke fra når svar eller teksttype er endret etter at teksten ble laget, og «Erstatt teksten» er et spørsmål i siden der «Behold teksten» sender brukeren til steg 3, ikke den modale dialogen story 3.4 krever (midlertidig avvik i `deferred-work.md`, vedtatt 2026-12-01).

**Approach:** Vis «Eldre tekst»-meldingen på steg 3 når tekstgrunnlaget er endret, og bytt spørsmålet i steg 2 med en modal `<dialog>` som gjenbruker serverregelen fra story 3.3 (issue #34, gren `gh-34-endre-svar-og-teksttype`).

**Decisions:**
- Tekstvalget autolagres også når ingen krav mangler (samme `/gap-analyse/svar` med tomme svar), så «Eldre tekst» og «valg beholdt» virker for testpar 4. Uten svarfelt vises ingen «Lagre svar»-knapp og ingen svartekst (Helle 2026-12-03).
- Hele specen beholdes, selv om den er over 1 600 tokens (Helle 2026-12-03).
- Underagenter brukes i hele kjøringen (Helle 2026-12-03).

## Boundaries & Constraints

**Always:**
- Akseptansekriteriene for story 3.4 og UX-DR19. Tekster ordrett fra EXPERIENCE.md. Bare tokener fra DESIGN.md (`dialog`: `kort`, `rounded.xl`, bakgrunn `rgba(30,26,36,.55)`).
- Serveren avgjør om det skal spørres (`er_egenredigert` og endret `tekstgrunnlag`), som i dag. `erstatt` er bundet til tekstversjonen brukeren så, og publiseringssjekken (AD-4) er uendret.
- Dialogen: fokus på «Behold teksten», Escape gjør det samme, fokus går så til «Lag tekst →», og resten av siden, også «Logg ut», kan ikke brukes mens den er åpen (`showModal`).
- «Behold teksten» og Escape lar brukeren bli på steg 2 uten endring og uten modellkall. Mislykket ny generering beholder den gamle teksten med egne endringer.
- Uten JavaScript vises dialogen i siden (som i dag), og «Behold teksten» lukker den uten å forlate steg 2.
- Navigasjon og visning av steg 3 starter aldri modellkall og registrerer ikke aktivitet utover det som gjelder i dag.

**Never:**
- Story 3.5 (dialogen «Endre CV eller annonse»), leverandørvarselet (epic 4), nye avhengigheter, endringer i mock eller modellgrensesnitt, samordning mellom faner.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Tilbake til steg 2 | «← Endre svar eller tekstvalg» eller stegindikatoren | Steg 2 med svar og valg beholdt, intet modellkall | – |
| Eldre tekst | Svar eller teksttype lagret etter generering, GET `/tekst` | `melding-info` «Teksten ble laget før du endret svar eller tekstvalg. Gå til steg 2 og trykk «Lag tekst» for å oppdatere den.» over brevet | – |
| Endret tilbake | Svar og valg som da teksten ble laget | Ingen melding | – |
| Egen tekst, endret grunnlag | «Lag tekst» uten `erstatt` | 200, steg 2 med dialogen «Erstatt teksten», intet kall | – |
| Behold / Escape | Dialogen er åpen | Dialogen lukkes, steg 2 uendret, fokus på «Lag tekst →» | – |
| Lag ny tekst | `erstatt` = gjeldende tekstversjon | Ny tekst publiseres, redigeringen forkastes | Modellfeil: gammel tekst beholdes, feilsiden har skjult `erstatt` |
| Uendret grunnlag | Egen tekst finnes | Til steg 3 uten kall og uten dialog | – |

</frozen-after-approval>

## Code Map

- `app/application.py` -- `tekstgrunnlag`, `er_egenredigert`, `tekstversjon`. Legg til en regel for «teksten er eldre enn grunnlaget» her (AD-1): `arbeid.tekst.grunnlag != tekstgrunnlag(arbeid)`.
- `app/routes/steg_3.py` -- `_vis` sender flagget til malen. `lag_tekst` (linje 217–234): spørsmålsregelen og `bekreftet_erstatning` er uendret.
- `app/routes/steg_2.py` -- `vis_steg_2`/`vis_okt` (`erstatt`; `svar_url` er i dag bare satt når `analyse.mangler`, linje 98). Skill autolagringen fra det som gjelder svarfelt. `valider_svar` godtar tomme svar, og `motta_svar` lagrer tekstvalget.
- `app/static/steg_2-lagring.js` -- virker med null svarfelt (`felter` tom); `svar-lagringsfeil` må stå på siden når autolagringen er på.
- `app/templates/steg_2.html` -- linje 18–26: spørsmålet i siden byttes med dialogen. Linje 184: gi «Lag tekst →» en id; skriptet linje 233 finner i dag primærknappen med `button.knapp-primar[form="gap-svar"]`, som ville truffet «Lag ny tekst» i dialogen.
- `app/templates/steg_3.html` -- meldingen etter overskriften, med `melding("info", …)` fra `makroer/melding.html`.
- `app/templates/makroer/` -- ny `dialog.html`-makro (tittel i sans, forklaring, knapper), så story 3.5 og leverandørvarselet kan bruke den.
- `app/static/` -- nytt `dialog.js`: åpner `dialog[data-modal]` med `showModal()`, lytter på `close` og flytter fokus til elementet i `data-fokus-etter`. Lukk dialogen når «Lag ny tekst» sender skjemaet, så «Lager tekst …» vises.
- `app/static/stil.css` -- `.dialog` (modal, midtstilt, `::backdrop`) og `.dialog:not(:modal)` som vanlig boks i flyten uten JavaScript. `.valgknapper` finnes (linje 672).
- `tests/test_tekstlagring.py` linje 499–528 -- forutsetter spørsmål i `melding-info` og «Behold teksten» som lenke til steg 3; skrives om. Hjelperne `redigert`, `andre_svar`, `skjema`, `lag` gjenbrukes.
- `tests/test_steg_3.py` linje 210–230 -- tilbakelenke og stegindikator (finnes).
- `tests_nettleser/test_kjerneflyt_nettleser.py` -- Playwright-mønster for fokus (`logg_inn`, `analyser_testpar_1`, `lag_tekst`).
- `tests/maler/komponentside.html` -- komponentsiden; dialogen legges til der.

## Tasks & Acceptance

**Execution:**
- [ ] `app/application.py`, `app/routes/steg_3.py`, `app/templates/steg_3.html` -- «Eldre tekst»-meldingen på steg 3 -- AC 2
- [ ] `app/templates/makroer/dialog.html`, `app/static/dialog.js`, `app/static/stil.css`, `app/templates/steg_2.html` -- dialogen «Erstatt teksten» med `form method="dialog"` for «Behold teksten», «Lag ny tekst» som `knapp-primar` med `erstatt`, `autofocus` på «Behold teksten», id på «Lag tekst →» -- AC 3–4
- [ ] `app/routes/steg_2.py`, `steg_2.html`, `steg_2-lagring.js` -- autolagring av tekstvalget også uten svarfelt, med test for testpar 4 (valg lagret → «Eldre tekst» på steg 3)
- [ ] `tests/test_tekstlagring.py`, `tests/test_steg_3.py` -- radene i matrisen gjennom HTTP: melding/ingen melding, dialogens markering og knapper, ingen kall
- [ ] `tests_nettleser/test_kjerneflyt_nettleser.py` -- dialog i ekte nettleser: fokus på «Behold teksten», Escape og «Behold teksten» lukker med fokus på «Lag tekst →», «Logg ut» er inert, «Lag ny tekst» gir ny tekst
- [ ] `tests/maler/komponentside.html`, `README.md` (linje 76, 103–104), `deferred-work.md` (lukk avviket linje 127–128), EXPERIENCE.md (fjern merknaden «Før dialogen i story 3.4 …» linje 247)

**Acceptance Criteria:**
- Given steg 3, when brukeren går til steg 2 med tilbakelenken eller stegindikatoren, then er svar og valg beholdt og ingen modellkall startet.
- Given endret svar eller teksttype, when steg 3 vises uten ny «Lag tekst», then står «Eldre tekst»-meldingen over brevet.
- Given egenredigert tekst og endret grunnlag, when «Lag tekst» trykkes, then åpnes dialogen modalt med fokus på «Behold teksten», og Escape eller «Behold teksten» lukker den med fokus på «Lag tekst →».
- Given dialogen, when «Lag ny tekst» velges og genereringen lykkes, then er teksten erstattet; mislykkes den, beholdes den gamle teksten med endringene.

## Spec Change Log

## Review Triage Log

## Design Notes

Serveren avgjør fortsatt om det skal spørres, så klienten trenger ikke sammenligne svar. Svaret på «Lag tekst» er steg 2 med `<dialog open data-modal>`; `dialog.js` lukker og åpner den med `showModal()`. `form method="dialog"` gjør at «Behold teksten» lukker dialogen også uten JavaScript, og Escape gir `cancel` gratis. Fokus tilbake må settes i `close`, fordi dialogen åpnes ved sidelasting og nettleseren ikke har et tidligere fokus å gå tilbake til.

## Verification

**Commands:**
- `uv run pytest` -- expected: alle består
- `uv run --group nettleser pytest tests_nettleser` -- expected: alle består
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: ingen funn

**Manual checks (if no CLI):**
- Edge ved 1024 og 1440 px: dialogen midtstilt med mørk bakgrunn, Tab blir i dialogen, uten JavaScript står dialogen i siden.
