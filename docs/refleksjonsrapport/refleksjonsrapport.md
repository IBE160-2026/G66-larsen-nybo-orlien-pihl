# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Status:** Arbeidsutkast oppdatert per 07.12.2026 – til felles gjennomgang, ikke endelig godkjent  
**Innleveringsdato:** 15.12.2026 (gruppas mål 14.12; intern frist for komplett mock-versjon på `main` er 07.12)

> **Om dette utkastet:** Rapporten følger den utdelte malen og er oppdatert med verifiserte GitHub-hendelser til og med 4. desember 2026. Opplysninger fra `main`, åpne PR-er, review og sesjonslogger er holdt atskilt. Testtall som står i PR-beskrivelser, er *rapporterte resultater fra de aktuelle grenene*, ikke nye testkjøringer for denne rapporten. Dette er ikke en felles godkjent sluttrapport. Helle og Elisabeth må kontrollere felles «vi»-formuleringer og skrive sine personlige refleksjoner. `[FYLL INN SENERE]` betyr at opplysninger fortsatt mangler eller skal bekreftes.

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

**Status ved dette utkastet (04.12):** Arkitektur og teststrategi (PR #46), modellkontrakten (#47), kontoer og innlogging, de tre appstegene og en deterministisk mock-modus er integrert på `main`. Brukeren kan nå redigere og kopiere tekst i steg 3 (#77), og mock-kjerneflyten og T-8/T-9 har automatiserte tester (#80, #84 og #100). API-adapteren, leverandørvarselet og den **simulerte** budsjettsperren ble merget i #78, mens de isolerte HTTPS-testene fortsatt ligger som utkast i #99. Ingen ekte OpenAI-kall eller betalte modelltester er gjennomført. Manuelle tilgjengelighetstester, installasjon på en annen PC og felles sluttdokumentasjon gjenstår.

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

Mock-adapteren er lokal og deterministisk og gjør ikke betalte kall. Responses-adapteren med leverandørvarsel og simulert budsjettsperre er merget i #78, men den ordinære appstarten har fortsatt ingen autorisert betalt transport. HTTPS-prosessen i #99 er merget i `main`, men er ikke aktivert i serverens ordinære oppstart. ReportLab ble brukt tidligere til produksjon av fiktivt PDF-testmateriale, ikke som en nødvendig komponent i appens kjøring.

### 2.4 Utviklingsfaser

**Fase 1 – Planlegging og krav.** Først ble Product Brief utarbeidet og justert etter faglærers tilbakemeldinger. PRD-en ble deretter utviklet med brukerreise, funksjonskrav FR-1–FR-30, ikke-funksjonelle krav, suksessmål og testopplegg. Miranda videreførte Helles utkast, konkretiserte krav og laget en endringsoversikt. Ni åpne spørsmål ble formulert som forslag, ikke feilaktig presentert som gruppevedtak. Etter faktisk godkjenning ble de innarbeidet i PRD-en.

**Fase 2 – Kvalitetssikring og revisjon.** Faglærer ga formativ tilbakemelding: Dokumentet var gjennomarbeidet, men kunne bli for detaljert og ressurskrevende. Gruppa forenklet blant annet regelen for endret CV/annonse, presiserte grenser, reserveregel for ekte KI-tester og skilte tydeligere mellom obligatoriske og ønskelige enkeltpunkter. Dette demonstrerte forskjellen mellom å skrive mange krav og å ha en gjennomførbar prosjektplan.

**Fase 3 – UI/UX-konsepter.** Først laget Miranda en klikkbar prototype med omfattende simulert brukerflyt. Etter å ha gjennomgått undervisningen om konseptvalg innså hun at oppgaven på det stadiet først og fremst gjaldt visuell utforskning. Hun endret derfor instruksjonen til Codex og laget to ytterligere, hovedsakelig statiske uttrykk, med samme eksempelinnhold som første konsept. Sammenligningssiden gjorde det mulig å studere de tre variantene side ved side. Premium/Editorial ble Mirandas foreløpige favoritt. Gruppa skal velge samlet retning før endelig `design`- og `experience`-dokumentasjon.

**Fase 4 – Testforberedelser.** Miranda laget en separat leveranse med fire tekstbaserte PDF-er, to T-8-scenarioer, T-9 med seks varianter, fasiter, kildehasher, sporbarhetsmatrise og kontrollskript. Kontrollene bekreftet blant annet gyldig JSON, ordrette CV-sitater og riktig uttrekk av norsk PDF-tekst. Dette er validering av *testmateriale*; appens egen PDF-leser, modellkvalitet, installasjon og ende-til-ende-flyt er ikke verifisert av disse kontrollene.

**Fase 5 – Arkitektur, kontrakt og implementering (24. november–4. desember).** I PR #46 ble FastAPI/Jinja2, SQLite for kontoer og RAM for øktdata dokumentert sammen med teststrategien. Miranda laget eksempler på analyse og begge tekstvalg i modellkontrakten (#47). Etter review ble blant annet et negativt svar, entydige krav-ID-er, kravtekst og kontraktversjon 1 tatt inn. PR #48 implementerte et felles modellgrensesnitt og en deterministisk mock-adapter for fire fiktive testpar. I #51 utviklet Miranda servervalidering av gap-analysen, ordrette CV-sitater, ansettelsesvilkår og valgfrie svar. #59 fulgte opp UX og hjelpetekst. Helles og Elisabeths leveranser ble integrert gjennom blant annet #53, #62–64, #66 og #74. PR #72 (automatisk svarlagring i steg 2) var Mirandas bidrag. Stegbytte, redigering og kopiering (#75 og #77) samt støtte for T-8/T-9 (#84) er nå merget i `main`.

**Fase 6 – Kodegjennomgang og regresjon.** Mirandas review av testkontoen førte til PR #58; gjennomgang av økter, CSRF, samtidige operasjoner og steg 1 førte til separate rettelser (#67–71). Disse PR-ene dokumenterer målrettede tester, mutasjonsprøver og nettleserkontroller. PR #72 implementerte automatisk svarlagring i steg 2. Elisabeths #80 testet 24 kombinasjoner av mock-kjerneflyten og ble senere merget. T-8/T-9 i #84 er også merget. Ved den lokale integrasjonen av #84 med den godkjente API-grenen #78 besto **875 pytest-tester**, med åtte forventede Unix-spesifikke hopp på Windows; Ruff-kontroll og formatering besto. Disse resultatene gjelder den oppgitte integrasjonskjøringen, ikke en ny test av siste `main` etter samtlige etterfølgende merges. Nettlesertestene i #100 ble merget 04.12. **Felles kvalitetssikring av `main`, 07.12:** På commit `953e24a` besto 887 pytest-tester, mens åtte Unix-spesifikke tester ble hoppet over på Windows. Ruff-kontroll besto, og 54 filer var riktig formatert. Resultatet ble dokumentert i issue #40; dette erstatter ikke en uavhengig installasjonstest etter README.

**Fase 7 – API-forberedelser og gjenstående kvalitetssikring.** API-adapteren, leverandørvarselet og den simulerte budsjettsperren ble først gjennomgått i #78/#82 og deretter merget til `main` 04.12 etter Helles godkjenning. Ekte modelltransport er fortsatt deaktivert. Isolert HTTPS-transport med tidsbegrenset underprosess ble godkjent og merget i #99 den 6. desember etter testing med falske arbeidere. Den er fortsatt ikke koblet til den ordinære appstarten. PR #122, #124, #137 og #139 er testet på egne grener, men var fortsatt åpne per 7. desember. Prosessbundet oppstart, sikkerhet rundt personopplysninger, reelle priser, budsjettavstemming og T-2/#38 må gjennomgås før ekte modelltest. Manuell tilgjengelighetskontroll (#37), ren installasjon etter README (#40), sluttsjekk (#42) og endelig felles refleksjon (#41) gjenstår.

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1 – Git-konflikter i PRD-arbeidet.** Helle og Miranda arbeidet på forskjellige branches med dokumenter som hadde samme stier. Dette gjorde automatisk sammenslåing vanskelig, og Miranda var særlig opptatt av å ikke overskrive de andres arbeid. Vi sammenlignet endringer og historikk og lot en samlet PRD-branch kombinere bidragene kontrollert. KI-verktøy hjalp med kommandoer og analyse, men menneskene måtte forstå og godkjenne resultatet. Lærdommen var at en Pull Request er et forslag, ikke det samme som å endre `main`.

**Utfordring 2 – Manglende BMAD-konfigurasjon.** `bmad-build` stoppet med `HALT: missing config value communication_language`. Codex undersøkte oppsettet, og vi la inn `communication_language = "Norwegian Bokmål"` i `_bmad/custom/config.toml`. Da testarbeidet startet på en branch uten rettelsen, kom feilen tilbake. Vi brukte `git cherry-pick` for å hente inn den allerede testede rettelsen i stedet for å improvisere en ny. Deretter ble BMAD-renderingen verifisert med exitkode 0. Dette viste betydningen av å forstå hvilke commits en branch faktisk inneholder.

**Utfordring 3 – Feil i KI-generert prototypekode.** Under utvikling av visuelle konsepter oppdaget kontrollarbeidet at en CSS-selektor også kunne skjule selve siden ved navigasjon. Selektoren ble avgrenset til aktuelle seksjoner, og kontrollverktøyet ble utvidet for å oppdage blanke skjermbilder. Etter retting rapporterte Codex 93 beståtte nettleserkontroller. Det viser hvorfor faktisk testing er viktig selv når KI rapporterer at en løsning er ferdig.


**Utfordring 4 – Testkonto og bevaring av data.** I gjennomgangen av konto-PR #53 ble det oppdaget at den opprinnelige KI-assisterte løsningen kunne la en mock-testkonto kollidere med en vanlig konto og risikere å slette denne. Det fantes også risiko for demoidentitet i API-modus. Tre regresjonstester viste svakheten før rettingen. PR #58 flyttet demoidentiteten til RAM, ga ordinær konto forrang og lot ukjente eldre databaser være urørt. Dette var en viktig påminnelse om at et praktisk testoppsett også kan være en sikkerhets- og datarisiko.

**Utfordring 5 – Økter og samtidige modelloperasjoner.** Review av #62–64 og steg 1 i #66 viste at automatisk opprydding, CSRF og samtidige forespørsler måtte fungere sammen. PR #67–69 sikret låsing av øktregister, opprydding, aktiv økt og riktig engangs-ID ved «Prøv igjen». I #70–71 ble det blant annet hindret at et tregt PDF-uttrekk eller sent modellsvar erstattet nyere data, og feil ved tidsavbrudd fikk kontrollert retry. Her måtte kode fra forskjellige grener integreres uten å miste hverandres sikkerhetstiltak. Testene var en del av rettelsene, ikke et etterfølgende pyntetrinn.

**Utfordring 6 – Et API-forslag er ikke en godkjent betalt integrasjon.** I #78 ble API-oppsettet prøvd med falsk transport. Elisabeth påpekte blant annet en misvisende feiltekst som kunne gi inntrykk av at ekte modellkall var tilgjengelige. #82 rettet meldingene, fjernet ubrukt transportkode og beholdt konservativ budsjetthåndtering. Etter integrasjonstester og Helles review ble #78 merget i `main` 04.12. Dette gjør ikke løsningen betalingsklar: gjennomgangen avdekket også personverntilfeller som må håndteres før #38, og HTTPS-prosessen i #99, nå merget i `main`, er fortsatt ikke koblet til serveren.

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

API-modusen krever leverandørvarsel, serveroppbevart nøkkel og konservativ kostnadskontroll. Hemmeligheter som API-nøkler skal holdes utenfor Git; en eventuell `.env.example` kan bare inneholde plassholdere. API-adapteren og den simulerte budsjettsperren er merget på `main` i #78, men betalt modelltransport er fortsatt deaktivert. Dette er ikke dokumentasjon på en fullstendig sikkerhetsrevisjon: ekte nettverkstransport, personvernhåndtering, budsjett i godkjent driftsoppsett og full tilgjengelighetskontroll er ikke ferdig verifisert. [FYLL INN VED SLUTTKONTROLL: faktisk gjennomførte tester av tilgangskontroll og sletting, med commit og resultat.]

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

Arbeidet med Supersøker har lært meg at KI-assistert programmering krever mer enn å få generert kode. Jeg må forstå hvorfor en løsning er valgt, hvilke krav den skal oppfylle, og hvordan jeg kan kontrollere at den faktisk virker. I starten var jeg usikker på Git og redd for å påvirke de andres arbeid. Jeg valgte derfor å arbeide trinnvis og kontrollere hver kommando. Etter hvert ble jeg tryggere på branches, worktrees, commits og Pull Requests. Jeg har spesielt lært at en vellykket test på én gren ikke dokumenterer at samme kode er trygg på `main`.

Jeg bidro tidlig til PRD-en ved å konkretisere testbare krav og avklare forskjellen mellom manglende dokumentasjon og manglende kompetanse. Jeg laget også UX-konsepter og fiktive CV-er, annonser og fasiter. Først bestilte jeg en altfor omfattende, klikkbar prototype. Da jeg sammenlignet resultatet med målet for oppgaven, justerte jeg instruksjonen og fikk mer relevante designalternativer. Det lærte meg å vurdere om KI har løst *riktig problem*, ikke bare produsert et imponerende resultat.

I implementeringen arbeidet jeg blant annet med modellkontrakt, gap-analyse, svarlagring og kvalitetssikring av andres kode. Gjennomgangen av testkontoen viste at en tilsynelatende praktisk løsning kunne risikere å påvirke ordinære brukerkontoer. Jeg lærte å lage regresjonstester som først demonstrerer feilen og deretter viser at en rettelse virker, uten å endre andre gruppemedlemmers arbeidsgrener.

Det siste API-arbeidet har gjort ansvaret tydeligere. Jeg bidro til leverandørvarsel, kostnadssperre, isolert HTTPS-transport og kontroll av serveroppstart. Vi testet med fiktive data og lot ekte modellkall forbli sperret. Jeg opprettet en egen API-konto og kjøpte forhåndsbetalt kreditt, men lærte at tilgjengelig kreditt ikke betyr at programmet har fått godkjenning til å bruke den. Prisgrunnlag, personvern og uavhengig gjennomgang må være på plass først.

Et konkret eksempel på kritisk KI-bruk kom i arbeidet med CV-rensing. Tester var grønne, men Helles gjennomgang fant nye tilfeller der adresser eller navn kunne lekke. Vi endret reglene og la til flere tester. Jeg valgte å prioritere personvern når en linje både kunne ligne på en adresse og en erfaringsopplysning. Det kunne fjerne relevant informasjon, men en opplysning som allerede er sendt til en ekstern modell, kan ikke trekkes tilbake.

Den viktigste lærdommen min er derfor at KI er en god læringspartner, men ikke en erstatning for egen vurdering. Neste gang ville jeg samlet avhengige endringer tidligere og brukt færre parallelle PR-er. Jeg vil bli bedre til å forklare koden selv, stille spørsmål ved KI-forslag og dokumentere både tester og begrensninger ærlig.

**Helle Hoggen Nybø**

[FYLLES INN AV HELLE: egne oppgaver, læring, kritiske erfaringer med KI, utfordringer og hva hun ville gjort annerledes.]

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
- **Status oppdatert 04.12:** [#75](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/75), [#77](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/77), [#78/#82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/78), [#80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/80), [#83](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/83), [#84](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/84) og [#100](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/100) er merget. [#99](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/99) ble merget 06.12 etter gjennomgang. [#122](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/122), [#124](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/124), [#137](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/137), [#139](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/139) og denne #86 var fortsatt åpne per 07.12. Dokumenterte testresultater fra tidligere grener er ikke automatisk sluttresultater på `main`.
- Sesjonslogger under `.logs/`; PRD og beslutningslogg under `_bmad-output/planning-artifacts/prds/`.
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)

**Flere vedlegg som bør samles før innlevering:** Fullstendige eller representative KI-prompts, dokumenterte rettelser av KI-forslag, skjermbilder av endelig app, gjennomførte testresultater og instruksjoner for å starte appen.

---

**Ordantall:** [Beregnes ved ferdigstilling]  
**Forventet lengde i malen:** 3 000–5 000 ord.  
**Merk:** Dette er et arbeidsutkast. Gruppa må korrigere felles «vi»-påstander hvis noen av medlemmene har andre erfaringer eller vurderinger.
