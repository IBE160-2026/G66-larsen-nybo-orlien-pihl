# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Status:** Arbeidsutkast til gruppegjennomgang, oppdatert 2. desember 2026\
**Innleveringsdato:** [FYLL INN SENERE]

> **Om dette utkastet:** Rapporten følger den utdelte malen. Dokumenterte hendelser er hentet fra prosjektets GitHub-historikk og sesjonslogger samt arbeidsprosessen som er gjennomgått. Felles vurderinger må gjennomgås av gruppa. `[FYLL INN SENERE]` markerer opplysninger og vurderinger som gjenstår.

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

**Status 2. desember.** På `main` (`2c1ea76`) er registrering, innlogging og utlogging, innlasting av CV, gap-analyse med svar og visning av generert søknadstekst på plass i mock-modus. Arbeidet i åpne PR-er og de gjenstående testene er beskrevet i 2.5. [README](../../README.md)

### 2.2 Arbeidsmetodikk

Vi har samarbeidet gjennom Teams, Git og GitHub, med separate branches, Pull Requests og felles vurdering før endringer legges i `main`. BMAD har vært brukt som rammeverk for å strukturere krav, beslutninger og videre planlegging. KI-assistenter har vært brukt til analyse, utkast, utvikling av prototyper, tekniske kontroller og forslag til forbedringer. Gruppa har beholdt ansvaret for de endelige beslutningene.

Arbeidsfordelingen har delvis fulgt selvstendige leveranser. Helle laget det første PRD-utkastet. Miranda kvalitetssikret og konkretiserte dette, særlig med tanke på testbarhet, KI-ærlighet og håndtering av feil, og foreslo løsninger på ni åpne spørsmål. Elisabeth laget en tidlig klikkbar UX-prototype og bidro med fiktive testpar og samordning av PRD-arbeidet. Etter en ny gjennomgang fra faglærer ble PRD-en ytterligere forenklet, med tydeligere prioritering og mer realistiske rammer.

I den videre designfasen laget Miranda tre ulike visuelle konsepter: Stegvis veiviser, Premium/Editorial og Moderne/Bold. Hun laget også supplerende testdata for krav om politiattest, annonser uten tydelige krav og tekstbaserte PDF-varianter av fiktive CV-er. Begge bidragene ble publisert i egne Pull Requests for gjennomgang. [FYLL INN SENERE: Helles og Elisabeths tilsvarende designbidrag og endelig arbeidsfordeling.]

