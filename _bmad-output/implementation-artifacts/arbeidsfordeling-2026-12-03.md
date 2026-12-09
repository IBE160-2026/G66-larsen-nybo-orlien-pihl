# Arbeidsfordeling fram til innlevering 15.12.2026

Oppdatert etter gruppemøtet 3.12.2026. Erstatter fristene i issuene #21–#42 (laget 23.11 med 7.12 som mål). Alt i fila er vedtatt av gruppa. Endres noe, oppdateres fila i en egen PR.

**Til KI-assistenten som leser dette:** Les også `CLAUDE.md` og sensorveiledningen i `.docs/`. Arbeid bare med oppgavene til personen du hjelper. Følg arbeidsreglene under, og spør før du endrer noe som tilhører en annen.

## Vedtak 3.12

| Vedtak | Innhold |
|---|---|
| Frist | Innleveringsfristen er 15.12.2026. Gruppas mål er å ha alt klart 14.12. Sensor ser bare siste commit før fristen. |
| Ekte modell (#38) | Gruppa kjører mot ekte modell. Kuttlinjen i `epics.md` er oppfylt: budsjettsperren (story 4.4) er verifisert med simulert leverandør i #78 og #82. |
| OpenAI-konto | Miranda oppretter kontoen og er eneste som har nøkkelen. Høyst 100 kr forhåndsbetalt, automatisk påfylling av. Kostnaden deles på tre. |
| Refleksjonsrapport | #86 er grunnlaget. #85 er lukket. 400–500 ord per person i 7.4. |
| Fordeling | Helle tar story 5.3, Elisabeth tar story 5.2. Oppdatert 3.12: Elisabeth tar også 5.3, etter avtale med Helle. Stopp for ny funksjonalitet 11.12 kl. 18. |
| Review | Én gjennomgang holder: ett annet gruppemedlem (med sin KI) går gjennom PR-en før merge. Det trengs ikke review fra begge de andre. Logg-PR-er (bare `.logs/`) er unntatt. |

## Tidsplan

| Dato | Mål |
|---|---|
| 3.–5.12 | Merge-runden under er ferdig. Story 3.4 og 3.5 er ferdige. |
| **7.12** | **Intern frist: komplett app i mock-modus på `main`.** Story 5.2 og 5.3 er gjort, README del 2 er skrevet, og koden for #38 er klar til review. Denne versjonen kan leveres hvis #38 går galt. |
| 8.12 | Installasjonstest (#40) på versjonen fra 7.12. |
| 8.–11.12 | Kjøring mot ekte modell (#38) med testrapport og kostnadsavstemming. |
| 11.12 kl. 18 | Stopp for ny funksjonalitet. Etter dette bare rettinger og dokumentasjon. |
| 12.–13.12 | Sluttsjekk (#42), endelig testrapport, README og refleksjonsrapport. |
| 14.12 | Alt klart (gruppas mål). Ingen store commits de siste dagene. |
| 15.12 | Innleveringsfrist. |

## Merge-rekkefølge nå

1. **#77** (Helle): merge `main` på nytt etter #75. Konflikt i `steg_2-lagring.js`. Legg `lenke.origin === location.origin` og `lenke.pathname` inn i `ventLenke` i både `steg_2-lagring.js` og `steg_3.js`. Ny review, så merge.
2. **#82 → #78** (Miranda): merge #82 inn i `miranda-issue36-api` (godkjent). Elisabeth godkjenner den samlede #78, og Miranda merger den til `main`.
3. **#84** (Miranda): løs README-konflikten (behold både `tests/test_kjerneflyt.py` og T-8/T-9-kommandoen), så merge.
4. **#83** (Miranda): konflikt med #84 i `.logs/miranda-larsen/issues.md`. Løs den, så merge.
5. **#56** (Elisabeth): merges når Miranda har godkjent. Lukker #27.
6. **#86** (Miranda): merges når gruppa har sett over fellesdelene. Deretter bygger Elisabeth og Helle sine deler oppå.

## Per person

### Miranda

| Oppgave | Issue/story | Ferdig når |
|---|---|---|
| Merge #82/#78, #84 og #83 (se over) | #36, #33 | Alt er på `main`, og #33 og #36 er lukket med avkrysset sjekkliste |
| Terminaloppstart og HTTPS-transport etter «Før #38 kan autoriseres» i `spec-gh-36-api.md` | #38, story 4.5 | Testet med falsk transport og gjennomgått av Elisabeth eller Helle **før** ekte nøkkel brukes. Klar til review 7.12 |
| OpenAI-konto: høyst 100 kr forhåndsbetalt, automatisk påfylling av, nøkkel bare i egen `.env` | #38 | Kontoen finnes, og nøkkelen er aldri committet |
| Kjøring mot ekte modell: fire av fire testpar i tre runder, begge teksttyper (vedtak 4, reserveregel i vedtak 12) | #38, story 4.5 | Dato, modell-ID, promptversjon, resultat og avvik står i `testrapport.md` under «Runder mot ekte modell». Kostnaden er avstemt i Teams og oppsummert under «Kostnader» |
| Refleksjonsrapporten: merge #86 etter gjennomgang | #41 | #86 er på `main` |

### Helle

| Oppgave | Issue/story | Ferdig når |
|---|---|---|
| #77: merge `main`, rett `ventLenke`, merge | #34, story 3.3 | På `main`. #35 kan da lukkes |
| Story 3.4: endre svar eller teksttype (dialogen før en egenredigert tekst erstattes) | #34 | Merget med tester |
| Story 3.5: endre CV eller annonse etter analysen (låsen med dialog) | #34 | Merget med tester. #34 er lukket |
| Installasjonstest på en annen PC, bare etter README | #40, story 5.5 | Gjort 8.12 på versjonen fra 7.12. Dato, OS, versjoner, commit, kommandoer, tid, avvik og resultat står i `testrapport.md` |

### Elisabeth

| Oppgave | Issue/story | Ferdig når |
|---|---|---|
| Dokumentere vedtaket om ekte modell i #38 og i kuttlinjen i `epics.md` | #38 | Kommentar i #38 og oppdatert `epics.md` |
| Føre Helles fire småpunkter fra reviewen av #75 inn i `deferred-work.md` | #35 | Ført inn |
| Review av koden for #38 (terminaloppstart og transport) | #38 | Godkjent eller funn levert innen 8.12 |
| Story 5.2: nettlesertest av kjerneflyten med kopiering (Elisabeth, som skrev 5.1) | #37 | Egen kommando i README. `uv run pytest` virker fortsatt uten nettleser |
| Story 5.3: manuell kontroll med tastatur, skjermleser og bredder 1024 og 1440 px (Elisabeth, overtatt fra Helle 3.12) | #37 | Sjekklisten med funn og rettinger står i `testrapport.md` under «Manuelle kontroller». Ta med Helles tre JS-sjekker fra reviewen av #75 (ekstern lenke, `<a>` uten `href`, stegindikator under pågående lagring), og at stegbytte venter på lagring i steg 2 og 3 |
| README del 2: status, kjente begrensninger, skjermbilde og ekte modell | #39, story 5.4 | Alle punkter i #39 er avkrysset. #39 er lukket |
| Refleksjonsrapporten: egen 7.4 kortet til avtalt lengde, og hullene i #86 (2.2, fase 3, 3.1/3.3, 3.2) | #41 | PR mot `main` oppå #86 |

### Felles

| Oppgave | Issue | Ferdig når |
|---|---|---|
| Refleksjonsrapport: Helles 7.4, felles gjennomlesing og ordtelling | #41 | 3 000–5 000 ord totalt (malen), 400–500 ord per person i 7.4 |
| Sluttsjekk mot sensorveiledningen, kriterium for kriterium | #42, story 5.6 | Alle punkter i #42 er avkrysset, og åpne issues er lukket eller begrunnet |
| Review av hverandres PR-er | alle | Innen ett døgn, etter regelen under |

## Arbeidsregler for alle (og for KI-assistentene)

- **Én gren per oppgave.** PR mot `main` med `Closes #nr` (engelsk nøkkelord, ellers lukker ikke GitHub issuet) eller `Refs #nr` når issuet ikke blir ferdig.
- **Små commits** med beskrivende meldinger på norsk. Ingen store commits rett før fristen.
- **Tester sammen med koden.** Kjør `uv run pytest`, `uv run ruff check .` og `uv run ruff format --check .` før PR. Sjekk at nye tester feiler mot gammel kode.
- **Review før merge (vedtatt 3.12, presisert samme dag).** Ett annet gruppemedlem går gjennom PR-en, gjerne med sin KI, og godkjenner før merge. Det trengs ikke review fra begge de andre. En KI-gjennomgang i forfatterens egen økt, også med uavhengige underagenter, er nyttig kvalitetssikring, men erstatter ikke gjennomgangen fra et annet gruppemedlem. Gjennomgangen legges ut som review i PR-en, så den er synlig for sensor. Den som eier PR-en, merger. Unntak: logg-PR-er som bare endrer egne filer i `.logs/`, kan merges uten review.
- **Ikke push til andres grener.** Foreslå endringer i review eller i en egen PR mot deres gren.
- **Dokumenter feil i KI-generert kode** i PR-teksten og i testrapporten når de blir funnet.
- **Logg økten** med `sesjonslogg`-skillen. Loggene går til `main` i egne logg-PR-er.
- **Ingen hemmeligheter.** API-nøkkelen ligger bare i Mirandas lokale `.env`. Bruk bare fiktive testdata mot ekte modell.
- **Oppdater planleggingsdokumentene** (PRD, epics, `deferred-work.md`, denne fila) når noe endres.
- **Status per story** står i `sprint-status.yaml` (laget 3.12). `bmad-build` oppdaterer den selv. Merger du en story uten `bmad-build`, oppdaterer du statusen og PR-koblingen øverst i fila i samme PR. Rollene: `sprint-status.yaml` = status, denne fila = hvem og når, issuene = diskusjon og lukking.
