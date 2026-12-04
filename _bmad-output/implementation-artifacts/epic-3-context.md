# Epic 3 Context: Ærlig søknadstekst

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren velger helt søknadsutkast eller forslag til formuleringer, får en tekst som bare bygger på CV, annonse og egne svar, ser hva den bygger på, redigerer og kopierer den, og kan gå tilbake for å endre. Dette er slutten på kjerneflyten sensor prøver i mock-modus.

## Stories

- Story 3.1: Velge teksttype og lage tekst
- Story 3.2: «Teksten bygger på» og veiledning
- Story 3.3: Redigere og kopiere teksten
- Story 3.4: Endre svar eller teksttype
- Story 3.5: Endre CV eller annonse etter analysen

## Requirements & Constraints

- Teksttype er «Helt søknadsutkast» (forhåndsvalgt) eller «Forslag til formuleringer» (ett punkt per linje med «- »). Begge har samme faktagrunnlag. Brevet er på bokmål med riktig tittel, arbeidsgiver, minst ett CV-eksempel og signatur.
- Generert tekst bygger bare på CV, annonse og svar. Ubesvarte krav nevnes ikke, og negasjoner, forbehold og nivå bevares. Reglene gjelder ikke brukerens egne redigeringer.
- «Teksten bygger på» hevder aldri at et svar er brukt eller bekreftet. Veiledning står utenfor teksten og kopieres ikke.
- Teksten kan redigeres og kopieres med «Kopier tekst». Tillater ikke nettleseren kopiering, markeres teksten, og brukeren bes trykke Ctrl+C. Brukeren får vite at teksten slettes ved utlogging. Ingen nedlasting eller fileksport.
- Egenredigert tekst beholdes ved navigasjon og sideoppdatering. Den erstattes bare etter bekreftelse og en vellykket ny generering.
- Navigasjon, omlasting og skriving starter aldri modellkall. Uendret inndata gir ikke nytt kall. Ingen automatiske nye forsøk.
- Arbeidsdata ligger bare i serverens RAM og slettes ved utlogging eller 30 minutter uten aktivitet. Sene kall gjenoppretter aldri noe. Bare eieren har tilgang.
- Meldinger er på bokmål og sier hva som er galt og hva brukeren kan gjøre. Flyten virker med tastatur og ved 1024 og 1440 px.

## Technical Decisions

**Lag og modell**
- Ruter → brukstilfeller → adaptere. Modellen nås bare gjennom `app/models/contracts.py` og leverer bare `resultattype` og `tekst`. Serveren validerer likt i mock og API og bygger selv kildegrunnlag og veiledning. Fast eksempel i mock merkes og kontrolleres mot eksempelgrunnlaget.

**Lagring av redigeringer (AD-4, obligatorisk i v1)**
- Redigeringer synkroniseres fortløpende til øktens RAM med revisjon og kvittering. Serveren avviser eldre sekvenser, så en sen eller utdatert skriving aldri overskriver en nyere.
- Stegbytte og generering som avhenger av siste redigering, bruker siste versjon. Stegbytte venter på kvittering.
- Sideoppdatering skal vise siste redigering, også umiddelbart og før lagringen er kvittert. Klienten samordner den pågående lagringen med første innlasting, og serveren viser siste kvitterte revisjon.
- Ved generering må også den godkjente revisjonen av eventuell egenredigert tekst stemme ved publisering. Generering er dessuten bundet til dokument, analyse, svar og teksttype. Publisering er atomisk og krever aktiv økt og gjeldende operasjon.
- Utlogging, utløp, tidsavbrudd og bekreftet endring gjør gamle operasjoner ugyldige. Klienten forkaster også svar for en tidligere visningsrevisjon. Øktlåsen holdes bare rundt sjekk og endring, aldri under nettverksventing.
- Oppdaging av foreldede faner og samordning mellom flere faner er valgfritt. Valgt løsning (også eventuell keepalive-skriving) må bestå T-10 med forsinket lagring.
- Svarlagringen i steg 2 er etablert forbilde i koden (visning og sekvens, CSRF, venting ved omlasting). Uinnsendt tekst i steg 1 er et eget, utsatt punkt.

