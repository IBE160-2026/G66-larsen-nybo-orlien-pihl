# Endre CV eller annonse

## 2026-12-03 kl. 14:56 — Helle Hoggen Nybø

### Oppgave
Story 3.5 (#34) med `bmad-build`: endre CV eller annonse etter analysen, med dialogen «Endre CV eller annonse». Grenen `gh-34-endre-cv-eller-annonse` er laget fra `gh-34-endre-svar-og-teksttype` (PR #97, ikke merget), og dialogmakroen fra #97 skulle gjenbrukes. Story 3.5 er Helles etter arbeidsfordelingen 3.12 og PR #96, selv om epics.md på main fortsatt sier Elisabeth og #35.

### Plan
- Spec: [spec-gh-34-endre-cv-eller-annonse.md](../../_bmad-output/implementation-artifacts/spec-gh-34-endre-cv-eller-annonse.md).
- Vedtak fra Helle: låsetekst A («CV-en og annonsen er analysert. Trykk «Endre CV eller annonse» hvis du vil endre dem.»), full spec selv om den er over 1 600 tokens, og underagenter gjennom hele kjøringen.
- `epic-3-context.md` er rettet i stedet for kompilert på nytt. Bare eierlinjen for 3.5 var utdatert.
- Implementert av én underagent. Gjennomgått i tre uavhengige lag (blindgjennomgang, kanttilfeller, hull i verifiseringen), og fire funn er rettet av samme underagent.

### Resultat
- **Lås:** Steg 1 låses så snart det finnes en analyse. Det midlertidige avviket fra AD-4 (vedtatt 30.11) og `_forkast_utdatert_analyse` er fjernet.
- **Dialog:** «Endre CV eller annonse» i steg 1 og «← Endre CV eller annonse» i steg 2 åpner dialogen via `GET /?endre` og `GET /gap-analyse?endre`, med den nye makroen `endre_dialog` i `makroer/dialog.html` og `dialog.js`. «Forkast og endre» ligger i et eget skjema, så Enter i et skrivebeskyttet felt aldri kan forkaste.
- **Uendret ny analyse:** Serveren husker grunnlaget som ble forkastet (`forkastet_grunnlag`). Uendret ny analyse gir «Endre CV-en eller annonsen før du analyserer på nytt.» uten modellkall.
- **Tester:**
  - 808 enhetstester og 6 nettlesertester består, og ruff er ren.
  - Ny nettlesertest av dialogen fra steg 2 og steg 1.
  - Ny samtidighetstest for låsen etter filinnlesing. Sjekket at den feiler når låsesjekken i `_les_fil` fjernes.
- **Gjennomgangen:** 16 funn er ført i triage-loggen i specen. Fire ble rettet: dialogen duplisert i to maler (nå én makro), et testhull for låsen i `_les_fil`, en misvisende testkommentar og README om nettlesertestene. Tolv ble avvist med begrunnelse, og ingenting ble utsatt.
- **Dokumenter:** README, EXPERIENCE.md (ny låsetekst og ny beskrivelse av dialogen), `deferred-work.md` (avviket lukket) og sprint-status (3.5 til review).
- **Commits:**
  - `4e73988`: spec og epic-kontekst.
  - `c4df78c`: story 3.5.
  - `4b42830`: sprint-status.
  - `e964eeb`: sprint-status med PR-nummeret.
  - Pushet, og [PR #102](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/102) er opprettet med `gh-34-endre-svar-og-teksttype` (PR #97) som base. Basen flyttes til `main` når #97 er merget.
- **issues.md:** To punkter om å si fra til Elisabeth om låsen og dialogmakroen er lukket, fordi story 3.5 er tilbake hos Helle. Punktet om å bekrefte flyttingen av 3.5 og kuttlinjen er lukket, fordi begge er avgjort 3.12.

### Åpne punkter
- #34 (story 3.5): sjekke dialogen «Endre CV eller annonse» manuelt i Edge ved 1024 og 1440 px, med og uten JavaScript. Den er bare testet i Chromium.
- `origin/dok-story-3-5` (eierlinjen for 3.5 i epics.md, Helle og #34) må merges. Inntil da sier epics.md på main fortsatt Elisabeth og #35.
