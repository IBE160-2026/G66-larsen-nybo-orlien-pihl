# Epic 2 Context: Fra CV og annonse til gap-analyse i mock-modus

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren kan legge inn CV og annonse, rette teksten, se hvilke krav CV-en dokumenterer og hvilke som mangler dokumentasjon, og svare på dem. Alt skal virke i mock-modus med de fire fiktive testparene, uten API-nøkkel og uten utgående trafikk. Sensor kjører appen slik, og steg 1 ligger på den kritiske stien. Kravdokumentet (PRD) går foran epics og UX. Ved uenighet om utseende, oppførsel og tekster gjelder DESIGN.md og EXPERIENCE.md foran epics.

## Stories

- Story 2.1: Modellgrensesnitt og mock-adapter
- Story 2.2: Legge inn CV som tekst eller fil
- Story 2.3: Legge inn annonse og kontroll før analyse
- Story 2.4: Bekrefte stillingstittel og arbeidsgiver
- Story 2.5: Laste inn eksempel og egen tekst i mock
- Story 2.6: Kjøre analysen med sitatkontroll
- Story 2.7: Vise gap-analysen
- Story 2.8: Svare på krav som mangler dokumentasjon

## Requirements & Constraints

**CV**
- Kan limes inn eller lastes opp som TXT eller tekstbasert PDF. OCR og DOC/DOCX er utenfor omfang.
- Grenser: filer 2 000 000 byte, CV-tekst 10 000 tegn. Meldingen oppgir grensen.
- Annet format, korrupt, passordbeskyttet, uleselig, skannet eller for stor fil gir en melding med filnavnet, uten teknisk feildump. Tidligere gyldig CV-tekst beholdes.
- Innholdet avgjør om fila kan leses, ikke endelsen. Alt valideres på serveren.
- Innlest tekst vises redigerbar, og analysen bruker den rettede teksten. Etter PDF minnes brukeren på å sjekke rekkefølgen på kolonner og overskrifter. Uten tekst i CV-feltet kommer man ikke videre.

**Annonse og kontroll**
- Annonsen kan bare limes inn, med høyst 10 000 tegn og en hjelpetekst om å ta med stillingstittel, arbeidsgiver og krav.
- Tomme eller blanke felt og for lang tekst stopper analysen. Serveren avviser det samme uten JavaScript. Det brukeren har skrevet, beholdes, og teksten kuttes aldri.

**Stilling og arbeidsgiver**
- Begge er obligatoriske og må ikke være blanke. Funne verdier vises og kan rettes. Manglende eller tvetydige verdier etterspørres med forklaring. Appen gjetter aldri.
- De bekreftede verdiene brukes i overskriften på gap-analysen og i teksten.

**Mock**
- Mock er standard og merkes på alle sider. I mock fyller en knapp CV og annonse fra testpar 1. Den finnes ikke i API-modus.
- Egen tekst gir et fast, tydelig merket eksempel som sier at teksten ikke er analysert. Merkingen følger analyse, tekst og kildevisning.
- Alle fire testpar skal kunne brukes som scenarioer i testoppsettet, beskrevet i README. Mock tolker ikke vilkårlig tekst.

**Analyse og svar (2.6–2.8)**
- Hvert dokumentert krav har et ordrett sitat fra den analyserte CV-versjonen. Ett ugyldig sitat avviser hele analysen, også i mock.
- Manglende krav vises først. Ansettelsesvilkår står separat, uten status, svarfelt eller opptelling. Svar er valgfrie, høyst 1 000 tegn, og endrer aldri status.
- Ny analyse krever faktisk endret inndata. Navigasjon og sideoppdatering starter aldri modellkall.

**Tverrgående**
- Meldinger på bokmål sier hva som er galt og hva brukeren kan gjøre.
- Hele flyten virker med tastatur og ved 1024 og 1440 px. Bare datamaskin.
- Bare fiktive data. CV-tekst og svar logges aldri, heller ikke ved parsingsfeil, feilsvar eller i rammeverkets logging.
- Hver story har tester for meningsfull logikk. `uv run pytest` kjører uten nettleser. Nettleserkrav (fokus, sticky linje) kontrolleres i egen nettlesertest eller manuelt, og ingen test skal påstå mer enn den viser.
- PR-en navngir stories og issue. 2.2–2.5 hører til issue #31.

## Technical Decisions