Etter planleggingsfasen fikk oppgavene egne GitHub-issues med eier, frist, krav, tester og avhengigheter. Implementeringen ble delt i epics og stories med akseptansekriterier. Ved kryssgjennomgang ble flere rettelser lagt i egne PR-er mot grenen som inneholdt funksjonen. Elisabeth kunne dermed gjennomgå testkontorettelsen før den fulgte kontoarbeidet inn i `main`. Tilsvarende ble økt- og modellrettelsene gjennomgått på Helles grener. Miranda brukte separate Git-worktrees til review, rettelser og lokal integrasjon mot oppdatert `main`. Da kunne hun prøve hvordan endringene virket sammen mens de opprinnelige arbeidskopiene var tilgjengelige. [PR #43](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/43) · [PR #45](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/45) · [PR #58](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58) · [PR #67](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/67)–[PR #69](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/69)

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

**Teknologi i appen.** FastAPI med Python 3.12 og Uvicorn på serveren. Jinja-maler, CSS og JavaScript gir brukergrensesnittet. pypdf leser tekstbaserte PDF-er. SQLite lagrer kontoer med e-post og Argon2id-hash av passordet. Søknadsarbeidet ligger i en midlertidig økt i serverminnet. `uv` låser avhengighetene og brukes til oppstart, pytest og Ruff. Mock er standard på `main`. OpenAI er leverandøren det arbeides mot i #36. [README](../../README.md) og [avhengigheter](../../pyproject.toml)

### 2.4 Utviklingsfaser

**Fase 1 – Planlegging og krav.** Først ble Product Brief utarbeidet og justert etter faglærers tilbakemeldinger. PRD-en ble deretter utviklet med brukerreise, funksjonskrav FR-1–FR-30, ikke-funksjonelle krav, suksessmål og testopplegg. Miranda videreførte Helles utkast, konkretiserte krav og laget en endringsoversikt. Ni åpne spørsmål ble formulert som forslag, ikke feilaktig presentert som gruppevedtak. Etter faktisk godkjenning ble de innarbeidet i PRD-en.

**Fase 2 – Kvalitetssikring og revisjon.** Faglærer ga formativ tilbakemelding: Dokumentet var gjennomarbeidet, men kunne bli for detaljert og ressurskrevende. Gruppa forenklet blant annet regelen for endret CV/annonse, presiserte grenser, reserveregel for ekte KI-tester og skilte tydeligere mellom obligatoriske og ønskelige enkeltpunkter. Dette demonstrerte forskjellen mellom å skrive mange krav og å ha en gjennomførbar prosjektplan.

**Fase 3 – UI/UX-konsepter.** Først laget Miranda en klikkbar prototype med omfattende simulert brukerflyt. Etter å ha gjennomgått undervisningen om konseptvalg innså hun at oppgaven på det stadiet først og fremst gjaldt visuell utforskning. Hun endret derfor instruksjonen til Codex og laget to ytterligere, hovedsakelig statiske uttrykk, med samme eksempelinnhold som første konsept. Sammenligningssiden gjorde det mulig å studere de tre variantene side ved side. Premium/Editorial ble Mirandas foreløpige favoritt. Gruppa samlet designbidragene i et felles forslag og beskrev retningen og brukerflyten i `DESIGN.md` og `EXPERIENCE.md`. [PR #19](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/19) og [PR #49](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/49)

**Fase 4 – Testforberedelser.** Miranda laget en separat leveranse med fire tekstbaserte PDF-er, to T-8-scenarioer, T-9 med seks varianter, fasiter, kildehasher, sporbarhetsmatrise og kontrollskript. Kontrollene bekreftet blant annet gyldig JSON, ordrette CV-sitater og riktig uttrekk av norsk PDF-tekst. Dette er validering av *testmateriale*; appens egen PDF-leser, modellkvalitet, installasjon og ende-til-ende-flyt er ikke verifisert av disse kontrollene.

**Fase 5 – Arkitektur og implementering.** Den felles arkitekturen beskrev blant annet skillet mellom kontolagring, økttilstand og modellkjøring. Miranda laget modellkontrakten med JSON-eksempler for analyse, helt søknadsutkast og formuleringsforslag. Etter Helles og Elisabeths gjennomgang ble kontrakten presisert med versjon, feilformat og et eksempel som bevarer «Jeg har ikke førerkort». Kravet beholder statusen «mangler», mens svaret registreres som gitt. Det viser hvordan appen kan ta hensyn til svaret uten å endre hva CV-en dokumenterer. Parser og lokale sjekker validerte eksemplene mot fasiten og kildene. [PR #46](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/46) · [PR #47](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/47)

Miranda bygget så modellgrensesnittet og mock-adapteren med faste svar for fire fiktive CV-er med tilhørende annonser. Andre tekster får et tydelig merket, fiktivt eksempel. Helles forslag om å sammenligne ordsekvenser gjorde adapteren mer tolerant for linjeskift fra PDF. Miranda beholdt samtidig kravet om at hvert fasitsitat må finnes ordrett. I steg 2 kontrollerer serveren hele analysen før visning, avviser den hvis et sitat er ugyldig og holder ansettelsesvilkår utenfor opptellingen av kompetansekrav. Etter review viser appen hvilke demosvar mock kan bruke. Andre svar beholdes som brukerens egne opplysninger, og appen forteller når de er utelatt fra teksten. [PR #48](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/48) · [PR #51](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/51) · [PR #59](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/59)

**Fase 6 – Sperret API-integrasjon.** Miranda jobbet med en adapter for analyse og tekst, varsel før første utsending og simulert budsjettsperre. I review påpekte Elisabeth at «Kostnadsgrensen er nådd» kunne vises selv med null forbruk fordi transporten var deaktivert. Miranda skilte meldingene for stengt transport, utilstrekkelig bekreftet budsjett og uavklart kostnadsdekning. Hun forenklet budsjettkoden og beholdt prosesslås og reservasjoner fordi en teller i minnet alene ikke dekker avstemming ved omstart eller mellom maskiner. Begge PR-ene er åpne, og den verifiserte flyten bruker falsk transport. [PR #78](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/78) · [PR #82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/82)

### 2.5 Funksjoner og teststatus 2. desember

| Status | Hva vi har grunnlag for å si |
|---|---|
| Implementert på `main` | Felles sideramme, konto og mock-testbruker, midlertidig arbeidsområde med øktutløp, innlimt CV eller TXT/tekstbasert PDF og innlimt annonse. Brukeren bekrefter tittel og arbeidsgiver, får gap-analyse med kontrollerte sitater, kan lagre frivillige svar og se et helt utkast eller formuleringer med «Teksten bygger på». [README](../../README.md) · [PR #53](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/53) · [PR #66](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/66) · [PR #72](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/72) · [PR #74](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/74) |
| Dokumenterte kjøringer under utviklingen | Rettelsen for testkonto rapporterte tre regresjonstester som feilet før og besto etter retting. Sluttkontrollen av steg 1 rapporterte 546 beståtte pytest-tester på rettelsesgrenen og hodeløs Edge ved 1024 og 1440 px. Den dekket blant annet innlogging, TXT/PDF, analyse og utlogging. De kjøringene gjelder versjonene i de respektive PR-ene. [PR #58](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58) · [PR #71](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/71) |
| Implementert i åpne PR-er | Redigering, kopiering og lagring i steg 3 (#77), stegbytte som øktaktivitet og fokusflytting (#75), sperret API-integrasjon (#78/#82), utvidede T-8/T-9-scenarioer i mock (#84) og automatiserte tester av kjerneflyten (#80). [PR #75](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/75) · [PR #77](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/77) · [PR #78](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/78) · [PR #80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/80) · [PR #82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/82) · [PR #84](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/84) |
| Rapporterte kjøringer og funn i åpne PR-er | Testrapporten i #80 dokumenterer 24 mock-kombinasjoner gjennom FastAPI TestClient og 679 beståtte totalt på Elisabeths gren. Miranda gjennomgikk diffen og godkjente story 5.1 uten å kjøre testene på nytt. T-8/T-9-oppfølgingen rapporterte 681 beståtte pytest-tester og Edge-kontroller av blant annet tvetydige stillingsfelt, fokus, svargrense og simulert øktutløp. API-oppfølgingen rapporterte 684 beståtte i en lokal integrasjonskopi, med falsk transport. Gjennomgangen av #77 fant en mulig risiko for tapt redigering ved rask omlasting. Mirandas gjennomgang ble stanset før en full pytest- og nettleserkjøring kunne bekreftes. [Testrapporten i #80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/f5eb293988d3c050825b94dcd7baa426e87e0574/_bmad-output/implementation-artifacts/testrapport.md) · [PR #80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/80) · [PR #84](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/84) · [PR #82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/82) · [PR #77](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/77) |
| Planlagt og gjenstående | Fullfør kjerneflyten fra innlogging til kopiert tekst med alle fire testparene, inkludert feilinput, gjentatte handlinger, tastatur, synlig fokus og manuell skjermleser ved 1024 og 1440 px. Verifiser rask omlasting etter redigering, samspill mellom åpne PR-er og installasjon på en annen PC fra README. Før ekte modelltesting må oppstart, avstemming og transportfrist verifiseres og første betalte kjøring godkjennes. Deretter gjenstår blant annet T-2 om sitatenes relevans og de avtalte modellrundene innenfor 100 kr. [#33](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/33) · [#34](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/34) · [#37](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/37) · [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38) · [#40](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/40) |

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1 – Git-konflikter i PRD-arbeidet.** Helle og Miranda arbeidet på forskjellige branches med dokumenter som hadde samme stier. Dette gjorde automatisk sammenslåing vanskelig, og Miranda var særlig opptatt av å ikke overskrive de andres arbeid. Vi sammenlignet endringer og historikk og lot en samlet PRD-branch kombinere bidragene kontrollert. KI-verktøy hjalp med kommandoer og analyse, men menneskene måtte forstå og godkjenne resultatet. Lærdommen var at en Pull Request er et forslag, ikke det samme som å endre `main`.

**Utfordring 2 – Manglende BMAD-konfigurasjon.** `bmad-build` stoppet med `HALT: missing config value communication_language`. Codex undersøkte oppsettet, og vi la inn `communication_language = "Norwegian Bokmål"` i `_bmad/custom/config.toml`. Da testarbeidet startet på en branch uten rettelsen, kom feilen tilbake. Vi brukte `git cherry-pick` for å hente inn den allerede testede rettelsen i stedet for å improvisere en ny. Deretter ble BMAD-renderingen verifisert med exitkode 0. Dette viste betydningen av å forstå hvilke commits en branch faktisk inneholder.

**Utfordring 3 – Feil i KI-generert prototypekode.** Under utvikling av visuelle konsepter oppdaget kontrollarbeidet at en CSS-selektor også kunne skjule selve siden ved navigasjon. Selektoren ble avgrenset til aktuelle seksjoner, og kontrollverktøyet ble utvidet for å oppdage blanke skjermbilder. Etter retting rapporterte Codex 93 beståtte nettleserkontroller. Det viser hvorfor faktisk testing er viktig selv når KI rapporterer at en løsning er ferdig.

**Utfordring 4 – Testkonto og ordinære kontoer.** En KI-assistert kryssgjennomgang av #53 pekte på at appen kunne slette en ordinær konto ved oppstart i API-modus hvis e-postadressen samsvarte med testdataene. Tre regresjonstester gjorde det mulig å se konsekvensene før retting. Testidentiteten ble flyttet til serverminnet i mock-modus, og ordinære kontoer fikk forrang ved adressekollisjon. En eldre database med uavklart kontoopphav stanser API-oppstart og beholdes uendret. Rettelsen ble gjennomgått i en egen PR mot kontogrenen. [PR #53](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/53) · [PR #58](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58)

**Utfordring 5 – Øktutløp og samtidige handlinger.** Gjennomgangene avdekket at bakgrunnsrydding, oppslag og brukerforespørsler måtte samordnes. Øktregisteret ble låst, ryddingen kunne fortsette etter en feil, og utløpsmeldingen ble knyttet til den faktiske økten. Øktbundne skjemaer krever aktiv økt og gyldig CSRF-token, som beskytter mot innsending fra en annen nettside. Modellarbeidet fikk en kontroll av økt og revisjon ved start og ved retur. Samtidige forsøk på samme handling deler operasjon, og et sent svar kan avvises hvis økten eller grunnlaget er endret. Testene styrte rekkefølgen på rydding, retur og duplikatforespørsler. Midlertidige kodeendringer i testkopien viste at regresjonstestene slo ut når en beskyttelse ble svekket. [PR #67](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/67) · [PR #68](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/68) · [PR #69](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/69)

### 3.2 Samarbeidsutfordringer

Parallelt KI-assistert arbeid gjør det mulig å produsere mye raskt, men gjør også kommunikasjon og versjonsstyring viktigere. Vi måtte avklare hvem som eide hvilke utkast, hva som var godkjente beslutninger, og når andre kunne merge. Vi brukte separate branches, PR-beskrivelser, Teams-godkjenninger og sesjonslogger for å gjøre prosessen synlig. Samtidig opplevde vi at uregistrerte lokale filer og endringer på forskjellige branches gjorde Git vanskelig å orientere seg i. [FYLL INN SENERE: Gruppas samlede vurdering av koordinering og eventuelle forbedringer i arbeidsfordeling.]

### 3.3 KI-spesifikke utfordringer

KI foreslo tidvis mer omfattende løsninger enn vi trengte. Første UX-konsept ble en nesten full brukerflytsimulering, selv om oppgaven i forelesningen var å utforske visuelle konsepter. Ved å endre instruksjonene fikk vi et mer relevant sammenligningsgrunnlag. På samme måte viste PRD-gjennomgangen at mange presise krav også kan gjøre prosjektet mindre realistisk å bygge. Dette er eksempler på at riktig teknisk svar ikke nødvendigvis er riktig *prosjektvalg*.

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet.** KI hjalp oss med å formulere testbare krav, lage alternative utforminger, produsere fiktive testfiler og kontrollere formelle detaljer. Oppgaver som manuell bygging av flere PDF-varianter eller gjentatte layoututkast kunne utføres raskere og mer systematisk.

**Læring og forståelse.** ChatGPT fungerte som en veileder i Git ved at kommandoene ble forklart én om gangen. Miranda lærte gradvis forskjellen på `fetch`, `merge`, `cherry-pick`, `push` og Pull Requests. Oppgaven ble ikke bare gjennomført; det ble også lettere å forstå hvorfor feil oppsto og hvordan man kunne redusere risikoen for å påvirke andre.

**Kvalitet på kode og dokumentasjon.** KI bidro med strukturerte krav, testkoblinger og automatiske kontroller. Når en test fant en feil, kunne KI foreslå en rettelse og kjøre kontrollene på nytt. Samtidig er verktøyets egen oppsummering ikke nok som bevis: Vi må kunne vise til de faktiske kontrollene og deres avgrensninger.

**Gjennomgang med motspørsmål.** I steg 1 ble et KI-funn om ulåst øktregister lagt til side etter at Miranda sjekket den integrerte versjonen og fant at låsingen var med. Andre funn ble bekreftet med styrte prøver. En treg filinnlesing kunne overskrive nyere CV-tekst, og siste PDF-side kunne passere fristen. Rettelsene ble fulgt av tester for økt, revisjon og tidsavbrudd. Gjennomgangen fikk verdi fordi hvert funn ble kontrollert mot koden og versjonen det gjaldt. [PR #70](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/70) · [PR #71](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/71) · [Mirandas verifiseringslogg](../../.logs/miranda-larsen/991-2026-12-01-08-47-36-verifisering-pr66.md)

Testrapporten viser også at et KI-utkast til en test forventet ny analyse etter at søknadsteksten var laget. Appen avviste handlingen. Da Elisabeth sjekket FR-21, viste det seg at grunnlaget skulle være låst på dette tidspunktet. Hun flyttet kontrollen av uendret analyse til før grunnlaget låses og la inn en egen kontroll av låsen. En feilet test kan dermed være en anledning til å sjekke både kravet og testens forventning. [Testrapporten i #80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/f5eb293988d3c050825b94dcd7baa426e87e0574/_bmad-output/implementation-artifacts/testrapport.md)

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

Supersøker håndterer potensielt sensitive opplysninger i CV-er. Derfor har vi valgt å bruke fiktive personer, stillingsannonser og CV-er i prosjektdataene. PRD-en krever midlertidig behandling av dokumentopplysninger, kontroll av brukertilgang og tydelig varsel før opplysninger sendes til ekstern modell. API-nøkler skal ikke lagres i versjonskontroll. På `main` lagres arbeidsdata i serverøkten. Gjennomgangene dokumenterer tester av øktutløp, sletting, token og testkonto. Leverandørvarselet og kontrollen før utsending er prøvd med fiktive data og falsk transport i API-grenen. Det gjenstår å teste den reelle leverandørflyten. [PR #58](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58) · [PR #67](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/67) · [PR #68](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/68) · [PR #78](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/78) · [PR #82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/82)

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

KI-generert kode må vurderes med tanke på lesbarhet og vedlikehold. Vi har forsøkt å holde selvstendige leveranser adskilt, for eksempel UX-konsepter i Mirandas mappe og nye testdata under `tests/testgrunnlag/`. Det reduserer risikoen for at eksperimenter påvirker felles filer. Oppdagelsen og rettingen av CSS-feilen viste også at små tekniske detaljer kan få store konsekvenser for brukeropplevelsen. Modellgrensesnittet og serverens validering har ulike oppgaver. Adapteren leverer rådata, mens serveren kontrollerer sitater og bygger kildeoversikten fra de bekreftede opplysningene. I gap-analysen ble forslaget om å godta variasjoner i blanktegn tilpasset. Serveren må finne ett entydig sammenhengende treff og vise utdraget slik det står i CV-en. Det gjør at visningen kan bevare originale linjeskift og at tvetydige sitater blir avvist. [PR #47](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/47) · [PR #51](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/51) · [PR #74](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/74)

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

Da jeg gikk fra PRD til modellkontrakten, fikk jeg et konkret eksempel på hvor mye som ligger i ett felt. Helle og Elisabeth gjennomgikk JSON-eksemplene, og jeg la inn et søknadsutkast der brukeren svarer «Jeg har ikke førerkort». Da kunne vi se at brukeren hadde svart, samtidig som kravet fortsatt sto som «mangler». Jeg sjekket sitatene mot den fiktive CV-en. Da jeg bygde mock-adapteren og gap-analysen, kunne jeg bruke de samme eksemplene til å sjekke hva appen faktisk viste og hva den avviste.

I gjennomgangen av testkontoen ble en mulig feil veldig konkret da tre tester feilet før rettelsen og besto etterpå. En av dem viste at en vanlig konto kunne bli slettet fordi den hadde samme adresse som testkontoen. Senere, med økter og modellkall, måtte testene også styre hva som skjedde først. Hva skjer hvis økten utløper mens appen venter, eller to forsøk kommer samtidig? I gjennomgangen av steg 1 la jeg bort et KI-funn om manglende låsing etter at jeg sjekket koden i den integrerte versjonen. Andre funn kunne vi gjenskape og rette. For meg ble det en konkret måte å bruke KI på. Jeg kunne ta et forslag på alvor og fortsatt spørre hvilken kodeversjon og hvilken test som støttet det.

Da Elisabeth gjennomgikk API-arbeidet, pekte hun på at feilmeldingen om oppbrukt budsjett var misvisende når transporten var stengt. Jeg endret meldingen og forenklet budsjettkoden. Jeg beholdt kontrollene rundt omstart og avstemming fordi en teller i minnet ville mistet den informasjonen. Jeg brukte et eget arbeidsområde for rettelsen og en lokal kopi for å prøve den sammen med `main`. Der kunne jeg teste samtykke og kostnadssperre med falsk transport. Ekte modellkjøring gjenstår, blant annet for å vurdere om sitatene modellen velger faktisk er relevante.

Jeg opplever foreløpig KI som et nyttig læringsverktøy, særlig når jeg får stille spørsmål og gjøre kontroller underveis. Samtidig ser jeg risikoen for å bli passiv dersom KI gjør alt automatisk. Mitt mål videre er å bli tryggere på å vurdere kode, tester og tekniske valg selv, slik at jeg ikke bare kan vise frem et resultat, men også forklare hvordan og hvorfor det ble til.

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
- [Mirandas sesjonslogger](../../.logs/miranda-larsen/), [etterførte reviewlogger til gjennomgang](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/83) og [PRD med beslutningslogg](../../_bmad-output/planning-artifacts/prds/).
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)

**Flere vedlegg som bør samles før innlevering:** Fullstendige eller representative KI-prompts, dokumenterte rettelser av KI-forslag, skjermbilder av endelig app, gjennomførte testresultater og instruksjoner for å starte appen.

---

**Ordantall:** [Beregnes ved ferdigstilling]  
**Forventet lengde i malen:** 3 000–5 000 ord.  
**Merk:** Dette er et arbeidsutkast. Gruppa må korrigere felles «vi»-påstander hvis noen av medlemmene har andre erfaringer eller vurderinger.
