---
title: 'API-modus med leverandørvarsel og kostnadssperre'
type: 'feature'
created: '2026-12-02'
status: 'done'
baseline_commit: '588893d8a3e219c79937244de8c94e578f64fb87'
route: 'dispatch'
---

<frozen-after-approval reason="Oppdrag og avgrensning i issue 36">

## Intent

Implementer story 4.1–4.4. API-modus krever servernøkkel og øktbekreftelse. Mock forblir standard. Ekte transport forblir sperret under utvikling og verifisering. Bruk fiktive priser og data og falsk transport i budsjettøvelsen. Teams føres manuelt av gruppa.

</frozen-after-approval>

## Code Map

- `app/models/contracts.py` definerer adaptergrensesnittet. `app/application.py` validerer resultat og fjerner feiltekster.
- `app/routes/steg_1.py` og `app/routes/steg_3.py` kobler økter og revisjoner til operasjonskoordinatoren.
- `app/main.py` velger adapter. Økten eier leverandørbekreftelsen.

## Tasks & Acceptance

- Bygg Responses-adapter med strukturert resultat, begrensninger, én transportutsending og trygg feilkategorisering.
- Legg inn varsel før modellen kan starte. Avbryt skal bevare arbeidsdata. Bekreftelsen er begrenset til aktiv økt.
- Håndhev tildeling og reservasjon i hele øre, prosesslås og konservativ beregning. Sperr ved usikkerhet og behold reservasjon fram til dokumentert oppgjør.
- Verifiser med falsk transport, låst pytest-miljø og Edge i mock.

## Implementation Notes

Den vanlige appoppstarten velger Responses-adapteren i API-modus, men betalt sending er sperret ved transportgrensen. Terminaløvelsen tildeler bare fiktive hele øre, bruker en kunstig priskonvolutt og sender gjennom falsk transport under maskinlåsen. Appen fristiller ingen reservasjon på grunnlag av HTTP-status eller estimerte brukstall. Funksjonen for dokumentert oppgjør er testet separat.

## Review Triage Log

- Høy, rettet. Lagde en stengt standardtransport i stedet for å slutte fra transportfunksjonens identitet at den var simulert.
- Middels, rettet. Avbryt poster et eget CSRF-beskyttet valg, bevarer redigerte skjemaopplysninger og forkaster ventende samtykke. Escape bruker samme valg.
- Middels, dokumentert. Den aktive operasjonen har totalfrist på 30 sekunder. Den underliggende DNS-resolveren kan fremdeles holde en arbeidstråd opptatt. Betalt transport er sperret.
- Middels, forbedret. Sendte mindre analysestruktur og fjernet gjenkjennelige CV-kontaktfelter og unødvendig identifisert navn. Fritekst kan fremdeles inneholde personopplysninger.
- Middels, rettet. Bekreftelsesknappen får ventestatus og sperres etter innsending.
- Middels, rettet. Terminaløvelsen bruker nå adapteren med samme simulerte tildeling.
- Middels, rettet. Gyldighet sjekkes før varsel og en eldre innsending kan ikke erstatte varselet fra en nyere innsending.
- Middels, rettet. Godta eksplisitt navn eller en gjenkjennelig kontaktblokk, ellers bruk plassholder. Modellen velger ikke den endelige signaturen.
- Middels, rettet. Begge tekstvalg og HTTPS-grensen er testet med falske svar og forbindelser.
- Middels, avgrenset. Appen beholder hele reservasjonen. Automatisk kobling til leverandørens sluttfaktura inngår ikke i denne simulerte øvelsen.
