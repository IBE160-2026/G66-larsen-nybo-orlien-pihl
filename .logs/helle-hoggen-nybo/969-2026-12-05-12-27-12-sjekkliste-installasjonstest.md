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
