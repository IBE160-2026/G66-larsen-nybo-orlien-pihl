---
title: 'CSRF bundet til aktiv økt i PR 63'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Øktbundne handlinger krever en aktiv økt og dens token. Innlogging og registrering beholder eksplisitt double-submit. Utloggingsforsøk fra faktisk utløpt økt viser utløpsmeldingen uten å godkjenne handlingen. Behold skjuling av øktdata og hemmeligheter, flett inn main og verifiser begge PR-enes atferd før publisering av en egen fix-PR.

</frozen-after-approval>

## Implementation Notes

- Main ble flettet inn på daf9b735dd6bded41d88dff77c15ed536d0085b0. Eneste konflikt var app/routes/auth.py. Utløpsomdirigering beholder økt-cookien til innloggingssiden kan vise meldingen. Gyldig utlogging beholder sletting av både økt- og CSRF-cookie. Låsing, bakgrunnsrydding, no-store og repr=False fra #62 er bevart.
- CSRF-valideringen krever aktiv økt i øktbundet modus. Innlogging og registrering bruker fortsatt double-submit eksplisitt. Regresjonstestene dekker manglende, ukjent og utløpt økt, aktivt økttoken, manipulert cookie, rotasjon, utløpsmelding og repr.

## Review Triage Log

- Lav, utsatt. Den eksisterende delte CSRF-cookien kan i en annen fane overskrive verdien som et tidligere rendret anonymt skjema forventer.
- Lav, utsatt. Den samme cookien kan etter utløp brukes som anonymt skjematoken. Øktbundne handlinger krever fortsatt aktiv økt og dens token.
- Lav, utsatt. To eksisterende oppslag ved visning kan ved samtidig utløp gi innloggede kontroller som må lastes på nytt.
- Lav, verifisert. En kjent utløpt økt sendes til innlogging med eller uten skjematoken. Testen sjekker at omdirigeringen ikke kjører utlogging eller endrer cookies.
