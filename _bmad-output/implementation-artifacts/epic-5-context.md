# Epic 5 Context: Klar for sensor

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

En person som ikke kjenner prosjektet, skal kunne installere appen bare etter README, starte den i mock-modus og prøve hele kjerneflyten med testbrukeren og testparene. Flyten skal være testet automatisk, i ekte nettleser og manuelt med tastatur, skjermleser og ved 1024 og 1440 px. Epic 5 er en akseptanse-epic: den gir README, kjørbarhet og samlet kvalitetskontroll en eier, slik at ingenting trekker ned hos sensor. Innleveringsfristen er 15.12.2026, og gruppas mål er å ha alt klart 14.12 (vedtatt 3.12). Sensor ser bare siste commit før fristen.

## Stories

- Story 5.1: Automatiske tester av kjerneflyten i mock (ferdig)
- Story 5.2: Nettlesertest av kjerneflyten (ferdig)
- Story 5.3: Manuell kontroll av tilgjengelighet og bredder (Elisabeth, overtatt fra Helle 3.12)
- Story 5.4: Komplett README (ferdig)
- Story 5.5: Installasjonstest på en annen PC (Helle)
- Story 5.6: Sluttsjekk mot sensorveiledningen (felles)

## Requirements & Constraints

- **Kjørbarhet:** En ukjent person installerer og starter i mock på en ren maskin uten nøkkel, nettverk eller hjelp, og gjennomfører kjerneflyten med testbruker og testpar 1. Kommandoene i README må være eksakte og kopierbare.
- **Tester:** `uv run pytest` må virke uten nettlesere, nøkkel og nettverk. Nettlesertester har egen kommando i README. Navigasjon og sideoppdatering starter aldri modellkall, og uendret inndata gir ikke nytt kall.
- **Sideoppdatering (T-10):** En redigering som ikke er kvittert ennå, skal vises etter umiddelbar sideoppdatering, uten modellkall og uten at øktfristen forlenges.
- **Tilgjengelighet:** Hele flyten med tastatur, synlig fokus og synlige etiketter. Fokus til `h1` ved stegbytte og til første ugyldige felt ved feil. Feil og status leses opp. Tegntelleren leses bare opp ved 90 % og over grensen, lagringsstatus bare ved feil. Status vises aldri bare med farge. Kontrast etter WCAG 2.1 AA.
- **Bredder:** Bare datamaskin. Fungerer fra 1024 px, testes ved 1024 og 1440 px med lange kravtitler, sitater og filnavn. Under 1024 px kan siden rulles sidelengs uten overlapp. Kjent begrensning: reflow ved sterk zoom er ikke oppfylt.
- **Meldinger:** Alle på bokmål, ordrett som i meldingstabellen i EXPERIENCE.md, og de sier hva som er galt og hva brukeren kan gjøre. Tomtilstander forklarer hva som mangler.
- **README** må dekke: hva appen gjør og for hvem, minst ett skjermbilde, forutsetninger med versjoner, installasjon, oppstart, testbruker, testscenarioer, testkommandoer og nettlesertester. Begrensninger: omstart logger alle ut, økten utløper etter 30 minutter uten aktivitet, bare datamaskin. Mappetabellen skal stemme med koden og si at testparene i `tests/fixtures/` også er appdata. Lenker til PRD, arkitektur, UX, epics og prosessdokumentasjon. API-modus: miljøvariabler, at mock er standard, og status for ekte modell.
- **Ekte modell (vedtak 3.12):** Kuttlinjen er oppfylt, så gruppa kjører mot ekte modell (#38). README og testrapporten skal beskrive dette, ikke at betalte kall er sperret. Bare fiktive testdata, og nøkkelen ligger bare i Mirandas lokale `.env`.
- **Sluttsjekk:** Ingen nøkler, passord eller `.env` i siste commit eller historikk. `.gitignore` holder ute `.venv`, databasefiler, byggeartefakter og lokale filer. Ingen løse filer i rotmappen. Hver FR og story er ferdig med koblet PR eller utsatt med begrunnelse. PRD, arkitektur, UX og epics har riktig status og dato.
- **Testrapport:** `_bmad-output/implementation-artifacts/testrapport.md` har seksjoner for testkjøringer, runder mot ekte modell, manuelle kontroller, installasjonstest og kostnader. Manuell kontroll registrerer dato, ansvarlig, nettleser, skjermleser, funn og rettinger. Installasjonstesten registrerer dato, testansvarlig, OS, versjoner, commit, kommandoer, tidsbruk, avvik og resultat. Bare fiktive data.

## Technical Decisions

- Nettlesertester bruker Playwright som første kandidat og holdes adskilt fra `uv run pytest` (egen markør eller kommando), så en ren maskin uten nettlesere kan kjøre standardtestene.
- Nettlesertesten går mot lokal app i mock-modus med testpar 1, fra innlogging til kopiert tekst. Kopiering har en fallback (teksten markeres og brukeren bes trykke Ctrl+C), som testen må ta høyde for.
- Arbeidsdata ligger bare i serverens RAM. Redigeringer lagres fortløpende med revisjon og kvittering, og stegbytte venter på kvittering. Det er dette T-10-testen kontrollerer.
- Før PR: `uv run pytest`, `uv run ruff check .` og `uv run ruff format --check .`. PR-er som endrer `app/templates/` eller `app/static/`, kjører også `uv run --group nettleser pytest tests_nettleser`, så fokus og autolagring ikke brytes uten at noen merker det. Nye tester skal feile mot gammel kode.
- Review-regel (3.12): ett annet gruppemedlem (med sin KI) går gjennom og godkjenner PR-en før merge; det trengs ikke review fra begge. KI-gjennomgang i egen økt erstatter ikke dette. Gjennomgangen legges ut i PR-en. Feil i KI-generert kode dokumenteres i PR-teksten og i testrapporten.

## UX & Interaction Patterns

- Fokus flyttes til `h1` ved stegbytte og til første ugyldige felt ved feil. Felt får `aria-invalid` og `aria-describedby`. Feil bruker `role="alert"`, status `role="status"`. Symboler er skjult for skjermleser når ordet står ved siden av.
- Knekkpunkt 1200 px, minstebredde 1024 px, samme DOM-rekkefølge ved alle bredder.
- «Prøv igjen» finnes bare ved tidsavbrudd, midlertidig feil og ugyldig modellsvar.
- Story 5.3 tar også med tre JS-sjekker fra reviewen av #75: ekstern lenke, `<a>` uten `href`, og stegindikatoren under pågående lagring. Den sjekker også at stegbytte venter på lagring i steg 2 og 3.

## Cross-Story Dependencies

- Epic 5 forutsetter at kjerneflyten fra Epic 1–3 er på `main`, også story 3.4 og 3.5 (mål 3.–5.12).
- Intern frist 7.12: komplett app i mock på `main`, med 5.2, 5.3 og README del 2 (5.4) ferdige. Denne versjonen kan leveres hvis kjøringen mot ekte modell går galt.
- 5.5 gjøres 8.12 på versjonen fra 7.12. Avvik retter README, og de berørte stegene gjentas.
- 5.2 bygger på testoppsettet fra 5.1. 5.4 må beskrive kommandoen fra 5.2 og resultatet av #38.
- Kjøringen mot ekte modell (Epic 4, story 4.5, #38) skjer 8.–11.12. Resultat og kostnader føres i testrapporten før sluttsjekken.
- Stopp for ny funksjonalitet 11.12 kl. 18. Sluttsjekken (5.6) gjøres 12.–13.12. Innleveringsfristen er 15.12.2026, som i story 5.6. Gruppas mål er 14.12.
