# Refleksjonsrapport – Programmering med KI

**Prosjekt:** Supersøker – KI-assistent for CV og jobbsøknader  
**Emne:** IBE160 – Programmering med KI, Høgskolen i Molde  
**Gruppe:** G66  
**Gruppemedlemmer:** Miranda Eriksen Larsen, Helle Hoggen Nybø, Elisabeth Kirkeland Orlien  
**Dato:** 13.12.2026 (forslag til felles gjennomgang; innleveringsfrist 15.12.2026)

> **MERKNAD TIL GRUPPA – FJERN FØR INNLEVERING:** Dette er et **nytt sammenslått forslag**, ikke en endring av rapportene som ligger i GitHub. Fellesavsnittene er redigert med utgangspunkt i Elisabeths egen rapportversjon, Mirandas refleksjoner i samtale og dokumentert prosjektarbeid. Helles personlige refleksjon er tatt inn fra hennes utkast i PR #171. Alle må lese gjennom og godkjenne formuleringer i «vi»-form og sine personlige avsnitt. Sjekk siste prosjektstatus og ordgrense før levering. Forslaget er KI-assistert redigert.

## 1. Gruppeinformasjon

Vi er gruppe G66, bestående av Miranda Eriksen Larsen, Helle Hoggen Nybø og Elisabeth Kirkeland Orlien. Vi har utviklet Supersøker i emnet IBE160 høsten 2026.

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Vi har utviklet Supersøker for studenter og unge jobbsøkere, særlig dem med lite arbeidserfaring. Målet er å gjøre det enklere å skrive en søknad til en konkret stilling uten at KI finner på erfaring eller kvalifikasjoner. Brukeren legger inn CV og stillingsannonse. Appen undersøker hvilke krav i annonsen som kan dokumenteres med opplysninger fra CV-en, viser konkrete CV-sitater, og spør om forhold som ikke er dokumentert. Brukeren kan selv supplere før appen lager et søknadsutkast eller forslag til formuleringer.

Det som skiller appen fra å be en generell chatbot skrive en søknad, er at Supersøker forsøker å vise grunnlaget for teksten. Vi syntes det var særlig viktig å skille mellom **manglende dokumentasjon** og **manglende kompetanse**. At noe ikke står i CV-en, betyr ikke nødvendigvis at personen ikke kan det. Vi har laget en lokal mock-modus med fiktive eksempler slik at hele brukerflyten kan demonstreres uten betalt API-nøkkel. Bruk av ekte språkmodell ble avgrenset til en kontrollert pilot, ikke åpnet som normal appdrift.

### 2.2 Arbeidsmetodikk og samarbeid

Vi startet med flere individuelle utkast og uten en helt tydelig arbeidsfordeling. Etter hvert brukte vi et Teams-møte og KI til å foreslå en fordeling med eiere, oppgaver og frister i GitHub-issues. Vi valgte i stor grad å følge denne planen, men tilpasset den underveis. BMAD hjalp oss med å ta ting i rekkefølge: product brief, kravdokument (PRD), UX, arkitektur, epics og stories. Det var nyttig å ha PRD-en å gå tilbake til når vi ble usikre på hvordan noe egentlig skulle fungere.

Vi brukte Teams til møter, avklaringer og påminnelser, og GitHub til branches, commits, pull requests og review. Alle jobbet på egne grener, og en annen i gruppa skulle gjennomgå endringene før de ble flettet inn i `main`. Det ga oss et sikkerhetsnett. Samtidig betydde det at vi av og til ble sittende fast fordi en oppgave ventet på at en annen skulle gjøre review. Vi gikk fra å vente på gjennomgang fra flere til at det holdt med én av de andre. Det gjorde samarbeidet enklere.

Vi brukte ulike KI-verktøy: Helle og Elisabeth arbeidet særlig med Claude Code, mens Miranda brukte ChatGPT og Codex. Det opplevde vi som en styrke fordi ett verktøy kunne gjennomgå og finne svakheter i det et annet hadde laget. Men KI-verktøyene hadde ikke automatisk oversikt over alt de andre gjorde. Vi måtte fortsatt kommunisere, minne hverandre om review og ta de endelige beslutningene selv.

