---
title: 'API-modus med leverandørvarsel og kostnadssperre'
type: 'feature'
created: '2026-12-02'
status: 'done'
baseline_commit: '588893d8a3e219c79937244de8c94e578f64fb87'
route: 'dispatch'
---

<frozen-after-approval reason="Oppdrag og avgrensning i issue 36">

## Intent

Implementer story 4.1–4.4. API-modus krever servernøkkel og øktbekreftelse. Mock forblir standard. Ekte transport forblir sperret under utvikling og verifisering. Bruk fiktive priser og data og falsk transport i budsjettøvelsen. Teams føres manuelt av gruppa.

</frozen-after-approval>

## Oppdatert status ved sluttsjekk 10.12.2026 (#42)

Story 4.1–4.4 / #36 er implementert, gjennomgått og testet med **simulert leverandør**. Leverandørvarsel, API-adapter og kostnadssperre er ferdig i den avgrensede mock-/offline-leveransen. Ordinær app har fortsatt **ingen aktiv betalt HTTPS-transport**. Den isolerte transporten er levert separat i #99, og #160 opprettet en egen, sperret CLI for en mulig godkjent analyse i #38. `done` betyr her ferdig **#36/offline-omfang**, ikke at ekte modelltest eller leverandøravstemming er gjennomført. Eldre «gjenstår»-punkter nedenfor er en historisk logg og beskriver ikke nødvendigvis gjeldende status; faktisk resultat av #38 føres i testrapporten.

## Code Map

- `app/models/contracts.py` definerer adaptergrensesnittet. `app/application.py` validerer resultat og fjerner feiltekster.
- `app/routes/steg_1.py` og `app/routes/steg_3.py` kobler økter og revisjoner til operasjonskoordinatoren.
- `app/main.py` velger adapter. Økten eier leverandørbekreftelsen.

## Tasks & Acceptance

- Bygg Responses-adapter med strukturert resultat, begrensninger, én transportutsending og trygg feilkategorisering.
- Legg inn varsel før modellen kan starte. Avbryt skal bevare arbeidsdata. Bekreftelsen er begrenset til aktiv økt.
- Håndhev tildeling og reservasjon i hele øre, prosesslås og konservativ beregning. Sperr ved usikkerhet og behold reservasjon fram til dokumentert oppgjør.
- Verifiser med falsk transport, låst pytest-miljø og Edge i mock.

## Implementation Notes

Den vanlige appoppstarten velger Responses-adapteren i API-modus. Adapteren har ingen transport ved ordinær oppstart. Terminaløvelsen tildeler fiktive hele øre, beregner kostnad med fiktive priser og sender gjennom falsk transport under maskinlåsen. Reservasjonen beholdes ved HTTP-feil, tidsavbrudd og uavklart fakturering. Funksjonen for dokumentert oppgjør er testet separat.

## Review Triage Log

- Høy, rettet. Lagde en stengt standardtransport i stedet for å slutte fra transportfunksjonens identitet at den var simulert.
- Middels, rettet. Avbryt poster et eget CSRF-beskyttet valg, bevarer redigerte skjemaopplysninger og forkaster ventende samtykke. Escape bruker samme valg.
- Middels, dokumentert. Den aktive operasjonen har totalfrist på 30 sekunder. Den underliggende DNS-resolveren kan fremdeles holde en arbeidstråd opptatt. Betalt transport er sperret.
- Middels, forbedret. Sendte mindre analysestruktur og fjernet gjenkjennelige CV-kontaktfelter og unødvendig identifisert navn. Fritekst kan fremdeles inneholde personopplysninger.
- Middels, rettet. Bekreftelsesknappen får ventestatus og sperres etter innsending.
- Middels, rettet. Terminaløvelsen bruker nå adapteren med samme simulerte tildeling.
- Middels, rettet. Gyldighet sjekkes før varsel og en eldre innsending kan ikke erstatte varselet fra en nyere innsending.
- Middels, rettet. Godta eksplisitt navn eller en gjenkjennelig kontaktblokk, ellers bruk plassholder. Modellen velger ikke den endelige signaturen.
- Middels, rettet. Begge tekstvalg og HTTPS-grensen er testet med falske svar og forbindelser.
- Middels, avgrenset. Appen beholder hele reservasjonen. Automatisk kobling til leverandørens sluttfaktura inngår ikke i denne simulerte øvelsen.

