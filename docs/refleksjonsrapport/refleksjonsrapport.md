# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Status:** Arbeidsutkast per 15.11.2026 – ikke godkjent av gruppa  
**Innleveringsdato:** [FYLL INN SENERE]

> **Om dette utkastet:** Rapporten følger den utdelte malen. Dokumenterte hendelser er hentet fra prosjektets GitHub-historikk og sesjonslogger samt arbeidsprosessen som er gjennomgått. Vurderingene er foreløpige refleksjoner, ikke formuleringer som Helle eller Elisabeth har godkjent. `[FYLL INN SENERE]` markerer opplysninger som må bekreftes eller skrives etter videre utvikling. Planlagte tester må ikke beskrives som gjennomførte.

## 1. Gruppeinformasjon

**Gruppemedlemmer:**

- Miranda Eriksen Larsen – [student-ID/e-post]
- Helle Hoggen Nybø – [student-ID/e-post]
- Elisabeth Kirkeland Orlien – [student-ID/e-post]

**Dato:** [Dato ved ferdigstilling]

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Supersøker er en KI-assistent som skal hjelpe studenter og unge jobbsøkere med å utarbeide søknadstekster til konkrete stillingsannonser. Brukeren legger inn sin CV og stillingsannonsen. Appen sammenligner annonsens kompetansekrav med opplysningene i CV-en, viser hva som er dokumentert og hva som mangler dokumentasjon, og gir brukeren mulighet til å supplere med egne opplysninger før den lager tekst.

Brukeren skal kunne velge mellom et sammenhengende søknadsutkast og forslag til formuleringer. Et sentralt prinsipp er at KI-en ikke skal finne på kompetanse, utdanning eller erfaring, og at relevante CV-sitater skal gjøre vurderingene etterprøvbare. Manglende dokumentasjon skal ikke automatisk omtales som manglende kompetanse. Et annet viktig valg er å skille mellom en gratis, deterministisk mock-modus for demonstrasjon og faktisk bruk av en språkmodell.

Prosjektet er avgrenset som et studentprosjekt med en førsteversjon (V1). Funksjoner som CV-forbedring, en tredje gap-status og avanserte eksport- og profilfunksjoner er utsatt. Avgrensningen ble viktig etter tilbakemelding fra faglærer om at omfattende spesialtilfeller kunne stjele utviklingstid fra kjerneflyten.

**Status ved dette utkastet:** Product Brief og PRD er utarbeidet, revidert og godkjent. Gruppevalg av felles UI/UX-konsept, arkitektur og implementering må dokumenteres når dette arbeidet er fullført. Tre visuelle konsepter og et supplerende testgrunnlag er levert som separate forslag fra Miranda. Disse skal ikke omtales som ferdig gruppeintegrerte løsninger før de er gjennomgått og eventuelt merget.

### 2.2 Arbeidsmetodikk

Vi har samarbeidet gjennom Teams, Git og GitHub, med separate branches, Pull Requests og felles vurdering før endringer legges i `main`. BMAD har vært brukt som rammeverk for å strukturere krav, beslutninger og videre planlegging. KI-assistenter har vært brukt til analyse, utkast, utvikling av prototyper, tekniske kontroller og forslag til forbedringer. Gruppa har beholdt ansvaret for de endelige beslutningene.

Arbeidsfordelingen har delvis fulgt selvstendige leveranser. Helle laget det første PRD-utkastet. Miranda kvalitetssikret og konkretiserte dette, særlig med tanke på testbarhet, KI-ærlighet og håndtering av feil, og foreslo løsninger på ni åpne spørsmål. Elisabeth laget en tidlig klikkbar UX-prototype og bidro med fiktive testpar og samordning av PRD-arbeidet. Etter en ny gjennomgang fra faglærer ble PRD-en ytterligere forenklet, med tydeligere prioritering og mer realistiske rammer.

I den videre designfasen laget Miranda tre ulike visuelle konsepter: Stegvis veiviser, Premium/Editorial og Moderne/Bold. Hun laget også supplerende testdata for krav om politiattest, annonser uten tydelige krav og tekstbaserte PDF-varianter av fiktive CV-er. Begge bidragene ble publisert i egne Pull Requests for gjennomgang.