### 2.3 Teknologi og verktøy

| Område | Teknologi/verktøy og bruk |
| --- | --- |
| Backend | Python, FastAPI og Uvicorn til appens logikk og server |
| Frontend | HTML-maler med Jinja2, CSS og JavaScript |
| Lagring | SQLite til brukerkontoer og midlertidige serverøkter til CV og søknadsinnhold |
| KI i utviklingen | ChatGPT, Codex og Claude Code til veiledning, forslag, kode og review |
| KI i produktet | Lokal mock-adapter og avgrenset OpenAI-modelltest |
| Planlegging | BMAD, PRD, arkitektur, epics, stories og sesjonslogger |
| Samarbeid | Teams og Git/GitHub med branches, pull requests og review |
| Testing | pytest, Ruff, Playwright og manuelle kontroller med tastatur og Skjermleser |

### 2.4 Utviklingsfaser

**Fase 1 – planlegging.** Vi startet med product brief og flere utkast til PRD. KI hjalp oss med å sammenligne og strukturere forslagene. Faglærer ga tilbakemelding om at den første kravbeskrivelsen var for omfattende, og vi måtte prioritere kjernefunksjonene. Vi laget ni UX-konsepter, tre hver, og vurderte dem sammen i Teams. Konseptene Editorial, Kort og mot og Bento ble viktige i arbeidet med en felles retning. Vi brukte også KI til å fordele oppgavene. Det var vanskelig å vite hvor mye arbeid hver oppgave innebar før vi hadde prøvd denne måten å utvikle på.

**Fase 2 – utvikling.** Vi bygde innlogging, håndtering av CV og annonse, gap-analyse og en arbeidsflyt med tre steg. KI laget mye av koden, men vi sammenlignet den med kravene, kjørte tester og gjennomgikk hverandres endringer. I ett tilfelle fant Mirandas KI feil i kode de andre hadde arbeidet med, og i andre tilfeller oppdaget Helles eller Elisabeths KI feil hos Miranda. Vi syntes det var lærerikt å se hvor raskt KI kunne produsere kode, men også hvor lett det var å gå videre uten å forstå hver enkelt detalj.

**Fase 3 – testing og ferdigstilling.** Vi kjørte automatiske tester og testet appen i nettleser. Den manuelle kontrollen med tastatur og Skjermleser tok mer tid enn forventet, blant annet fordi vi først måtte få testen til å kjøre i riktig miljø. Sammen med en gjennomgang av meldingstekstene mot koden fant kontrollen fire problemer som de grønne automatiske testene ikke hadde fanget opp. Vi gjennomførte også installasjonskontroll, men denne ble utført som ny bruker på Helles egen utvikler-PC, ikke på en uavhengig, ren PC; dette ble dokumentert som et avvik (vedtak 21). Den opprinnelige planen for ekte språkmodell ble redusert til **ett kontrollert analysekall** av et fiktivt testpar. Kallet ble gjennomført 10. desember, og resultatet ble kontrollert mot fasiten.

Ved sluttkontroll 12. desember ble det dokumentert **1016 beståtte pytest-tester, 9 forventede hopp over på Windows, 9 beståtte nettlesertester og Ruff uten feil** på den kontrollerte `main`-commiten. Dette er et resultat fra dette tidspunktet, ikke en påstand om at alle mulige feil eller all fremtidig drift er testet.

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Feilmeldinger og skjermleser.** Under manuell testing oppdaget vi at Skjermleser ikke leste opp feilmeldinger slik vi ønsket når en side lastet på nytt. Løsningen ble å sette «Feil:» først i sidetittelen, som skjermleseren leser. Etter rettingen kontrollerte Elisabeth at feilen ble lest opp. I samme runde skjulte vi pilene i knappene for skjermleseren. Den første KI-genererte rettelsen av pilene gjaldt bare steg 2. I steg 1 ble pila lesbar igjen hver gang siden ble lastet, og testene av HTML-koden kunne ikke se det. En KI-gjennomgang fant feilen, og vi la til en nettlesertest. Det viste oss hvorfor en tilsynelatende ferdig rettelse må prøves i praksis.

