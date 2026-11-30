# Review av PR #16 (refleksjonsrapport), 30.11.2026

Gjennomgang av Mirandas førsteutkast (`docs/refleksjonsrapport/refleksjonsrapport.md`), gjort av Elisabeth med Claude. Ikke postet på GitHub. Rapporten leveres felles.

## Bra
- Alle åtte kapitler fra malen er med.
- Skiller konsekvent mellom «planlagt», «kontrollert testmateriale» og «faktisk testet app».
- Konkrete eksempler på KI-feil som ble rettet: CSS-selektoren, BMAD-konfigurasjonen og PRD-en som ble for omfattende.
- Manglende deler er merket med `[FYLL INN SENERE]`.

## Bør rettes (faktafeil)
1. **Hvem laget prototypen?** Kap. 2.2 sier at Elisabeth laget den tidlige klikkbare prototypen, mens 2.4 (fase 3) og 3.3 sier Miranda. I repoet er `ux/prototype-kjerneflyt.html` Elisabeths (logg 994). Hvis Miranda også laget en egen, må det stå hvem som laget hvilken.
2. **Utdatert status i 2.1:** «Gruppa skal velge samlet retning» og «arkitektur må dokumenteres» stemmer ikke lenger. Samlet forslag er vedtatt (vedtak 15), UX-spesifikasjonen (#49) og arkitekturen (#46) er final, og epics (#45) og vedtak 16 (#50) er merget.
3. **Teknologivalget (2.3)** står fortsatt som `[FYLL INN SENERE]`. Det er tatt: alternativ A (FastAPI, Jinja2, SQLite for kontoer), Argon2id, uv, pytest og ruff (#21, PR #46).

## Bør legges til (mangler eksempler)
4. **Fase 5 og kap. 3.1/3.3** har ingen eksempler fra appbyggingen. De beste ligger i `refleksjonsnotater-utkast.md`: mutasjonstesting (PR #44, #62–#64), falsk «ingen duplikater» (PR #44), mobilvisning og farger avvist (PR #19, #20), og kryssgjennomgangen av #53 som fant at en konto kunne slettes ved API-oppstart (funn A, PR #58).
5. **Arbeidsfordelingen i 2.2** nevner ikke Helles UX-spesifikasjon og felles mal og CSS (#28), og ikke Elisabeths skjelett, epics og konto.

## Små ting
6. «Fase 1–5» i rapporten kan forveksles med GitHub-milepælene «Fase 1–3». Bruk et annet navn, for eksempel «Steg A–E».
7. «93 beståtte nettleserkontroller» (3.1) og «T-9 med seks varianter» (fase 4) har ingen kilde i utkastet. Legg inn en henvisning til PR eller logg.
8. Statuslinjen sier «per 15.11.2026» og må oppdateres til dato ved innlevering.
9. Student-ID og e-post i kap. 1 må fylles inn.

## Anbefaling
Merg #16 som arbeidsutkast og ta punktene over som oppgaver på en egen gren, i stedet for å vente på retting i selve PR-en. Punkt 1–3 gjelder dokumenter jeg selv har laget.
