# Testrapport – Supersøker

Rapporten samler testkjøringer, runder mot ekte modell, manuelle kontroller, installasjonstest og kostnader (se «Testrapporten» i [epics.md](../planning-artifacts/epics.md)). Den inneholder bare fiktive data. Teststrategien står i [teststrategi.md](../planning-artifacts/architecture/supersoker-v1/teststrategi.md).

## Testkjøringer

Automatiske tester i mock, kjørt med `uv run pytest` slik README beskriver. De krever verken nøkkel, nettverk eller nettleser.

| Dato | Commit | Ansvarlig | Miljø | Kommando | Resultat |
|---|---|---|---|---|---|
| 2026-12-02 | `66adaea` (gren `gh-37-kjerneflyt-tester`) | Elisabeth | Windows 11, Python 3.12.11, uv 0.8.23 | `uv run pytest` | 679 bestått, 0 feilet (ca. 2 min 15 s) |
| 2026-12-02 | `66adaea` | Elisabeth | Som over | `uv run pytest tests/test_kjerneflyt.py` | 24 av 24 bestått (story 5.1) |
| 2026-12-02 | `61a0370` (gren `miranda-33-verifisering`) | Miranda | Python 3.12.14, uv-låst miljø, pypdf 7.2.0 | `uv run pytest tests/test_steg_3.py -k "test_t8 or test_t9"` | 26 T-8/T-9-tester bestått; gjennomført før senere integrasjon i `main` |
| 2026-12-02 | `61a0370` (samme gren) | Miranda | Som over | `uv run pytest` | 681 bestått, 0 feilet; Ruff lint og format besto på grenen |

### Story 5.1: kjerneflyten i mock

`tests/test_kjerneflyt.py` går gjennom UJ-1 via HTTP for hvert testpar (4) × hver måte å legge inn CV-en på (innlimt, TXT, tekstbasert PDF) × begge teksttypene (2) = 24 kombinasjoner. Hver kombinasjon:

1. Starter uten innlogging og blir sendt til innloggingen, og logger inn med testbrukeren.
2. Legger inn CV-en og kontrollerer at teksten i skjemaet har de samme ordene som `cv.txt`. Limer inn annonsen.
3. Trykker «Analyser kravene» to ganger og kontrollerer at stillingstittel og arbeidsgiver er funnet i annonsen.
4. Kontrollerer at steg 2 viser testparets krav etter fasiten, og besvarer det manglende kravet med et svar mock forstår.
5. Lager teksten og kontrollerer innledningen, signatur eller punktliste, CV-sitatene og svaret i «Teksten bygger på».
6. Teller modellkall: første trykk i steg 1 er bare en kontroll, navigasjon og sideoppdatering starter ingen kall, og uendret inndata gir ingen ny analyse eller tekst. Med tekst er grunnlaget låst (FR-21), og en ny analyse avvises med 409 uten kall.

Kopiering og fokus i nettleseren dekkes av story 5.2.

**Funn under arbeidet:** Det første utkastet til testen (KI-generert) forventet at en ny analyse med uendret inndata etter at teksten var laget, skulle gå rett til steg 2. Appen svarte 409. Det var testen som tok feil: FR-21 låser grunnlaget så snart det finnes svar eller tekst. Kontrollen av uendret analyse ble flyttet til steg 2 før svarene, og låsen ble lagt til som egen kontroll.

### T-8/T-9 – gap-analyse og ansettelsesvilkår i mock

PR #84 kobler de to T-8-scenarioene og T-9 med seks annonsevarianter til lokal mock, uten å endre fasitene for de fire opprinnelige testparene. Testene kontrollerer separat visning av ansettelsesvilkår, riktig opptelling og svarfelt, null krav for T-9, rettede stillingsfelt og begge tekstvalg. Den rapporterte Edge 158-kontrollen ved 1024 og 1440 px omfattet fokus, feil/retry, lagring og øktutløp; se [sesjonsloggen](../../.logs/miranda-larsen/993-2026-11-26-08-01-20-gap-analyse.md). Dette er ikke en erstatning for full nettleserkopiering i story 5.2 eller skjermlesertest i story 5.3. Tallene gjelder den oppgitte PR-commiten og er ikke en ny testkjøring på dagens `main`.

## Runder mot ekte modell

Ikke gjennomført ennå (story 4.5, #38).

## Manuelle kontroller

Ikke gjennomført ennå (story 5.3, #37).

## Installasjonstest

Ikke gjennomført ennå (story 5.5, #40).

## Kostnader

Ingen betalte kall er gjort. Oppsummeringen fra Teams-oversikten føres her etter story 4.5.