**Testkonto og risiko for sletting.** Review av konto- og innloggingsarbeidet fant at en testidentitet kunne kollidere med en ordinær konto. Det ble laget regresjonstester som viste problemet før rettelsen. Den nye løsningen holdt demonstrasjonsidentiteten i minnet uten å påvirke vanlige brukerkontoer. Vi lærte at en praktisk KI-foreslått snarvei kan få konsekvenser andre steder i appen.

**API og kostnadsgrense.** Vi ønsket å teste ekte modell, men måtte passe på å ikke bruke mer enn gruppa hadde godkjent. Med en konservativ reservasjon på 366 øre per kall ville en opprinnelig serie på 36 kall krevd opptil 131,76 kroner, over rammen på 100 kroner. Derfor endret vi planen og vedtok ett kontrollert kall. Pilotkallet 10. desember med `gpt-6.1-terra` ga riktig analyse av **4 av 4 krav** i testpar P01, med registrert forbruk på **987 tokens og 0,0021 USD**. Dette var en separat kontrollert kjøring, ikke bevis på at appens vanlige API-modus var åpnet for betalt bruk. Vi lærte at en API-nøkkel og tilgjengelig kreditt ikke er det samme som godkjent og kontrollert drift.

### 3.2 Samarbeidsutfordringer

Den største samarbeidsutfordringen var venting på review. Noen oppgaver var avhengige av at andre først hadde godkjent og flettet inn en tidligere PR. I begynnelsen regnet vi med at KI-verktøyene ville minne oss på det som ventet, men det gjorde de ikke alltid. Vi begynte derfor å bruke Teams mer aktivt for å si fra om hva vi jobbet med, og hva som trengte gjennomgang. Det hjalp også å avtale at én uavhengig review var nok. Vi hadde ulike arbeidstider og måtte være fleksible med møter. Selv om det tidvis stoppet opp, opplevde vi samarbeidet som godt og var glade for at vi kunne utfordre og hjelpe hverandre.

### 3.3 KI-spesifikke utfordringer

Vi oppdaget at måten et spørsmål stilles på, påvirker hvilket råd KI gir. I diskusjonen om ekte modelltest anbefalte KI først alternativet med minst arbeid. Da spørsmålet ble endret til hva som ville gi best mulig karakter, anbefalte den det mer arbeidskrevende alternativet. Det gjorde oss mer bevisste på å undersøke et valg fra flere vinkler og kontrollere det mot PRD-en før gruppa bestemmer seg.

En annen utfordring var at KI kunne lage tester basert på feil antakelser. Automatiske tester kunne være grønne uten å dekke det en virkelig bruker opplevde. Den manuelle kontrollen viste blant annet at feilmeldinger ikke ble lest opp av skjermleseren. Vi erfarte også at KI kan foreslå for mye: et tidlig UX-konsept ble mer en nesten ferdig app enn et designforslag. Vi måtte presisere oppgaven og begrense omfanget. For oss ble lærdommen at KI ikke bare må levere *noe som virker*; det må løse riktig problem.

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

Den største fordelen var at vi kunne lage en mye større app enn vi ellers ville klart i løpet av ett semester. Ingen av oss var erfarne programmerere. Uten KI ville innlogging, PDF-lesing, analyse, tekstforslag og et omfattende testopplegg vært vanskelig å gjennomføre i samme prosjekt. KI gjorde det mulig å prøve flere design og løsninger og å få forklart tekniske problemer underveis.

Vi brukte KI også som lærer. Når et begrep, en kommando eller en feil var vanskelig å forstå, kunne vi be om en enklere forklaring. Miranda brukte spesielt ChatGPT som trinnvis veileder ved installasjon og GitHub-arbeid. KI-genererte gjennomganger fant også feil som vi ikke selv oppdaget, for eksempel i håndtering av testkonto og i en feilretting som bare gjaldt ett av appens steg. Verdien kom ikke av at KI alltid hadde rett, men av at vi kunne kombinere forslagene med prøving og kontroll.

