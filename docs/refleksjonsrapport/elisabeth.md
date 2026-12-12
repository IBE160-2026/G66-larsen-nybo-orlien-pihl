# Refleksjonsrapport – Elisabeths versjon

> **Arbeidsfil.** Gruppa har avtalt at alle skriver alle punktene med egne ord, og at versjonene slås sammen til slutt. Under hvert punkt står spørsmålene fra malen, et ordbudsjett og stikkord med kilder fra repoet. Stikkordene er bare hjelp til å huske og finne bevis. Teksten skriver du selv, og stikkordene slettes før sammenslåingen.
>
> **Lengde:** malen sier 3 000–5 000 ord for hele rapporten. Budsjettene under er til sammen ca. 4 500 ord.

## 1. Gruppeinformasjon

**Gruppenavn:** G66
**Gruppemedlemmer:**
- Miranda Eriksen Larsen – [student-ID/e-post]
- Helle Hoggen Nybø – [student-ID/e-post]
- Elisabeth Kirkeland Orlien – [student-ID/e-post]

**Dato:** [DD.MM.ÅÅÅÅ]

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

> **Malen:** Kort beskrivelse av hva dere har utviklet. Hva var hovedmålet med applikasjonen?
> **Budsjett:** ca. 150 ord

**Stikkord (slettes):**
- Supersøker: sammenligner CV med en stillingsannonse, viser hvilke krav CV-en dokumenterer (med ordrett CV-sitat) og hvilke som mangler, spør om de manglende kravene, og lager enten et helt søknadsutkast eller forslag til formuleringer (PRD §1, FR-10–FR-20).
- Ærlighetsregelen: teksten skal aldri finne på kvalifikasjoner (FR-18).
- Mock-modus er standard, så sensor kan prøve hele flyten uten nøkkel. API-modus mot ekte språkmodell er bygget, men sperret (FR-26–FR-29).
- Status ved levering: se beslutningen om ekte modell i #38.

**Skriv her:**
Vi har utviklet Supersøker for studenter og unge jobbsøkere med lite jobberfaring. Den skal hjelpe brukeren med å sammenligne egen erfaring med stillingsannonse og skrive søknadstekst. Det som skiller denne appen fra å spørre for eksempel ChatGPT er at den peker ut hvilke krav fra stillingsannonsene CV-en ikke dokumenterer, og gir søkeren mulighet til å fylle inn manuelt hvis hun eller han likevel har erfaringen. Det var også viktig for oss i utviklingen at appen plukker opp hva som faktisk mangler, sånn at det ikke står at et krav er dekket når det egentlig ikke er det.


### 2.2 Arbeidsmetodikk

> **Malen:** Hvordan fordelte dere oppgaver? Hvilke verktøy brukte dere for samarbeid, og hvordan fungerte det (f.eks. Git og Teams)? Hvordan brukte dere KI-verktøy i prosessen?
> **Budsjett:** ca. 250 ord

