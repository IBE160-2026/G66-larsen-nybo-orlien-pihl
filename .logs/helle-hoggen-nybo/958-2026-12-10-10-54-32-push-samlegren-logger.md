# Push av samlegren med logger

## 2026-12-10 kl. 10:54 — Helle Hoggen Nybø

### Oppgave
Samlegrenen `logg-helle-05-12` inneholdt logger fra flere dager enn 05.12. Helle spurte om grenen burde få nytt navn, og ba om at loggene ble pushet når navnet var rettet.

### Plan
- Sjekke hvilke logger samlegrenen har som ikke ligger på `main`.
- Gi grenen nytt navn etter konvensjonen `logg-helle-DD-MM`, med pushdatoen i navnet.
- Pushe og åpne PR mot `main`, på samme måte som PR #128.

### Resultat
- Samlegrenen hadde loggene 959–969 (5.–9.12) og en oppdatert `issues.md`. Remote-grenen `logg-helle-05-12` var allerede merget i `main` via PR #128, så å pushe til det gamle navnet ville gitt en misvisende gren.
- Omdøpt lokalt til `logg-helle-10-12`, koblet fra den gamle upstream-grenen og pushet som ny gren.
- PR #161 «Logg: Helles økter 5.–9.12» er åpnet: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/161
- Loggen fra refleksjon-7-4 (974) ligger fortsatt bare på grenen `helle-issue41-refleksjon-7-4`, som ikke har noen PR. Den er ikke tatt med her.

### Åpne punkter
Ingen.
