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
