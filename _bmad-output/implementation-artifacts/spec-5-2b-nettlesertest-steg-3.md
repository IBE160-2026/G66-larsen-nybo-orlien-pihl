---
title: 'Story 5.2, oppfølging: kopiering og T-10 i steg 3 i nettlesertestene'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-2-nettlesertest-kjerneflyt.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Nettlesertestene fra story 5.2 (PR #94) stopper ved teksten i steg 3. Kopiering og T-10 i steg 3 ble utsatt til story 3.3 (PR #77) var på `main` (`deferred-work.md`). Nå er #77 merget.

**Approach:** Utvid `tests_nettleser/` med tre tester mot appen i mock, uten endring i `app/`:
1. **Kopiering tillatt:** «Kopier tekst» gir meldingen «Kopiert. Lim inn teksten der du skriver søknaden.», hakker av «Kopier teksten» i «Før du sender», og utklippstavlen inneholder bare brevteksten.
2. **Kopiering sperret:** med utklippstavlen nektet blir hele teksten markert, feltet får fokus, og meldingen ber brukeren trykke Ctrl+C.
3. **T-10 i steg 3:** en redigering av brevet som ikke er kvittert (lagringen holdes på serveren til omlastingen har startet), står etter umiddelbar omlasting, uten modellkall, og en ny omlasting forlenger ikke økten.

Utvid `HoldLagring` i `tests_nettleser/conftest.py` så den kan holde `POST /tekst/lagre` til `GET /tekst` har startet, på samme måte som for steg 2. Oppdater README, testrapporten og `deferred-work.md`.

</frozen-after-approval>

## Implementation Notes

- `HoldLagring` er gjort generell med `LAGRING_TIL_SIDE` (`/gap-analyse/svar` → `/gap-analyse`, `/tekst/lagre` → `/tekst`), så samme innpakning holder lagringen i begge steg.
- Tre nye tester i `tests_nettleser/test_kjerneflyt_nettleser.py`. Steg 3 nås uten svar på førerkortkravet, så siden har veiledning, og testen kan vise at veiledningen ikke kopieres.
- Kopiering tillatt: tillatelse til utklippstavlen gis til testserverens opprinnelse. Windows kan legge til CR i utklippstavlen, så CRLF normaliseres før sammenligning.
- Kopiering sperret: `navigator.clipboard.writeText` erstattes med en som avvises (`NotAllowedError`) via et init-skript. Det er deterministisk, i motsetning til å stole på nettleserens standardtillatelser.
- Mutasjoner (hver tilbakestilt, `app/` uendret): uten `hakAv(true)` feiler kopieringstesten, uten `felt.select()` feiler testen for sperret kopiering, og uten cookien `steg3_venter` i `lagring.js` feiler T-10 i steg 3.
- README, testrapporten og `deferred-work.md` (statuslinje på oppføringen fra 5.2) er oppdatert.
- Etter gjennomgangen: mutasjonen for T-10 i steg 3 er byttet til et feil cookienavn i `steg_3.js`, så den treffer bare steg 3. Testen for sperret kopiering dekker Ctrl+C, og kopieringstesten dekker at en endring åpner punktet igjen. Hver av de tre mutasjonene slår nå ut nøyaktig én test. 9 av 9 nettlesertester består (medregnet de to dialogtestene fra story 3.4, #34).

## Review Triage Log

Gjennomgang med Blind Hunter (oneshot). Edge Case Hunter og Verification Gap hoppes over etter workflowen.

| Funn | Verdikt | Bevis og ruting |
|---|---|---|
| Mutasjonen «`steg3_venter` fjernet i `lagring.js`» er feil beskrevet, og treffer begge steg | medium | Linjen i den felles `lagring.js` slo ut T-10 i både steg 2 og 3. → patch: ny mutasjon (feil cookienavn i `steg_3.js`) slår bare ut steg 3, og testrapporten er rettet |
| Gammel rad i testrapporten nevner `steg_2-lagring.js` | low | `planlegg()` ble flyttet til `lagring.js` i #77. → patch |
| Nye tester mangler funksjonsnavn i testrapporten | low | → patch: tabellen bruker funksjonsnavn |
| Ingen QA-funn ført for oppfølgingen | low | → patch: avsnitt om funnene i testrapporten |
| Specen står som `in-progress` og mangler felt som i 5.2-specen | false | Status settes til `done` i dette steget. Oneshot-specen skal bare ha Intent og Implementation Notes (malen). |
| `sprint-status.yaml` peker fortsatt på oppfølgingen som ikke gjort | low | → patch: header-linjen viser til `spec-5-2b` |
| Utdaterte docstrings og kommentarer (steg 2) | low | → patch |
| `LAGRING_TIL_SIDE` lover at hver lagring slippes av sin egen side | low | Koden brukte bare nøkler og verdier hver for seg. → patch: to mengder (`LAGRINGER`, `SIDER`) og en docstring som sier at testene holder én lagring om gangen. Å slippe per side ville gitt en ny rekkefølgerisiko. |
| Sperret kopiering er bare halvveis testet (Ctrl+C, nullstilling ved endring) | medium | `copy`-lytteren og `hakAv(false)` var uten test. → patch: begge er lagt til, og hver feiler mot sin egen mutasjon |
| Påstanden om veiledning i utklippstavlen er nesten tom | low | → patch: kontrollerer at veiledningen vises på siden og ikke er i utklippstavlen |
| Kopieringstesten kan erstatte innholdet i utklippstavlen | low | → patch: én setning i README |
| Funksjonsnavn i stedet for beskrivelser i tabellen | low | Tatt med i raden over. |