### 4.2 Begrensninger og ulemper

Det mest utfordrende er at feil fra KI ofte kan se riktige ut. Under sluttsjekken ble installasjonstesten omtalt som bestått på en annen PC, selv om den faktisk var utført av Helle som ny bruker på hennes egen PC. Det var en viktig forskjell, fordi maskinen allerede hadde utviklingsverktøy installert. Miranda påpekte dette, og vi korrigerte dokumentasjonen. En annen KI-foreslått regel begrenset passordlengden uten at dette opprinnelig stod i PRD-en. Det måtte avklares gjennom et eget vedtak.

Vi opplevde dessuten at mye KI-generert tekst og kode kunne gjøre det fristende å godkjenne noe uten å sette seg ordentlig inn i alt. Selv med god kritisk innstilling er det lett å senke kontrollnivået når mye ser ut til å fungere. Derfor trengte vi både uavhengige reviews og manuelle tester.

### 4.3 Sammenligning med og uten KI

Vi har lite erfaring med å bygge apper helt uten KI, så vi kan ikke si sikkert hvordan dette prosjektet ville blitt. Vi tror kodeskriving og feilsøking ville tatt mye lengre tid, og vi måtte trolig ha redusert omfanget betydelig. Samtidig kunne man kanskje fått en mer detaljert forståelse av hver kodelinje ved å skrive alt selv. Med KI har vi lært mye om planlegging, krav, testing og kvalitetssikring, men det betyr ikke at vi forstår all koden like godt som en erfaren programmerer. Det er ulike ferdigheter, og det bør vi være åpne om.

### 4.4 Samlet vurdering

For oss har KI samlet sett vært en stor fordel. Den gjorde prosjektet mulig og hjalp oss å lære underveis. Men vi har også sett at KI både kan ta feil og forsterke egne antakelser. Derfor er det fortsatt vi som må formulere mål, ta beslutninger, kontrollere kvalitet og erkjenne begrensningene. Vi opplever at samarbeid mellom mennesker og flere KI-verktøy ga bedre kontroll enn å la ett verktøy vurdere alt alene.

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Vi mener at ansvaret ligger hos dem som bruker KI og godkjenner resultatet. Miranda sammenligner det med en kalkulator: Hvis regnestykket er satt opp feil, hjelper det ikke at kalkulatoren regner korrekt ut fra det den fikk. På samme måte må vi være tydelige på hva KI skal gjøre, dele opp store oppgaver og kontrollere resultatene. Vi kan ikke skylde på verktøyet dersom vi leverer kode som ikke oppfyller kravene. Samtidig betyr ansvar også å være ærlige om det vi ikke fullt ut forstår. Vi må være oppmerksomme på opphavsrett og lisenser når vi bruker kode og biblioteker fra andre.

### 5.2 Transparens

Vi mener det er relevant å være åpne om **hvilken rolle** KI har spilt, ikke bare om vi har brukt det. Det er forskjell på en forfatter som bruker stavekontroll, en som bruker KI til å diskutere ideer, og en som lar KI skrive store deler av boken. På samme måte ville det være misvisende å fremstille Supersøker som om vi hadde skrevet all koden for hånd. KI har laget mye, men vi har satt mål, prioritert, testet og godkjent. Git-historikk, PR-er, dokumenterte beslutninger og sesjonslogger gjør arbeidet mer etterprøvbart. Vi bør likevel ikke påstå at alle KI-prompter er fullstendig dokumentert dersom vi bare har loggsammendrag.

### 5.3 Påvirkning på læring og kompetanse

Vi tror KI både kan hjelpe og hemme læring. Det avhenger av hvordan man bruker det. Det er mulig å mate inn en oppgave, få et ferdig svar og lære lite. Men man kan også bruke KI til å få noe forklart med teskje, stille spørsmål man kanskje ikke tør å stille andre, og gradvis forstå stadig mer. Miranda opplever at hun nå våger større prosjekter fordi hun vet at hun kan lære stegene underveis. Samtidig er det en reell risiko for å bli for avhengig av verktøyet. Vi tror skolen må finne måter å vurdere faktisk forståelse på når KI er en del av hverdagen.