## Oppfølging av PR #78

Deaktivert transport, utilstrekkelig bekreftet restbudsjett og manglende verifisert kostnadsdekning har hver sin feilmelding. Alle tre stopper før utsending og gir ingen «Prøv igjen»-handling. Den tidligere `send_openai` var en sperret standardfunksjon. Den separate `_post_openai` kunne opprette en HTTPS-forbindelse, men var bare koblet til en test med falsk forbindelse. Begge er fjernet. Adapterens ordinære transport er nå fraværende, og simuleringen får sin falske transport eksplisitt.

Brevet får en normalisert avslutning. Tomme linjer, enkel tegnsetting og utheving kan variere. Serveren godtar én avslutning med en signaturlinje, forkaster den modellskrevne signaturen og setter inn navnet utledet fra CV-en eller plassholderen. Ekstra tekstlinjer etter hilsenen blir avvist. Gjenkjennelig søkeridentitet tas ut av CV-grunnlaget før sending. Brevåpningen og brødteksten omfattes fortsatt av modellkontrakten og må vurderes mot de fiktive fasitene før ekte testing.

### Oppfølging av Helles gjennomgang 3. desember 2026

- **Rettet i denne PR-grenen:** Internmarkørene `[navn fjernet]` og `[e-post fjernet]` avvises nå dersom modellen gjengir dem i søknadsbrev eller formuleringer. Instruksjonen ber også modellen utelate dem. Avvisning brukes fremfor stille tekstendring; feil håndteres som ugyldig modellresultat.
- **Rettet:** Gjenkjenning av CV-navn med bindestrek og apostrof samt varierende mellomrom rundt `Navn :` bruker nå samme mønster for signatur og fjerning før transport. `Med vennlig hilsen` kan normaliseres til standardavslutningen.
- **Dokumentert:** `SUPERSOKER_OPENAI_MODELL` i README og forskjellen på API-rutenes budsjettmeldinger og terminaløvelsens samlede avvisningsmelding.
- **Tester lagt til:** Regresjonstester med fiktivt CV-grunnlag og falsk transport for navn og personvernmarkører. De er **ikke kjørt på nytt** i denne oppfølgingen; tidligere rapporterte 684 beståtte pytest gjelder en eldre commit og skal ikke brukes som resultat for disse rettelsene.
- **Rettet i oppfølgingen:** Helles hovedfunn om 16 000 byte mot dokumentenes to grenser på 10 000 tegn. API-adapteren bruker nå samme `TEKSTGRENSE` som dokumentlesingen og en separat totalgrense på 256 000 byte for hele JSON-forespørselen. Den tar høyde for to ganger tegnbegrensningen, dobbelt JSON-escaping og plass til modellskjema, krav og svar. Ved ekte autorisering må `Kostnadstak.input_tokens` dekke minst totalgrensen, med verifisert maksimal tokenkostnad; ellers sperres sendingen konservativt. Grensen betyr ikke at en bestemt modell eller budsjett allerede er godkjent.
- **Regresjonstester lagt til:** Fiktiv CV og annonse helt opptil 10 000 tegn hver, inkludert norske og kinesiske tegn og escapet JSON, blir sendt via falsk transport når kostnadstaket dekker hele forespørselen. Tekst over dokumentgrensen, for lavt verifisert budsjettak og en urimelig stor totalforespørsel avvises før transport. Disse testene er ikke ennå kjørt i hele pytest-miljøet.
- **Rettet i Unix-prosesslåsen:** I stedet for en forutsigbar låsfil direkte i delt `/tmp`, bruker alle prosesser for **samme Unix-konto** `~/.supersoker-ad6/leverandor.lock`, der hjemmekatalogen hentes fra operativsystemets brukerdatabase (ikke `HOME`/`TMPDIR`). Låskatalogen må tilhøre prosessens UID og ikke være tilgjengelig for gruppe/andre. Den åpnes med `O_DIRECTORY | O_NOFOLLOW`; filen åpnes relativt til verifisert katalog med `O_NOFOLLOW`, `O_NONBLOCK` og kontroll av UID, type, rettigheter og hardlenkeantall før `flock(LOCK_EX | LOCK_NB)`. Manglende støtte eller utrygt oppsett stopper tildelingen. Brukerens egne `OSError` under den låste operasjonen blir ikke omskrevet til `Kostnadssperre`.
- **Sikkerhetsregresjon:** Nytt Unix-testgrunnlag kontrollerer private rettigheter, re-entrering, katalog-/fil-symlink, gruppe-/allmenn tilgang, hardlenke og FIFO, samt at kallerens egne `OSError` bevares. Testene er lagt til, men **ikke kjørt som del av repoets pytest-suite**. En isolert kontroll av den samme låsealgoritmen på Linux avviste alle seks usikre oppsett.
- **Begrensning ved aktivering:** Unix-låsen samordner *én OS-bruker på én maskin*, ikke ulike brukerkontoer, maskiner eller gamle prosesser som fortsatt bruker den tidligere låsfilen. Gruppas nøkkel skal derfor bare brukes i én godkjent prosess/konto; gammel prosess stanses og tilgang tilbakekalles før ny tildeling etter AD-6, og Teams-/leverandøravstemming må gjennomføres.
- **Rettet i API-tidsvinduet:** Selve modelloperasjonen beholder 30 sekunder, mens adapteren nå gir den injiserte transporten 20 sekunder og kontrollerer samme transportfrist etter retur. Differansen på 10 sekunder er en sikkerhetsmargin til validering, øktlåsing og publisering/feilhåndtering. Begge API-rutene bruker nå samme forståelige tidsfristmelding; tidligere villedende «Vi fikk ikke svar» ved timeout er erstattet. Ved timeout beholdes kostnadsreservasjonen når faktisk fakturering er uavklart. Falsk transport og simulert klokke brukes i nye regresjonstester. Full pytest/Ruff på siste gren må fortsatt gjennomføres.
- **DNS/ressursgrensen er fremdeles ikke bevist:** En transportfunksjon som ignorerer den oppgitte fristen kan fortsatt blokkere en arbeidstråd i `socket.getaddrinfo`. Den nye 20-sekundersgrensen er *ikke* en hard prosess- eller DNS-kansellering. Før ekte betalt trafikk i #38 må HTTPS-kallet derfor utføres med en kontrollerbar, tidsbegrenset prosessgrense der en DNS-blokkert underprosess kan termineres og ryddes innen operasjonsfristen. Prøv dette med falsk transport som henger i DNS, og dokumenter faktisk prosessopprydding og sperret kostnadsreservasjon.
- **Fortsatt åpent før ekte modelltest:** Prosessbundet terminaloppstart, verifisert DNS-/ressurskansellering og ekte HTTPS-transport. Kontroller konservativ maksimal kostnad, kjør hele testsettet og få uavhengig sikkerhetsreview før merge og aktivering.

