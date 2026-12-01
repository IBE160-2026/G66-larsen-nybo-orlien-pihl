---
title: 'Pålitelig øktutløp i PR 62'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Økter skal slettes etter fristen selv om ingen side besøkes, også etter en enkelt ryddefeil. Innloggingssiden viser utløp for en faktisk utløpt økt. Dokumenter fristen og skjul økt-ID, arbeidsdata og framtidige hemmeligheter fra øktens repr. Verifiser med styrt klokke, regresjonsprøver og full testpakke. Lever en fix-PR mot gh-35-okt.

</frozen-after-approval>

## Implementation Notes

- Én lås omfatter øktregisteret, utløpshistorikken og aktivitetstidspunktet. Ryddejobben logger en fast melding ved feil, prøver ved neste intervall og avventer kansellering ved nedstenging.
- Innloggingssiden bruker økt-cookien og utløpshistorikken. Sidens respons har no-store. Dataklassene genererer ingen repr, slik at også et senere CSRF-felt holdes skjult.
- Regresjonsprøvene avdekket manglende lifespan, stopp ved ryddefeil, ulåst rydding, validering av ugyldig URL-parameter og eksponert økt-ID.

## Review Triage Log

- Lav, rettet. README skiller øktfrist fra tidspunktet for bakgrunnssletting.
- Middels, rettet. Innloggingssiden får no-store, og HTTP-testene sjekker den.
- Lav, beholdt. Et samtidig bortfall fra historikken krever at 1000 nyere utløp fortrenger ID-en. Den samme kapasitetsgrensen gjelder mellom forespørslene i omdirigeringen, og egen status-API er utsatt.
- Lav, rettet. Samtidighetstesten sjekker lås under både skanning og sletting og kontrollerer at den nye økten er tilgjengelig.
- Lav, rettet. Lifespan-testen sjekker intervallet og kansellering ved nedstenging.