### 5.4 Arbeidsmarkedet

Vi tror det ligger mye i utsagnet om at KI kanskje ikke først og fremst erstatter mennesker, men at mennesker som kan bruke KI, kan få et fortrinn framfor dem som ikke kan det. Arbeidstakere kan løse nye typer oppgaver ved hjelp av KI, også uten å være spesialister på alt fra før. Samtidig blir det viktig å kunne vurdere kvaliteten, se konsekvensene av feil og bruke egen fagkunnskap. Vi tror derfor kompetanse i å stille gode spørsmål, vurdere forslag og ta ansvar vil bli viktigere.

### 5.5 Datasikkerhet og personvern

Vi har brukt fiktive CV-er og stillingsannonser i utvikling og testing. Dette er viktig fordi en ekte CV kan inneholde navn, telefonnummer, adresse og andre personopplysninger. Arbeidet med CV-rensing viste at opplysninger kunne slippe gjennom selv etter at tester hadde vært grønne. Vi gjennomgikk reglene på nytt og la til flere tester. API-nøkler skulle holdes lokalt i en ignorert `.env`-fil, ikke publiseres i GitHub. Den ordinære API-modusen ble ikke åpnet for betalte kall; kun et separat, godkjent pilotkall ble gjennomført.

Ikke alle i gruppa synes personvern er den mest spennende delen av prosjektet. Likevel har vi lært at vår personlige interesse eller bekymring ikke avgjør hvor viktig sikkerhet er for dem som skal bruke appen. Vi har et ansvar for å beskytte data uansett.

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

Vi tror KI også kan hjelpe dem som senere skal forstå og videreutvikle Supersøker. Samtidig vet vi ikke hvor vanskelig koden ville vært å vedlikeholde uten KI, fordi ingen av oss har mye erfaring med det. En programmerer kan kanskje oppdage problemer som vi ikke ser. Derfor er testene, README, PRD-en og ryddig oppdeling av funksjoner viktige. Prosjektet viste at kode kan virke riktig i én isolert del, men få problemer når flere deler brukes sammen. Gode testresultater gir trygghet, men erstatter ikke forståelse av hva som er testet.

### 6.2 Standarder og beste praksis

Vi mener at KI-forslag må kontrolleres, også når de ser overbevisende ut. Vi har brukt egne branches, review før merge, automatiske regresjonstester, manuelle kontroller og dokumentasjon av beslutninger. Mirandas erfaring er at man kan være kritisk som person og likevel bli mindre grundig når noe tilsynelatende går bra. Derfor trenger man rutiner som gjør at kvalitetssikringen ikke bare avhenger av magefølelse. Et viktig prinsipp vi tar med oss, er å teste både at funksjoner virker, og at testene faktisk undersøker det de sier at de gjør.

### 6.3 Fremtidig utvikling

Vi ser for oss at KI vil bli en vanlig del av programvareutvikling. Hvorfor gjøre all koding manuelt hvis et verktøy kan hjelpe oss til samme mål raskere? Miranda sammenligner det med å gå fra skrivemaskin til Word eller fra penn og papir til kalkulator. Men Supersøker har lært oss at «samme resultat» ikke alltid bare betyr at skjermen ser riktig ut. Sikkerhet, vedlikehold, personvern og robusthet teller også. Vi tror derfor at mennesker fortsatt må vurdere løsningene og kontrollere det KI lager, selv om selve kodeskrivingen blir stadig mer KI-assistert.

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

Det viktigste vi tar med oss, er at store oppgaver blir mer håndterlige når de deles opp, og at KI kan være både produsent og lærer. Vi lærte også at gode instruksjoner ikke garanterer korrekt kode, at testing må omfatte reell bruk, og at samarbeid og reviews er nødvendig når mange jobber parallelt. Vi har erfart at det hjelper å bruke ulike KI-verktøy til å utfordre hverandres løsninger, men at KI ikke overtar ansvaret for kommunikasjon og beslutninger. Til slutt har vi lært å skille mellom at noe *ser ferdig ut*, at testene er grønne, og at resultatet faktisk er godt nok dokumentert.