### Hvorfor AD-6 har flere mekanismer

| Mekanisme | Hva den sikrer |
|---|---|
| Manuell tildeling fra ansvarlig i terminal | Kobler beløpet til en konkret prosess og en Teams-avstemming som trekker både dokumentert forbruk og uavklarte bevilgninger fra gruppens 100 kr. |
| OS-lås på samme maskin | Sperrer parallelle kjøringer selv om prosessene har hver sin teller. På Windows brukes navngitt mutex, og på Unix en låst fil. Teams og tilbakekalling av tidligere nøkkel håndterer andre maskiner. |
| Atomisk reservasjon | Gjør kontroll og trekk under samme lås slik at samtidige kall ikke kan bruke samme øre. |
| Eksakt og konservativ beregning | Regner med heltall, desimalpriser og eksakte brøker fram til avrunding opp til hele øre. Dekker beregnet maksimal eksponering. Ukjent pris, kostnadsgrunnlag eller restbeløp stopper utsending. |
| Prosessbundet tildeling | En ny prosess starter sperret. Tildelingen kan bare skje én gang per budsjettobjekt, og oppgjør frigjør kun dokumentert ubrukt beløp mens tildelingen er aktiv. Etter krasj står hele bevilgningen som uavklart i Teams fram til avstemming. |

### Før #38 kan autoriseres

