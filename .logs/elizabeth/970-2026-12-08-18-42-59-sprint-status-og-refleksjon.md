# Sprint-status og refleksjonsrapporten

## 2026-12-08 kl. 18:42 — Elisabeth Kirkeland Orlien

### Oppgave
Elisabeth ville vite om det var mer hun kunne gjøre før fristene. Hun valgte å rydde i sprint-statusen og deretter å ta refleksjonsrapporten: først stikkord, så en sammenligning med Mirandas versjon, og til slutt å korte ned sine egne deler så mye som mulig uten å miste innhold som teller for karakteren.

### Plan
- Satte story 2.7 og 4.1–4.4 og epic 2 til `done` med `sprint_plan.py generate --set …`, og oppdaterte kommentarlinjene.
- Lagde først stikkord fra loggene 989–991 og 973. Elisabeth påpekte at hun allerede hadde skrevet sin del på `refleksjon-7-4-elisabeth`, så stikkordene ble forkastet. Feil fra Claude: sjekket ikke branchen hennes først.
- Sammenlignet avsnitt for avsnitt med Mirandas nyeste versjon i #86 (`431bb5a`).
- Elisabeth spurte hvor ordgrensen kom fra. Claude hadde først sagt at sidegrensen var uavklart, men den står i `arbeidsfordeling-2026-12-03.md` linje 77: 3 000–5 000 ord totalt og 400–500 ord per person i 7.4. Retting nummer to fra Claude i samme økt.
- Kortet ned Elisabeths utkast i 2.2, 2.3, 2.4 (fase 3 og 5), 3.1 (utfordring 4 og 5) og 3.3. Konkrete eksempler og PR-numre ble beholdt.

### Resultat
- PR #143 (Miranda er reviewer): `sprint-status.yaml` med 2-7 og 4-1–4-4 satt til `done`, og epic-2 satt til `done`. Epic 4 står fortsatt som `in-progress` på grunn av 4.5 (#38). Verktøyet rapporterte ingen ulovlige statuser. Miranda er bedt om å lukke #33 og #36.
- Sammenligningen med #86:
  - **2.2:** Elisabeths avsnitt erstatter [FYLL INN].
  - **2.3:** Mirandas tabell brukes, pluss uv, mock-modus og at faglærers dokument ikke var et vedtak.
  - **Fase 3:** Elisabeths siste setning brukes.
  - **Fase 5:** Mirandas tekst brukes, pluss skjelett og epics/stories. «680 tester» strykes.
  - **3.1:** Åtte utfordringer er for mange.
  - **3.2:** De to versjonene slås sammen.
  - **3.3:** #58 og kjerneflyten står dobbelt.
- Ordtelling: Mirandas versjon har ca. 4 540 ord. Sammen med Elisabeths og Helles 7.4 og Elisabeths unike deler blir rapporten ca. 5 800 ord, altså over grensen på 5 000. Elisabeth vil ta det opp i gruppa før det kuttes i de andres tekst.
- `3bc6cac` på `refleksjon-7-4-elisabeth` (lokalt, ikke pushet) fjerner ca. 250 ord fra Elisabeths utkast. Endringer:
  - 2.2: 160 → 92 ord.
  - 2.3: 153 → 98 ord.
  - Fase 5: 153 → 67 ord.
  - Utfordring 4: 105 → 94 ord.
  - Utfordring 5: 116 → 95 ord.
  - 3.3: 133 → 139 ord. Skjermleserkontrollen 6.12, KI-rettingen som bare virket i ett steg, og vedtak 18 er lagt til.
  - 7.4 er uendret (498 ord).
- Status for review: ingenting venter på Elisabeth.
  - #86, #137 og #139 er godkjent, men Miranda har ikke merget dem.
  - #134, #136 og #143 venter på review fra Miranda.
  - #118 har ikke fått nye commits siden Elisabeth ba om endringer 4.12.
  - Det er foreslått en melding til Miranda.

### Åpne punkter
- Gruppa må bli enige om hvordan rapporten skal kortes ned til 5 000 ord. Den er beregnet til ca. 5 800, og forslag til kutt står i Resultat.
- 3.2 i refleksjonsrapporten: Elisabeth skriver 2–3 setninger om arbeidsfordeling etter funksjoner, review-regelen fra 3.12 og ventetid på review.
- Når #86 er merget: sett Elisabeths deler (`refleksjon-7-4-elisabeth`) inn i fellesfilen etter sammenligningen, og fjern UTKAST-merkene etter gjennomgang i gruppa.
