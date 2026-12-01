---
title: 'Trygg innsending og analyse i PR 66'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Behold den testede integrasjonen med main. Bruk øktlåsen, revisjoner og rekkefølgen på POST-innsendingene for å beskytte ny CV og analyse mot gamle skjemaer, filuttrekk og modellsvar. Kjør analyse gjennom operasjonskoordinatoren utenfor hendelsesløkka. Håndter adapterfeil og eksplisitt nytt forsøk med trygge meldinger. Kontroller PDF-fristen etter sideuttrekk. Opplys om midlertidige svar i steg 2, presiser mottaksfeilen og begrens arbeidsgiverutfylling. Verifiser låst miljø og publiser egen fix-PR mot gh-31-cv-og-annonse.

</frozen-after-approval>

## Implementation Notes

- Bevarte prøveflettingen som mergecommit 22dee5cff2427c04602b2ba1dfe76a507b4fa33d med den lokale verifiseringsloggen som første forelder og main på 0ae096a7b042e2fd9ec7c33f59184c01e3640d6f som andre. PR-grunnlaget var 021c995e0a5be050f1e31b1ca32fc12ce732d040.
- Ruten nummererer mottak før lesing av skjemaet og godtar bare gyldige POST-er i rekkefølge. Ved ferdig filuttrekk sjekkes både økt, revisjon og seneste gyldige innsending. Modellgrunnlag er uforanderlig og revisjonen kontrolleres både ved reservasjon og publisering. Fil og modell kjøres utenfor hendelsesløkka. Bare den nyeste analysens omdirigering setter overskriftsfokus.
- Retry valideres før tilstanden oppdateres. Det bekreftede grunnlaget brukes ved nytt forsøk. Feilmeldinger fra adapteren normaliseres, og invalidert resultat vises aldri. Økten og den gjeldende analysen sjekkes ved bygging av steg 2-siden.
- PDF-fristen sjekkes etter hver side. Svar i steg 2 merkes som midlertidige og ubrukte. Mottaksgrensen har en skjemamelding, og arbeidsgiverregelen beholder testparenes navn og avviser rekrutteringssetninger.

- Før publisering oppdaterte Helle PR-grenen til ea3f5fa65267a5facb9c0427a4520a30dccdb085. Den andre flettingen hadde seks konfliktfiler. Beholdt alle oppfølgingspunktene i deferred-work, brukte Helles parameterløse innloggingshjelper gjennom begge stegrutene, beholdt felles RLock og slo sammen utløpstestene slik at innloggingssiden bare leses én gang. Den sentrale no-store-mellomvaren gjelder fortsatt.

## Review Triage Log

- Rettet. Gammelt retry-skjema kan ikke lagre innhold eller forkaste nyere analyse ved avvist ID.
- Avgrenset. Sene modellsvar avvises med norsk tidsfristmelding. Adapteren må fortsatt håndheve aktivt nettverkstidsavbrudd når en ekte adapter kobles til.
- Rettet. Kode ved adaptergrensen normaliserer alle unntak og visningen bruker faste meldinger.
- Rettet. Steg 2 bygger responsen under samme øktlås som oppslag og revisjonsendringer.
- Rettet. Gjenbruk av et ferdig resultat ved en ny gyldig POST kan telle som aktivitet. Samtidige duplikater venter på eksisterende operasjon.
- Rettet. Hjelpeteksten ved svarfelt stemmer med sidens beskjed om at svar foreløpig ikke lagres eller brukes.
