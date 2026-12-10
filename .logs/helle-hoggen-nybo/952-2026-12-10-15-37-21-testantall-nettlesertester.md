# Testantall-nettlesertester

## 2026-12-10 kl. 15:37 — Helle Hoggen Nybø

### Oppgave
Rette antallet nettlesertester fra 7 til 9 i testrapporten og spec-5-2b. Punktet kom fra gjennomgangen av PR #100 ([review-pr100](977-2026-12-03-15-47-32-review-pr100.md)).

### Plan
- Telle testene i `tests_nettleser/test_kjerneflyt_nettleser.py`, og finne ut hvor de to ekstra kom fra.
- Rette tallet i de to filene og kjøre nettlesertestene.

### Resultat
- `tests_nettleser/` har 9 tester. De to som manglet i tellingen, er dialogtestene fra story 3.4 (#34, commit `58b6488`).
- `testrapport.md` (Oppfølging 3.12) og `spec-5-2b-nettlesertest-steg-3.md` (Implementation Notes) sier nå 9 av 9, medregnet de to dialogtestene fra story 3.4. Commit `9af5d1e` på grenen `fix/review-smating`.
- `uv run --group nettleser pytest tests_nettleser`: 9 passed.
- Punktet fra review-pr100 er lukket i `issues.md`.

### Åpne punkter
Ingen.