[UTKAST – Elisabeth, til gjennomgang i gruppa] Helle og Elisabeth laget også tre visuelle konsepter hver (PR #15 og #18). På møtet 23.11 valgte gruppa ett konsept fra hver og satte dem sammen til ett designforslag (PR #19). Helle skrev UX-spesifikasjonen, DESIGN.md og EXPERIENCE.md, ut fra det (PR #49). Samme dag fordelte vi resten av arbeidet i GitHub-issues #21–#42 med frist 7. desember (PR #43). Miranda tok arkitekturen og teststrategien (PR #46), modellkontrakten og mock-adapteren (PR #47 og #48), gap-analysen i steg 2 (PR #51) og API-modus (#36). Helle tok felles HTML-mal og CSS (PR #52), steg 1 med CV og annonse (PR #66) og steg 3 (PR #74 og #77). Elisabeth tok prosjektskjelettet (PR #44), epics og stories (PR #45), konto og innlogging (PR #53) og økten (PR #62–#64). Testing av hele kjerneflyten, refleksjonsrapporten og sluttsjekken mot sensorveiledningen er felles. Vi gikk gjennom hverandres PR-er, og flere av gjennomgangene førte til egne rettelses-PR-er (for eksempel PR #58 og #67–#71).

Vi lærte at separate branches ikke alene hindrer konflikter. Da Helles og Mirandas PRD-versjoner inneholdt de samme filbanene, oppsto risiko for *add/add*-konflikter. I stedet for å overskrive en av versjonene valgte gruppa en kontrollert sammenslåing som beholdt begge bidrag og Git-historikken. Det ga en konkret forståelse av hvordan samarbeid, teknisk versjonskontroll og kommunikasjon henger sammen.

### 2.3 Teknologi og verktøy

| Verktøy/teknologi | Bruk dokumentert så langt |
|---|---|
| Git og GitHub | Branches, commits, Pull Requests, endringshistorikk og samarbeid |
| Visual Studio Code | Lokal utvikling og håndtering av prosjektfiler |
| Teams | Gruppas kommunikasjon og avklaringer |
| ChatGPT og Codex | Trinnvis Git-veiledning, oppgaveavgrensning, prototyper og kontroll |
| Claude Code | KI-assistert dokumentproduksjon, UX-arbeid og revisjoner i gruppa |
| BMAD | Arbeidsflyt for krav, beslutninger, design og kvalitetssikring |
| HTML, CSS, JavaScript | Visuelle konsepter og klikkbar prototype |
| Python, ReportLab og pypdf | Kontrollskript og tekstbaserte PDF-testfiler |

**Endelig teknologistakk for appen** [UTKAST – Elisabeth, til gjennomgang i gruppa]**:** Gruppa valgte stakken i issue #21 og PR #17, og arkitekturen beskriver den (PR #46). Appen er én Python 3.12-app med FastAPI og Uvicorn. Jinja2 lager HTML-sidene, med vanlig CSS og litt JavaScript. Bare kontoene lagres permanent, i SQLite, med passord hashet med Argon2id (pwdlib). Alt annet arbeid ligger i serverens minne og slettes ved utlogging, etter 30 minutter uten aktivitet eller ved omstart. PDF-er leses med pypdf. Avhengighetene styres med uv og en låsefil, testene kjøres med pytest, og Ruff brukes til lint og formatering. Språkmodellen er OpenAIs gpt-5-mini, men appen starter i mock-modus med faste svar for de fire testparene. Da kan sensor prøve hele flyten uten nøkkel og uten kostnad. Vi valgte uv fordi `python` ikke lå på PATH på Elisabeths maskin, og uv henter riktig Python-versjon selv (PR #44). Faglærers teknologidokument var et utgangspunkt, ikke et automatisk gruppevedtak.

### 2.4 Utviklingsfaser

**Fase 1 – Planlegging og krav.** Først ble Product Brief utarbeidet og justert etter faglærers tilbakemeldinger. PRD-en ble deretter utviklet med brukerreise, funksjonskrav FR-1–FR-30, ikke-funksjonelle krav, suksessmål og testopplegg. Miranda videreførte Helles utkast, konkretiserte krav og laget en endringsoversikt. Ni åpne spørsmål ble formulert som forslag, ikke feilaktig presentert som gruppevedtak. Etter faktisk godkjenning ble de innarbeidet i PRD-en.

**Fase 2 – Kvalitetssikring og revisjon.** Faglærer ga formativ tilbakemelding: Dokumentet var gjennomarbeidet, men kunne bli for detaljert og ressurskrevende. Gruppa forenklet blant annet regelen for endret CV/annonse, presiserte grenser, reserveregel for ekte KI-tester og skilte tydeligere mellom obligatoriske og ønskelige enkeltpunkter. Dette demonstrerte forskjellen mellom å skrive mange krav og å ha en gjennomførbar prosjektplan.

**Fase 3 – UI/UX-konsepter.** Først laget Miranda en klikkbar prototype med omfattende simulert brukerflyt. Etter å ha gjennomgått undervisningen om konseptvalg innså hun at oppgaven på det stadiet først og fremst gjaldt visuell utforskning. Hun endret derfor instruksjonen til Codex og laget to ytterligere, hovedsakelig statiske uttrykk, med samme eksempelinnhold som første konsept. Sammenligningssiden gjorde det mulig å studere de tre variantene side ved side. Premium/Editorial ble Mirandas foreløpige favoritt. Helle og Elisabeth laget også tre konsepter hver (PR #15 og #18). Gruppa valgte samlet retning 23.11 (PR #19), og Helle skrev DESIGN.md og EXPERIENCE.md ut fra den (PR #49).

**Fase 4 – Testforberedelser.** Miranda laget en separat leveranse med fire tekstbaserte PDF-er, to T-8-scenarioer, T-9 med seks varianter, fasiter, kildehasher, sporbarhetsmatrise og kontrollskript. Kontrollene bekreftet blant annet gyldig JSON, ordrette CV-sitater og riktig uttrekk av norsk PDF-tekst. Dette er validering av *testmateriale*; appens egen PDF-leser, modellkvalitet, installasjon og ende-til-ende-flyt er ikke verifisert av disse kontrollene.

**Fase 5 – Arkitektur og implementering.** [UTKAST – Elisabeth, til gjennomgang i gruppa] Miranda ferdigstilte arkitekturen og teststrategien med BMAD (PR #46), og gruppa avtalte modellkontrakten for analyse og tekst med JSON-eksempler (PR #47). Elisabeth laget prosjektskjelettet før arkitekturen var ferdig (PR #44), og arkitekturen bygde videre på mappestrukturen derfra. Kravene ble så brutt ned i 5 epics og 33 stories med akseptansekriterier (PR #45), og hver story ble koblet til et GitHub-issue. Fra 25.11 bygde vi appen i små PR-er per story: konto og innlogging, økten med utløp og CSRF-vern, steg 1 med innlesing av PDF og TXT, gap-analysen i steg 2 og teksten i steg 3. Per 2.12.2026 hadde appen rundt 680 automatiske tester. Én av dem går gjennom hele kjerneflyten for alle fire testpar, tre måter å legge inn CV-en på og begge teksttypene (story 5.1). [OPPDATER VED INNLEVERING: antall tester, status for API-modus, kjøring mot ekte modell og installasjonstest.]

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1 – Git-konflikter i PRD-arbeidet.** Helle og Miranda arbeidet på forskjellige branches med dokumenter som hadde samme stier. Dette gjorde automatisk sammenslåing vanskelig, og Miranda var særlig opptatt av å ikke overskrive de andres arbeid. Vi sammenlignet endringer og historikk og lot en samlet PRD-branch kombinere bidragene kontrollert. KI-verktøy hjalp med kommandoer og analyse, men menneskene måtte forstå og godkjenne resultatet. Lærdommen var at en Pull Request er et forslag, ikke det samme som å endre `main`.

**Utfordring 2 – Manglende BMAD-konfigurasjon.** `bmad-build` stoppet med `HALT: missing config value communication_language`. Codex undersøkte oppsettet, og vi la inn `communication_language = "Norwegian Bokmål"` i `_bmad/custom/config.toml`. Da testarbeidet startet på en branch uten rettelsen, kom feilen tilbake. Vi brukte `git cherry-pick` for å hente inn den allerede testede rettelsen i stedet for å improvisere en ny. Deretter ble BMAD-renderingen verifisert med exitkode 0. Dette viste betydningen av å forstå hvilke commits en branch faktisk inneholder.

**Utfordring 3 – Feil i KI-generert prototypekode.** Under utvikling av visuelle konsepter oppdaget kontrollarbeidet at en CSS-selektor også kunne skjule selve siden ved navigasjon. Selektoren ble avgrenset til aktuelle seksjoner, og kontrollverktøyet ble utvidet for å oppdage blanke skjermbilder. Etter retting rapporterte Codex 93 beståtte nettleserkontroller. Det viser hvorfor faktisk testing er viktig selv når KI rapporterer at en løsning er ferdig.

**Utfordring 4 – Tester som ikke tester det de skal.** [UTKAST – Elisabeth, til gjennomgang i gruppa] Da prosjektskjelettet var laget (PR #44), sjekket vi testene med mutasjonstesting: vi endret koden med vilje og så om testene oppdaget det. De første åtte testene besto alle tre endringene, fordi oppstarten, lesingen av `.env` og `.env.example` ikke var testet. Vi la til tre tester. Vi brukte samme kontroll i øktarbeidet (PR #62–#64). Der var to av de første testene for CSRF-vernet for svake, og de ble strammet inn etter mutasjonskontrollen. Lærdommen var at grønne tester ikke viser at koden er riktig, bare at testene ikke fant noe.

**Utfordring 5 – Feil som bare viser seg når endringer møtes.** [UTKAST – Elisabeth, til gjennomgang i gruppa] Steg 2 venter på at autolagringen av svarene er ferdig før brukeren bytter steg. Skriptet kjente igjen stegindikatorens lenker på den nøyaktige adressen. Da PR #75 la `?via=steg` på lenkene, sluttet ventingen å virke, men ingen tester feilet, fordi JavaScript ikke testes automatisk. Feilen ble funnet da vi gikk gjennom PR #77, som brukte samme mønster i steg 3, og den ble rettet ved å sammenligne bare stien. Det viste oss at kode som er gjennomgått hver for seg, også må sjekkes sammen, og at det som mangler automatiske tester, må med i den manuelle testplanen (story 5.3).

### 3.2 Samarbeidsutfordringer

Parallelt KI-assistert arbeid gjør det mulig å produsere mye raskt, men gjør også kommunikasjon og versjonsstyring viktigere. Vi måtte avklare hvem som eide hvilke utkast, hva som var godkjente beslutninger, og når andre kunne merge. Vi brukte separate branches, PR-beskrivelser, Teams-godkjenninger og sesjonslogger for å gjøre prosessen synlig. Samtidig opplevde vi at uregistrerte lokale filer og endringer på forskjellige branches gjorde Git vanskelig å orientere seg i. [FYLL INN SENERE: Gruppas samlede vurdering av koordinering og eventuelle forbedringer i arbeidsfordeling.]

### 3.3 KI-spesifikke utfordringer

KI foreslo tidvis mer omfattende løsninger enn vi trengte. Første UX-konsept ble en nesten full brukerflytsimulering, selv om oppgaven i forelesningen var å utforske visuelle konsepter. Ved å endre instruksjonene fikk vi et mer relevant sammenligningsgrunnlag. På samme måte viste PRD-gjennomgangen at mange presise krav også kan gjøre prosjektet mindre realistisk å bygge. Dette er eksempler på at riktig teknisk svar ikke nødvendigvis er riktig *prosjektvalg*.

[UTKAST – Elisabeth, til gjennomgang i gruppa] I implementeringen så vi at KI kunne ta feil på begge sider av en test. I kryssgjennomgangen av kontoarbeidet (PR #53) fant en uavhengig KI-gjennomgang at oppstart i API-modus kunne slette en ordinær konto med samme e-postadresse som testbrukeren. Miranda skrev først tre tester som feilet mot den opprinnelige koden, og rettet den deretter (PR #58). Det motsatte skjedde da vi skrev testen for hele kjerneflyten (story 5.1). KI-utkastet forventet at en ny analyse etter at teksten var laget, skulle gå rett videre. Appen avviste den, fordi grunnlaget er låst når det finnes svar eller tekst (FR-21). Der var det testen som tok feil, ikke appen. I begge tilfellene var det kravene i PRD-en som avgjorde hva som var riktig, ikke hva KI-en eller koden sa.

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet.** KI hjalp oss med å formulere testbare krav, lage alternative utforminger, produsere fiktive testfiler og kontrollere formelle detaljer. Oppgaver som manuell bygging av flere PDF-varianter eller gjentatte layoututkast kunne utføres raskere og mer systematisk.

**Læring og forståelse.** ChatGPT fungerte som en veileder i Git ved at kommandoene ble forklart én om gangen. Miranda lærte gradvis forskjellen på `fetch`, `merge`, `cherry-pick`, `push` og Pull Requests. Oppgaven ble ikke bare gjennomført; det ble også lettere å forstå hvorfor feil oppsto og hvordan man kunne redusere risikoen for å påvirke andre.

**Kvalitet på kode og dokumentasjon.** KI bidro med strukturerte krav, testkoblinger og automatiske kontroller. Når en test fant en feil, kunne KI foreslå en rettelse og kjøre kontrollene på nytt. Samtidig er verktøyets egen oppsummering ikke nok som bevis: Vi må kunne vise til de faktiske kontrollene og deres avgrensninger.

### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet.** KI kan produsere overbevisende, men feil eller overdimensjonerte forslag. CSS-feilen i prototypen er et konkret eksempel på en teknisk feil. Et annet er den opprinnelige omfattende håndteringen av spesialtilfeller i PRD-en, der faglærer anbefalte prioritering og forenkling.

**Avhengighet og forståelse.** Når KI lager lange dokumenter og mange filer, kan det være fristende å godkjenne uten å kontrollere. Miranda forsøkte derfor å beholde konkrete kontrollpunkter, spesielt før Git-operasjoner og endringer som kunne berøre gruppa. Denne arbeidsmåten er tryggere, men koster tid og krever at vi er aktive i prosessen.

**Kreativitet og problemløsning.** KI gjorde det enkelt å utforske tre ulike visuelle retninger, men den kan også trekke mot vanlige designmønstre. Den menneskelige delen av oppgaven var å velge hva som faktisk passet Supersøkers målgruppe, sammenligne alternativene og endre bestillingen når den første løsningen ble for omfattende.

### 4.3 Sammenligning: Med og uten KI

Uten KI ville planlegging, prototyper og testdata sannsynligvis krevd mer manuelt arbeid. Det kunne gitt mer direkte erfaring med hvert tekniske valg, men også redusert hvor mange alternativer vi hadde tid til å undersøke. Med KI kunne vi produsere mer materiale, men måtte bruke tid på kvalitetssikring, avgrensning, forståelse og dokumentasjon. Verdien lå derfor ikke bare i raskere produksjon, men i at vi fikk flere forslag å vurdere kritisk.

### 4.4 Samlet vurdering

Foreløpig vurderer vi KI som et nyttig verktøy, forutsatt at vi ikke overlater produktansvaret til modellen. Målet må være å styre KI mot et bestemt problem, undersøke resultatet og kunne forklare hvorfor en løsning er valgt eller forkastet. [FYLL INN SENERE: Vurdering av den faktiske ferdige applikasjonen og hva KI betydde for sluttresultatet.]

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Det er gruppa som har ansvar for innlevert kode og dokumentasjon, uansett hvor stor andel KI har produsert. Vi må kunne forklare viktige funksjoner, forstå mulige feil og vise at vi har vurdert forslagene kritisk. Gjenbruk av tredjepartsbiblioteker og kode krever dessuten oppmerksomhet om lisenser og opphavsrett. [FYLL INN SENERE: Konkret kontroll av eksterne avhengigheter i den ferdige appen.]

### 5.2 Transparens

Vi har brukt Git-historikk, PR-beskrivelser, BMAD-dokumenter og sesjonslogger til å synliggjøre hvordan løsningen utviklet seg. En verdi med dette er at sensor kan se forskjellen mellom opprinnelige KI-forslag, menneskelige beslutninger og rettelser. Vi bør likevel være bevisste på at en loggoppsummering ikke nødvendigvis inneholder den fullstendige KI-instruksjonen. Presise prompts og utvalgte dialogutdrag bør derfor bevares som etterprøvbar dokumentasjon.

### 5.3 Påvirkning på læring og kompetanse

KI senker terskelen for å prøve utviklingsoppgaver, men gir ikke automatisk forståelse. Vi risikerer å lære mindre dersom vi bare aksepterer resultatene. Trinnvis veiledning, kildekontroll og diskusjon av alternative løsninger gjorde det enklere å utvikle egen kompetanse. Samtidig må vi etter hvert kunne bruke verktøyene mer selvstendig og forklare tekniske valg uten å støtte oss fullt og helt på KI.

### 5.4 Arbeidsmarkedet

KI kan redusere tidsbruken på rutinepreget koding og dokumentasjon. Det kan gjøre kompetanse i kravforståelse, kvalitetssikring, sikkerhet, arkitektur og kritisk vurdering mer verdifull. Programmeringskunnskap vil fortsatt være viktig for å finne feil og vurdere om løsninger er robuste. [FYLL INN SENERE: Gruppemedlemmenes egne vurderinger av framtidig arbeidsliv.]

### 5.5 Datasikkerhet og personvern

Supersøker håndterer potensielt sensitive opplysninger i CV-er. Derfor har vi valgt å bruke fiktive personer, stillingsannonser og CV-er i prosjektdataene. PRD-en krever midlertidig behandling av dokumentopplysninger, kontroll av brukertilgang og tydelig varsel før opplysninger sendes til ekstern modell. API-nøkler skal ikke lagres i versjonskontroll. Dette er planlagte krav, ikke bevis på at sikkerheten allerede er implementert og testet. [FYLL INN SENERE: Faktiske tester av tilgangskontroll, dataflyt og sletting.]

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

KI-generert kode må vurderes med tanke på lesbarhet og vedlikehold. Vi har forsøkt å holde selvstendige leveranser adskilt, for eksempel UX-konsepter i Mirandas mappe og nye testdata under `tests/testgrunnlag/`. Det reduserer risikoen for at eksperimenter påvirker felles filer. Oppdagelsen og rettingen av CSS-feilen viste også at små tekniske detaljer kan få store konsekvenser for brukeropplevelsen. [FYLL INN SENERE: Eksempler fra appens faktiske arkitektur og kodevedlikehold.]

### 6.2 Standarder og beste praksis

Viktige erfaringer har vært bruk av branches og Pull Requests, sporbarhet mellom krav og test, tydelig skille mellom testdata og testresultater, bevaring av fiktive data og Git-konfigurasjon som utelukker hemmeligheter. Feilen med `communication_language` viste samtidig at et etablert arbeidsrammeverk som BMAD fortsatt avhenger av riktig oppsett og praktisk feilsøking.

### 6.3 Fremtidig utvikling

Vi forventer mer KI-støtte i planlegging, programmering, testing og dokumentasjon. En sannsynlig konsekvens er at utviklere må bli bedre til å formulere små, tydelige arbeidsoppgaver, evaluere resultater og opprettholde en sammenheng mellom krav, arkitektur, design og kode. [FYLL INN SENERE: Refleksjoner etter implementeringen.]

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. Gode KI-instruksjoner krever tydelig mål, avgrensning og kontrollkriterier.
2. KI-generert innhold må vurderes mot faktiske krav og tester, ikke bare KI-ens egen oppsummering.
3. Git og branches er avgjørende når flere arbeider parallelt på samme prosjekt.
4. Detaljert planlegging er nyttig, men må balanseres mot tidsramme og realistisk V1-omfang.
5. Menneskene må ta ansvar for beslutninger og dokumentere hvilke KI-forslag som ble valgt, endret eller forkastet.

### 7.2 Hva ville dere gjort annerledes?

Vi ville avklart felles Git-praksis tidligere og skilt tydeligere mellom godkjente vedtak, forslag og arbeidsutkast. Vi ville også tidligere definert hva som var en *visuell konseptskisse* og hva som var en *funksjonell prototype*. Det kunne spart tid og gitt mer målrettet KI-bruk. [FYLL INN SENERE: Erfaringer fra apputviklingen og gruppas samlede vurdering.]

### 7.3 Anbefalinger

Vi anbefaler andre studenter å bruke KI til å undersøke alternativer, men å stille tydelige krav til hva som skal leveres. Be om en plan før store endringer, behold avgrensede commits og dokumenter konkrete eksempler på når KI ble korrigert. Skill mellom «planlagt», «kontrollert testmateriale» og «faktisk testet applikasjon». Den sistnevnte forskjellen er viktig for å kunne gjøre redelige påstander om kvalitet.

### 7.4 Personlig refleksjon (individuelt)

**Miranda Eriksen Larsen**

For meg har Supersøker vært en praktisk innføring i hvordan KI kan brukes som støtte i systemutvikling, men også hvor viktig det er å forstå prosessen selv. Jeg begynte med begrenset trygghet rundt Git og var bekymret for at endringene mine skulle kunne ødelegge noe Helle eller Elisabeth hadde gjort. Da vi møtte problemer med å sammenligne og merge PRD-versjonene, ønsket jeg derfor å ta ett steg om gangen og forstå hver kommando før jeg kjørte den.

Etter hvert lærte jeg hva `fetch`, commits, branches og Pull Requests faktisk betyr, og hvorfor en endring på min egen branch ikke automatisk påvirker `main`. Dette var en konkret mestringsopplevelse. Jeg fikk også større forståelse for at godt samarbeid ikke bare betyr å fordele oppgaver, men å gjøre arbeidet synlig og etterprøvbart for de andre.

PRD-revisjonen ble et viktig selvstendig bidrag. Jeg jobbet med tydeligere krav, kontroll av KI-sitater, behandling av negative svar og testopplegg. Jeg foreslo også løsninger på ni åpne spørsmål. Det var viktig for meg at forslagene først ble omtalt som nettopp forslag og ikke som gruppebeslutninger. Først etter at vi hadde fått tilslutning, ble de dokumentert som vedtak. Jeg lærte at en KI-assistent kan formulere mange gode detaljer, men ikke kan ta beslutninger på vegne av gruppa.

I UX-arbeidet opplevde jeg hvor lett det er å bestille mer enn man egentlig trenger. Jeg fikk først laget en omfattende klikkbar prototype. Da jeg sammenlignet arbeidet med faglærers demonstrasjon, oppdaget jeg at vi på det stadiet først og fremst skulle sammenligne hvordan løsningen kunne se ut. Jeg justerte bestillingen og fikk laget to tydelig forskjellige visuelle konsepter i tillegg. Jeg foretrekker selv Premium/Editorial, men mener gruppa må velge sammen. Denne erfaringen viste meg at en viktig del av KI-kompetansen er å vite *når man skal endre kurs*.

Arbeidet med testgrunnlaget lærte meg å skille mellom å ha en testplan og å ha gjennomført en test. Vi kunne kontrollere at fiktive CV-er, PDF-er og fasiter var konsistente, men det beviser ikke at appen eller språkmodellen vil fungere riktig. Denne forskjellen vil jeg ta med meg videre. Det samme gjelder BMAD-feilen: Selv når KI forklarte hvordan den kunne løses, måtte jeg se at løsningen faktisk ble testet og kom inn på riktig branch.

Jeg opplever foreløpig KI som et nyttig læringsverktøy, særlig når jeg får stille spørsmål og gjøre kontroller underveis. Samtidig ser jeg risikoen for å bli passiv dersom KI gjør alt automatisk. Mitt mål videre er å bli tryggere på å vurdere kode, tester og tekniske valg selv, slik at jeg ikke bare kan vise frem et resultat, men også forklare hvordan og hvorfor det ble til.

**Helle Hoggen Nybø**

[FYLLES INN AV HELLE: egne oppgaver, læring, kritiske erfaringer med KI, utfordringer og hva hun ville gjort annerledes.]

**Elisabeth Kirkeland Orlien**

[UTKAST – Elisabeth leser gjennom og skriver om med egne ord før dette godkjennes. Hakeparenteser må fylles inn av Elisabeth eller fjernes.]

Dette var første gang jeg jobbet med branch, pull request og merge. Jeg godkjente og merget Helles PR #2 selv, og det var en liten, men viktig mestringsopplevelse. Fra starten valgte jeg å bruke KI som coach. Jeg ville forstå hva som skjedde og ta flere av avgjørelsene selv, i stedet for å la KI-en velge for meg. Det betydde å tenke gjennom hvordan jeg ville prioritere og hvorfor, og hva som faktisk virker lurest i praksis.

Det vanskeligste med å bruke KI som coach var at jeg i starten ikke forsto noe av det. Jeg fulgte med på videoene og all undervisningen, men syntes det var altfor vanskelig, så jeg skjønte at jeg bare måtte begynne å prøve meg fram. Også etter at jeg hadde begynt, tenkte jeg at dette ble altfor vanskelig, men etter hvert begynte ting å gi mening. Det skjedde egentlig bare etter at jeg hadde prøvd en stund. Jeg spurte KI-en om det jeg ikke forsto, og begynte etter hvert å se hvor godt den kunne hjelpe meg, ikke bare med oppgaven, men også med å forstå. Det var også stressende i starten at KI-en prøvde å pushe og merge uten at jeg hadde bedt om det. Det virket så endelig og litt skummelt, selv om tillatelsessystemet stoppet det. Å jobbe slik tok lengre tid i starten, men det har gitt mer og mer mening, og det har absolutt vært verdt det. Det tar uansett ikke lengre tid enn jeg ville brukt uten KI.

Det tydeligste eksempelet på dette var ATS. I begynnelsen ville jeg ha ATS med i versjon 1, men jeg var usikker på hvor mye den ga. Jeg visste heller ikke hvordan en gap-analyse virker, så jeg spurte KI-en og lærte forskjellen. Da forstod jeg at ATS ikke ga nok i V1 til at den burde ta tid fra kjernen, og jeg endret mening og foreslo å vente. Jeg gikk motsatt vei da KI-en foreslo å utsette tone og stil til trinn 2. Jeg tenkte at det kan gi stor effekt i et søknadsbrev uten at det krever mye mer arbeid, og ville ha det med i V1 for å sikre at det ble prioritert tidlig. Jeg kom også med en egen idé: en oppsummering som viser hvor i CV-en kravene ble funnet. Sporene finnes i PR #2, PR #3 og `.memlog.md`.

I samarbeidet lærte jeg mye av å slå sammen andres arbeid. Da jeg satte sammen mitt og Mirandas forslag til product brief, ble det ett samlet forslag med to punkter der vi ikke var enige, og de tok vi på et møte. Mens vi ventet, laget jeg testCV og stillingsannonse som KI-en foreslo, siden det ikke påvirket det vi skulle bli enige om. Jeg glemte derimot å lese gjennom hele forslaget etter sammenslåingen, og måtte ta det på slutten av økten. Da jeg slo sammen PRD-forslagene i november, fulgte jeg KI-ens råd om å bruke Mirandas versjon som grunnlag, siden den bygde videre på Helles. Faglærers tilbakemelding på PRD-en var nyttig, fordi vi var usikre på om innholdet var passe, og jeg gjorde 30-sekundersgrensen om til en startverdi som arkitekturen kan justere etter måling. På møtet 23.11 gikk vi gjennom tre designforslag hver, valgte ett fra hver og laget et samlet design, og vi fordelte oppgavene fram mot slutten.

Det som har fungert godt i samarbeidet, er at vi stort sett jobber til forskjellige tider. Jeg har 100 % jobb og tre små barn, så jeg har ikke mulighet til å tilpasse meg de andre så godt. De har vært veldig fleksible, så vi har fått til møter når det trengs. Selv om dette er grunnen til at samarbeidet har fungert så bra, har det også gjort det litt tregt til tider. Jeg kan bare jobbe på ganske faste tidspunkter, så hvis de andre ikke har vært inne før det, har jeg måttet vente. Jeg tror også det er en fordel at vi bruker forskjellige KI-verktøy, fordi de da kan gjennomgå hverandres arbeid. Når vi har vært uenige, har vi tatt et møte på Teams hvis det har passet. Ellers har vi blitt enige om å gå for forslaget som to av KI-verktøyene mener er best, hvis vi ikke har løst det selv.

Fordi jeg aldri har skrevet kode med høy selvtillit og tenkt at alt var bra, har jeg ikke slitt med tilbakemeldingene fra de andre når noe ikke holdt mål. Jeg har satt pris på dem.

Etter hvert som vi gikk fra planlegging til kode, lærte jeg mest av at KI-en ikke kan gjennomgå sin egen kode. Skjelettet ble gjennomgått tre ganger av samme KI-økt som skrev det, og jeg skrev selv i PR-teksten at det ikke var en uavhengig kontroll. PR #44 ble den uavhengige kontrollen, og den fant at tre deler av oppstarten var utestet. Det samme skjedde med kontoene. Helle fant fire feil i min første versjon, blant annet at testbrukeren kunne logge inn i API-modus. Jeg rettet det ved å slette kontoer med testbrukerens e-post, og både jeg og KI-en mente det var løst.

Det var Mirandas kryssgjennomgang, med en annen KI, som viste at rettingen selv var feil: den kunne slette en vanlig brukers konto hvis e-posten var den samme. Tre regresjonstester som feilet mot koden, gjorde feilen umulig å diskutere bort. Løsningen ble en helt annen: testbrukeren ligger nå bare i minnet og skrives aldri til databasen (PR #58). Jeg tar med meg at en retting bør gjennomgås like kritisk som den opprinnelige koden, og at to ulike KI-er og flere mennesker finner mer enn én.

Jeg har også lært å mistro testene mine. Da jeg endret koden bevisst for å se om testene fanget det (mutasjonskontroll), viste det seg at to av CSRF-testene bestod av feil grunn, og at utløpstesten ble stoppet av tidsavbruddet før den nådde økten. Begge ga grønt uten å teste det de sa. KI-ens egne påstander var også ofte for sterke: første README og PR-tekst sa at arkitekturgrunnlaget var merget og at 1024 piksler «fungerer», og en sjekk av duplikater sa «ingen» fordi den kuttet midt i norske bokstaver. Selv gjorde jeg en feil da jeg kjørte `git checkout` på en fil med ucommittede endringer og mistet dem. Jeg hentet dem fra en kopi, og siden har jeg tatt en kopi først.

Tre ting ville jeg gjort annerledes. Jeg la mappestrukturen i skjelettet før arkitekturen var ferdig. Jeg tenkte for kort på hvor testbrukeren hørte hjemme, og valgte en rask retting i stedet for å spørre hva som var riktig modell. Og jeg bygde økten som tre PR-er som måtte merges i rekkefølge, noe som gjorde gjennomgangen tyngre for de andre mens fristen nærmet seg.

Det viktigste jeg tar med meg til neste prosjekt, er å gå kritisk gjennom rettingene. Jeg trodde jeg hadde vært nøye med dette, men ser at det ikke har blitt gjort hundre prosent hver gang. Hvis jeg hadde vært enda flinkere med det, hadde det kanskje gått fortere, og vi hadde sluppet å vente så mye på hverandre med godkjenninger og gjennomganger.

Jeg ser KI som et verktøy som gjør det raskt å få et utkast, men som flytter arbeidet over til å vurdere og kontrollere. Det ble tydelig for meg da gruppa førte passordgrensen som vedtak 17 i PRD-en, i stedet for at koden bare avvek stille fra kravet.

Jeg har vært i arbeidslivet i mange år, og jeg ser store muligheter med KI, samtidig som det gjør meg litt bekymret. Når man er usikker, er det lett å gjemme seg litt bak det KI-en foreslår og håpe at det stemmer. Ofte går det bra, og da kan KI være et kjempefortrinn. Men i en jobb der det ikke er rom for feil, kan det være skummelt hvis ingen egentlig har forstått og kontrollert det KI-en har foreslått. Det opplevde jeg selv i prosjektet, da både jeg og KI-en mente en feil var rettet, og det var de andre som fant at rettingen var feil.

## 8. Vedlegg (valgfritt)

**GitHub-repository:** https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl

**Dokumenterte arbeidsbidrag som kan brukes som spor:**

- [PR #3 – Oppdatering av Product Brief](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/3)
- [PR #6 – Tidlig UX-prototype](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/6)
- [PR #8 – Mirandas PRD-revisjon](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/8)
- [PR #9 – Samlet PRD](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/9)
- [PR #11 – Dokumenterte gruppevedtak](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/11)
- [PR #12 – PRD-revisjon etter faglærers tilbakemelding](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/12)
- [PR #13 – Mirandas UX-konsepter](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/13)
- [PR #14 – Mirandas testgrunnlag](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/14)
- Sesjonslogger under `.logs/`; PRD og beslutningslogg under `_bmad-output/planning-artifacts/prds/`.
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)

**Flere vedlegg som bør samles før innlevering:** Fullstendige eller representative KI-prompts, dokumenterte rettelser av KI-forslag, skjermbilder av endelig app, gjennomførte testresultater og instruksjoner for å starte appen.

---

**Ordantall:** [Beregnes ved ferdigstilling]  
**Forventet lengde i malen:** 3 000–5 000 ord.  
**Merk:** Dette er et arbeidsutkast. Gruppa må korrigere felles «vi»-påstander hvis noen av medlemmene har andre erfaringer eller vurderinger.
