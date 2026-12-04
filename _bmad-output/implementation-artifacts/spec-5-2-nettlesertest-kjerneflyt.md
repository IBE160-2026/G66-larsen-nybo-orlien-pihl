---
title: 'Story 5.2: Nettlesertest av kjerneflyten'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '8c93109c033b047302dcd1a0a8703866b8506326'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Kjerneflyten er bare testet gjennom HTTP (`tests/test_kjerneflyt.py`). Fokus, JavaScript-autolagring og sideoppdatering slik brukeren opplever dem i en ekte nettleser har ingen automatisk test (story 5.2, #37, T-7, T-10).

**Approach:** Playwright for Python i en egen avhengighetsgruppe og egen testmappe som kjører kjerneflyten med testpar 1 mot appen i mock-modus, startet i samme prosess. Egen kommando i README; `uv run pytest` er uendret.

## Boundaries & Constraints

**Always:** Mock-modus med testbrukeren og testpar 1, bare fiktive data. Appen startes på loopback med en ledig port og midlertidig database. Nettleseren kjøres headless med Playwrights Chromium. Modellkall telles på serveren. Kopiering og T-10 i steg 3 legges til i en oppfølgings-PR når PR #77 (story 3.3) er på `main`. (Endret av Elisabeth 3.12: denne PR-en merges før #77, så nettlesertestene kan beskytte #77.)

**Never:** Ingen endring i `app/`. Ikke legg Playwright i `dev`-gruppen eller i `testpaths`, så `uv sync` og `uv run pytest` virker uten nettleser. Ingen `sleep`; vent på elementer og tilstand. Ingen nettverk utenfor loopback.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Hele flyten | Logg inn, lim inn testpar 1, analyser to ganger, svar på førerkortkravet, lag tekst | Steg 3 viser teksten med svaret. Ett analysekall og ett tekstkall | N/A |
| Stegbytte | Ny side etter analyse, etter «Lag tekst» og etter klikk i stegindikatoren | Fokus står på `h1` | N/A |
| Feil i steg 1 | «Analyser kravene» med tom CV | Fokus står på CV-feltet (første ugyldige felt), `aria-invalid="true"` | N/A |
| T-10 i steg 2 | Skriv i svarfeltet og last siden på nytt med en gang | Svaret vises etter omlasting. Ingen modellkall | N/A |
| Uten Playwright | `uv run pytest` på en maskin uten nettlesere | Samme resultat som før | N/A |

</frozen-after-approval>

## Code Map

- `pyproject.toml` -- `[dependency-groups]` har bare `dev`; `testpaths = ["tests"]`. Ny gruppe `nettleser`.
- `app/main.py` -- `create_app(settings, klokke)`; mock laster testbrukeren fra `tests/fixtures/testbruker.json`. Brukes uendret av testserveren.
- `tests/test_kjerneflyt.py` -- `Tellemodell` (arver `MockAdapter`, teller kall). Gjenbruk ideen, ikke importer testmoduler som krever annet oppsett.
- `app/templates/logg_inn.html` -- feltene `#epost`, `#passord`, knappen «Logg inn».
- `app/templates/steg_1.html` -- `#cv`, `#annonse`, `#tittel`, `#arbeidsgiver`, knappen `value="analyser"` («Analyser kravene →»). Serverfeil gir `autofocus` på første ugyldige felt.
- `app/templates/steg_2.html`, `app/static/steg_2-lagring.js` -- svarfelt `textarea[name^="svar["]`, status «Lagret i økten», cookie `steg2_venter`, knappen «Lag tekst →».
- `app/templates/makroer/stegindikator.html` -- lenker bygget med `steglenke()` (`?via=steg`).
- `tests/fixtures/job-applications/01-mangler-sertifikat/` -- `cv.txt`, `annonse.txt`, `fasit.json`. Demosvar for `forerkort-b` i `app/models/mock.py`.
- `README.md` -- avsnittet «Tester og kodestil».
- `_bmad-output/implementation-artifacts/testrapport.md` -- «Testkjøringer».

## Tasks & Acceptance

**Execution:**
- [x] `pyproject.toml`, `uv.lock` -- gruppe `nettleser = ["playwright>=1.65.2"]`, låst med `uv lock` -- skilt fra `dev`. (Beholdt fra første runde.)
- [x] `tests/tellemodell.py`, `tests/test_kjerneflyt.py` -- flytt `Tellemodell` til en egen hjelpemodul uten annet oppsett, og importer den fra begge testmappene -- ingen duplisering.
- [x] `tests_nettleser/conftest.py` -- (a) gi en tydelig feilmelding som nevner `--group nettleser` hvis Playwright ikke kan importeres; (b) server-fixture med `create_app(Settings(mode="mock", database=tmp, testbruker_fil=<fixtures>/testbruker.json), klokke)` og en styrt klokke, `Tellemodell` og ledig port, som venter på `uvicorn.Server.started` og feiler med tydelig melding hvis tråden dør, og som avslutter med `join(timeout)` og feil ved heng; (c) en ASGI-innpakning som kan holde `POST /gap-analyse/svar` til neste `GET /gap-analyse` har startet; (d) side-fixture som stopper og samler alle forespørsler utenfor testserveren og feiler i teardown hvis listen ikke er tom -- robust oppsett og T-10 som faktisk prøver ukvittert lagring.
- [x] `tests_nettleser/test_kjerneflyt_nettleser.py` -- én test per rad i matrisen unntatt «Uten Playwright», der (a) feiltesten også dekker gyldig CV med tom annonse (fokus på `#annonse`); (b) T-10 holder lagringen igjen, laster siden på nytt, og kontrollerer svar, status og at `sist_aktiv` for økten ikke endres av omlastingen; (c) statuselementet finnes ut fra svarfeltets id, ikke `#svar-1-lagring` -- matrisen og epic-konteksten (T-10 uten forlenget frist).
- [x] `README.md` -- egne kommandoer for installasjon og kjøring, med `--with-deps` på Linux, at første kjøring laster ned Playwright-pakkene og Chromium, og at nettleserkommandoene alltid trenger `--group nettleser` -- kjørbart på en ren maskin (kriterium 6).
- [x] `_bmad-output/implementation-artifacts/epic-5-context.md` -- legg nettleserkommandoen til «Før PR» for PR-er som endrer `app/templates/` eller `app/static/` -- så fokus og autolagring ikke brytes uten at noen merker det.
- [x] `_bmad-output/implementation-artifacts/testrapport.md` -- rad under «Testkjøringer» og avsnitt for story 5.2 med én mutasjon per test (se Verification). Commit fylles inn når endringen er committet -- sporbarhet.

**Acceptance Criteria:**
- Given en ren klon uten nettlesere, when `uv sync` og `uv run pytest` kjøres, then installeres ikke Playwright, og alle tester består som før.
- Given kommandoene i README, when nettlesertestene kjøres, then består alle uten nøkkel og uten nettverk utenfor loopback.
- Given hver mutasjon i Verification, when nettlesertestene kjøres, then feiler testen mutasjonen gjelder.

## Spec Change Log

- **Runde 1 (3.12.2026).** Utløst av funn fra alle tre gjennomgangslagene: T-10-testen holdt ikke lagringen igjen, så den gikk trolig gjennom vanlig kvittert lagring og ville bestått uten cookie-markeringen i `steg_2-lagring.js`. Endret: Tasks, Design Notes og Verification. T-10 holder nå `POST /gap-analyse/svar` på serveren til omlastingen har startet, og fristen kontrolleres. Feiltesten dekker også tom annonse, oppsettet feiler raskt i stedet for å henge, eksterne forespørsler kontrolleres, `Tellemodell` deles, README dekker Linux, og nettleserkommandoen står i «Før PR». Unngår: en grønn T-10 som ikke viser at et ukvittert svar overlever omlasting. KEEP: avhengighetsgruppen og låsefila (uendret), serveren i samme prosess med socket bundet før tråden starter, Playwright-hjelperne `logg_inn`, `analyser_testpar_1` og `lag_tekst`, `expect(...).to_be_focused()` på `h1`, ruteblokkering per kontekst, README-avsnittet «Nettlesertester» og raden i mappetabellen.

## Review Triage Log

| Funn | Verdikt | Bevis |
|---|---|---|
| T-10 holder ikke lagringen igjen (alle tre lag) | medium | `fill()` starter lagringen straks, og serveren er i samme prosess. Ingenting holder POST-en, så omlastingen går normalt gjennom kvittert lagring. → bad_spec |
| T-10 kontrollerer ikke at fristen ikke forlenges | medium | Epic-konteksten krever det, og testen sjekker bare modellkall. → bad_spec |
| Feiltesten dekker bare tom CV, som også er første felt | low | En mal som alltid fokuserer `#cv`, ville bestått. Billig å utvide. → bad_spec |
| Server-fixture kan henge eller feile uten tydelig melding | medium | `traad.join()` uten tidsavbrudd, og ingen sjekk av `started`. → bad_spec |
| `Tellemodell` duplisert | medium | Linje for linje lik `tests/test_kjerneflyt.py`. To steder å endre ved ny kontrakt. → bad_spec |
| Blokkerte eksterne forespørsler kontrolleres ikke | low | Ruten avbryter, men ingen assert. Testrapporten påstår mer enn testen viser. → bad_spec |
| `#svar-1-lagring` er hardkodet | low | Feltet velges på krav-id, statusen på nummer. Billig å utlede. → bad_spec |
| README mangler Linux (`--with-deps`) og at pakkene også lastes ned | medium | Kriterium 6, ren maskin. → bad_spec |
| Nettlesertestene står ikke i «Før PR» | medium | Ingen regel krever dem, så #77 og andre kan bryte fokus eller autolagring. → bad_spec |
| Mutasjoner dokumentert for bare to av fire tester | low | Epic-konteksten krever at nye tester feiler mot gammel kode. → bad_spec |
| Uklar feilmelding uten `--group nettleser` | low | ImportError uten hint, og det skjer lett. Rettes med én tydelig melding. → bad_spec |
| `SUPERSOKER_TESTBRUKER_FIL` i miljøet kan gi feil testbruker | low | Miljøvariabler slår igjennom. Rettes ved å sende `testbruker_fil` eksplisitt. → bad_spec |
| Testrapport-raden har ingen ekte commit | low | Fylles inn etter commit. → patch ved commit |
| Kopiering og T-10 i steg 3 mangler | false | Specen sier eksplisitt at de legges til når #77 er på `main`, og PR-en merges ikke før det. |
| Eier av 5.2 er inkonsistent | false | `epics.md` sier at issue #37 er felles. Arbeidsfordelingen gir story 5.2 til Elisabeth. Ingen motsigelse. |
| Specen er ikke med i diffen | false | Bevisst: specen går bare til edge-case-laget. |
| Tom `demosvar_for_krav` gir IndexError ved import | false | Feiler høyt ved en situasjon som ikke kan oppstå med dagens mock. Det er korrekt oppførsel. |
| **Runde 2:** `slipp()` slipper ikke en holdt POST, og `hold`/`slipp` mangler `try/finally` (tre lag) | medium | En feil mellom `hold()` og `reload()` gir «Testserveren stoppet ikke» i stedet for den egentlige feilen. → patch |
| **Runde 2:** `holdt` teller POST-er som ikke ble holdt | low | Telleren øker før sjekken av om hendelsen alt er satt. Kommentaren og testrapporten påstår mer enn telleren viser. → patch |
| **Runde 2:** Ingen test viser at GET med `steg2_venter` lar fristen være (verification-gap) | medium | POST og GET kjører på samme klokkeslett i T-10, og den andre omlastingen er uten cookie. Ingen HTTP-test leser `sist_aktiv` i ventegrenen. → patch: HTTP-test i `tests/test_steg_2_lagring.py` |
| **Runde 2:** Slippes POST-en ved GET-start, kan cookie-mutasjonen i teorien gå uoppdaget | low | Riktig kode er ikke berørt: GET venter på `lagring.endret`. Foreslått retting (slipp etter GET-svaret) gir vranglås mot riktig kode. Mutasjonen feilet i alle kjøringene. Avvist: rettingen gir mer kompleksitet enn gevinst. |
| **Runde 2:** Kopiering og T-10 i steg 3 er ikke ført noe sted | low | Står bare i testrapporten. → defer-oppføring i `deferred-work.md` |
| **Runde 2:** Nettlesertestene kjøres ikke automatisk (ingen CI) | medium, uverifisert | Bevisst holdt utenfor `uv run pytest`. Regelen i «Før PR» er det avtalte vernet. → defer, og regelen nevnes i README |
| **Runde 2:** README: `--with-deps` gjelder bare apt-baserte distribusjoner, og det står ikke hva som ikke dekkes ennå | low | Direkte retting av tekst. → patch |
| **Runde 2:** Testrapporten forklarer ikke 679 → 707 | low | Andre PR-er (#75 m.fl.) ble merget i mellomtiden. Én setning. → patch |
| **Runde 2:** Feiltesten sjekker ikke `aria-describedby`, `role="alert"` eller ordlyden | false | Dekket av HTTP-testene i `tests/test_steg_1.py` (feltfeil, `role="alert"` og ordlyd). Nettlesertesten skal bare vise fokus. |
| **Runde 2:** Ikke-reproduserbar mutasjonstabell | low | Beskrivelsen er presis nok til å gjenta. Avvist. |
| **Runde 2:** Hjelpere importeres fra testmoduler (`Klokke`, `TESTBRUKER`, `TESTPAR`) | low | Samme konvensjon som resten av testene, og `dev` er alltid installert. Avvist. |
| **Runde 2:** `KRAV_ID` og `FASIT["krav"][0]` er hardkodet | low | Testpar 1 er fast, og en endring gir en tydelig feil. Avvist. |
| **Runde 2:** Svarfelt uten `id` eller manglende øktcookie gir uklar feil | false | Feltet har alltid `id` (`steg_2.html`), og innlogging er alltid sjekket først. Feilen blir uansett høylytt. |
| **Runde 2:** Specen er ikke i diffen, og `sprint-status.yaml` er ikke oppdatert | false | Specen er bevisst holdt utenfor diffen, og `sprint-status.yaml` finnes ikke i prosjektet. |

## Design Notes

Kommandoer (første kjøring laster ned Playwright-pakkene og Chromium, ca. 200 MB til sammen):

```sh
uv run --group nettleser playwright install chromium              # Windows og macOS
uv run --group nettleser playwright install --with-deps chromium  # Linux
uv run --group nettleser pytest tests_nettleser
```

T-10: slå på holdingen, `fill()` i svarfeltet, `page.reload()`. Serveren venter på lagringen fordi nettleseren har satt `steg2_venter`, og innpakningen slipper POST-en når omlastingen har startet. Kontroller svar og «Lagret i økten» etter omlasting, les `sist_aktiv` (via cookien `okt` og `app.state.okter`), last på nytt én gang til, og kontroller at `sist_aktiv` er uendret. Bruk en styrt klokke så verdiene er sammenlignbare.

## Verification

**Commands:**
- `uv run pytest` -- expected: samme antall bestått som på `main`, ingen Playwright-import.
- `uv run --group nettleser pytest tests_nettleser` -- expected: alle bestått, tre kjøringer på rad.
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: grønne.

**Mutasjoner (midlertidige, tilbakestilles; ta vare på kopi først):**
- Fjern `autofocus` fra overskriften ved stegbytte -- fokus-testen feiler.
- Fjern linjen som setter cookien `steg2_venter` i `planlegg()` i `steg_2-lagring.js` -- T-10-testen feiler.
- Fjern `autofokus` på ugyldig felt i steg 1 -- feiltesten feiler.
- La mock utelate svaret i teksten -- hele-flyten-testen feiler.
