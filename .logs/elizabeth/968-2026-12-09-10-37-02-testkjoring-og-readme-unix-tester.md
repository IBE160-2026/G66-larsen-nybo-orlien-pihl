# Testkjøring på main og README om Unix-testene

## 2026-12-09 kl. 10:37 — Elisabeth Kirkeland Orlien

### Oppgave
Få råd om hva som gir best karakter, kontrollere at testene er grønne på `main`, og forklare i README hvorfor noen tester hoppes over på Windows.

### Plan
- Kontrollere rotmappen og historikken (hemmeligheter) mot kriterium 7.
- Kjøre alle testkommandoene i README på `main` (`d75ff6a`).
- Finne årsaken til testene som hoppes over, og forklare den i README på en egen branch.

### Resultat
- Anbefalingene i prioritert rekkefølge: merge alt som er klart innen 12.–13.12., avgjøre #38 før `gpt-5-mini` stenges 11.12., installasjonstest runde 2 etter README-endringene, kjøre testene på nytt rett før fristen (gjerne GitHub Actions), korte ned refleksjonsrapporten fra ca. 5 800 til 5 000 ord, og holde BMAD-dokumentene i takt med koden.
- Rotmappen på `main` er ryddig, og søket etter API-nøkler i historikken ga ingen treff.
- På `main` (`d75ff6a`): `uv run pytest` ga 986 bestått og 8 hoppet over, `ruff check` og `ruff format --check` passerte, og nettlesertestene ga 9 bestått.
- De 8 testene som hoppes over er Unix-låsfiltestene i `tests/test_api.py` (`skipif os.name == "nt"`).
- README: én setning om de 8 testene i avsnittet om testkjøring, commit `bb61915` på branchen `readme-unix-tester` (ikke pushet ennå).

### Åpne punkter
Ingen.