1. Bekreft ansvarlig og godkjenning fra gruppa. Opprett et dedikert leverandørprosjekt og avklar databehandling og vilkår. Avstem Teams mot faktiske leverandørtall og utestående eksponering. Stopp tidligere prosess og verifiser tilbakekalling av gammel nøkkel før en ny prosess får tilgang.
2. Verifiser modell-ID, gjeldende makspriser for alle fakturerbare kategorier, hard grense for hele forespørselen med prompt og skjema, hard utgrense, konservativ valutakurs, avgifter og forsinkelse i fakturering. Knytt de kontrollerte verdiene til akkurat den godkjente modellen. Ukjent verdi eller usikker tidligere tilgang holder kjøringen sperret.
3. Implementer en eksplisitt terminaloppstart som holder OS-låsen i hele serverens levetid, tildeler midler én gang og injiserer samme budsjett og prisgrunnlag i modellen. Håndhev én godkjent serverprosess uten flere workers eller reload. Koble HTTPS-transport først i denne inngangen. Krev fast TLS-vert, ingen omdirigeringer eller automatiske nye forsøk, avgrenset svar og en håndhevet frist også for DNS og ressursopprydding.
4. Kjør hele oppstarts- og faktureringsforløpet med fiktiv transport, inkludert to prosesser, omstart, nøkkeltilbakekalling, tidsavbrudd, uavklart faktura og manuell retry. Verifiser samtykke og personvern for godkjent testdata. Dokumenter resultatet og få uttrykkelig godkjenning før en ekte nøkkel gis til den ene prosessen.
5. Bruk bare fiktive testpar i godkjent serie. Avstem etter kjøring og publiser dato, modell-/testversjon, antall kall, resultat og avstemt kostnad i #38. Trekk tilbake nøkkel ved avslutning. Hold reell tildeling og kostnadsmetadata i Teams.

### Review Findings

Kodegjennomgang av PR #124 (`miranda-38-cv-personvern`, e26ff4d), 2026-12-05. Fire uavhengige reviewere. Alle regresjoner er reprodusert ved å kjøre samme fiktive CV mot `origin/main` og PR-grenen.

