# Testmelding-sekvenslagring

## 2026-12-10 kl. 15:18 — Helle Hoggen Nybø

### Oppgave
Rette feilmeldingen i `tests/test_steg_2_lagring.py:54`, som sa `Svarlagring` mens klassen heter `Sekvenslagring` (åpent punkt fra [review-pr77](981-2026-12-03-11-03-20-review-pr77.md)).

### Plan
- Bytte ordet i `pytest.fail`-meldingen og kjøre testfila.

### Resultat
- `tests/test_steg_2_lagring.py:54`: `"Svarlagring skal ikke kjøre modellen"` → `"Sekvenslagring skal ikke kjøre modellen"`.
- `pytest tests/test_steg_2_lagring.py`: 13 passerte.
- Kodeendringen er committet som `9bf8f38` på grenen `fix/review-smating`.
- Lukket punktet fra 2026-12-03 i `issues.md`.

### Åpne punkter
Ingen.