**Stikkord (slettes):**
- Arbeidsfordeling i GitHub-issues #21–#42 fra 23.11., oppdatert 3.12. (`_bmad-output/implementation-artifacts/arbeidsfordeling-2026-12-03.md`).
- Egen branch og PR for hver endring, og review fra en annen før merge. Per 9.12.: 128 mergede PR-er og 676 commits på `main`.
- Teams til møter og vedtak (f.eks. modellvalget 27.11., møtet 3.12.). GitHub til review og beslutninger som skal kunne spores.
- Sesjonslogger i `.logs/<navn>/` med oppgave, plan, resultat og åpne punkter.
- BMAD-arbeidsflyt: product brief → PRD → UX → arkitektur → epics og stories → sprint-status.
- Dine egne bidrag: UX-konsepter (PR #18, #19), konto, story 1.3–1.5 (PR #53), økt og 30 minutter (#35, PR #62–#64), manuell kontroll, story 5.3 (#114), og mange reviews (#53, #78, #99, #118, #138, #147, #152, #153, #154, #156).

**Skriv her:**
Vi startet hver for oss og hadde egentlig ikke blitt enige om noe særlig oppgavefordeling. Vi brukte Teams til å chatte og under et møte fikk vi KI til å lage en arbeidsfordeling. Fordelingen la vi inn i GitHub-issues der de fikk eier og frist og ble fordelt mellom oss. Etter at den var satt, ble vi egentlig bare enige om å gjøre det sånn den foreslo. Vi har oppdatert arbeidsplanen underveis, men har egentlig holdt oss til forslaget vi har fått fra Claude hele tiden. Samtidig har vi vært flinke til å bruke Teams til å si fra når vi jobber, når vi trenger review og til å hjelpe hverandre. Vi har også hatt flere "fysiske" Teams-møter for å bli enige hvis det har vært beslutninger som har krevd enighet mellom oss.

Vi har jobbet i GitHub på egne brancher der alle endringene har gått inn i main gjennom en pull request som en annen i gruppa har gått gjennom. Vi har vært nøye på at branchene får review av et gruppemedlem som ikke har laget den før den kan godkjennes og merges. Dette har fungert som et sikkerhetsnett, men har også til tider ført til litt venting da man ikke kommer så langt på egen hånd uten at noen andre er inne og godkjenner jobben så man kan gå videre.

Vi har også brukt BMAD-rammeverket som har gitt oss rekkefølgen på prosjektet med product brief, PRD, UX, arkitektur, stories og sprint-status. Det har hjulpet veldig, og vi har brukt f.eks. PRD'en flere ganger senere i byggingen da det har kommet opp spørsmål om hvordan vi vil ha det for å ta avgjørelser. 


### 2.3 Teknologi og verktøy

> **Malen:** Liste over de viktigste teknologiene og verktøyene (frontend, backend, database, KI-verktøy, andre verktøy).
> **Budsjett:** ca. 100 ord (liste)

**Stikkord (slettes, sjekk at listen stemmer med det du selv brukte):**
- Frontend: HTML-maler med Jinja2, CSS og litt JavaScript (`app/templates`, `app/static`)
- Backend: Python 3.12, FastAPI, Uvicorn, pypdf (PDF-innlesing)
- Database: SQLite for kontoer, Argon2id-hash av passord (`pwdlib`)
- Backend-avhengigheter står i `pyproject.toml`: fastapi, jinja2, pwdlib[argon2], pydantic-settings, pypdf, python-multipart, uvicorn
- KI-verktøy i utviklingen: Claude Code (Elisabeth og Helle), ChatGPT og Codex (Miranda, f.eks. kryssgjennomgangen av #53), Impeccable til designsjekk (mest Helle)
- Språkmodell i selve appen: OpenAI `gpt-6.1-terra` i API-modus, mock-modus som standard (skill gjerne mellom KI som verktøy og KI i produktet)
- Prosess: BMAD (brief, PRD, UX, arkitektur, epics/stories) og sesjonslogger i `.logs/`
- Andre: uv, pytest, Ruff, Playwright (nettlesertester), Git og GitHub (branches, PR-er, issues), Teams

**Skriv her:**

- **Backend:** Python med FastAPI. Miranda foreslo teknologien i arkitekturen, og vi godtok den.
- **Frontend:** HTML-maler (Jinja2), CSS og litt JavaScript.
- **Database:** SQLite for brukerkontoene.
- **KI-verktøy:** Claude Code til kode og dokumenter. Miranda brukte ChatGPT og Codex.
- **Planlegging:** BMAD, for å få ting i riktig rekkefølge.
- **Samarbeid:** GitHub til pull requests og review. Teams til avtaler, avklaringer og møter, og til kostnadsoversikten.
- **Testing:** pytest og Playwright til automatiske tester, og Skjermleser til den manuelle testingen av appen.



### 2.4 Utviklingsfaser

> **Malen:** Beskriv fasene. For hver fase: hva gjorde dere, og hvordan brukte dere KI? Husk å lagre promptene. Inkluder ALLE stegene.
> **Budsjett:** ca. 450 ord

**Stikkord (slettes):**

*Fase 1: Planlegging*
- 7.9.: repoet opprettet.
- Oktober: product brief slått sammen fra tre utkast (26.10.), bekreftet av gruppa 30.10. Testpar med fasit (26.10.).
- PRD: utkast 3.11., samlet i PR #9 (5.11.), ferdig 12.11. (PR #11). Vedtak føres i PRD §9.
- UX: ni konsepter (22.–23.11.), samlet forslag (PR #19), deretter `bmad-ux` (DESIGN.md og EXPERIENCE.md).
- Arkitektur (PR #46) og epics med 33 stories (PR #45), 24.–26.11.
- Sprint-status først 3.12. (PR #95), sent, og det er notert ærlig.
- KI: BMAD-skills med Claude Code. Promptene og øktene ligger i `.logs/`. Vis til konkrete loggfiler.
- Egne logger å vise til: product brief (`999`, `998`), testpar (`997`), PRD (`993`, `992`), UX (`991`, `990`), epics (`987`), prosjektskjelett (`988`), alle i `.logs/elizabeth/`.

*Fase 2: Utvikling*
- Prosjektskjelett 24.11., konto og innlogging (PR #53, 30.11.), økt (PR #62–#64), steg 1–3, API-adapter med kostnadssperre (#78, #82, #99, #122).
- Intern frist for mock-versjonen 7.12.
- Testing: story 5.1 (automatiske tester), 5.2 (nettleser), 5.3 (manuell kontroll 6.12.), installasjonstest runde 1 og 2 (8.–9.12.).
- Ekte modell (#38): gruppa valgte 10.12. høyst ett kontrollert analysekall av testpar 1, med stopp 11.12. kl. 20. Avviket fra PRD-en er ført inn som vedtak 20 etter `bmad-correct-course` (PR #167).
- Sluttsjekk mot sensorveiledningen: runde 1 3.12. og 10.12. (#42), runde 2 planlagt 12.12.
- KI: Claude Code skrev mye av koden, og en egen KI-gjennomgang fant feil før merge (se 3.3).

**Skriv her:**

**Fase 1: Planlegging**

Det aller viktigste som skjedde i planleggingsfasen, var at vi fikk fordelt oppgavene og begynte å jobbe på en strukturert måte. Det gjorde vi på et langt møte 23.11., og fordelingen ble lagt inn som GitHub-issues med frister. Vi brukte KI til å fordele oppgavene mest mulig hensiktsmessig. Det var vanskelig for oss, som aldri har gjort en slik oppgave før, å fordele dem slik at de ga mening og alle fikk bidratt best mulig, samtidig som vi dobbeltsjekket hverandres arbeid for å få et best mulig resultat.

Før vi fordelte oppgavene, lagde vi for eksempel flere utkast til PRD og fikk KI til å hjelpe oss med å sammenligne dem, så vi fikk det beste produktet vi kunne. Det ville ikke vært en hensiktsmessig måte å gjøre hele oppgaven på, fordi det hadde tatt mye mer tid. Men helt i starten var det nyttig, fordi vi alle prøvde å lære oss denne måten å jobbe på.

**Fase 2: Utvikling**

Det var bra og lærerikt at Mirandas KI fant feilen som både Elisabeth og Helle hadde oversett. Elisabeth og Helle brukte Claude Code, mens Miranda brukte Codex. Før vi begynte på prosjektet, snakket vi om å bruke forskjellige KI-er, slik at de kunne sjekke hverandre og vi fikk et best mulig resultat. I akkurat dette eksempelet ser det ut som vi greide å dra nytte av det.

Vi ble også ganske overrasket over hvor lett det var å lage kode med KI. Det vil si: det føles lett fordi KI-en på en måte drar oss gjennom det. Samtidig kan det være utfordrende å ta seg tid til å lese gjennom absolutt alt og spørre når noe er uklart, når det føles som at KI-en har så mye bedre peiling enn oss. Selve det å lage koden var lettere enn vi hadde trodd, men det var også veldig lærerikt å følge hele prosessen.

**Fase 3: Testing og ferdigstilling**

Vi ble veldig overrasket over hvor lang tid den manuelle kontrollen med tastatur og Skjermleser tok. Det ble mye knoting i starten før Elisabeth fikk ting til å virke. Det viste seg etter hvert at appen var kjørt inne i Claude Code i stedet for i nettleseren, slik den skulle. Kontrollen fant fire feil som ble rettet. Det var lærerikt, fordi det ble enda tydeligere for oss at KI-en fortsatt gjør feil, selv om arbeidet er kryssjekket før testen. Det var også veldig gøy å teste appen selv og se hvor godt nesten alt fungerte.

Vi hadde også en plan om å teste med ekte språkmodell, men det rakk vi ikke. Elisabeth la derfor fram to alternativer, og gruppa vedtok å avgrense det til ett kontrollert kall (vedtak 20).



---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

> **Malen:** 2–3 konkrete tekniske problemer. For hvert: problem, løsning og KI sin rolle.
> **Budsjett:** ca. 350 ord

**Stikkord (slettes, velg 2–3):**
- **Skjermleseren leste ikke feilmeldinger (F-2).** Siden lastes på nytt etter innsending, og `role="alert"` leses bare opp i en side som allerede er lastet. Løsning: «Feil: » først i sidetittelen (#134). KI sin rolle: den første KI-rettingen virket bare i steg 2, og en KI-gjennomgang fant det. Kontrollert med Skjermleser 9.12.
- **Kontoen kunne slettes ved en feil (PR #53).** En uavhengig KI-gjennomgang fant det, og testene ble skrevet før rettingen (PR #58).
- **Kostnadssperre for ekte modell.** Den konservative reservasjonen på 366 øre per kall gjør at 36 kall (131,76 kr) går over 100-kronersrammen. Det påvirket hele planen for #38.
- **Stegbytte mens lagring pågår.** `?via=steg` og ventelenker (#75, #77), kontrollert i M-18 og M-19.

**Skriv her:**

**Skjermleseren leste ikke opp feilmeldinger**

Den første tekniske utfordringen vi vil trekke fram, er fra den manuelle testen med Skjermleser. Skjermleseren leste ikke opp feilmeldinger når man la inn feil informasjon. Siden ble lastet på nytt etter innsending, og skjermleseren leser bare opp varsler som dukker opp mens man er på siden, ikke varsler som står der fra start. Løsningen ble at «Feil:» ble lagt først i sidetittelen, som skjermleseren alltid leser. Det var KI-en som hjalp oss med å komme fram til forslaget. Den første rettingen virket bare i steg 2, men en egen KI-gjennomgang oppdaget det før vi merget. Da løsningen var lagt inn, testet Elisabeth på nytt og hørte tydelig at skjermleseren sa «Feil» der den skulle.

*(Budsjettgrensa for ekte modell tas fra Mirandas versjon ved sammenslåingen.)*



### 3.2 Samarbeidsutfordringer

> **Malen:** Utfordringer knyttet til teamarbeid og kommunikasjon, og hvordan dere løste dem.
> **Budsjett:** ca. 200 ord

**Stikkord (slettes):**
- Ventetid på review: #134 og #136 ventet fra 6.12. til 9.12. Det løste seg da flere tok review samme dag.
- Parallelt arbeid: Miranda merget #136 og #143 før du rakk det, og hun tok sprint-status ut av #118 for å unngå overlapp med #143.
- Konflikter i felles filer (f.eks. `deferred-work.md` mellom #134 og #135, og loggfila `issues.md`).
- Git-oppsett: to GitHub-kontoer (Elisabethkorlien ble slettet 3.12.), og problemer med OneDrive og gamle branches (bruk eget arbeidstre utenfor OneDrive).
- Hva fungerte: issues med eier og frist, review-regelen og sesjonslogger.

**Skriv her:**

Den største utfordringen med samarbeidet, som vi har vært litt inne på før, var at det kunne ta tid å vente på review fra hverandre før vi kunne gå videre. I begynnelsen trodde vi at KI-en ville si fra om reviews som ventet på oss når vi logget på og kjørte `git pull` eller `/bmad-help`. Etter hvert lærte vi at det var lurt å skrive i Teams-chatten til de andre hva som trengte gjennomgang. Det har vist seg å være nødvendig: KI-en har mange ganger beklaget at den ikke så at noe ventet på oss.

Vi gikk også fra at alle tre reviewet noen av PR-ene, til å bli enige om at det holdt at én av de andre gikk gjennom en PR. Da slapp vi å vente på alle for hvert steg, og det gikk fortere.

Alt i alt synes vi samarbeidet har gått veldig bra. Vi har hatt en god arbeidsflyt og vært fleksible alle sammen.



### 3.3 KI-spesifikke utfordringer

> **Malen:** Problemer spesifikt knyttet til KI (feil kode, misforståelser, inkonsistent kvalitet), og hvordan dere håndterte dem.
> **Budsjett:** ca. 300 ord

**Stikkord (slettes):**
- KI-testen tok feil (story 5.1): den forventet at appen skulle godta en ny analyse, men FR-21 sa nei. PRD-en avgjorde.
- 875 automatiske tester besto, men skjermleseren leste ikke feilene (F-2). Bare manuell kontroll fant det.
- For store løsninger: det første UX-konseptet ble nesten en full simulering av brukerflyten. Ca. 800 linjer sikkerhetskode for ekte kjøring som ingenting i appen starter (review av #147 og #152, 9.12.).
- Dokumentasjon som blir utdatert: en dagsstatus i `teststrategi.md` var feil samme dag (review av #156).
- KI endret anbefaling: i #38 anbefalte KI først B (ingen ekte kjøring). Da du spurte hva som gir best karakter, ble det A med tidsgrense. Du sjekket selv om forslaget brøt med PRD-en (begge gjorde det), og gjorde det til din stemme (kommentar i #38, 9.12.).

**Skriv her:**

En av de KI-spesifikke utfordringene vi har tenkt mest på, er at spørsmålene vi stiller, ser ut til å styre svaret vi får når vi ber KI-en om hjelp til å ta et valg vi er usikre på. Et eksempel er da KI-en skiftet anbefaling i #38. Først anbefalte den B, som var minst arbeid. Men da Elisabeth spurte hva den anbefalte hvis vi ville ha best mulig karakter, svarte den A, som absolutt ga mest arbeid. Vi er litt redde for at den alltid vil anbefale det alternativet som krever mest arbeid når spørsmålet handler om karakter, fordi den tenker at mer arbeid gir bedre resultat. Derfor spurte vi også hva som var i tråd med PRD-en, men etter den sjekken anbefalte den fortsatt A. Vi valgte A, og testen med ekte språkmodell ga det resultatet vi håpet på. Likevel har vi lært å stille flere spørsmål fra ulike vinkler før vi stoler på en anbefaling, og å la gruppa ta den endelige beslutningen.

En annen KI-spesifikk utfordring oppdaget vi under den manuelle kontrollen. Før kontrollen hadde KI-en laget mange automatiske tester, og alle var grønne. Likevel fant den manuelle testen med tastatur og Skjermleser fire feil som KI-en ikke hadde fanget opp. I ettertid har vi lært at det kommer av at det er KI-en selv som bestemmer hva den skal teste. Har den for eksempel ikke tenkt på hvordan en skjermleser faktisk oppfører seg, klarer den ikke å teste det ordentlig. KI-en sjekker altså bare det den selv tror er riktig.



---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

> **Malen:** Effektivitet og produktivitet (arbeidshastighet, eksempler). Læring og forståelse. Kvalitet på koden (eksempler på forbedringer KI foreslo).
> **Budsjett:** ca. 300 ord

**Stikkord (slettes):**
- Mange tester raskt: 989 automatiske tester og 9 nettlesertester per 9.12.
- KI som reviewer: fant kontosletting (#53), retting som bare virket i ett steg (#134), utdatert status (#156) og død kode (#147).
- Rask utforskning: ni UX-konsepter på to dager.
- Hva lærte du selv? For eksempel om tilgjengelighet (skjermleser, `aria-hidden`), Git, sikkerhet og kostnadskontroll.

**Skriv her:**
Den største fordelen med KI-assistansen var at vi kunne lage en mye større app enn vi ellers ville klart. Ingen av oss er erfarne programmerere, så det ville vært svært utfordrende å lage en app med innlogging, PDF-lesing, gap-analyse og over 1000 automatiske tester uten KI. Da hadde vi måttet velge et mye mindre prosjekt, og vi hadde ikke fått like godt innblikk i alle sidene ved apputvikling.

KI hjalp oss med å lære om sikkerhet, særlig om hvordan API-nøkler skal håndteres. En API-nøkkel skal aldri legges inn i repoet, fordi andre da kan få tak i den. Det finnes automatiske programmer som leter etter nøkler i offentlige repoer, og en nøkkel som er lagt inn, ligger igjen i historikken selv om fila slettes senere. Den som har nøkkelen, kan bruke den på vår regning. Derfor lå nøkkelen bare i en lokal `.env`-fil som Git ignorerer, og repoet har en `.env.example` uten ekte verdier. Dette mener vi er veldig viktig læring også til senere, fordi vi i arbeidslivet kan komme til å jobbe med systemer der en lekket nøkkel kan gi tilgang til kundedata eller koste mye penger.

KI-assistanse var også viktig for kvaliteten på koden. For eksempel rettet vi feil fra den manuelle kontrollen med skjermleser, og en uavhengig KI-gjennomgang fant at rettingen bare gjaldt ett av stegene og ikke resten av appen. Den feilen hadde det vært svært utfordrende å finne selv. Samtidig var vi nøye med ikke å stole blindt på alt KI-en foreslo. Vi har hele tiden sjekket forslagene, både gjennom review og ved å teste rettingene.



### 4.2 Begrensninger og ulemper

> **Malen:** Kvalitet og pålitelighet (feil fra KI, hvordan oppdaget). Avhengighet og forståelse (for avhengige? hindret KI læring?). Kreativitet og problemløsning.
> **Budsjett:** ca. 300 ord

**Stikkord (slettes):**
- Feil som tester ikke ser (F-2), og tester som tar feil (5.1).
- Mye tekst og kode å kontrollere. Lange PR-beskrivelser og dokumenter kan friste til å godkjenne uten å lese.
- Ble du avhengig? Hva skjønte du, og hva stolte du bare på?
- Kreativitet: KI trekker mot vanlige mønstre (UX-konseptene), og du måtte styre bestillingen.

**Skriv her:**
Vi har lært at KI også har begrensninger. En av dem er at feilene KI gjør, noen ganger ser helt riktige ut. Et eksempel er sluttsjekken, der KI-en hjalp Elisabeth og krysset av for at installasjonstesten på en annen PC var bestått. Testen var bestått, men den var gjort som ny bruker på Helles egen PC. Det er ikke det samme, fordi programmer som Git allerede var installert på PC-en, og Helle kjenner appen. Testen kunne derfor ikke vise at sensor får appen til å kjøre på en helt ren maskin bare ved å følge README. KI-en sjekket at testen var bestått, men ikke hvordan den var gjort. Miranda fant feilen, og avviket ble ført som et eget vedtak (vedtak 21). Slike feil er svært vanskelige å oppdage, men ved å bruke flere KI-er og review fra hverandre klarte vi å finne og rette dem.

En annen begrensning vi har sett, er at det fort kan bli lett å godkjenne noe KI-en foreslår uten at vi helt vet hva vi svarer ja til. Det er et stort prosjekt med mange faser og mange valg som må tas. Når vi har dårlig tid eller er usikre på hva som er best, er det fort gjort å godkjenne noe vi ikke har helt kontroll på. Et eksempel er da KI-en til Elisabeth la inn en regel om at passord kan ha høyst 256 tegn, selv om PRD-en ikke sa noe om det. Det ble ikke oppdaget før kryssgjennomgangen, så forslaget må ha blitt godkjent uten at Elisabeth helt forsto hva det innebar. Heldigvis ble det oppdaget nettopp fordi vi sjekker hverandres arbeid, og regelen ble gjort til et eget vedtak i PRD-en (vedtak 17).



### 4.3 Sammenligning: med og uten KI

> **Malen:** Hva ville vært annerledes? Hvilke deler ville vært vanskeligere eller lettere? Ville sluttresultatet vært bedre eller dårligere?
> **Budsjett:** ca. 150 ord

**Stikkord (slettes):**
- Omfanget (konto, PDF-innlesing, tre steg, kostnadssperre, nesten 1 000 tester) ville neppe vært mulig på ett semester uten KI.
- Men: mer kode enn appen trenger, og mer tid på kontroll og review.

**Skriv her:**
Det er vanskelig for oss å sammenligne, siden ingen av oss har laget en app uten KI før. Det vi ser for oss ville vært vanskeligere, er å skrive koden, og som nevnt tidligere å finne feil i både egen og hverandres kode. Samtidig tror vi at noen deler kunne vært lettere uten KI. Hadde vi ikke brukt KI hele veien, hadde vi forstått koden linje for linje gjennom hele prosjektet, og passordregelen som slapp gjennom uten at Elisabeth fikk det med seg, hadde aldri dukket opp. Det er derfor vanskelig å si hva som er best. Med KI får vi til større prosjekter, men med mindre forståelse for hver linje i koden. Uten KI blir prosjektene mye mindre, men forståelsen større. Vi tror det er to ulike ferdigheter, som passer til ulike oppgaver i arbeidslivet.



### 4.4 Samlet vurdering

> **Malen:** Var KI netto positiv eller negativ? Hva var den viktigste lærdommen om KI i utviklingsprosessen?
> **Budsjett:** ca. 120 ord

**Skriv her:**
Totalt sett har KI vært en stor fordel for oss. Ingen av oss er erfarne programmerere, og uten KI hadde vi måttet velge et mye mindre prosjekt. Samtidig har vi sett at feilene KI gjør, noen ganger ser helt riktige ut, og at det fort kan bli lett å godkjenne noe vi ikke har helt kontroll på. Det som har gjort at det likevel har fungert, er at vi har sjekket hverandres arbeid, både med flere KI-er og med review fra hverandre. Det viktigste vi har lært, er at KI er et godt verktøy, men at det er vi som har ansvaret for det den lager.



---

## 5. Etiske implikasjoner

> **Budsjett:** ca. 100 ord per underpunkt (500 til sammen)

### 5.1 Ansvar og eierskap

> **Malen:** Hvem er ansvarlig for koden når KI har bidratt? Hvordan sikrer man kvalitet? Opphavsrett og intellektuell eiendom.

**Stikkord (slettes):** review før merge, du godkjenner og står ansvarlig. PRD-en som fasit.

**Skriv her:**



### 5.2 Transparens

> **Malen:** Bør det være åpent at KI er brukt? Hvordan dokumenterer man KI sitt bidrag? Konsekvenser av å ikke være åpen.

**Stikkord (slettes):** «Co-Authored-By: Claude …» i commits, «Review skrevet sammen med Claude Code» i reviews, sesjonslogger i `.logs/`. HiMolde har en KI-erklæring (`ki-erklering-norsk---himolde.pdf` i Nedlastinger). Sjekk om den skal leveres.

**Skriv her:**



### 5.3 Påvirkning på læring og kompetanse

> **Malen:** Hvordan påvirker KI-avhengighet fremtidig kompetanse? Hvilke ferdigheter risikerer man å ikke utvikle? Balanse mellom effektivitet og læring.

**Skriv her:**



### 5.4 Arbeidsmarkedet

> **Malen:** Hvordan kan KI påvirke fremtidige IT-jobber? Hvilke roller blir viktigere eller mindre viktige? Din egen fremtidige karriere.

**Skriv her:**



### 5.5 Datasikkerhet og personvern

> **Malen:** Hvilke data delte dere med KI-verktøy? Risikoer ved å dele kode og data. Hvordan tenke sikkerhet?

**Stikkord (slettes):** bare fiktive testpar. Personopplysninger fjernes før sending til modellen (#124). API-nøkkelen ligger aldri i repoet (`.env`, NFR-4). Hele repoet, logger og PR-er er delt med Claude Code. Betalingsdetaljer i #138 (du anbefalte å fjerne dem).

**Skriv her:**



---

## 6. Teknologiske implikasjoner

> **Budsjett:** ca. 120 ord per underpunkt

### 6.1 Kodekvalitet og vedlikehold

> **Malen:** Hvordan påvirker KI-kode langsiktig vedlikehold? Er KI-kode like forståelig? Utfordringer med å feilsøke KI-kode.

**Stikkord (slettes):** moduler uten bruk (#147, #152), private metoder brukt på tvers (`_tildel`), Ruff som felles stil.

**Skriv her:**



### 6.2 Standarder og beste praksis

> **Malen:** Følger KI alltid beste praksis? Eksempler på utdaterte eller dårlige løsninger. Hvorfor validere KI sine forslag.

**Stikkord (slettes):** misvisende feiltype (`Kostnadssperre` for feil datatype, #147), testnavn som lover mer enn testen sjekker (#118), ustabile dialogtester som feilet 1 av 5 ganger (rettet i #134).

**Skriv her:**



### 6.3 Fremtidig utvikling

> **Malen:** Hvordan vil KI påvirke programvareutvikling? Hvilke ferdigheter blir viktigere? Dine anbefalinger for bruk av KI.

**Skriv her:**



---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

> **Malen:** De 3–5 viktigste tingene du lærte.
> **Budsjett:** ca. 150 ord

**Skriv her:**



### 7.2 Hva ville du gjort annerledes?

> **Malen:** Tekniske valg, bruk av KI, samarbeid og organisering.
> **Budsjett:** ca. 150 ord

**Stikkord (slettes):** sprint-status tidligere (kom først 3.12.), ekte modell tidligere i løpet, færre og mindre dokumenter, review-dag fast i uka.

**Skriv her:**



### 7.3 Anbefalinger

> **Malen:** Råd om effektiv bruk av KI, fallgruver å unngå, beste praksis dere oppdaget.
> **Budsjett:** ca. 150 ord

**Skriv her:**



### 7.4 Personlig refleksjon (individuelt)

> **Malen:** Personlig refleksjon over egen læring og utvikling.
> **Budsjett:** ca. 500 ord

**Stikkord (slettes):** teksten under er kopiert fra din 7.4 på branchen `refleksjon-7-4-elisabeth` (siste versjon, `3bc6cac`). Oppdater den med det som har skjedd siden, for eksempel story 5.3 og skjermleseren, reviewene i desember og beslutningen om ekte modell.

**Skriv her:**
Fra starten valgte jeg å bruke KI som coach. Jeg ville forstå hva som skjedde og ta flere av avgjørelsene selv, i stedet for å la KI-en velge for meg.

Det mest utfordrende var at jeg i starten ikke forsto noe av det. Jeg fulgte med på videoene og all undervisningen, men det var mye å ta inn, så jeg måtte begynne å prøve meg fram. Jeg spurte KI-en om det jeg ikke forsto, og så etter hvert hvor godt den kunne hjelpe meg, ikke bare med oppgaven, men også med å forstå. Det var også stressende at KI-en tidlig prøvde å pushe og merge uten at jeg hadde bedt om det. Det virket så endelig og litt skummelt. Å jobbe slik tok lengre tid til å begynne med, men det har absolutt vært verdt det.

Det tydeligste eksempelet var ATS. Jeg ville først ha det med i versjon 1, men da jeg lærte hvordan en gap-analyse virker, forstod jeg at ATS ikke ga nok til å ta tid fra kjernen. Jeg gikk motsatt vei da KI-en foreslo å utsette tone og stil, fordi det kan gi stor effekt i et søknadsbrev uten mye ekstra arbeid.

Det som har fungert godt i samarbeidet, er at vi stort sett jobber til forskjellige tider. Jeg har 100 % jobb og tre små barn, og de andre har vært veldig fleksible, så vi har fått til møter når det trengs. Det har også gjort det litt tregt til tider, fordi jeg bare kan jobbe på faste tidspunkter. Jeg tror det er en fordel at vi bruker forskjellige KI-verktøy, fordi de da kan gjennomgå hverandres arbeid. Fordi jeg aldri har skrevet kode med høy selvtillit og tenkt at alt var bra, har jeg ikke slitt med tilbakemeldingene fra de andre. Jeg har satt pris på dem.

Jeg har også lært å mistro testene mine. Da jeg endret koden med vilje, viste det seg at noen av testene ga grønt uten å teste det de sa.

To ting ville jeg gjort annerledes. Jeg la mappestrukturen før arkitekturen var ferdig. Og jeg bygde økten som tre PR-er som måtte merges i rekkefølge, noe som gjorde gjennomgangen tyngre for de andre. Det viktigste jeg tar med meg, er å gå kritisk gjennom rettingene. Hadde jeg vært enda flinkere med det, hadde vi kanskje sluppet å vente så mye på hverandre.

Jeg har vært i arbeidslivet i mange år, og jeg ser store muligheter med KI, samtidig som det gjør meg litt bekymret. Når man er usikker, er det lett å gjemme seg bak det KI-en foreslår og håpe at det stemmer. Ofte går det bra, og da kan KI være et kjempefortrinn. Men i en jobb der det ikke er rom for feil, kan det være skummelt hvis ingen egentlig har forstått og kontrollert det KI-en har foreslått. Det opplevde jeg selv i prosjektet, da både jeg og KI-en mente en feil var rettet, og det var de andre som fant at rettingen var feil.


---

## 8. Vedlegg (valgfritt)

- Skjermbilder: `docs/skjermbilder/`
- GitHub: https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl
- Planleggingsdokumenter: `_bmad-output/planning-artifacts/`

---

**Ordantall:** [ca. antall ord]