- [x] [Review][Decision] **B1 avklart: personvern først** (Elisabeth i #125, støttet av Helle i #124, 7.12). En postadresselignende linje fjernes i hele CV-en uansett overskrift og postnummer (også 1900–2099). Smalt unntak gjelder tydelig datert teknologierfaring som `Python 3, 2020 Oslo kommune`. Noen legitime erfaringslinjer forsvinner; dette er en kjent begrensning, ikke grunnlag for å slippe gjennom adresser.
- [x] [Review][Decision] **B2 rettet:** `_cv_navn` kan finne kontaktbekreftelse etter seksjonsoverskrifter innenfor avgrenset kontaktvindu. Nye tester dekker kontakt 4–5 linjer under navnet og to overskrifter før kontaktfelt; kontroller på ny branch gjenstår.
- [x] [Review][Decision] **B3 rettet:** telefon alene kan føre til at en kandidat fjernes fra modellgrunnlaget dersom CV-tittelen finnes, men brevet bruker `[ditt navn]`. I oppfølgingen 08.12 utelukkes datert teknologierfaring som kontaktbekreftelse, så `Senior Utvikler\nErfaring\nJava 17, 2021 Bekk AS` ikke lenger skal bli signatur (test lagt til, ikke kjørt ennå).
- [x] [Review][Patch] «vei», «veien», «allé»/«alle» og tilsvarende adresselinjer dekkes av konservativt `_POSTADRESSE`-mønster og tester. Den senere redundante `_GATEADRESSE`-substitusjonen ble fjernet 08.12.
- [x] [Review][Patch] NBSP i telefonetikett og adresse støttes og er dekket i tester.
- [x] [Review][Patch] Telefonetikett uten kolon krever et gjenkjennelig nummer; erfaringslinjene `Mobil 2019 apputvikling` og `Telefon 2 år support` bevares. Ny test for nummer med etterfølgende parentes ble lagt til 08.12.
- [x] [Review][Patch] Testsuite dekker postnummergrensene 1899/1900/2099/2100/5003, adresser med/uten overskrift, `Tlf/Mobil +47` og ny parentesvariant. 08.12-endringer avventer ny lokal testkjøring.
- [x] [Review][Patch] Loggsetningen i `.logs/miranda-larsen/990-2026-12-02-08-06-08-api-budsjettsperre.md` presiseres som en KI-assistert gjennomgang, uten å tillegge det opprinnelige funnet en udokumentert person.
- [x] [Review][Defer] CV uten blanklinje og uten overskrift mister erfaringslinjer med årstall [app/models/api.py:147] — deferred: finnes også på main. PR-teksten om at erfaringslinjen «bevares» gjelder bare når den står etter en blanklinje eller en overskrift.
- [x] [Review][Defer] Navn med bare telefonlinje og uten CV-tittel blir ikke gjenkjent, og navnet sendes [app/models/api.py:124] — deferred: finnes også på main
- [x] [Review][Defer] Kontaktformater som ikke fanges: telefonnummer uten etikett, adresse uten komma eller over to linjer, `Tel`, `Mob.`, `Fødselsnummer` uten kolon, `CV – Ola Nordmann`, og navn skrevet med annen kasus i brødteksten [app/models/api.py:47] — deferred: finnes også på main
- [x] [Review][Defer] Kvadratisk backtracking i `_POSTADRESSE`: omtrent 3,4 s for 10 000 sifre [app/models/api.py:52] — deferred: finnes også på main (målt 3,45 s mot 3,44 s)
- [x] [Review][Defer] Den tidligere manglende beslutningsbegrunnelsen er nå ført under B1 ovenfor, med referanse til Elisabeths forslag i #125 og Helles review av #124. Ført som vedtak 19 i PRD §9, med henvisning fra AD-5 og risikotabellen i arkitekturen (2026-12-10).

### Oppfølging av Helles review 7. desember – nye funn (PR #124)

- [ ] [Review][Patch] **Funn 1 – feil signatur:** «Senior Utvikler» skal ikke gjenkjennes som navn på grunn av datert erfaringslinje uten blanklinje. Rettet 8.12 med eksklusjon av `_TYDELIG_ERFARING` i kontaktgrunnlaget; ny regresjonstest lagt til. Avventer pytest.
- [ ] [Review][Patch] **Funn 2 – telefon med parentes:** «Tlf 912 34 567 (privat)» skal ikke sendes til modell. Rettet mønsteret og lagt til tre nye varianter. Avventer pytest og kontroll av at legitime tekstlinjer fortsatt bevares.
- [ ] [Review][Patch] **Funn 3 – død kode:** `_GATEADRESSE` og ekstra substitusjon fjernet; `_POSTADRESSE` gjør konservativ fjerning. Avventer pytest.
- [ ] [Review][Patch] **Funn 4 – svake navnetester:** kontaktvinduet kan hoppe over overskrifter og erfaring uten å bruke dem som kontaktbevis. To nye tester dekker femte linje og to mellomliggende overskrifter. Avventer pytest.
- [ ] [Review][Docs] **Funn 5–6:** Oppdatert PR-beskrivelse, beslutning og restanseliste, inkludert kjent tap av tvetydige erfaringslinjer og uavklarte betalte API-sperrer. Resultattall fra tidligere commits skal ikke brukes som dokumentasjon for endringene 8.12.

Ingen endring her er autorisasjon til ekte API-kall, og ingen ekte persondata eller nøkler er brukt i testgrunnlaget.

**Rejected**

- `low`: Utsagnene i denne spec-en om at testene ikke er kjørt er utdaterte, og en oppføring for PR #124 mangler. Forkastet fordi rettingen ville endre selve spec-en under gjennomgang. Kriterium 1 i CLAUDE.md taler likevel for å oppdatere den.
- `false`: CRLF er ikke testet. Det har ingen betydning, fordi `app/application.py:124` normaliserer linjeskift før CV-en når adapteren.
- `low`: U+2028 og form feed som linjeskille. Lite sannsynlig i limt CV-tekst.
- `low`: Magiske tall og manglende docstring i `_fjern_postadresser`. Ingen konkret skade er påvist.
- `low`: Testen kaller den private metoden `ApiAdapter._grunnlag`. Det følger eksisterende mønster i testfila.
- `low`: Loggen gjentar teststatistikk, Plan-avsnittet beskriver hva som ble gjort, og filnavnet heter `api-budsjettsperre`. Kosmetisk.
- `low`: Unix-låstestene hoppes over på Windows. Det skyldes ikke PR-en og er opplyst i PR-teksten.
- `low`: Overskriftsvarianter som `Work Experience` og `## Erfaring` gjenkjennes ikke. Koden faller da tilbake på blanklinjeregelen, som dekkes av første beslutningspunkt og første utsatte punkt.
- `low`: Stillingstittel fulgt av e-post blir tatt som navn. Oppførselen er uendret fra main, og oppsettet er lite sannsynlig.