- Lagdeling: ruter → brukstilfeller → adaptere. Innlesing, grenser, TXT/PDF-uttrekk og gjenkjenning av stillingsfelt hører til `app/documents.py`. Steg, revisjoner og brukstilfeller hører til `app/application.py`. Visningen får bare data som trengs på skjermen.
- Server-rendret Jinja2, egen CSS og vanlig JavaScript med bare lokale ressurser. Nye avhengigheter (pypdf) legges i `pyproject.toml` og låses.
- Arbeidsdata, også stillingsfeltene, finnes bare i RAM-økten. Serveren finner arbeidsområdet fra økten, aldri fra en klient-ID. CSRF kreves på tilstandsendrende forespørsler. Arbeidsdata får `Cache-Control: no-store` og holdes ute av URL-er og nettleserlagring.
- Gyldige brukerutløste endringer og stegnavigasjon teller som aktivitet. Sideoppdatering gjør det ikke.
- Opplasting bruker FastAPIs `UploadFile`:
  - Samlet forespørsel begrenses under mottak (med plass til multipart-overhead), også uten pålitelig `Content-Length`. Filens egen grense sjekkes før uttrekk.
  - TXT dekodes som UTF-8 med valgfri BOM, og PDF leses med pypdf. Kryptert fil og tomt uttrekk avvises.
  - Opplastings- og parserfiler slettes i en garantert oppryddingssti, også ved parserfeil, avbrutt mottak og feil før ruten kjører, og også når mottaket har spolet til disk. Dette skal verifiseres med test.
  - PDF-parseren trenger verifiserte grenser for minne og tid. Verdiene er ikke fastsatt.
  - Bare godkjent CV-tekst går videre til økten.
- Stillingsfelt gjenkjennes lokalt uten modellkall, bare når funnet er entydig. Endres annonsen før analyse, leses de på nytt.
- Redigeringer synkroniseres til økten med revisjon og kvittering. Eldre sekvenser avvises, og stegbytte venter på kvittering.
- Etter analyse krever alle veier til endring av CV eller annonse at «Endre CV eller annonse» er bekreftet.
- Mock velger testpar bare når både CV og annonse samsvarer, ellers testpar 1 som merket eksempel med eksempelets stillingsfelt og sitatkontroll mot eksempel-CV-en. Scenario-ID og versjon følger resultatet. Adapteren får bekreftede stillingsfelt som inndata, og serveren setter `stilling` på analysen.
- Testdata: testparene ligger i `tests/fixtures/job-applications/` (også appdata, stillingsfasit i `fasit.json`). PDF-varianter og scenarioer for vilkår, annonse uten krav og manglende eller tvetydige stillingsfelt ligger i `tests/testgrunnlag/`. Planleggingsdokumentene omtaler dem fortsatt som manglende.

## UX & Interaction Patterns

- Alle meldinger brukes ordrett fra tabellen «Meldinger» i EXPERIENCE.md. Faste sidetekster står i «Faste tekster på sidene». Bruk bare tokens fra DESIGN.md og komponentnavnene derfra. Hver story lager CSS for egne komponenter, uten nye farger, skrifter eller knappestiler.
- Steg 1 har egen `h1` og `<title>`, CV- og annonsekort side om side, sidekolonne («Før du analyserer» med huskeliste, og «Godt å vite» som nøytral `melding-info`) og sticky handlingslinje. Sekundærknappen laster eksempelet (bare mock), og primærknappen er «Analyser kravene →».
- Veksleren «Lim inn tekst» / «Last opp fil» gjelder CV-en. Den er en radiogruppe, går tilbake til tekstfeltet etter vellykket opplasting og sletter aldri tekst.
- Primærknappen er aktiv også ved tomme felt, og deaktivert bare mens et kall pågår. Enter i flerlinjefelt sender aldri.
- Filfeil vises i CV-kortet, feltfeil under feltet med `aria-invalid` og `aria-describedby`. Fokus går til første ugyldige felt, eller til selve meldingen når feilen ikke har et felt. Feil har `role="alert"`, status `role="status"`.
- Stillingsflyt: første trykk validerer CV og annonse og viser «Stilling og arbeidsgiver» under annonsen uten modellkall. Delen vises alltid. Fokus går til første tomme felt, ellers tittelfeltet. Neste trykk krever begge og starter analysen.
- Huskelisten hakes bare av automatisk («CV lagt inn», «Annonse lagt inn») og er ikke klikkbar. Skjermlesertekst for et åpent punkt som ikke er et krav, er ikke vedtatt. Gruppa må velge den og oppdatere EXPERIENCE.md før listen tas i bruk.
- Handlingslinjen skal aldri dekke fokusert innhold. `scroll-padding-bottom` holder ikke for flerlinjefelt, så CV- og annonsefeltet trenger en JavaScript-løsning i issue #31.
- Etter analyse er feltene i steg 1 skrivebeskyttet, ikke deaktivert, med «Endre CV eller annonse» og «Til gap-analysen →».

## Cross-Story Dependencies

- Epic 1 gir sideramme og tokens (1.2), innlogging og CSRF (1.4), arbeidsområde og utløp (1.6–1.7), lagring av redigeringer (1.8), og duplikatsperre og vern mot sene svar (1.9). Sjekk hva som er bygget før en story forutsetter det. Den styrte modelloppgaven i `tests/` gjenbrukes.
- 2.2 → 2.3 → 2.4 deler skjema og validering i steg 1. 2.5 bygger på dette og på mock-adapteren (2.1).
- 2.6 bruker bekreftet CV, annonse og stillingsfelt fra 2.2–2.4. 2.7 viser analysen og låser steg 1, og 2.8 bygger på 2.7 og 1.8.
- Merkingen av eget eksempel (2.5) vises i steg 2 (2.7). Videreføringen til steg 3 og kildelisten kan først fullføres i Epic 3.
- Dialogen for «Endre CV eller annonse» bygges i Epic 3 (story 3.5).
