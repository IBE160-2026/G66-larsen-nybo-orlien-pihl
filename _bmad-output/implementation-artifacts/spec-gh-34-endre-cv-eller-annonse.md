---
title: 'Endre CV eller annonse etter analysen (story 3.5)'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '701769009d7b5c398e4f428d6de73063a93f234e'
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 1 låses bare når det finnes svar eller tekst, og bekreftelsen står i siden. Uten svar og tekst forkastes analysen stille når grunnlaget endres, og uendret ny analyse går til steg 2. Dette er det midlertidige avviket fra AD-4 «til story 3.5» (`deferred-work.md`, vedtatt 2026-11-30).

**Approach:** Lås steg 1 når det finnes en analyse, og la «Endre CV eller annonse» i steg 1 og steg 2 åpne dialogen med dialogmakroen og `dialog.js` fra story 3.4 (#97). «Forkast og endre» forkaster analyse, svar og tekst i én operasjon. Serveren husker det forkastede grunnlaget, så uendret ny analyse gir meldingen og ikke noe kall (issue #34, gren `gh-34-endre-cv-eller-annonse`, PR mot `gh-34-endre-svar-og-teksttype`).

**Decisions:**
- Story 3.5 er Helles (#34) etter arbeidsfordelingen 3.12 og PR #96. Eierlinjen i epics.md rettes i `origin/dok-story-3-5`, ikke her.
- Låst steg 1 forklares i `melding-info` med «CV-en og annonsen er analysert. Trykk «Endre CV eller annonse» hvis du vil endre dem.» (ny tekst, Helle 2026-12-03).
- Hele specen beholdes, selv om den er over 1 600 tokens (Helle 2026-12-03).
- Underagenter brukes i hele kjøringen (Helle 2026-12-03).

## Boundaries & Constraints

**Always:**
- Akseptansekriteriene for story 3.5, UX-DR11 og UX-DR19. Tekster ordrett fra EXPERIENCE.md: tittel «Endre CV eller annonse», forklaringen «Svarene, gap-analysen og teksten, også det du har redigert, forkastes.», «Avbryt» / «Forkast og endre», og «Endre CV-en eller annonsen før du analyserer på nytt.».
- Dialogen: fokus på «Avbryt», Escape gjør det samme, fokus går så til knappen som åpnet den, og resten av siden kan ikke brukes. Uten JavaScript står dialogen i siden, og «Avbryt» lukker den.
- «Forkast og endre» sendes i et eget skjema i dialogen, aldri med `form="steg-1"`, så Enter i et skrivebeskyttet felt ikke kan forkaste. Bekreftelsen er bundet til svarvisningen og sekvensen som i dag, og `bekreft_endring` gjør pågående operasjoner ugyldige.
- Å vise dialogen endrer ingenting, starter ingen kall og registrerer ikke aktivitet.
- Feilet ny analyse etter forkasting: data er fortsatt borte, CV og annonse beholdt.

**Never:** Leverandørvarselet (epic 4), samordning mellom faner, nye avhengigheter, endringer i mock eller modellgrensesnitt, endringer i «Erstatt teksten».

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Låst etter analyse | Analyse uten svar og tekst, GET `/` | Felt skrivebeskyttet, låsemeldingen, «Endre CV eller annonse» og «Til gap-analysen →» | Gammel fane som poster endring: 409 med dagens `_BESKYTTET` |
| Åpne fra steg 1 | «Endre CV eller annonse» | Steg 1 med dialogen, intet endret | – |
| Åpne fra steg 2 | «← Endre CV eller annonse» (venter på ventende svarlagring) | Steg 2 med dialogen, svar og valg uendret | – |
| Avbryt / Escape | Dialogen åpen | Lukkes på samme side, fokus på knappen som åpnet den | – |
| Forkast og endre | Gyldig bekreftelse | Analyse, svar, tekst og redigering borte, steg 1 ulåst | Utdatert bekreftelse: 409, ingenting forkastet |
| Uendret ny analyse | Forkastet, grunnlag likt | Meldingen som sidefeil, intet kall | – |
| Endret ny analyse | CV, annonse, tittel eller arbeidsgiver endret | Kall som vanlig | Feil: data fortsatt borte, CV og annonse beholdt |

</frozen-after-approval>

## Code Map

- `app/sessions.py` -- `Arbeidsomrade`: nytt felt `forkastet_grunnlag: Modellgrunnlag | None`.
- `app/application.py` -- `er_laast` (linje 111) blir `arbeid.analysert is not None`. `forkast_analyse` (91) setter `forkastet_grunnlag = grunnlag(arbeid)`. `_forkast_utdatert_analyse` (83) og kallene i `lagre_grunnlag`, `forbered_analyse`, `bruk_cv_fil` og `last_eksempel` blir død kode når låsen gjelder all analyse: fjernes. `forbered_analyse` (247) gir ikke snapshot når grunnlaget er likt det forkastede; ny konstant `UENDRET_ANALYSE`.
- `app/routes/steg_1.py` -- `_vis` (56): `bekreft_endring` kommer fra `GET /?endre` når låst. `_ENDRE` i POST (26, 178, 193) erstattes av lenken og fjernes. `_FORKAST` (180–190) beholdes; sett `arbeid.fokus = "cv"`. I `_utfor` (217–223): uendret → `_vis(status=422, modellfeil=UENDRET_ANALYSE)`.
- `app/templates/steg_1.html` -- linje 24–36: bytt meldingen med `dialog("endre", …, "Avbryt", "endre-grunnlag")` og et eget POST-skjema til `/steg-1` med `csrf`, `handling=forkast-og-endre`, `bekreft_visning`, `bekreft_sekvens`. Låst: deaktivert skjult første knapp i `steg-1`. Linje 142: lenke `href="/?endre"` med `id="endre-grunnlag"`. Last `dialog.js`.
- `app/routes/steg_2.py` -- `vis_steg_2`/`vis_okt`: parameter for dialogen og bekreftelsesverdiene; `gap_analyse_side` sender `"endre" in request.query_params`.
- `app/templates/steg_2.html` -- linje 176: alltid «← Endre CV eller annonse», `href="/gap-analyse?endre"`, `id="endre-grunnlag"`, `data-vent-pa-svar` beholdes. Dialogen og skjemaet som i steg 1. `dialog.js` er allerede lastet for «Erstatt teksten».
- `app/templates/makroer/dialog.html`, `app/static/dialog.js` -- gjenbrukes uendret.
- `tests/test_steg_1.py` 1189–1275 (midlertidig oppførsel), 1070; `tests/test_steg_3.py` 914; `tests/test_steg_2_lagring.py` 171; `tests/test_tekstlagring.py` 378 -- skrives om fra `endre-grunnlag`-POST til `GET ?endre`.
- `tests_nettleser/test_kjerneflyt_nettleser.py` -- mønster fra `test_dialogen_erstatt_teksten` (110–200).

## Tasks & Acceptance

**Execution:**
- [x] `app/sessions.py`, `app/application.py` -- lås ved analyse, husk forkastet grunnlag, uendret-regelen, fjern `_forkast_utdatert_analyse` -- AD-4, FR-21
- [x] `app/routes/steg_1.py`, `app/templates/steg_1.html` -- `GET /?endre` med dialogen, eget forkast-skjema, låsemeldingen, uendret-meldingen, fjern `_ENDRE`
- [x] `app/routes/steg_2.py`, `app/templates/steg_2.html` -- `GET /gap-analyse?endre` med dialogen og forkast-skjemaet
- [x] `tests/` -- matrisen gjennom HTTP: lås uten svar, dialogens markering og fokusmål i begge steg, Avbryt uendret, forkast, utdatert bekreftelse, uendret → ingen kall, endret → kall, feilet analyse etter forkasting
- [x] `tests_nettleser/test_kjerneflyt_nettleser.py` -- fra steg 2: fokus på «Avbryt», Escape og «Avbryt» gir fokus på `#endre-grunnlag`, «Logg ut» inert, «Forkast og endre» gir redigerbart steg 1
- [x] `README.md` (linje 76), EXPERIENCE.md (avsnittet «Midlertidig til story 3.5», linje 213, og ny låsetekst), `deferred-work.md` (lukk oppføringen linje 25–26), `tests/maler/komponentside.html` ved behov, `sprint-status.yaml`

**Acceptance Criteria:**
- Given en analyse, when «Endre CV eller annonse» trykkes i steg 1 eller steg 2, then åpnes dialogen modalt med fokus på «Avbryt».
- Given dialogen, when «Avbryt» eller Escape, then endres ingenting i økten og ingen kall starter.
- Given dialogen, when «Forkast og endre», then er analyse, svar og tekst forkastet i samme operasjon, CV og annonse kan redigeres, og et sent analysesvar gjenoppretter ingenting.
- Given forkastet og uendret grunnlag, when «Analyser kravene», then vises «Endre CV-en eller annonsen før du analyserer på nytt.», og modellen kalles ikke.
- Given forkastet og endret grunnlag, when den nye analysen feiler, then er de forkastede dataene fortsatt borte, og CV og annonse er beholdt.

## Implementation Notes

## Spec Change Log

## Review Triage Log

Runde 1, 2026-12-03. Lag: blindgjennomgang (B), kanttilfeller (K) og hull i verifiseringen (V). Ingen funn krevde endring i intensjonen eller specen. Rettingene sendes til samme underagent som implementerte.

| Funn | Dom | Rute | Belegg |
|---|---|---|---|
| B2: Hele dialogblokken (tittel, forklaring, skjema) er kopiert i `steg_1.html` og `steg_2.html` | medium | patch | Stemmer. Tekstene kan gli fra hverandre, og kriterium 5 ber om lite duplisering. Én makro i `makroer/dialog.html`. |
| K3/B1: Den slettede testen var den eneste som dekket `er_laast`-sjekken etter filinnlesingen i `_les_fil` | medium | patch | Stemmer delvis. `test_sen_filinnlesing_bevarer_nyere_cv_og_analyse` gir 409 fra `siste_gyldige_steg_1_post`, ikke fra låsen. Låsen er eneste vern når analysen startet før filinnlesingen og publiseres under den. Ny samtidighetstest. |
| V-annet: README linje 140 nevner bare «Erstatt teksten» blant nettlesertestene | low | patch | Stemmer, og rettingen er én setning. |
| B6: Kommentaren «Etter «Avbryt» er alt som før» i `test_endre_i_steg_1_…` stemmer ikke med koden | low | patch | Stemmer. Ingen «Avbryt» skjer der. Kommentaren rettes. |
| B3: Hardkodede adresser i stedet for `steglenke`, og `endre_url` brukes bare som sannhetsverdi | low | avvist | Å åpne dialogen er ikke et stegbytte, så `steglenke` (som teller som aktivitet) ville vært feil. `endre_url` brukes fortsatt av stegindikatoren. |
| B4: `?endre` står igjen etter «Avbryt», så omlasting viser dialogen igjen | low | avvist | Kjent og dokumentert i Design Notes og EXPERIENCE.md, som etter «Behold teksten» (3.4). Rettingen endrer `dialog.js` for begge dialogene. |
| B5: `test_forkast_og_endre_tar_svar_og_valg_…` sjekker ikke tekst, og tekstvalget er en streng | false | avvist | Navnet lover svar og valg, ikke tekst. Tekst dekkes i `test_steg_3.py`. `Tekstvalg` er en `Literal`, så strengen er riktig type. |
| B7: Løse påstander (bare 409 i `test_kjerneflyt.py`, Tab-løkken godtar `body`, `force=True`, `if rettet`) | low | avvist | Meldingen og at analysen beholdes er dekket i `test_steg_1.py`. Tab-løkken og `force=True` følger mønsteret fra 3.4. |
| B8: Sporbarhet (gren i stedet for PR i sprint-status, ingen logg, spec usporet) | false | avvist | PR-nummer, sesjonslogg og commit av specen kommer i neste steg. Andre planleggingsdokumenter nevner ikke avviket (sjekket med grep). |
| B9: Uendret ny analyse etter forkasting er en blindvei | false | avvist | Det er kravet: FR-21 og T-4 sier at ny analyse krever faktisk endret inndata. |
| B10/K5: `forkastet_grunnlag` nullstilles aldri, og lagres fra feltene i stedet for `analysert.grunnlag` | false | avvist | Så lenge det finnes en analyse, er steg 1 låst, og feltene er lik `analysert.grunnlag` (publisering krever uendret revisjon). Feltet leses bare uten analyse. |
| K1: Sendt «analyser» på nytt etter fullført analyse gir 409 med `_BESKYTTET` i stedet for steg 2 | low | avvist | Bare ved omsending uten JavaScript etter at analysen er ferdig. Samtidig dobbelttrykk virker (`test_dobbelttrykk_…`). Rettingen krever en ny gren som sammenligner innsendte felt. |
| K2: Gammel fane som poster `endre-grunnlag` etter oppdatering, får CSRF-avvisning | false | avvist | Øktene ligger i RAM, så en omstart logger alle ut. Ingen gammel fane har en gyldig økt. |
| K4: En fremtidig kaller kan endre CV uten `er_laast`-vern | low | avvist | Spekulativt. Alle rutene sjekker låsen i dag, og testen `test_laast_grunnlag_avviser_alle_handlinger_…` dekker dem. |
| K6: Uten stillingsfeltene (gammel fane) gir uendret grunnlag meldingen i stedet for stillingskontrollen | low | avvist | Bare fra en gammel fane. Meldingen er riktig, fordi grunnlaget faktisk er uendret. |
| K7: En lagring fra en annen fane mens dialogen i steg 2 er åpen gjør «Forkast og endre» utdatert på steg 1 | low | avvist | Krever to faner, og samordning mellom faner er utenfor (Never). Ingenting forkastes feilaktig. |

## Design Notes

Samme mønster som «Erstatt teksten»: serveren viser dialogen åpen i siden, og `dialog.js` gjør den modal. Visningen styres av en GET-parameter fordi det å åpne dialogen ikke endrer noe. Forkast-knappen ligger i et eget skjema fordi en lukket dialog fortsatt er i DOM, og en knapp med `form="steg-1"` ville vært skjemaets standardknapp for Enter. Etter «Avbryt» står `?endre` igjen i adressen, så omlasting viser dialogen igjen. Det er samme kjente begrensning som etter «Behold teksten».

## Verification

**Commands:**
- `uv run pytest` -- expected: alle består
- `uv run --group nettleser pytest tests_nettleser` -- expected: alle består
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: ingen funn

**Manual checks (if no CLI):**
- Edge ved 1024 og 1440 px: dialogen midtstilt i begge steg, Tab blir i dialogen, uten JavaScript står den i siden.
