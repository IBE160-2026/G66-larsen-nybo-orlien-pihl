# Refleksjonsrapport – fellesdeler (#41)

## 2026-12-02 kl. 10:39 — elizabeth

### Oppgave
Begynne på refleksjonsrapporten: lage en arbeidsmappe utenfor OneDrive og skrive utkast til Elisabeths fellesdeler (2.2–2.4, 3.1 og 3.3) fra det repoet viser.

### Plan
- Rapporten leveres felles i ett dokument (avklart 30.11). 7.4 skrives av Elisabeth med egne ord.
- Arbeidstre `C:\Users\janso\g66-refleksjon` på `refleksjon-7-4-elisabeth`, som bygger på Mirandas `miranda-refleksjonsrapport` (PR #16).
- På sikt: merge #16 til `main` som arbeidsutkast, og ta Elisabeths del som egen PR mot `main`.

### Resultat
- Commit `6a40d98` på `refleksjon-7-4-elisabeth` (lokalt, ikke pushet): utkast i 2.2 (arbeidsfordeling), 2.3 (teknologistakk), 2.4 (fase 3 oppdatert, fase 5), 3.1 (utfordring 4 om mutasjonstesting og 5 om `?via=steg`) og 3.3 (funn A i PR #58 og testen som tok feil om FR-21). Alt er merket «UTKAST – Elisabeth, til gjennomgang i gruppa».
- Faktaene er hentet fra PR-er, issues og arkitekturen.

### Åpne punkter
- Elisabeth leser gjennom utkastene i 2.2–2.4, 3.1 og 3.3 før de deles.
- Fire hakeparenteser i 7.4 skal fylles inn med egne ord.
- Utdatert status i 2.1 og andre punkter fra reviewen av #16 (30.11) er ikke rettet.
- Avklar med Miranda å merge #16 som arbeidsutkast, så Elisabeths del kan gå som PR mot `main`.
- «Rundt 680 tester» i fase 5 må oppdateres ved innlevering.

## 2026-12-02 kl. 11:16 — elizabeth

### Oppgave
Fylle inn de fire hakeparentesene i Elisabeths 7.4 med hennes egne ord, med spørsmål som støtte og refleksjonsnotatene (`.logs/elizabeth/refleksjonsnotater-utkast.md`, utenfor git) som påminnelse.

### Plan
- Ett spørsmålssett per hakeparentes. Elisabeth svarer, og Claude strukturerer og retter språket uten å legge til tanker hun ikke har skrevet.
- Faktafeil rettes mot loggene (KI *prøvde* å pushe og merge, stoppet av tillatelsessystemet).

### Resultat
- Commits `2affa1b`, `0ceca20`, `17aceee` og `0bbd3bd` på `refleksjon-7-4-elisabeth` (lokalt): det vanskeligste med KI som coach, samarbeidet, det hun tar med seg videre (gå kritisk gjennom rettinger), og KI i arbeidslivet.
- Alle fire hakeparentesene er fylt inn. Elisabeths 7.4 er på ca. 1350 ord, mot Mirandas ca. 440.

### Åpne punkter
- Elisabeth leser gjennom hele 7.4, stryker gjentakelser fra 3.1 og 3.3 og fjerner UTKAST-merket når hun godkjenner teksten.
- Sidegrense for rapporten er ikke avklart (#41).
- Kortet ned Elisabeths 7.4 fra ca. 1350 til ca. 1000 ord (`9ab2c9e`): fjernet det som gjentok 2.2, 3.1 og 3.3 (funn A, mutasjonstesting, 30-sekundersgrensen, møtet 23.11) og gjorde «Tre ting» om til «To ting». Elisabeths egne svar fra i dag er urørt.
- Utkast-merket i 7.4 endret til «Elisabeth kan endre teksten før innlevering» (`a3509e9`), og grenen er pushet som sikkerhetskopi (ingen PR).
- Elisabeth leste gjennom: påstanden «første gang jeg jobbet med branch, pull request og merge» stemte ikke. Den og setningen om mestring ved å merge Helles PR #2 er fjernet (`79a20b6`, pushet). Påstanden kom fra det første utkastet laget fra notatene og var ikke sjekket med Elisabeth.
- Avsnittet om det mest utfordrende i 7.4 er skrevet om etter ønske fra Elisabeth: «vanskelig» (tre ganger) erstattet med «utfordrende», «mye å ta inn» og «krevende», og «i starten» redusert (`8939d36`, pushet). Godkjent av Elisabeth.
- Kl. 22:13: Mirandas #85 og #86 (refleksjonsrapporten) overlapper med fellesdelene på `refleksjon-7-4-elisabeth` (2.3, 2.4, 3.1). #86 mangler det Elisabeth har: arbeidsfordeling i 2.2, oppdatert fase 3, `?via=steg`- og FR-21-eksemplene og samarbeid i 3.2. Malen sier 3 000–5 000 ord. #86 er på ca. 4 850 uten Helles og Elisabeths 7.4, og Elisabeths 7.4 er på ca. 1 000. Avtalt å ikke lage PR fra grenen nå, men ta ordgrense og #85/#86 på møtet 3.12, og deretter legge Elisabeths del kort oppå #86.