### 7.2 Hva ville vi gjort annerledes?

Vi ville forsøkt å få bedre oversikt over hvor mye tid ulike oppgaver krevde og lagt store oppgaver til dager da vi hadde god kapasitet. Vi ville også avtalt tidligere hvordan reviews skulle fordeles, slik at ingen ble stående fast og vente. Noen deler av prosjektet ble planlagt for omfattende; vi kunne vært raskere til å avgrense til kjernefunksjonene. Samtidig er det lett å være etterpåklok. Vi hadde ikke erfaringen vi har nå da vi begynte. Mye av læringen kom nettopp av problemene vi møtte. Vi fulgte også undervisningens progresjon, så en tidligere praktisk oppstart var ikke nødvendigvis helt opp til oss.

### 7.3 Anbefalinger

Vi vil anbefale nye studenter å følge undervisningen, selv om teorien er vanskelig å forstå første gang. Den gir mer mening når man etter hvert får brukt den i praksis. Bruk KI aktivt til installasjon, begreper og trinnvis veiledning; be gjerne om helt enkle forklaringer. Ikke vær redd for å stille spørsmål eller prøve noe du ikke kan. Samtidig bør man gi KI presise oppgaver, be om forklaring på viktige valg og la andre kontrollere resultatet. Avtal gode reviewrutiner fra starten og test appen slik en virkelig bruker ville gjort.

### 7.4 Personlig refleksjon

#### Miranda Eriksen Larsen

Da jeg begynte med IBE160, hadde jeg begrenset kunnskap om programmering og verktøyene vi skulle bruke. Jeg husker at mye av teorien i de første forelesningene virket veldig komplisert og uoversiktlig. I starten følte jeg egentlig at jeg måtte bruke prinsippet «fake it till you make it». Jeg kastet meg ut i oppgaver jeg ikke helt forsto, og håpet at forståelsen ville komme etter hvert. Det gjorde den også.

Jeg har brukt KI aktivt gjennom hele prosjektet, ikke bare til å løse oppgaver, men også til å forstå hva jeg holder på med. Jeg har fått forklart alt fra installasjon av programvare til GitHub, testing og tekniske begreper, ofte helt steg for steg. Det fine med KI er at man kan stille alle de «dumme» spørsmålene man kanskje ikke ville stilt til andre. Jeg har kunnet spørre om det samme flere ganger, be om enklere forklaringer og få ting inn med teskje når jeg har trengt det.

Jeg har ikke alltid forstått alt vi har gjort, og det gjør jeg fortsatt ikke. Likevel har jeg lært mye om hvordan jeg kan bruke KI for å komme videre når jeg står fast. Det har vært en viktig del av læringsprosessen min.

Noe jeg synes har fungert spesielt godt i gruppa, er at vi har brukt forskjellige KI-verktøy. Jeg har ofte omtalt ChatGPT og Codex som «min KI», mens de andre har brukt sine verktøy. Flere ganger har de andres KI funnet feil i arbeidet mitt, og omvendt. Det har gitt oss muligheten til å utfordre løsningene fra flere sider. Samtidig har vi erfart at KI ikke alltid har hatt oversikt over hva som ventet på gjennomgang. Vi måtte derfor selv minne hverandre på å gjennomgå og godkjenne arbeidet, og dette skapte noen flaskehalser mot slutten.

Jeg var kritisk til KI allerede før prosjektet, og erfaringene har egentlig ikke endret det. Jeg mener det er viktig å kontrollere resultatene, men har også sett hvor lett det er å stole litt ekstra på noe når det ser ut til å fungere. Jeg har lært at gode instruksjoner, testing og gjennomgang fra andre er nødvendig, selv når KI virker overbevisende.

