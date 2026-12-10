# Sjekkliste for installasjonstesten

## 2026-12-05 kl. 12:27 — Helle Hoggen Nybø

### Oppgave
Helle spurte når installasjonstesten på en annen PC, bare etter README (#40, story 5.5), kan begynne, og ba om en sjekkliste til selve testen.

### Plan
- Sjekket tidsplanen i [arbeidsfordeling-2026-12-03.md](../../_bmad-output/implementation-artifacts/arbeidsfordeling-2026-12-03.md), issue #40 og åpne PR-er.
- Bygde sjekklisten på akseptansekriteriene i story 5.5 (`epics.md`), NFR-7 i PRD-en, README-versjonen i PR #103 og seksjonen «Installasjonstest» i `testrapport.md`.

### Resultat
- Svar: testen begynner 8.12 og gjelder versjonen på `main` fra 7.12. Først må PR #103 (README del 2, #39) og resten av mock-versjonen være merget. Fristen 05.12 i issue #40 er fra før vedtaket 3.12.
- Sjekklisten ligger som Claude-dokument: https://claude.ai/artifact/UwkFxb4rAfrFodrzT6zrR6. Den har fem deler: før du starter, installasjon og oppstart (tabell med tid, kommando og avvik per steg), kjerneflyten med testbrukeren og testpar 1, tester og kodestil, og etter testen (feltene til `testrapport.md`).
- Med vilje står ingen installasjonskommandoer i sjekklisten. Alt som gjøres på test-PC-en skal komme fra README, ellers blir testen påvirket.
- I dokumentet står en kommentar som spør om nettlesertestene (ca. 200 MB) skal være med i testen.
- Ingen endringer i repoet utenom denne loggen.

### Åpne punkter
- Avgjør om nettlesertestene skal være med i installasjonstesten (kommentaren i sjekklisten)
- Sjekklisten ligger bare i Claude-dokumentet. Vurder å legge den i repoet som testplan for T-7 (kriterium 3: dokumenterte manuelle testplaner)

## 2026-12-05 kl. 12:33 — Helle Hoggen Nybø

### Oppgave
Helle avgjorde: nettlesertestene er et valgfritt siste punkt etter kravene i story 5.5, og resultatet registreres uansett (også «ikke kjørt»). `uv run pytest` skal stå i hovedlista. Sjekklisten skal inn i `testrapport.md` som testplan for T-7, på egen branch med PR.

### Plan
- Endret Claude-dokumentet og svarte i kommentartråden.
- Laget branch `gh-40-testplan-installasjonstest` fra `main` og la testplanen inn under «Installasjonstest» i `testrapport.md`.

### Resultat
- Claude-dokumentet: delen om tester har nå `uv run pytest` i hovedlista og en egen siste del, «Til slutt, valgfritt: nettlesertestene». Under «Etter testen» står at nettlesertestene alltid registreres. Kommentartråden er besvart.
- `_bmad-output/implementation-artifacts/testrapport.md`: testplan med regler, før start, fire deler (installasjon, kjerneflyten, tester, valgfrie nettlesertester), resultatfeltene NFR-7 krever og en tabell for gjentak. Commit 6f2f809, PR #127: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/127
- Bare dokumentasjon, så ingen tester ble kjørt.

### Åpne punkter
- PR #127 (testplanen for #40) trenger én review før merge

## 2026-12-05 kl. 12:38 — Helle Hoggen Nybø

### Oppgave
Gi samlegrenen for logger nytt navn, pushe den og lage PR. Det gamle navnet viste til én PR (#78).

### Plan
- Sjekket at grenen ikke hadde PR, bare endret `.logs/`, og ikke ville gi konflikt mot `main`.
- Ga den navn etter samme mønster som Elisabeths logg-grener.

### Resultat
- `logg-helle-ny-review-pr78` heter nå `logg-helle-05-12`, er pushet og har PR #128: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/128. Den har loggene 969–973 og 982 og `issues.md`.
- Den gamle grenen `logg-helle-ny-review-pr78` ligger fortsatt på GitHub.

### Åpne punkter
- Når #128 er merget: slett den gamle grenen `logg-helle-ny-review-pr78` på GitHub

## 2026-12-05 kl. 12:40 — Helle Hoggen Nybø

### Oppgave
Merge PR #128 (logg-PR) og slette den gamle grenen `logg-helle-ny-review-pr78`.

### Plan
- Logg-PR-er er unntatt fra review-kravet (vedtak 3.12), så Helle ba om merge direkte.

### Resultat
- PR #128 er merget til `main` (merge-commit e78537c).
- Grenen `logg-helle-ny-review-pr78` er slettet på GitHub.
- Den lokale grenen `logg-helle-05-12` er spolt fram til `main` og fortsetter som samlegren for nye logger.

### Åpne punkter
Ingen.

## 2026-12-06 kl. 12:01 — Helle Hoggen Nybø

### Oppgave
Helle ba om en forklaring av reviewen på PR #127 (testplanen for #40) og et forslag til løsning for hver kommentar. Ingenting skulle endres før hun sa ok. Etterpå skulle testene kjøres, og endringene committes og pushes til samme branch.

### Plan
- Leste reviewen til Eli1409 (godkjent, fire forslag, ingen kommentarer på kodelinjene) med `gh pr view 127 --comments` og PR-API-et.
- Kontrollerte forslagene mot README og PR-ene: `## Konfigurasjon` står på linje 116, etter «Installasjon og oppstart» (linje 24). #97 og #102 endret bare steg 1–3, «Kjente begrensninger» og nettlesertestene. #103 ble merget 6.12 kl. 07:17.
- Viste forslagene først. Helle sa ok til alle fire.

### Resultat
- `_bmad-output/implementation-artifacts/testrapport.md`:
  1. Ny rad sist i tabell 1: «Konfigurasjon: går det fram før oppstart at mock-modus ikke trenger `.env`?» Med «før oppstart» blir det registrert som avvik hvis seksjonens plassering forvirrer.
  2. Ny rad i resultattabellen: «Terminal (PowerShell, Git Bash, Terminal på macOS)».
  3. Regelen om testansvarlig sier nå at Helle ikke har skrevet installasjonsdelen av README (Forutsetninger, Installasjon og oppstart, Konfigurasjon). Hun har endret beskrivelsen av stegene og nettlesertestene (#97, #102) og reviewet #103. Det er mer presist enn Elis forslag, fordi del 4 tester nettlesertestene.
  4. Punktet under «Før start» er delt i to: #103 er krysset av, og «resten av 7.12-versjonen» står igjen.
- `uv run pytest`: 875 bestått, 8 hoppet over. `ruff check` og `ruff format --check` er grønne.
- Commit 4146fba er pushet til `gh-40-testplan-installasjonstest` (PR #127).
- Helle ba om svar til Eli før merge. Kommentaren i PR #127 lister de fire endringene, begrunner at punkt 1 og 3 er litt utvidet fra forslagene, og sier at PR-en merges når Eli har sett på den: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/127#issuecomment-7456319078

### Åpne punkter
- PR #127: merge når Eli har sett svaret
- Installasjonstesten 8.12: følg med på om det er tydelig at `.env` ikke trengs, siden Konfigurasjon står etter oppstart i README. Er det uklart, flytt eller henvis i README.

## 2026-12-08 kl. 21:19 — Helle Hoggen Nybø

### Oppgave
Helle har gjennomført runde 1 av installasjonstesten (#40) og spurte hvordan funnene skal dokumenteres. Hun stoppet på «Testdata i mock-modus» i README, fordi beskrivelsen ikke var god nok, og hadde ikke notert klokkeslett. Hun ba Claude fylle ut testrapporten.

### Plan
- Fulgte testplanen under «Installasjonstest» i `_bmad-output/implementation-artifacts/testrapport.md` (fra PR #127).
- Fant årsaken til avviket i repoet: testdataene ligger i to ulike mapper, og README gir ingen full sti.
- Helles svar ble ført inn. Det hun ikke hadde registrert, står som «ikke notert» eller «ikke registrert», ikke som anslag.
- Avgjort: tidene manglet, men runde 1 tas ikke på nytt bare for det. De måles i runde 2, som uansett skal tas etter rettingen.

### Resultat
- `testrapport.md` på branchen `gh-40-installasjonstest-runde-1`, commit 15b361b, PR #150: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/150
  - Runde 1 ble kjørt 08.12.2026 i en ny Windows-bruker på Helles PC, i PowerShell. Kloning, `uv sync`, oppstart og alle åtte punktene i kjerneflyten med testpar 1 virket.
  - A1: «Testdata i mock-modus» sier «scenariomappen», `cv.txt`, `annonse.txt` og `varianter/` uten sti. Testpar 1–4 ligger i `tests/fixtures/job-applications/`, T-8 og T-9 i `tests/testgrunnlag/scenarioer/`, og `varianter/` bare i `t9-uten-krav/`.
  - Ikke registrert: klokkeslett, commit-hash og versjoner i testbrukeren. Versjonene fra Helles vanlige bruker er oppgitt med forbehold. `uv run pytest`, Ruff og nettlesertestene ble ikke kjørt.
  - Ny regel i testplanen: noter klokkeslett før hvert steg og hold terminalen åpen (`Get-History`).
- Issue #149 for A1, med forslag til retting: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/149
- Ingen tester kjørt, bare dokumentasjon.

### Åpne punkter
- #149: rett «Testdata i mock-modus» i README med full sti, helst av en annen enn testansvarlig
- Runde 2 av installasjonstesten etter #149: kjør hele planen i en ny Windows-bruker (eller på en annen PC) og noter klokkeslett, commit-hash og versjoner i testbrukeren. Kjør også `uv run pytest` og Ruff, og før alt i «Gjentak etter retting»
- PR #150 (resultatet av runde 1) trenger én review før merge

## 2026-12-09 kl. 14:50 — Helle Hoggen Nybø

### Oppgave
Helle har gjennomført runde 2 av installasjonstesten (story 5.5, #40) på commit `bebdbb9` i en ny Windows-bruker, og ba Claude føre resultatet inn i testrapporten fra notatene og svarene hennes.

### Plan
- `bmad-build` med spec [spec-5-5-installasjonstest-runde-2.md](../../_bmad-output/implementation-artifacts/spec-5-5-installasjonstest-runde-2.md). Svarene for del 1–4 ble hentet inn som åpne spørsmål før specen ble godkjent.
- Etter gjennomgangen: konfigurasjonsraden (`.env` før oppstart) ble vurdert i ettertid mot README. Helle fant opplysningen i «Konfigurasjon» og ble ikke stoppet, så den ble ført som merknad M2 (commit på samme gren).
- Grenen er pushet, og PR #157 er laget: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/157
- Rettet med Helle: uv-versjonen var 0.13.13, ikke 0.1.0. Claude sjekket at uv installeres per Windows-bruker (vanlig bruker har 0.12.9), så uv ble installert under testen og er med i de ca. 3 minuttene.
- Helle avgjorde at den uklare setningen om T-8/T-9 i punkt 2 føres som merknad (M1), ikke avvik, fordi hun ikke måtte gjette.
- Tre KI-gjennomgangslag (Blind Hunter, Edge Case Hunter, Verification Gap) fant 16 funn; triagen står i specen.

### Resultat
- Commit 27fe226 på grenen `gh-40-installasjonstest-runde-2` (ikke pushet): runde 2 i `testrapport.md` med egne tabeller og eget resultat, runde 1 uendret. 5.5 er `in-progress` i `sprint-status.yaml`, og A2/M1 og konfigurasjonsspørsmålet er ført i `deferred-work.md`.
- Runde 2: appen kjørte etter ca. 3 min (12:54–12:57), totalt ca. 26 min med valgfrie tester. Kjerneflyten: alle åtte punktene virket. `uv run pytest`: 999 bestått, 8 hoppet over (Windows), 0 feilet. Ruff besto. `test_kjerneflyt.py`: 24 bestått. T-8/T-9: 26 bestått. Nettlesertestene: 9 av 9 bestått. Versjoner: Git 2.55.0.windows.3, uv 0.13.13, Node v26.7.0, Chrome for Testing 159.0.8154.6.
- A1 er lukket. Nytt avvik A2: PDF-ene i `tests/testgrunnlag/pdf/` ble ikke funnet etter README. Resultat: bestått med ett mindre avvik.
- **Feil i KI-arbeidet, funnet i gjennomgangen:** Claude skrev at `bebdbb9` ikke hadde PR #155. Den lokale `main` var utdatert, og `bebdbb9` er nettopp `main` med #155. Grenen ble flyttet til `origin/main` og teksten rettet. Gjennomgangen fikk også inn en rad om begrensninger (ikke en annen PC, NFR-7-felt delvis tomme) og en tydeligere regel for bestått mellom runde 1 og 2.

### Åpne punkter
- A2, M1 og M2: rett README (PDF-ene med full sti og lenke, setningen om T-8/T-9 i punkt 2, og én setning i «Installasjon og oppstart» om at mock-modus ikke trenger `.env`), med issue og PR. Lukk #40 etterpå
- PR #157 (runde 2) trenger review før merge
