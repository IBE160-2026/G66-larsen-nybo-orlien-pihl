# Gjennomgang av PR #48 (mock-adapter)

## 2026-11-26 kl. 14:24 — Helle Hoggen Nybø

### Oppgave
Få oversikt over status og neste steg med `bmad-help`, og deretter gjennomgå Mirandas PR #48 (modellgrensesnitt og mock-adapter, #32) med `bmad-walkthrough`.

### Plan
- Lese BMad-katalogen, planfilene, PR-ene, issuene og milepælene.
- Lese endringene i PR #48 mot AD-5, modellkontrakten, PRD-en, testparene og Elis gjennomgang.
- Kjøre testene og ruff i et midlertidig worktree (fjernet etterpå), og prøve adapteren med test-PDF-ene fra PR #14, egen tekst, svarvarianter og valideringen fra PR #51.
- `_bmad/bmm/config.yaml` er utdatert (engelsk og `.docs/`). Gjennomgangen ble holdt på bokmål etter gruppas regler.

### Resultat
- `bmad-help`: PR #52 venter på Miranda og Eli. PR #45 var godkjent av Helle 25.11 på commit `9a43a93`, men de 33 storyene kom først 26.11, så godkjenningen dekker dem ikke. Sprintplan (`bmad-sprint-planning`) er ikke laget og står i #26.
- PR #48 på `01188f0`: 34 tester besto, `ruff check` og `ruff format --check` uten funn, ingen konflikt med #52. Analysene fra mocken besto valideringen i #51 for alle fire testpar. De faste setningene i mocken har dekning i de fiktive CV-ene.
- Funn i KI-generert kode (ikke rettet ennå):
  - Ingen av de fire test-PDF-ene ble gjenkjent (pypdf 7.1.1, standard `extract_text()`). Alle fikk testpar 1. CV-ordene er like, men blanktegnene er ulike, og alle fasitsitatene står ordrett i PDF-teksten. T-1 krever riktig scenario også for PDF. Testene bruker bare `.txt`-filene.
  - Ved egen tekst ignoreres også de faste demosvarene. Claude leser AD-5 slik at de skal virke, mens en test i PR-en krever det motsatte.
  - Svar med liten forbokstav, `!`, `..` eller mellomrom før punktum utelates uten beskjed. Story 2.1 i PR #45 krever at liten forbokstav og tegnsetting på slutten gjenkjennes.
- Rettelse av KI-utsagn: Claude sa først at PR #51 ikke har alt innholdet fra #48. Kontrollen viste at #51 ikke har noe av det og heller ikke importerer adapteren.
- Helle spurte om kommentaren burde vente til Elis punkter var rettet. Valget ble å sende den nå, så alt kan rettes i samme runde.
- Etter Helles godkjenning ble gjennomgangen lagt ut på PR #48 som «be om endringer» (26.11 kl. 13:24 UTC), med et tillegg om at punktene kan rettes sammen med Elis kommentarer.
- Ingen appkode er endret.

### Åpne punkter
- Se på PR #48 igjen når Miranda har oppdatert den, og godkjenne eller avvise egen «be om endringer»-gjennomgang.
- #31: teksten fra PDF-innlesingen har andre blanktegn enn `cv.txt`. Kontroller at opplastede test-PDF-er gir riktig mock-scenario når #31 og #48 kobles sammen.
- Lese de 33 storyene i PR #45 (særlig 1.2, 2.2–2.5, 3.1–3.4 og 5.5), og ta stilling til kuttlinjen 3.12 og flyttingen av story 3.5 til Eli.
- Avtale med Eli at `bmad-sprint-planning` kjøres etter at PR #45 er merget (#26).
