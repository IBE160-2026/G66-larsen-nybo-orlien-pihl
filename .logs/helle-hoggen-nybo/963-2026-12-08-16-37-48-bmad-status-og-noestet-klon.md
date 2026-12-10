# BMAD-status og nøstet klon

## 2026-12-08 kl. 16:37 — Helle Hoggen Nybø

### Oppgave
Helle kjørte `/bmad-help` for å se hvor gruppa står i BMAD-løpet og hva som er neste steg. Underveis kom det fram at det lå en klon av repoet inni repoet. Helle ville vite hvem som hadde laget den, og ba deretter om at den ble sjekket og slettet.

### Plan
- Lese `sprint-status.yaml`, `deferred-work.md` og BMAD-katalogen, og sjekke åpne PR-er med `gh`.
- Finne opphavet til klonen fra reflog, opprettelsestid og eier.
- Kontrollere at klonen ikke har egne endringer, stash, upushede commits eller data som må tas vare på, og så slette den.

### Resultat
- **Status:** `sprint-status.yaml` er sist oppdatert 6.12 og henger etter. PR #82 (4-1 til 4-4) og #84 (2-7) er merget, men storyene står fortsatt som `review`. PR #118 (Miranda) er åpen for å oppdatere sprintstatusen. Disse gjenstår: 4-5 (#137–#139), 5-3 (#114, #134, #136), 5-5 (installasjonstest) og 5-6 (sluttsjekk). Retrospektiv for epic 1 og 3, som er ferdige, ble anbefalt som prosessbevis for kriterium 1.
- **Klonen** `G66-larsen-nybo-orlien-pihl/G66-larsen-nybo-orlien-pihl/`: Den ble klonet 7.12.2026 kl. 20:32:40 fra GitHub med Helles git-identitet, på Windows-brukeren `orjan`. Ingen sesjonslogg nevner den. Den hadde ingen endringer, stash eller upushede commits. HEAD `8cb323f` (PR #141) ligger på `origin/main`. Det eneste som var ignorert, var `.venv/`, `__pycache__/` og `data/supersoker.db`, og databasen var tom (0 kontoer). Klonen ble slettet etter Helles godkjenning, og `git status` på `main` er rent.

### Åpne punkter
- Oppdatere `sprint-status.yaml`: 2-7 og 4-1 til 4-4 til `done`. Koordiner med Mirandas PR #118, så det ikke rettes to ganger.
- Ta stilling til om vi skal kjøre `bmad-retrospective` for epic 1 og 3.
