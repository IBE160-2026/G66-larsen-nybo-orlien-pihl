---
title: 'Svarlagring i steg 2'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Lagre validerte svar i serverens RAM-økt, bundet til gjeldende analyse og ordnet etter redigeringssekvens. Vis status ved automatisk lagring og behold ordinær skjemalagring uten JavaScript. Vent på kvittering ved intern navigasjon og samordne pågående lagring ved umiddelbar reload. Bare kvitteringsmetadata kan ligge i en kortlivet cookie. Dokumentendring, utlogging og utløp forkaster svar. Vis riktige opplysninger om lagring og mock, uten å bygge steg 3 eller ekte API. Verifiser med låst miljø og Edge og publiser til egen PR mot main.

</frozen-after-approval>

## Implementation Notes

Svar bindes til en analysegenerasjon, med sekvenssjekk under samme lås som øktens revisjon. Trådsynkronisering for sideoppdatering slipper låsen før venting. Et egnet skjema er tilgjengelig uten JavaScript. Grunnlagsredigering med lagrede svar krever bekreftelse. Den ordinære redigeringsflyten uten lagrede svar er bevart til story 3.5.

## Review Triage Log

- Åpning i en annen fane gjorde aktiv visning utdatert. Løst ved å la lesing beholde analysegenerasjonen og gi den nye siden oppdatert sekvens.
- Servervarsel etter rask reload blokkerte navigering uten pågående lokal innsending. Løst ved å bare blokkere for uavklarte lokale endringer.
- Et utdatert ordinært skjema fikk brukt sekvens etter feilsvar. Feilsiden får nå neste gyldige sekvens.
