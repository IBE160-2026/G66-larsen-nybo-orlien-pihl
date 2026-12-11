# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Status:** Arbeidsutkast oppdatert per 08.12.2026 – til felles gjennomgang, ikke endelig godkjent  
**Innleveringsdato:** 15.12.2026 (gruppas mål 14.12; intern frist for komplett mock-versjon på `main` er 07.12)

> **Om dette utkastet:** Rapporten følger den utdelte malen og er oppdatert med verifiserte GitHub-hendelser til og med 8. desember 2026. Opplysninger fra `main`, åpne PR-er, review og sesjonslogger er holdt atskilt. Testtall som står i PR-beskrivelser, er *rapporterte resultater fra de aktuelle grenene*, ikke nye testkjøringer for denne rapporten. Dette er ikke en felles godkjent sluttrapport. Helle og Elisabeth må kontrollere felles «vi»-formuleringer og skrive sine personlige refleksjoner. `[FYLL INN SENERE]` betyr at opplysninger fortsatt mangler eller skal bekreftes.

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

Vi har samarbeidet i Teams, Git og GitHub med separate branches, Pull Requests og gjennomgang før fletting til `main`. BMAD strukturerte krav og beslutninger. ChatGPT, Codex og Claude Code bidro med utkast, kode og testforslag, mens gruppa hadde ansvar for prioriteringer og godkjenninger.

Helle laget første PRD-utkast; Miranda konkretiserte testbarhet, feilhåndtering og ni åpne beslutningsspørsmål. Elisabeth utviklet en tidlig UX-prototype og bidro med testpar og PRD-samordning. Faglærers tilbakemelding førte til et enklere omfang. Miranda laget dessuten tre visuelle konsepter og supplerende fiktive PDF-testdata. Helle laget også tre designkonsepter, med hjelp av Impeccable-skillen i Claude Code. [FYLL INN SENERE: Elisabeths designbidrag og endelig arbeidsfordeling.]

