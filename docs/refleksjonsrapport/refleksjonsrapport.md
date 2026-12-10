# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Status:** Oppdatert arbeidsutkast per 02.12.2026 – til felles gjennomgang, ikke godkjent av gruppa  
**Innleveringsdato:** [FYLL INN SENERE – oppgitt leveringsfrist 15.12.2026; gruppas interne mål 07.12.2026]

> **Om dette utkastet:** Rapporten følger den utdelte malen og er oppdatert med dokumenterte hendelser til og med 2. desember 2026. Opplysninger fra `main`, åpne PR-er, review og sesjonslogger er holdt atskilt. Testtall som står i PR-beskrivelser, er *rapporterte resultater fra de aktuelle grenene*, ikke nye testkjøringer for denne rapporten. Dette er ikke en felles godkjent sluttrapport. Helle og Elisabeth må kontrollere felles «vi»-formuleringer og skrive sine personlige refleksjoner. `[FYLL INN SENERE]` betyr at opplysninger fortsatt mangler eller skal bekreftes.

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

**Status ved dette utkastet:** Arkitektur og teststrategi er vedtatt og publisert (PR #46), modellkontrakten er konkretisert (PR #47), og den felles UI-rammen og appen er utviklet videre. På `main` 02.12 er kontoer og innlogging, steg 1 med CV/annonse, gap-analyse og svarlagring i steg 2 samt tekstvisning med «Teksten bygger på» i steg 3 implementert i mock-modus. Begge tekstvalg finnes; teksten i steg 3 er fremdeles skrivebeskyttet på `main`. PR #77 foreslår redigering og kopiering, PR #75 stegbyttenavigasjon, og PR #84 utvidet T-8/T-9-støtte i mock. De må ikke omtales som merget før godkjenning. API-adapteren og den simulerte budsjettsperren er publisert til gjennomgang i PR #78 med rettelser i #82, men ikke integrert på `main`; ingen reelle modellkall er gjennomført. Felles sluttkontroll og refleksjon gjenstår.

### 2.2 Arbeidsmetodikk

Vi har samarbeidet gjennom Teams, Git og GitHub, med separate branches, Pull Requests og felles vurdering før endringer legges i `main`. BMAD har vært brukt som rammeverk for å strukturere krav, beslutninger og videre planlegging. KI-assistenter har vært brukt til analyse, utkast, utvikling av prototyper, tekniske kontroller og forslag til forbedringer. Gruppa har beholdt ansvaret for de endelige beslutningene.

Arbeidsfordelingen har delvis fulgt selvstendige leveranser. Helle laget det første PRD-utkastet. Miranda kvalitetssikret og konkretiserte dette, særlig med tanke på testbarhet, KI-ærlighet og håndtering av feil, og foreslo løsninger på ni åpne spørsmål. Elisabeth laget en tidlig klikkbar UX-prototype og bidro med fiktive testpar og samordning av PRD-arbeidet. Etter en ny gjennomgang fra faglærer ble PRD-en ytterligere forenklet, med tydeligere prioritering og mer realistiske rammer.

I den videre designfasen laget Miranda tre ulike visuelle konsepter: Stegvis veiviser, Premium/Editorial og Moderne/Bold. Hun laget også supplerende testdata for krav om politiattest, annonser uten tydelige krav og tekstbaserte PDF-varianter av fiktive CV-er. Begge bidragene ble publisert i egne Pull Requests for gjennomgang. [FYLL INN SENERE: Helles og Elisabeths tilsvarende designbidrag og endelig arbeidsfordeling.]

Vi lærte at separate branches ikke alene hindrer konflikter. Da Helles og Mirandas PRD-versjoner inneholdt de samme filbanene, oppsto risiko for *add/add*-konflikter. I stedet for å overskrive en av versjonene valgte gruppa en kontrollert sammenslåing som beholdt begge bidrag og Git-historikken. Det ga en konkret forståelse av hvordan samarbeid, teknisk versjonskontroll og kommunikasjon henger sammen.


I implementeringen ble arbeidsflyten enda mer konkret: små PR-er ble koblet til issues, kontrakter, regresjonstester og reviewkommentarer. Miranda la rettelser til andres arbeid i separate grener og PR-er (#58 og #67–71) i stedet for å skrive på deres arbeidsgrener direkte. Flere rettelser ble først flettet inn i en annen PR-gren og deretter videreført til `main`; «merget» betyr derfor ikke alltid «merget direkte til main». Isolerte worktrees og frakoblede integrasjonskopier ble brukt for å prøve konflikter mot ny `main` uten å endre andres pågående arbeid. Vi erfarte også at en grønn testpakke på én gren ikke automatisk beskriver statusen på en annen.
### 2.3 Teknologi og verktøy

| Verktøy/teknologi | Dokumentert bruk |
|---|---|
| Git, GitHub og isolerte worktrees | Issues, branches, commits, PR-er, review og kontrollert integrasjon |
| Visual Studio Code og Teams | Lokal utvikling, samarbeid og avklaringer |
| ChatGPT, Codex og Claude Code | Trinnvis veiledning, spesifikasjoner, kodeforslag, testing og uavhengige gjennomganger |
| BMAD | Krav, arkitektur, epics, beslutninger og sporbare arbeidsøkter |
| Python 3.12, FastAPI og Jinja2 | Applikasjonsruter, validering, servergenererte visninger og modellgrensesnitt |
| HTML, CSS og JavaScript | Felles brukergrensesnitt, skjemahåndtering og prototyper |
| SQLite og RAM | Kontoer/passordhasher i SQLite; CV, annonse, svar og tekst i serverens aktive økt i minnet |
| uv, pytest, Ruff og pypdf | Reproduserbare avhengigheter, tester, lint, formatkontroll og tekstbaserte PDF-er |

Mock-adapteren er lokal og deterministisk og gjør ikke betalte kall. Et Responses-basert API-forslag og kostnadssperre ligger i åpne PR-er (#78/#82), men betalt modelltransport er ikke aktivert eller verifisert. ReportLab ble brukt tidligere til produksjon av fiktivt PDF-testmateriale, ikke som en nødvendig komponent i appens kjøring.

### 2.4 Utviklingsfaser

**Fase 1 – Planlegging og krav.** Først ble Product Brief utarbeidet og justert etter faglærers tilbakemeldinger. PRD-en ble deretter utviklet med brukerreise, funksjonskrav FR-1–FR-30, ikke-funksjonelle krav, suksessmål og testopplegg. Miranda videreførte Helles utkast, konkretiserte krav og laget en endringsoversikt. Ni åpne spørsmål ble formulert som forslag, ikke feilaktig presentert som gruppevedtak. Etter faktisk godkjenning ble de innarbeidet i PRD-en.

**Fase 2 – Kvalitetssikring og revisjon.** Faglærer ga formativ tilbakemelding: Dokumentet var gjennomarbeidet, men kunne bli for detaljert og ressurskrevende. Gruppa forenklet blant annet regelen for endret CV/annonse, presiserte grenser, reserveregel for ekte KI-tester og skilte tydeligere mellom obligatoriske og ønskelige enkeltpunkter. Dette demonstrerte forskjellen mellom å skrive mange krav og å ha en gjennomførbar prosjektplan.

**Fase 3 – UI/UX-konsepter.** Først laget Miranda en klikkbar prototype med omfattende simulert brukerflyt. Etter å ha gjennomgått undervisningen om konseptvalg innså hun at oppgaven på det stadiet først og fremst gjaldt visuell utforskning. Hun endret derfor instruksjonen til Codex og laget to ytterligere, hovedsakelig statiske uttrykk, med samme eksempelinnhold som første konsept. Sammenligningssiden gjorde det mulig å studere de tre variantene side ved side. Premium/Editorial ble Mirandas foreløpige favoritt. Gruppa skal velge samlet retning før endelig `design`- og `experience`-dokumentasjon.

**Fase 4 – Testforberedelser.** Miranda laget en separat leveranse med fire tekstbaserte PDF-er, to T-8-scenarioer, T-9 med seks varianter, fasiter, kildehasher, sporbarhetsmatrise og kontrollskript. Kontrollene bekreftet blant annet gyldig JSON, ordrette CV-sitater og riktig uttrekk av norsk PDF-tekst. Dette er validering av *testmateriale*; appens egen PDF-leser, modellkvalitet, installasjon og ende-til-ende-flyt er ikke verifisert av disse kontrollene.

**Fase 5 – Arkitektur, kontrakt og implementering (24. november–2. desember).** I PR #46 ble FastAPI/Jinja2, SQLite for kontoer og RAM for øktdata dokumentert sammen med teststrategien. Miranda laget deretter eksempler på analyse og begge tekstvalg i modellkontrakten (PR #47). Etter review ble blant annet et negativt svar, entydige krav-ID-er, kravtekst i kildegrunnlaget og kontraktversjon 1 tatt inn. PR #48 implementerte et felles modellgrensesnitt og en deterministisk mock-adapter for fire fiktive testpar. I PR #51 utviklet Miranda servervalidering av gap-analysen, ordrette CV-sitater, ansettelsesvilkår skilt fra kompetansekrav og valgfrie svar på inntil 1 000 tegn. PR #59 fulgte opp UX og hjelpetekst etter review. Helles og Elisabeths leveranser ble koblet til i den samlede appen gjennom blant annet #53, #62–64, #66, #72 og #74. PR #77, #75 og #84 er ennå til gjennomgang.

**Fase 6 – Kodegjennomgang og regresjon.** Mirandas review av testkontoen førte til PR #58; granskingen av økter, CSRF, samtidige operasjoner og steg 1 førte til separate rettelser (#67–71). De tilhørende PR-ene beskriver målrettede tester, mutasjonsprøver og enkelte nettleserkontroller. PR #72 implementerte automatisk lagring av svar i steg 2. Elisabeths PR #80 rapporterer 24 kombinasjoner av mock-kjerneflyten og 679 beståtte tester på sin gren; Miranda godkjente diffen, men kjørte ikke en ny uavhengig pytest-runde for den reviewen. PR #84 rapporterer 681 beståtte tester og Edge-kontroller for T-8/T-9, men avventer godkjenning. Disse tallene er ikke et samlet sluttresultat på `main`.

**Fase 7 – API-forberedelser og gjenstående kvalitetssikring.** PR #78 og rettelses-PR #82 beskriver en Responses-adapter, leverandørvarsel og simulert budsjettsperre, prøvd med falsk transport og fiktive beløp. Etter Elisabeths review ble misvisende meldinger og ubrukt transportkode fjernet i #82; forslaget avventer review. Ekte API-transport, kostnadsavstemming og T-2/#38 er **ikke gjennomført**. Full manuell kjerneflyt, faktisk skjermleseropplesing og tilgjengelighetskontroll (#37), ren installasjon etter README (#40), sluttsjekk (#42) og gruppas refleksjon (#41) gjenstår eller må dokumenteres etter gjennomføring.

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1 – Git-konflikter i PRD-arbeidet.** Helle og Miranda arbeidet på forskjellige branches med dokumenter som hadde samme stier. Dette gjorde automatisk sammenslåing vanskelig, og Miranda var særlig opptatt av å ikke overskrive de andres arbeid. Vi sammenlignet endringer og historikk og lot en samlet PRD-branch kombinere bidragene kontrollert. KI-verktøy hjalp med kommandoer og analyse, men menneskene måtte forstå og godkjenne resultatet. Lærdommen var at en Pull Request er et forslag, ikke det samme som å endre `main`.

**Utfordring 2 – Manglende BMAD-konfigurasjon.** `bmad-build` stoppet med `HALT: missing config value communication_language`. Codex undersøkte oppsettet, og vi la inn `communication_language = "Norwegian Bokmål"` i `_bmad/custom/config.toml`. Da testarbeidet startet på en branch uten rettelsen, kom feilen tilbake. Vi brukte `git cherry-pick` for å hente inn den allerede testede rettelsen i stedet for å improvisere en ny. Deretter ble BMAD-renderingen verifisert med exitkode 0. Dette viste betydningen av å forstå hvilke commits en branch faktisk inneholder.

**Utfordring 3 – Feil i KI-generert prototypekode.** Under utvikling av visuelle konsepter oppdaget kontrollarbeidet at en CSS-selektor også kunne skjule selve siden ved navigasjon. Selektoren ble avgrenset til aktuelle seksjoner, og kontrollverktøyet ble utvidet for å oppdage blanke skjermbilder. Etter retting rapporterte Codex 93 beståtte nettleserkontroller. Det viser hvorfor faktisk testing er viktig selv når KI rapporterer at en løsning er ferdig.


**Utfordring 4 – Testkonto og bevaring av data.** I gjennomgangen av konto-PR #53 ble det oppdaget at den opprinnelige KI-assisterte løsningen kunne la en mock-testkonto kollidere med en vanlig konto og risikere å slette denne. Det fantes også risiko for demoidentitet i API-modus. Tre regresjonstester viste svakheten før rettingen. PR #58 flyttet demoidentiteten til RAM, ga ordinær konto forrang og lot ukjente eldre databaser være urørt. Dette var en viktig påminnelse om at et praktisk testoppsett også kan være en sikkerhets- og datarisiko.

**Utfordring 5 – Økter og samtidige modelloperasjoner.** Review av #62–64 og steg 1 i #66 viste at automatisk opprydding, CSRF og samtidige forespørsler måtte fungere sammen. PR #67–69 sikret låsing av øktregister, opprydding, aktiv økt og riktig engangs-ID ved «Prøv igjen». I #70–71 ble det blant annet hindret at et tregt PDF-uttrekk eller sent modellsvar erstattet nyere data, og feil ved tidsavbrudd fikk kontrollert retry. Her måtte kode fra forskjellige grener integreres uten å miste hverandres sikkerhetstiltak. Testene var en del av rettelsene, ikke et etterfølgende pyntetrinn.

**Utfordring 6 – Et API-forslag er ikke en godkjent betalt integrasjon.** PR #78 demonstrerte API-oppsett med falsk transport. Elisabeth påpekte blant annet at feilteksten kunne gi inntrykk av at ekte transport var tilgjengelig, selv om den var sperret. PR #82 retter meldingene, fjerner ubrukt transportkode og beholder konservativ budsjetthåndtering. Kontroll av priser, avstemming mellom prosesser/maskiner, DNS-frist og uttrykkelig autorisasjon står igjen før en ekte modelltest. Løsningen er dermed implementert og simulert på arbeidsgrenen, ikke driftsklar eller testet med ekte leverandør.
### 3.2 Samarbeidsutfordringer

Parallelt KI-assistert arbeid gjorde versjonsstyring og tydelige ansvarsgrenser viktigere. Helle, Elisabeth og Miranda leverte funksjoner i ulike rekkefølger, noen ganger med PR-er som bygget på hverandres grener. Reviewene av #53, #62–64 og #66 førte til separate rettelses-PR-er fremfor direkte endring av en annens historikk. Vi brukte worktrees for å kontrollere konflikter og simulere sammenslåinger mot oppdatert `main` uten å forstyrre pågående utvikling. Det var spesielt nyttig der innlogging, øktregister, CSRF og steg-ruter møttes. Samtidig måtte vi beskrive tydelig hvilke testresultater som tilhørte hvilken commit, og om en rettelse var på en undergren eller faktisk på `main`. [FYLL INN SENERE: Helles og Elisabeths vurdering av arbeidsfordeling, kommunikasjon og konflikthåndtering.]

### 3.3 KI-spesifikke utfordringer

KI foreslo tidvis mer omfattende løsninger enn vi trengte. Første UX-konsept ble en nesten full brukerflytsimulering, selv om oppgaven i forelesningen var å utforske visuelle konsepter. Ved å endre instruksjonene fikk vi et mer relevant sammenligningsgrunnlag. På samme måte viste PRD-gjennomgangen at mange presise krav også kan gjøre prosjektet mindre realistisk å bygge. Dette er eksempler på at riktig teknisk svar ikke nødvendigvis er riktig *prosjektvalg*.


I kodegjennomgangene oppsto en annen type KI-utfordring: et forslag kunne se gjennomarbeidet ut, men bygge på en feil antakelse. I PR #80 forventet den første KI-genererte testen at appen skulle godta ny analyse etter at søknadstekst var laget. Kravet FR-21 sa det motsatte, så testen ble rettet, ikke appen. I PR #77 ble risiko for tap av redigert tekst påpekt i en foreløpig review; det ble ikke gitt godkjenning på grunnlag av en statisk kontroll alene. Slike eksempler viser at krav, scenarioer og tester må kontrollere KI-utdata – og at selve testene også kan ta feil.
## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet.** KI hjalp oss med å formulere testbare krav, lage alternative utforminger, produsere fiktive testfiler og kontrollere formelle detaljer. Oppgaver som manuell bygging av flere PDF-varianter eller gjentatte layoututkast kunne utføres raskere og mer systematisk.

**Læring og forståelse.** ChatGPT fungerte som en veileder i Git ved at kommandoene ble forklart én om gangen. Miranda lærte gradvis forskjellen på `fetch`, `merge`, `cherry-pick`, `push` og Pull Requests. Oppgaven ble ikke bare gjennomført; det ble også lettere å forstå hvorfor feil oppsto og hvordan man kunne redusere risikoen for å påvirke andre.

**Kvalitet på kode og dokumentasjon.** KI bidro med strukturerte krav, testkoblinger og automatiske kontroller. Når en test fant en feil, kunne KI foreslå en rettelse og kjøre kontrollene på nytt. Samtidig er verktøyets egen oppsummering ikke nok som bevis: Vi må kunne vise til de faktiske kontrollene og deres avgrensninger.


**Raskere tilbakemeldingssløyfer.** KI bidro til forslag til regresjonstester, mutasjonstester og analyse av Git-differ. I gjennomgangen av økter og modelloperasjoner ble konkrete feilbeskrivelser fulgt av avgrensede endringer og etterfølgende tester (#67–71). Nytten var størst når forslagene kunne sammenlignes med dokumenterte krav og demonstreres i faktisk kode.
### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet.** KI kan produsere overbevisende, men feil eller overdimensjonerte forslag. CSS-feilen i prototypen er et konkret eksempel på en teknisk feil. Et annet er den opprinnelige omfattende håndteringen av spesialtilfeller i PRD-en, der faglærer anbefalte prioritering og forenkling.

**Avhengighet og forståelse.** Når KI lager lange dokumenter og mange filer, kan det være fristende å godkjenne uten å kontrollere. Miranda forsøkte derfor å beholde konkrete kontrollpunkter, spesielt før Git-operasjoner og endringer som kunne berøre gruppa. Denne arbeidsmåten er tryggere, men koster tid og krever at vi er aktive i prosessen.

**Kreativitet og problemløsning.** KI gjorde det enkelt å utforske tre ulike visuelle retninger, men den kan også trekke mot vanlige designmønstre. Den menneskelige delen av oppgaven var å velge hva som faktisk passet Supersøkers målgruppe, sammenligne alternativene og endre bestillingen når den første løsningen ble for omfattende.


**Tester er også påstander som må etterprøves.** Et stort antall grønne pytest-tester sier noe om den konkrete versjonen og kontrollene som er kjørt; det beviser ikke at ekte API-kall, skjermleser eller ren installasjon fungerer. Det gjelder også KI-genererte testtilfeller. Eksemplet i PR #80 og den misvisende transportmeldingen i #78 viste hvorfor vi måtte undersøke om testen eller brukerbeskjeden representerte riktig krav.
### 4.3 Sammenligning: Med og uten KI

Uten KI ville planlegging, prototyper og testdata sannsynligvis krevd mer manuelt arbeid. Det kunne gitt mer direkte erfaring med hvert tekniske valg, men også redusert hvor mange alternativer vi hadde tid til å undersøke. Med KI kunne vi produsere mer materiale, men måtte bruke tid på kvalitetssikring, avgrensning, forståelse og dokumentasjon. Verdien lå derfor ikke bare i raskere produksjon, men i at vi fikk flere forslag å vurdere kritisk.

### 4.4 Samlet vurdering

Erfaringene så langt peker på KI som et nyttig verktøy når vi avgrenser oppgaven, kontrollerer resultatet og kan forklare hvorfor en løsning velges eller forkastes. Review og tester avdekket feil som ikke kom fram av KI-verktøyenes egne oppsummeringer. Samtidig må vurderingen av hele sluttproduktet vente til de åpne integrasjonene og sluttestene er avklart. [FYLL INN SENERE: Gruppas felles vurdering av endelig app og KI sin betydning for resultatet.]

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Det er gruppa som har ansvar for innlevert kode og dokumentasjon, uansett hvor stor andel KI har produsert. Vi må kunne forklare viktige funksjoner, forstå mulige feil og vise at vi har vurdert forslagene kritisk. Gjenbruk av tredjepartsbiblioteker og kode krever dessuten oppmerksomhet om lisenser og opphavsrett. [FYLL INN SENERE: Konkret kontroll av eksterne avhengigheter i den ferdige appen.]

### 5.2 Transparens

Vi har brukt Git-historikk, PR-beskrivelser, BMAD-dokumenter og sesjonslogger til å synliggjøre hvordan løsningen utviklet seg. En verdi med dette er at sensor kan se forskjellen mellom opprinnelige KI-forslag, menneskelige beslutninger og rettelser. Vi bør likevel være bevisste på at en loggoppsummering ikke nødvendigvis inneholder den fullstendige KI-instruksjonen. Presise prompts og utvalgte dialogutdrag bør derfor bevares som etterprøvbar dokumentasjon.


Sesjonsloggene viser også hvorfor dokumentasjon må være presis: PR #83 etterfører eldre reviewarbeid med kildene oppgitt og dato for etterføringen, i stedet for å framstille teksten som samtidige originale logger. Testtallene der er hentet fra de opprinnelige PR-ene. Etterskriving kan gi bedre oversikt, men erstatter ikke den opprinnelige historikken.
### 5.3 Påvirkning på læring og kompetanse

KI senker terskelen for å prøve utviklingsoppgaver, men gir ikke automatisk forståelse. Vi risikerer å lære mindre dersom vi bare aksepterer resultatene. Trinnvis veiledning, kildekontroll og diskusjon av alternative løsninger gjorde det enklere å utvikle egen kompetanse. Samtidig må vi etter hvert kunne bruke verktøyene mer selvstendig og forklare tekniske valg uten å støtte oss fullt og helt på KI.

### 5.4 Arbeidsmarkedet

KI kan redusere tidsbruken på rutinepreget koding og dokumentasjon. Det kan gjøre kompetanse i kravforståelse, kvalitetssikring, sikkerhet, arkitektur og kritisk vurdering mer verdifull. Programmeringskunnskap vil fortsatt være viktig for å finne feil og vurdere om løsninger er robuste. [FYLL INN SENERE: Gruppemedlemmenes egne vurderinger av framtidig arbeidsliv.]

### 5.5 Datasikkerhet og personvern

Supersøker behandler CV-er og søknadsopplysninger som må beskyttes. Vi har brukt fiktive personer og annonser til utvikling og tester. På `main` er kontoopplysninger lagret i SQLite med passordhash, mens CV, annonse, svar og tekst ligger midlertidig i den aktive serverøkten i RAM. Økten utløper etter 30 minutter uten registrert aktivitet, og det finnes kontroller for CSRF, gamle svar, utdatert revisjon og sletting ved utlogging. Review av #53 og #62–64 viste at også testkontoer og samspill mellom låser kan skape reelle sikkerhetsproblemer.

Det planlagte API-et skal kreve tydelig leverandørvarsel, serveroppbevart nøkkel og kostnadssperre. API-forslaget i #78/#82 er simulert og ikke slått på for betalt bruk. Dette er ikke dokumentasjon på en fullstendig sikkerhetsrevisjon: ekte nettverkstransport, kostnadskontroll i driftsoppsett og full tilgjengelighets-/personverntest er ikke ferdig verifisert.

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

KI-generert kode må vurderes med tanke på lesbarhet og vedlikehold. Vi har forsøkt å holde selvstendige leveranser adskilt, blant annet UX-konsepter, testdata og separate modelladaptere. Implementeringen skiller rutene, modellkontrakten, mock-adapteren, gap-valideringen og økt-/operasjonstjenestene. Dette gjorde det mulig å prøve enkeltmoduler uten ekte modellkall. Samtidig viste samspillet mellom #62–64 og #66 at god modulstruktur ikke fjerner integrasjonsfeil: låser, revisjoner, utløp og sen respons måtte testes sammen. PR #58 viste dessuten hvorfor demonstrasjonsdata ikke bør blandes med ordinære kontodata.

### 6.2 Standarder og beste praksis

Viktige erfaringer har vært bruk av branches og Pull Requests, sporbarhet mellom krav og test, tydelig skille mellom testdata og testresultater, bevaring av fiktive data og Git-konfigurasjon som utelukker hemmeligheter. Feilen med `communication_language` viste samtidig at et etablert arbeidsrammeverk som BMAD fortsatt avhenger av riktig oppsett og praktisk feilsøking.


En konkret praksis var å knytte feilrettinger til uavhengige reviews, separate PR-er og regresjonstester som kunne feile på den gamle løsningen. Dette ga et sterkere grunnlag enn en beskrivelse av at KI-koden «så riktig ut». Versjonsnumre, låste avhengigheter og testsammendrag ble dokumentert per arbeidsgren.
### 6.3 Fremtidig utvikling

Neste steg er å avslutte og gjennomgå åpne PR-er, teste den samlede kjerneflyten manuelt med tastatur og skjermleser (#37), verifisere ren installasjon på en annen PC (#40) og gjennomføre eventuell ekte modellserie først etter godkjent transport- og budsjettprosedyre (#38). Først da kan rapporten beskrive resultatene som gjennomførte. Videre KI-assistert utvikling vil kreve samme sammenheng mellom krav, modellkontrakt, kode, tester og dokumenterte begrensninger.

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. Gode KI-instruksjoner krever tydelig mål, avgrensning og kontrollkriterier.
2. KI-generert innhold må vurderes mot faktiske krav og tester, ikke bare KI-ens egen oppsummering.
3. Git og branches er avgjørende når flere arbeider parallelt på samme prosjekt.
4. Detaljert planlegging er nyttig, men må balanseres mot tidsramme og realistisk V1-omfang.
5. Menneskene må ta ansvar for beslutninger og dokumentere hvilke KI-forslag som ble valgt, endret eller forkastet.
6. Uavhengig review og regresjonstester kan avdekke feil i både KI-generert kode og KI-genererte tester.
7. Et resultat på en PR-gren, en simulering og en faktisk test av hele appen er tre forskjellige ting.

### 7.2 Hva ville dere gjort annerledes?

Vi ville avklart felles Git-praksis tidligere og skilt tydeligere mellom godkjente vedtak, forslag og arbeidsutkast. Vi ville også tidligere definert hva som var en *visuell konseptskisse* og hva som var en *funksjonell prototype*. I apputviklingen ble det tydelig at tester for samspill mellom grener, økter og samtidige operasjoner bør planlegges tidlig, ikke først når funksjonene skal integreres. [FYLL INN SENERE: Gruppas felles vurdering av hva som burde vært gjort annerledes.]

### 7.3 Anbefalinger

Vi anbefaler andre studenter å bruke KI til å undersøke alternativer, men å stille tydelige krav til hva som skal leveres. Be om en plan før store endringer, behold avgrensede commits og dokumenter konkrete eksempler på når KI ble korrigert. Test også antakelsene som testene bygger på, og les reviewkritikk før noe godkjennes. Skill mellom «planlagt», «implementert på en åpen PR», «testet på en bestemt commit» og «faktisk verifisert i samlet applikasjon».

### 7.4 Personlig refleksjon (individuelt)

**Miranda Eriksen Larsen**

For meg har Supersøker vært en praktisk innføring i hvordan KI kan brukes som støtte i systemutvikling, men også hvor viktig det er å forstå prosessen selv. Jeg begynte med begrenset trygghet rundt Git og var bekymret for at endringene mine skulle kunne ødelegge noe Helle eller Elisabeth hadde gjort. Da vi møtte problemer med å sammenligne og merge PRD-versjonene, ønsket jeg derfor å ta ett steg om gangen og forstå hver kommando før jeg kjørte den.

Etter hvert lærte jeg hva `fetch`, commits, branches og Pull Requests faktisk betyr, og hvorfor en endring på min egen branch ikke automatisk påvirker `main`. Dette var en konkret mestringsopplevelse. Jeg fikk også større forståelse for at godt samarbeid ikke bare betyr å fordele oppgaver, men å gjøre arbeidet synlig og etterprøvbart for de andre.

PRD-revisjonen ble et viktig selvstendig bidrag. Jeg jobbet med tydeligere krav, kontroll av KI-sitater, behandling av negative svar og testopplegg. Jeg foreslo også løsninger på ni åpne spørsmål. Det var viktig for meg at forslagene først ble omtalt som nettopp forslag og ikke som gruppebeslutninger. Først etter at vi hadde fått tilslutning, ble de dokumentert som vedtak. Jeg lærte at en KI-assistent kan formulere mange gode detaljer, men ikke kan ta beslutninger på vegne av gruppa.

I UX-arbeidet opplevde jeg hvor lett det er å bestille mer enn man egentlig trenger. Jeg fikk først laget en omfattende klikkbar prototype. Da jeg sammenlignet arbeidet med faglærers demonstrasjon, oppdaget jeg at vi på det stadiet først og fremst skulle sammenligne hvordan løsningen kunne se ut. Jeg justerte bestillingen og fikk laget to tydelig forskjellige visuelle konsepter i tillegg. Jeg foretrekker selv Premium/Editorial, men mener gruppa må velge sammen. Denne erfaringen viste meg at en viktig del av KI-kompetansen er å vite *når man skal endre kurs*.

Arbeidet med testgrunnlaget lærte meg å skille mellom å ha en testplan og å ha gjennomført en test. Vi kunne kontrollere at fiktive CV-er, PDF-er og fasiter var konsistente, men det beviser ikke at appen eller språkmodellen vil fungere riktig. Denne forskjellen vil jeg ta med meg videre. Det samme gjelder BMAD-feilen: Selv når KI forklarte hvordan den kunne løses, måtte jeg se at løsningen faktisk ble testet og kom inn på riktig branch.

Etter 15. november gikk jeg fra krav og testdata til å jobbe mer direkte med modellgrensesnittet og selve appen. Jeg utarbeidet JSON-eksempler for gap-analyse og begge tekstvalgene. I review fikk jeg konkrete spørsmål om blant annet negative brukersvar, hvilke data som egentlig skulle komme fra serveren, og hvordan kildegrunnlaget skulle vises. Jeg endret kontrakten ut fra dette. Deretter jobbet jeg med mock-adapteren, slik at vi kunne teste fire fiktive testpar uten å sende CV-er til en ekstern modell. Det gjorde skillet mellom en avtalt datastruktur og en modell som faktisk fungerer, mer konkret for meg.

I gap-analysen arbeidet jeg med validering av sitater, kravstatuser og svarfelt. Et sitat måtte kunne finnes i CV-en, og et krav som ikke var dokumentert, måtte ikke framstilles som om brukeren manglet kompetansen. Gjennomgangen av steg 2 viste også hvor mye detaljer betyr: fokus ved feil, lange svar, hva som skjer når siden oppdateres, og om «Svar lagt til» har en status som kan leses opp. Vi fikk kjørt tester og nettleserkontroller for flere av disse forholdene, men en DOM-kontroll er ikke det samme som å ha bekreftet faktisk skjermleseropplesing.

I kodegjennomgangene måtte jeg undersøke hva som kunne gå galt, ikke bare hva koden var ment å gjøre. I review av konto-arbeidet fant vi at en vanlig konto kunne komme i konflikt med testkontoen. I arbeidet med økter og samtidige modelloperasjoner måtte vi blant annet hindre at et gammelt svar, en forsinket PDF-innlesing eller to like forespørsler skapte feil. Jeg bidro med rettelser i egne PR-er og brukte isolerte arbeidsområder for å kontrollere dem opp mot oppdatert kode. Det gjorde betydningen av en god review og tester som faktisk fanger feil tydeligere enn bare å se et grønt testresultat.

API-arbeidet ga en tilsvarende erfaring. Vi laget et forslag til adapter, leverandørvarsel og en budsjettsperre, men testet med falsk transport og fiktive beløp. Elisabeths gjennomgang avdekket blant annet en melding som kunne gi feil inntrykk av at ekte transport var klar. Jeg fulgte opp dette i en egen PR. Jeg synes det er viktig å være presis her: Vi har ikke gjennomført betalte modelltester, og full tilgjengelighetstesting og sluttkontroll gjenstår. For meg henger dette sammen med hele prosjektet: KI kan gi raske forslag, men vi må kontrollere dem mot kravene, teste dem og være åpne om hva vi ikke har undersøkt.

Jeg opplever foreløpig KI som et nyttig læringsverktøy, særlig når jeg får stille spørsmål og gjøre kontroller underveis. Samtidig ser jeg risikoen for å bli passiv dersom KI gjør alt automatisk. Mitt mål videre er å bli tryggere på å vurdere kode, tester og tekniske valg selv, slik at jeg ikke bare kan vise frem et resultat, men også forklare hvordan og hvorfor det ble til.

**Helle Hoggen Nybø**

Da jeg begynte på årsstudiet i IT, hadde jeg ingen erfaring med programmering. KI hadde jeg brukt som en søkemotor og til enkle oppgaver, som å forbedre tekst eller lage maler. Jeg så for meg at KI skulle skrive koden i Supersøker, og at min oppgave var å kvalitetssikre den. Samtidig var jeg redd for nettopp det. Jeg hadde ikke forutsetninger for å vurdere om det jeg gjorde var riktig, og jeg fryktet at manglende forståelse ville gi et produkt av lav kvalitet. Det jeg ønsket å lære i dette emnet, var å få en økt forståelse av ulike oppgaver KI kan brukes til.

Mine oppgaver har gått fra PRD-en og UX-spesifikasjonen, via den felles malen og CSS-en, til steg 1 og storyene i steg 3. I tillegg har jeg gått gjennom flere av Mirandas og Elisabeths PR-er og gjennomført installasjonstesten.

Kvalitetssikrerrollen ble ikke helt slik jeg hadde sett for meg. I koden oppdaget jeg ikke feil selv. Det var gjennomgangene, utført av KI, som fant dem, og flere av dem ville jeg ikke sett på egen hånd. Når gjennomgangene fant noe, fulgte jeg stort sett KI-ens anbefaling om hva som skulle rettes og hva som kunne avvises. I ettertid tror jeg at jeg gjorde meg litt for avhengig av KI for å kontrollere KI. Grunnen var manglende egen forståelse. For å vurdere mer selv måtte jeg enten forstått koden bedre eller bedt KI forklare hvert funn, og det siste ville tatt mye tid i et prosjekt som allerede var tidkrevende. Likevel ser jeg en forskjell på da og nå. Hvis jeg startet på nytt i dag, ville jeg vært i stand til å ta flere av beslutningene selv. Det har tatt tid å komme dit.

Det samme gjaldt reviewene av Mirandas og Elisabeths PR-er, der jeg også brukte KI i stor grad. Før PR #74 gikk til review, fikk jeg beskjed fra KI om at den var stor, men KI anbefalte å beholde den slik, slik at all nødvendig informasjon var samlet og KI ikke måtte gjette. Elisabeth påpekte deretter at den var vanskelig å gå grundig gjennom. I ettertid ser jeg at rådet passet KI bedre enn menneskene som skulle lese den.

I designarbeidet og installasjonstesten var det annerledes. I designet vurderte vi produktet slik en bruker møter det, og tok valgene selv i gruppa, ut fra forslagene alle hadde kommet med. I installasjonstesten fulgte jeg README slik en sensor ville gjort, og oppdaget selv at beskrivelsen av testing med mock var utydelig og viste til mapper uten å lenke til dem. Der jeg kunne se produktet som en bruker, vurderte jeg selv. Der jeg måtte vurdere koden, lente jeg meg på KI.

Prosjektet har også endret hvordan jeg ser på KI. Jeg trodde KI først og fremst skulle skrive kode, men underveis lærte jeg at den var minst like nyttig til å planlegge, prioritere og fordele oppgaver. Jeg er fornøyd med at vi klarte å fullføre, men først og fremst med at jeg har lært så mye.

Hvis jeg skulle gjort prosjektet på nytt, ville jeg i større grad gjort egne vurderinger, fortsatt med KI som hjelp. Til andre i samme situasjon vil jeg si at det er en fordel å kunne noe programmering fra før. Men hvis målet er å lære, og ikke å lage et perfekt produkt i første runde, vil jeg anbefale å gå i gang likevel.

**Elisabeth Kirkeland Orlien**

[FYLLES INN AV ELISABETH: egne oppgaver, læring, kritiske erfaringer med KI, utfordringer og hva hun ville gjort annerledes.]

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
- [PR #16 – Førsteutkast til refleksjonsrapporten](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/16)
- [PR #46 – Arkitektur og teststrategi](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/46), [#47 – Modellkontrakt](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/47), [#48 – Mock-adapter](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/48)
- [PR #51 – Gap-analyse](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/51), [#59 – UX-oppfølging](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/59), [#72 – Svarlagring](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/72)
- [PR #53 – Kontoer](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/53), [#58 – Sikker testkonto](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58), [#62–64 – Økter og operasjoner](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/62), [#67–71 – Mirandas rettelser](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/67)
- **Åpne per 02.12:** [#77 – Redigering/kopiering](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/77), [#78/#82 – API og rettelser](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/82), [#80 – Kjerneflyttester](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/80), [#83 – Etterførte logger](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/83), [#84 – T-8/T-9](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/84). Disse er kilder til arbeid og *rapporterte* tester, ikke bevis for funksjonalitet på `main`.
- Sesjonslogger under `.logs/`; PRD og beslutningslogg under `_bmad-output/planning-artifacts/prds/`.
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)

**Flere vedlegg som bør samles før innlevering:** Fullstendige eller representative KI-prompts, dokumenterte rettelser av KI-forslag, skjermbilder av endelig app, gjennomførte testresultater og instruksjoner for å starte appen.

---

**Ordantall:** [Beregnes ved ferdigstilling]  
**Forventet lengde i malen:** 3 000–5 000 ord.  
**Merk:** Dette er et arbeidsutkast. Gruppa må korrigere felles «vi»-påstander hvis noen av medlemmene har andre erfaringer eller vurderinger.