Hvis jeg skulle startet på nytt, ville jeg kanskje forsøkt å få bedre oversikt over hvor tidkrevende oppgavene kom til å bli, og planlagt større arbeidsoppgaver til dager med mer tid. Samtidig er det lett å være etterpåklok når man nå vet hvor mye arbeidet faktisk innebærer.

Det viktigste jeg sitter igjen med, er likevel ikke selve programmeringen, men roen jeg har fått i møte med nye utfordringer. Det føles nesten som om verden har blitt litt mindre. Tidligere kunne jeg se på en komplisert oppgave og tenke at dette kan jeg ikke. Nå tenker jeg heller at jeg kan finne ut av det underveis. Jeg trenger ikke kunne alt før jeg begynner, så lenge jeg kan lære ett steg om gangen. Det er kanskje den største forskjellen for meg før og etter dette faget.

#### Helle Hoggen Nybø

Da jeg begynte på årsstudiet i IT, hadde jeg ingen erfaring med programmering. KI hadde jeg brukt som en søkemotor og til enkle oppgaver, som å forbedre tekst eller lage maler. Jeg så for meg at KI skulle skrive koden i Supersøker, og at min oppgave var å kvalitetssikre den. Samtidig var jeg redd for nettopp det. Jeg hadde ikke forutsetninger for å vurdere om det jeg gjorde var riktig, og jeg fryktet at manglende forståelse ville gi et produkt av lav kvalitet. Det jeg ønsket å lære i dette emnet, var å få en økt forståelse av ulike oppgaver KI kan brukes til.

Mine oppgaver har gått fra PRD-en og UX-spesifikasjonen, via den felles malen og CSS-en, til steg 1 og storyene i steg 3. I tillegg har jeg gått gjennom flere av Mirandas og Elisabeths PR-er og gjennomført installasjonstesten.

Kvalitetssikrerrollen ble ikke helt slik jeg hadde sett for meg. I koden oppdaget jeg ikke feil selv. Det var gjennomgangene, utført av KI, som fant dem, og flere av dem ville jeg ikke sett på egen hånd. Når gjennomgangene fant noe, fulgte jeg stort sett KI-ens anbefaling om hva som skulle rettes og hva som kunne avvises. I ettertid tror jeg at jeg gjorde meg litt for avhengig av KI for å kontrollere KI. Grunnen var manglende egen forståelse. For å vurdere mer selv måtte jeg enten forstått koden bedre eller bedt KI forklare hvert funn, og det siste ville tatt mye tid i et prosjekt som allerede var tidkrevende. Likevel ser jeg en forskjell på da og nå. Hvis jeg startet på nytt i dag, ville jeg vært i stand til å ta flere av beslutningene selv. Det har tatt tid å komme dit.

Det samme gjaldt reviewene av Mirandas og Elisabeths PR-er, der jeg også brukte KI i stor grad. Før PR #74 gikk til review, fikk jeg beskjed fra KI om at den var stor, men KI anbefalte å beholde den slik, slik at all nødvendig informasjon var samlet og KI ikke måtte gjette. Elisabeth påpekte deretter at den var vanskelig å gå grundig gjennom. I ettertid ser jeg at rådet passet KI bedre enn menneskene som skulle lese den.

I designarbeidet og installasjonstesten var det annerledes. I designet vurderte vi produktet slik en bruker møter det, og tok valgene selv i gruppa, ut fra forslagene alle hadde kommet med. I installasjonstesten fulgte jeg README slik en sensor ville gjort, og oppdaget selv at beskrivelsen av testing med mock var utydelig og viste til mapper uten å lenke til dem. Der jeg kunne se produktet som en bruker, vurderte jeg selv. Der jeg måtte vurdere koden, lente jeg meg på KI.

Prosjektet har også endret hvordan jeg ser på KI. Jeg trodde KI først og fremst skulle skrive kode, men underveis lærte jeg at den var minst like nyttig til å planlegge, prioritere og fordele oppgaver. Jeg er fornøyd med at vi klarte å fullføre, men først og fremst med at jeg har lært så mye.