Da Helle og Miranda opprettet samme PRD-filstier på ulike grener, krevde sammenslåingen manuell kontroll. Vi beholdt begge bidrag og Git-historikken. Senere ble issues, kontrakter, regresjonstester og uavhengig review knyttet til små PR-er. Miranda la rettelser til andres funksjoner i egne PR-er (#58, #67–71) i stedet for å skrive på andres grener. Separate worktrees gjorde det mulig å prøve integrasjoner uten å forstyrre pågående arbeid. Vi lærte å skille mellom en grønn test på en arbeidsgren og verifisert kode på `main`.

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

**Fase 1 – Planlegging og krav.** Product Brief og PRD ble utviklet etter brukerreise, FR-1–FR-30 og testmål. Miranda videreførte Helles PRD-utkast og foreslo svar på ni spørsmål; forslagene ble først gjort til vedtak etter gruppas godkjenning.

**Fase 2 – Revisjon.** Faglærer mente den første PRD-en var for omfattende. Gruppa forenklet håndteringen av endret CV/annonse og skilte mellom nødvendig og ønskelig funksjonalitet. Rammen for ekte KI-testing ble presisert.

**Fase 3 – UI/UX.** Miranda laget først en for avansert klikkbar prototype. Etter å ha vurdert forelesningens mål endret hun Codex-bestillingen og laget to tydeligere, hovedsakelig visuelle alternativer. Konseptene ble sammenlignet side ved side. Helle og Elisabeth laget også tre konsepter hver, slik at gruppa hadde ni i alt. Vi vurderte hverandres konsepter sammen på Teams. Ut fra brukervennlighet og visuelt design gikk vi videre med tre favoritter: Mirandas «Editorial», Helles «Kort og mot» og Elisabeths «Bento». De ble utgangspunktet for et felles konsept (PR #19), som ble brukt videre i UX-designet (`DESIGN.md` og `EXPERIENCE.md`). [FYLL INN SENERE: Elisabeths egne kommentarer til designbidraget.]

**Fase 4 – Testgrunnlag.** Miranda leverte fire tekstbaserte PDF-er, to T-8-scenarioer, seks T-9-varianter, fasiter, kildehasher og sporbarhetsmatrise. Kontrollskript verifiserte kildedata og PDF-tekst, ikke hele appen.

**Fase 5 – Arkitektur og implementering (24.11–4.12).** Arkitekturen (#46) valgte FastAPI/Jinja2, SQLite for kontoer og RAM for øktdata. Modellkontrakten (#47) og mock-adapteren (#48) ble gjennomgått og bygd. Miranda implementerte gap-validering og ordrette CV-sitater (#51), UX-oppfølging (#59) og automatisk svarlagring (#72). Helles og Elisabeths bidrag kom blant annet gjennom #53, #62–64, #66 og #74. Stegbytte, redigering, kopiering og T-8/T-9 ble integrert via #75, #77 og #84.

**Fase 6 – Review og regresjon.** Gjennomgang av testkonto, økter, CSRF og samtidige operasjoner førte til Mirandas rettelser #58 og #67–71. Elisabeths #80 prøvde 24 kombinasjoner av mock-kjerneflyten; #100 utvidet nettlesertestene. En integrasjonskontroll med #84/#78 ga 875 beståtte tester og åtte Unix-hopp. På `main` `953e24a` ble senere **887 tester bestått, åtte Unix-hopp og Ruff grønn** på Windows. Dette erstattet ikke ren installasjon etter README (#40).

**Fase 7 – Sikkerhet og sluttkontroll.** API-adapteren med simulert budsjett (#78/#82) og isolert HTTPS-prosess (#99) ble merget, men ekte transport er fortsatt sperret ved ordinær oppstart. Deretter ble sperret mock-serveroppstart (#122), CV-personvern (#124), offline transporttester (#137) og simulert avstemming (#139) gjennomgått og merget 7.–8. desember. En separat integrasjonstest av disse komponentene ga **966 beståtte tester og åtte forventede Windows-hopp**; dette er ikke test av autorisert live-modus. Ekte modelltest (#38), uavhengig installasjon (#40), tilgjengelighet (#37) og sluttrapport (#41–42) gjenstår.

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1 – Git-konflikter.** Helle og Miranda hadde endret samme PRD-filstier på separate branches. Vi sammenlignet historikken og samlet bidragene uten å overskrive hverandre. En PR ble dermed forstått som et forslag, ikke som en direkte endring av `main`.

**Utfordring 2 – BMAD-oppsett.** `bmad-build` stoppet med manglende `communication_language`. Rettelsen i `_bmad/custom/config.toml` ble hentet til en annen gren med `git cherry-pick`, og renderingen ble kontrollert med exitkode 0. Det viste hvorfor branchens faktiske commits betyr noe.

**Utfordring 3 – KI-generert CSS.** En selektor i prototypen skjulte ved en feil hele siden. Selektoren og testverktøyet ble rettet; Codex rapporterte deretter 93 beståtte nettleserkontroller. KI-generert kode må prøves i praksis.

**Utfordring 4 – Testkonto og data.** Review av #53 avdekket at en mock-identitet kunne kollidere med en vanlig konto og medføre sletting, og at demoidentitet kunne lekke inn i API-modus. Tre regresjonstester viste svakheten. #58 flyttet testidentiteten til RAM og bevarte ordinære og eldre kontoer.

**Utfordring 5 – Samtidighet.** Review av #62–64 og #66 fant samspillfeil mellom øktopprydding, CSRF og samtidige modelloperasjoner. PR #67–71 la til låsing, revisjonssjekk og håndtering av trege PDF-uttrekk, sene svar og kontrollert retry. Rettelsene ble testet før integrasjon.

**Utfordring 6 – API er ikke lik betalt løsning.** Den simulerte transporten i #78 kunne gi en misvisende melding om ekte modelltilgang. #82 korrigerte denne. Senere review fant personvernrisiko i CV-rensingen (#124), og sikkerhetsarbeidet i #99, #122, #137 og #139 ble testet uten virkelige kall. Betalt transport kan først brukes etter særskilt godkjenning av modell, kostnad, personvern og prosess.

### 3.2 Samarbeidsutfordringer

Parallelt KI-assistert arbeid gjorde versjonsstyring og tydelige ansvarsgrenser viktigere. Helle, Elisabeth og Miranda leverte funksjoner i ulike rekkefølger, noen ganger med PR-er som bygget på hverandres grener. Reviewene av #53, #62–64 og #66 førte til separate rettelses-PR-er fremfor direkte endring av en annens historikk. Vi brukte worktrees for å kontrollere konflikter og simulere sammenslåinger mot oppdatert `main` uten å forstyrre pågående utvikling. Det var spesielt nyttig der innlogging, øktregister, CSRF og steg-ruter møttes. Samtidig måtte vi beskrive tydelig hvilke testresultater som tilhørte hvilken commit, og om en rettelse var på en undergren eller faktisk på `main`.

**Helles vurdering.** I starten fordelte vi oppgavene mellom oss på Teams. Da oppgavene ble flere, lot vi KI fordele dem innad i gruppa, og enkelte steg ble delt opp i flere mindre oppgaver. Denne fordelingen var kanskje ikke den mest effektive, men den ga et tettere samarbeid og involverte alle i gruppa mer enn i starten av prosjektet. Fordi alt arbeid skulle gjennom review, var vi svært avhengige av hverandre for å komme videre.

Vi kommuniserte først gjennom GitHub og tok det over på Teams når noen ventet på review for å komme videre. GitHub fungerte godt for tekniske oppgaver og kode, mens vi brukte Teams når vi sto fast eller var usikre på fremgangsmåten. En oppgave falt likevel mellom to stoler: ingen hadde fått ansvaret for sprint-statusfilen, og den ble først opprettet etter at vi hadde begynt å bygge. Vi oppdaget det gjennom `/bmad-help`.

Vi hadde få uenigheter. Som hovedregel ble vi enige om å følge anbefalingene fra KI når vi var usikre, og om designet var vi også enige. Neste gang ville jeg latt KI fordele oppgavene helt fra start, og sett om vi kunne fordelt dem mer effektivt, slik at vi ventet mindre på hverandre.

[FYLL INN SENERE: Elisabeths vurdering av arbeidsfordeling, kommunikasjon og konflikthåndtering.]

### 3.3 KI-spesifikke utfordringer

KI kunne foreslå mer enn prosjektet trengte. Første UX-prototype simulerte nesten hele appen, mens oppgaven gjaldt visuelle konsepter. Miranda måtte presisere bestillingen. Faglærers PRD-tilbakemelding viste tilsvarende at teknisk detaljerte krav ikke alltid gir en gjennomførbar plan.

KI-genererte tester kunne også bygge på feil antakelser. I PR #80 forventet en test ny analyse etter at søknadstekst var produsert, i strid med FR-21. Testen ble derfor rettet, ikke appen. PR #77 krevde dessuten mer enn en statisk review før risikoen for tapt redigering kunne avklares. Krav og faktisk atferd må overprøve overbevisende KI-forslag.

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet.** KI hjalp med testbare krav, alternative UX-uttrykk, fiktive PDF-er og testforslag som ellers måtte vært laget manuelt.

**Læring.** Miranda brukte ChatGPT som trinnvis Git-veileder og lærte å skille `fetch`, `merge`, `cherry-pick`, `push` og Pull Requests. Å forstå virkningen før neste kommando reduserte risikoen for å endre andres arbeid.

**Kvalitetssikring.** KI foreslo regresjons- og mutasjonstester ved feil i økter og modelloperasjoner (#67–71). Nytten kom av at vi kontrollerte forslagene mot krav og faktisk kjørte tester, ikke av KI-verktøyets oppsummeringer alene.

### 4.2 Begrensninger og ulemper

**Pålitelighet.** KI kan skrive overbevisende, men feil eller for omfattende løsninger. CSS-feilen og den første PRD-en, som måtte forenkles etter faglærers tilbakemelding, illustrerte dette.

**Avhengighet.** Lange KI-genererte dokumenter og mange endringer krever aktiv kontroll. Trinnvis Git-praksis reduserte risikoen, men tok tid.

**Kreativitet.** Tre UX-konsepter ga valgmuligheter, men vi måtte selv vurdere målgruppe og omfang.

**Testenes grenser.** Grønne pytest-tester dokumenterer kontrollert kode på en bestemt commit, ikke ekte API-transport, skjermleser eller ren installasjon. Feil forventning i #80 viste at også KI-genererte tester må vurderes kritisk.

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

Vi brukte egne grener og Pull Requests, sporbarhet fra krav til tester, fiktive testdata og `.gitignore` for hemmeligheter og lokale filer. BMAD krevde riktig konfigurasjon; låste avhengigheter og dokumenterte testsammendrag gjorde resultater etterprøvbare.

Uavhengig kodegjennomgang og regresjonstester som feiler på den gamle løsningen, ga sterkere bevis enn å hevde at KI-koden så riktig ut.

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
- **Status oppdatert 04.12:** [#75](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/75), [#77](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/77), [#78/#82](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/78), [#80](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/80), [#83](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/83), [#84](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/84) og [#100](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/100) er merget. [#99](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/99) ble merget 06.12 etter gjennomgang. [#122](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/122), [#124](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/124), [#137](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/137), [#139](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/139) og denne #86 var fortsatt åpne per 07.12. Dokumenterte testresultater fra tidligere grener er ikke automatisk sluttresultater på `main`.
- Sesjonslogger under `.logs/`; PRD og beslutningslogg under `_bmad-output/planning-artifacts/prds/`.
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)

**Flere vedlegg som bør samles før innlevering:** Fullstendige eller representative KI-prompts, dokumenterte rettelser av KI-forslag, skjermbilder av endelig app, gjennomførte testresultater og instruksjoner for å starte appen.

---

**Ordantall (arbeidsutkast per 08.12):** Omtrent 3 532 ord, inkludert overskrifter, vedlegg og Mirandas personlige refleksjon. Endelig telling må gjøres etter at Helle og Elisabeth har lagt inn sine bidrag.  
**Forventet lengde i malen:** 3 000–5 000 ord.  
**Merk:** Dette er et arbeidsutkast. Gruppa må korrigere felles «vi»-påstander hvis noen av medlemmene har andre erfaringer eller vurderinger.
