# Vedtak 21 – installasjonstesten ble ikke gjort på en annen PC

## 2026-12-11 kl. 22:43 — Helle Hoggen Nybø

### Oppgave
Story 5.5 / NFR-7 (refs #42, #40): Installasjonstesten ble kjørt av Helle som ny Windows-bruker på hennes egen PC, ikke av en annen person på en annen PC. Testrapporten sier dette, men PRD-en (§7.3, T-7, NFR-7) og story 5.5 gjorde det ikke. Miranda påpekte avviket i #42 11.12, og Elisabeths sluttsjekk 10.12 har krysset av «Installasjonstesten på annen PC er bestått». Avviket skulle føres inn med begrunnelse uten å skrive om den opprinnelige planen. Arbeidet skulle gjøres på egen branch med en PR, og det skulle lages et utkast til kommentar i #42.

### Plan
- Les PRD §7.3–§10, `.memlog.md`, story 4.5 og 5.5, testrapporten og #42. Følg mønsteret fra vedtak 20.
- Forslaget ble vist først. Helle valgte vedtak 21 (ikke bare en avviksmerknad), ga grunnen «jobb-PC-en tillot ikke nedlasting av nødvendige programmer», og ville ikke nevne Mirandas sluttest 11.12 som støttebevis («avventer»).

### Resultat
- Branch `helle-40-vedtak-21-installasjonstest`, **PR #173** mot main (Refs #42, Refs #40):
  - `f207f44` PRD §9: rad og utfallsavsnitt for vedtak 21, setning i historikkavsnittet, `updated: 2026-12-11`, og `(decision)`-linje i `.memlog.md`.
  - `cdcbcc1` NFR-7, §7.3 og T-7: «avgrenset i v1 ved vedtak 21» lagt til bak uendret kravtekst.
  - `bef5d2c` story 5.5: merknad på Krav-linja og nytt siste akseptansekriterium. Tittel, brukerhistorie og opprinnelige kriterier står urørt.
  - `ae8723b` testrapport: lenke fra planen for installasjonstesten til vedtak 21.
- Den doble tomme linjen etter «Utfall av vedtak 20» i `prd.md` (punkt fra 942) forsvant i PR #173.
- Utkast til kommentar i #42, som ber Elisabeth rette avkrysningen: `C:\Users\orjan\AppData\Local\Temp\claude\s\402253604593\scratchpad\kommentar-42-vedtak-21.md`. Kommentaren ble lagt ut i [#42](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/42#issuecomment-7635930387) etter Helles ja, og loggen ble lagt på PR #173.
- Ikke endret: `sprint-status.yaml` (5.5 står som `done`), `refleksjonsrapport.md:166` og `arbeidsfordeling-2026-12-03.md:59`.

### Åpne punkter
- Få Elisabeth til å rette avkrysningen om installasjonstesten i sluttsjekken 10.12.
- PR #173: få gruppa til å godkjenne vedtak 21 i PR-en, og merge.
- `refleksjonsrapport.md:166` sier fortsatt «verifisere ren installasjon på en annen PC» som neste steg. Dette må samsvare med vedtak 21 i sluttversjonen.