**Aktivitet og sikkerhet**
- Gyldige brukerutløste endringer og navigasjon via stegkontrollene forlenger økten (`registrer_aktivitet`). Sideoppdatering, bakgrunnsstatus, duplikater og ferdige modellsvar gjør det aldri. Fristen bruker monoton tid og sjekkes ved tilgang og før hver skriving.
- Kjent utsatt hull: lenker og stegindikator teller ikke som aktivitet og flytter ikke fokus til `h1`. Tas med story 1.7 og tilgjengelighetskontrollen (#37).
- Tilstandsendrende forespørsler krever CSRF-token. Arbeidsområdet utledes av økten. Arbeidsdata har `Cache-Control: no-store` og holdes ute av nettleserlagring, URL-er og logger. Utlogging og avklart utløp tømmer visningen.
- Planene angir ingen lengdegrense for egenredigert tekst og ingen egen melding for det.

**Test**
- T-10: forsink lagringen, oppdater rett etter siste redigering i én fane, og kontroller at siste tekst vises, at det kommer null nye modellkall og at fristen ikke forlenges. Utlogging og utløp testes også med sene modellsvar. Den bruker simulert klokke og styrt modelloppgave, uten `sleep`.
- `uv run pytest` tester server og HTML uten nettleser og skal virke uten installerte nettlesere. Omlasting under lagring, kopiering (også avvist) og fokus testes i nettlesertesten (story 5.2) eller manuelt (5.3). Ingen test skal påstå mer enn den viser.
- T-1 omfatter redigering og kopiering med begge teksttyper, også Ctrl+C-veien. T-3 kontrollerer at veiledning ikke kopieres.

## UX & Interaction Patterns

Meldinger og faste tekster brukes ordrett, og bare tokener og komponenter fra DESIGN.md/EXPERIENCE.md brukes.

**Steg 3**
- Overskrift «Nå gjør du teksten *til din.*» med «Steg 3 av 3». Ingress (inn med story 3.3): «Les gjennom, juster og kopier når du er fornøyd. Du kjenner erfaringen din best.»
- Sidekolonne «Før du sender» og «Teksten bygger på», uten kontroller. Handlingslinje: «← Endre svar eller tekstvalg» (sekundær) og «Kopier tekst» (eneste primærknapp).
- `brev-ark`: ett redigerbart felt med ren tekst og synlig etikett «Søknadsbrev» eller «Forslag til formuleringer». Kortflate, serif, rolig linjeavstand. Feltet kutter aldri tekst stille.
- Under teksten: «Teksten tas vare på mens du er innlogget, og slettes når du logger ut.»
- Redigert tekst merkes internt som egenredigert.

**Lagringsstatus**
- Liten dempet tekst under feltet: «Lagrer …», så «Lagret i økten». (Arkitekturen kaller synlig status valgfri, men UX og story 1.8 krever den.)
- Ved feil: «Endringen er ikke lagret ennå. Vent litt før du går videre eller laster siden på nytt.» Bare feil leses opp (`role="alert"`). Uten serverkontakt blir teksten stående i feltet.

**Kopiering**
- Bare innholdet i arket kopieres. Suksess: «Kopiert. Lim inn teksten der du skriver søknaden.» i `melding-bekreftelse` (lyseblå flate, blå hake) med `role="status"`. Den vises ved teksten (komponentregelen sier ved knappen som utløste den) og står til neste endring eller sidebytte.
- Avvist: teksten markeres, og «Nettleseren tillot ikke kopiering. Teksten er markert – trykk Ctrl+C.» vises.

**«Før du sender» (huskeliste, ikke klikkbar)**
- «Les gjennom teksten» og «Sjekk at alt stemmer med deg» er råd uten sirkler.
- «Kopier teksten» hakes av etter kopiering og åpnes igjen hvis teksten endres. Åpent punkt har tom stiplet sirkel og skjermlesertekst «Gjenstår», gjort har «Gjort».

**Fokus, tastatur og navigasjon**
- Fokus til `h1` ved stegbytte, alltid synlig fokusring, og handlingslinjen dekker aldri fokusert innhold, heller ikke brevfeltet.
- Tab følger leserekkefølgen: toppfelt, stegindikator, innhold, handlingslinje. Enter i flerlinjefelt gir bare linjeskift. Ingen egne hurtigtaster.
- Ved stegbytte med ventende lagring skjer byttet etter kvitteringen.
- Er svar eller teksttype endret etter generering: «Teksten ble laget før du endret svar eller tekstvalg. Gå til steg 2 og trykk «Lag tekst» for å oppdatere den.»
- «Lag tekst» over egenredigert tekst åpner dialogen «Erstatt teksten» («Du har redigert teksten. Lager du ny, erstattes endringene dine.», «Behold teksten» / «Lag ny tekst»). Fokus går til det trygge valget, Escape velger det, fokus går tilbake til knappen, og resten av siden er utilgjengelig. Mislykkes genereringen, beholdes gammel tekst.

## Cross-Story Dependencies

- Epic 3 bygger på økt, operasjonstjeneste, godkjent gap-analyse og lagrede svar fra Epic 1 og 2.
- Story 3.3 bygger på siden fra 3.1 og 3.2 og tar med lagringen av teksten etter story 1.8 (redigerbart felt, revisjon, kvittering, omlasting).
- Story 3.4 trenger redigeringen og egenredigert-merket fra 3.3. Varselet om eldre tekst og «Erstatt teksten» hører til 3.4. Story 3.5 eies av Helle (#34) etter arbeidsfordelingen 3.12 og gjenbruker dialogmakroen fra 3.4.
- Utsatt til story 4.1: «Vennlig hilsen [ditt navn]» for CV uten navn, og kontroll av tekstinnhold fra ekte modell. Epic 4 bruker samme grensesnitt og validering.
- Nettleserkontrollene samles i story 5.2 og 5.3.