Hvis jeg skulle gjort prosjektet på nytt, ville jeg i større grad gjort egne vurderinger, fortsatt med KI som hjelp. Til andre i samme situasjon vil jeg si at det er en fordel å kunne noe programmering fra før. Men hvis målet er å lære, og ikke å lage et perfekt produkt i første runde, vil jeg anbefale å gå i gang likevel.

#### Elisabeth Kirkeland Orlien

Fra starten valgte jeg å bruke KI som coach. Jeg ville forstå hva som skjedde og ta flere av avgjørelsene selv, i stedet for å la KI-en velge for meg.

Det mest utfordrende var at jeg i starten ikke forsto noe av det. Jeg fulgte med på videoene og all undervisningen, men det var mye å ta inn, så jeg måtte begynne å prøve meg fram. Jeg spurte KI-en om det jeg ikke forsto, og så etter hvert hvor godt den kunne hjelpe meg, ikke bare med oppgaven, men også med å forstå. Det var også stressende at KI-en tidlig prøvde å pushe og merge uten at jeg hadde bedt om det. Det virket så endelig og litt skummelt. Å jobbe slik tok lengre tid til å begynne med, men det har absolutt vært verdt det.

Det tydeligste eksempelet var ATS. Jeg ville først ha det med i versjon 1, men da jeg lærte hvordan en gap-analyse virker, forstod jeg at ATS ikke ga nok til å ta tid fra kjernen. Jeg gikk motsatt vei da KI-en foreslo å utsette tone og stil, fordi det kan gi stor effekt i et søknadsbrev uten mye ekstra arbeid.

Det som har fungert godt i samarbeidet, er at vi stort sett jobber til forskjellige tider. Jeg har 100 % jobb og tre små barn, og de andre har vært veldig fleksible, så vi har fått til møter når det trengs. Det har også gjort det litt tregt til tider, fordi jeg bare kan jobbe på faste tidspunkter. Jeg tror det er en fordel at vi bruker forskjellige KI-verktøy, fordi de da kan gjennomgå hverandres arbeid. Fordi jeg aldri har skrevet kode med høy selvtillit og tenkt at alt var bra, har jeg ikke slitt med tilbakemeldingene fra de andre. Jeg har satt pris på dem.

Jeg har også lært å mistro testene mine. Da jeg endret koden med vilje, viste det seg at noen av testene ga grønt uten å teste det de sa.

To ting ville jeg gjort annerledes. Jeg la mappestrukturen før arkitekturen var ferdig. Og jeg bygde økten som tre PR-er som måtte merges i rekkefølge, noe som gjorde gjennomgangen tyngre for de andre. Det viktigste jeg tar med meg, er å gå kritisk gjennom rettingene. Hadde jeg vært enda flinkere med det, hadde vi kanskje sluppet å vente så mye på hverandre.

Jeg har vært i arbeidslivet i mange år, og jeg ser store muligheter med KI, samtidig som det gjør meg litt bekymret. Når man er usikker, er det lett å gjemme seg bak det KI-en foreslår og håpe at det stemmer. Ofte går det bra, og da kan KI være et kjempefortrinn. Men i en jobb der det ikke er rom for feil, kan det være skummelt hvis ingen egentlig har forstått og kontrollert det KI-en har foreslått. Det opplevde jeg selv i prosjektet, da både jeg og KI-en mente en feil var rettet, og det var de andre som fant at rettingen var feil.

## 8. Vedlegg og dokumentasjon

- [GitHub-repository](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl)
- [Sensorveiledning](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/blob/main/.docs/sensorveiledning.md)
- [Felles PRD og beslutninger](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/tree/main/_bmad-output/planning-artifacts)
- [Test- og implementasjonsdokumentasjon](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/tree/main/_bmad-output/implementation-artifacts)
- Eksempler: [PR #58 – testkonto](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/58), [PR #134 – tilgjengelighet](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/134), [PR #167 – avgrenset ekte modell](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/167), [PR #173 – installasjonsavvik](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/173) og [PR #175 – sluttsjekk](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/175).