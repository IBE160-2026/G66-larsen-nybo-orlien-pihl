---
title: 'Trygge modelloperasjoner i PR 64'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Flett main og bevar beskyttelsene fra #67 og #68. Bruk én reentrant øktlås for registrering, revisjoner, rydding og modelloperasjoner. Krev aktiv økt før nye kall, og krev identisk engangs-ID for samtidige retryforespørsler. Slipp låsen før modellkall og venting, og skjul sensitive operasjonsfelter. Bevar eksisterende semantikk for revisjoner, tidsavbrudd og sene svar. Verifiser og publiser en fix-PR mot gh-35-operasjoner.

</frozen-after-approval>

## Implementation Notes

- Main på 988208b1ade3344d9a8fa2b667a52b3052c77ab6 ga én konflikt i app/sessions.py. Beholdt revisjoner og operasjonsinvalidering fra #64, og brukte én RLock til alle låsebeskyttede operasjoner fra main. Øktutløp, bakgrunnsrydding, CSRF og repr=False fra main er bevart.
- Aktiv økt kontrolleres under låsen før reservasjon. Rett før modellkallet kontrolleres økt, revisjon og frist på nytt, og utsending markeres som startet under låsen. Modellkall og venting skjer etter at låsen er sluppet.
- En aktiv retry kan bare deles med ID-en den ble startet med. En tidligere eller ugyldig ID avvises, også når en retry pågår. Gjenbruk og retry sjekker revisjon. Operasjonens automatiske repr er slått av.

## Review Triage Log

- Middels, rettet. Registrerte utsendingsstart atomisk under øktlåsen.
- Middels, utsatt til rutekobling. Ruten må kontrollere økt og revisjon før den viser et resultat som ble hentet eller ventet på.
- Middels, utsatt til rutekobling. Modellinndata og forventet revisjon må bindes sammen ved øktsnapshot før kallet.
- Middels, utsatt. Fristen sperrer publisering ved retur. Aktivt tidsavbrudd må håndheves av modelladapteren og samordnes med ventende forespørsler.
- Lav, rettet. Samtidighetstesten avviser både ukjent ID og en tidligere ekte ID mens neste retry pågår.
