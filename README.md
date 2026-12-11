# Supersøker

Gruppe **G66 — over 30?** · Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Supersøker hjelper unge jobbsøkere å tilpasse en søknad til en stilling, uten å påstå noe CV-en ikke viser. Brukeren legger inn CV og stillingsannonse. Appen viser hvilke krav CV-en dokumenterer, lar brukeren fortelle om det som mangler, og lager et utkast eller forslag til formuleringer som brukeren redigerer selv. Hva som skal bygges, står i [PRD-en](_bmad-output/planning-artifacts/prds/prd-supersoker-2026-11-03/prd.md).

**Status 2026-12-10:** Hele kjerneflyten virker i mock-modus: konto og innlogging, CV og annonse (innliming, TXT eller PDF), gap-analyse med svar, og en tekst som kan redigeres og kopieres. Flyten er testet automatisk gjennom HTTP og i en ekte nettleser, også redigering og kopiering i steg 3, se [testrapporten](_bmad-output/implementation-artifacts/testrapport.md). API-adapteren, leverandørvarselet og budsjettsperren er på plass og testet med simulert leverandør, men API-modus i appen stopper før betalte kall. Gruppa har avgrenset kjøringen mot ekte språkmodell til ett kontrollert analysekall av testpar 1, som ble gjennomført 10.12.2026 utenom appen ([vedtak 20](_bmad-output/planning-artifacts/prds/prd-supersoker-2026-11-03/prd.md#9-vedtak), [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38)). Utfallet står i testrapporten. Status per story står i [`sprint-status.yaml`](_bmad-output/implementation-artifacts/sprint-status.yaml). Innleveringsfristen er 15. desember 2026.

| Steg 2: hva CV-en dokumenterer, og hva som mangler | Steg 3: teksten og hva den bygger på |
|---|---|
| ![Steg 2 med gap-analysen for testpar 1: ett krav mangler dokumentasjon og har et svar, tre krav er dokumentert i CV-en](docs/skjermbilder/steg-2-gap-analyse.png) | ![Steg 3 med søknadsbrevet for testpar 1, huskelisten «Før du sender» og «Teksten bygger på»](docs/skjermbilder/steg-3-teksten.png) |

Skjermbildene er tatt i mock-modus med testbrukeren og testpar 1, så alt innholdet er fiktivt.

## Forutsetninger

- **Git**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)**, prøvd med 0.8.23. uv henter og bruker Python 3.12 selv (`.python-version`), så Python trenger ikke installeres på forhånd.
- **Valgfritt:** [Node.js](https://nodejs.org/), prøvd med 22, for testene som kjører JavaScript. Uten Node hoppes de over. Nettlesertestene trenger Chromium, som lastes ned med egen kommando (se «Nettlesertester»).

Appen er prøvd på Windows 11.

Installer uv hvis du ikke har det, og åpne en ny terminal etterpå:

```sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# macOS og Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Installasjon og oppstart

```sh
git clone https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl.git
cd G66-larsen-nybo-orlien-pihl
uv sync
uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Appen starter i **mock-modus uten `.env` eller API-nøkkel**. Du trenger ikke konfigurere noe for å prøve den. Se «Konfigurasjon» nedenfor dersom du vil endre standardoppsettet.

Åpne <http://127.0.0.1:8000> i nettleseren. Du skal se «Mock-modus er på – ingen tekst sendes til en språkmodell.» Stopp appen med `Ctrl+C`.

Appen er laget for datamaskin og fungerer i nettleservinduer fra 1024 px bredde. Mobil og nettbrett støttes ikke (vedtak 15 i PRD-en).

Under utvikling kan du legge til `--reload`, så starter appen på nytt når filer endres.

## Innlogging og testbruker

Alle sider unntatt innlogging og registrering krever innlogging. Appen har en ferdig testbruker i mock-modus, så du slipper å opprette konto:

| | |
|---|---|
| E-post | `testbruker@supersoker.no` |
| Passord | `Supersoker-test-2026` |

Testbrukeren lastes automatisk ved oppstart i mock-modus og finnes bare i serverens RAM. Den lagres ikke i SQLite og er utilgjengelig i API-modus.

Eldre databaser med kontoer av ukjent opphav kan blokkere API-oppstart. Behold den gamle fila og sett `SUPERSOKER_DATABASE` til en ny databasebane hvis appen melder fra om ukjent opphav. Eldre appversjoner må ikke skrive til en database som den nye løsningen har merket.

Du kan også opprette en egen konto med «Opprett konto» (e-post og passord på 8–256 tegn; navn lagres ikke).

Kontoene ligger i SQLite-filen `data/supersoker.db`, som opprettes automatisk og ikke er med i Git. Der lagres bare e-post og Argon2id-hash av passordet.

Kjente begrensninger:

- Økten utløper etter 30 minutter uten aktivitet, og midlertidige arbeidsdata slettes. Innsendinger forlenger den: knappene i steg 1, lagring av svar i steg 2 og av den redigerte teksten i steg 3 (også den automatiske) og «Lag tekst». Det gjør også lenkene i stegindikatoren og tilbakeknappene. Sideoppdatering og skriving i steg 1 uten innsending gjør det ikke. Uten trafikk slettes data ved neste vellykkede bakgrunnsrydding, som kjøres med 60 sekunders intervall.
- Økter ligger i serverens minne. En omstart av serveren logger alle ut.
- Appen begrenser ikke antall innloggingsforsøk.

## Steg 1: CV og annonse

Etter innlogging legger du inn CV-en og stillingsannonsen:

- **CV:** Lim inn teksten, eller velg en TXT-fil (UTF-8) eller en tekstbasert PDF og trykk «Les inn filen». Teksten havner i CV-feltet og kan redigeres. Grensene er 2 MB for fila, 20 sider for PDF og 10 000 tegn for teksten. Skannede PDF-er (bare bilder) og DOC/DOCX støttes ikke.
- **Annonse:** Lim inn teksten, høyst 10 000 tegn.
- **Stilling og arbeidsgiver:** Første «Analyser kravene» viser de to feltene under annonsen, forhåndsutfylt når annonsen oppgir dem entydig. Kontroller dem, og trykk én gang til.

I mock-modus fyller «Last inn eksempel (testpar 1)» begge feltene med fiktiv tekst. Raskeste vei gjennom appen er å trykke den, og så «Analyser kravene» to ganger.

## Steg 2: Gap-analyse

Steg 2 viser kravene CV-en ikke dokumenterer, og kravene den dokumenterer med et ordrett sitat fra CV-en. Serveren kontrollerer hvert sitat, og ett ugyldig sitat avviser hele analysen. Ansettelsesvilkår vises separat og inngår ikke i opptellingen eller svarfeltene.

- «← Endre CV eller annonse» åpner dialogen «Endre CV eller annonse» (samme knapp i steg 1). Etter en analyse er CV, annonse, stillingstittel og arbeidsgiver skrivebeskyttet i steg 1, til du bekrefter med «Forkast og endre». Da forkastes analyse, svar og tekst (også det du har redigert), og feltene kan endres. «Avbryt» og Escape endrer ingenting. Trykker du «Analyser kravene» med uendret grunnlag etter forkastingen, får du meldingen «Endre CV-en eller annonsen før du analyserer på nytt.», og modellen kalles ikke.
- Svar på manglende krav lagres bare i den aktive serverøkten og er tilgjengelige ved sideoppdatering og stegbytte. Svarene forkastes ved utlogging, øktutløp eller hvis du bekrefter at grunnlaget skal endres.
- Velg «Helt søknadsutkast» (forhåndsvalgt) eller «Forslag til formuleringer», og trykk «Lag tekst». Teksten lages bare når du trykker. Er svar og teksttype uendret siden sist, går knappen til teksten du har, uten nytt modellkall. Valget av teksttype lagres i økten med en gang, også når ingen krav mangler.
- Har du redigert teksten i steg 3 og endret svar eller teksttype, åpner «Lag tekst» dialogen «Erstatt teksten». «Behold teksten» eller Escape lukker den, og du blir på steg 2 uten endringer. «Lag ny tekst» erstatter teksten og endringene dine. Mislykkes det, beholdes den gamle teksten med endringene.
- Feiler tekstkallet, beholdes svarene og eventuell tidligere tekst. «Prøv igjen» vises ved tidsavbrudd, midlertidig feil og ugyldig svar fra modellen, og gir høyst ett nytt kall.

## Steg 3: Teksten

Steg 3 viser søknadsbrevet eller formuleringsforslagene i et redigerbart felt. Endringene lagres fortløpende i økten («Lagrer …», så «Lagret i økten»), står igjen etter omlasting og er begrenset til 10 000 tegn (for lang tekst lagres ikke, og kuttes aldri). «Kopier tekst» kopierer bare feltets innhold, ikke veiledningen. Tillater ikke nettleseren kopiering, markeres teksten, og du bes trykke Ctrl+C. «Før du sender» har to råd og punktet «Kopier teksten», som hakes av etter kopiering og åpnes igjen når teksten endres. Uten JavaScript finnes ikke «Kopier tekst», og «Lagre teksten» lagrer teksten. Haken «Kopier teksten» huskes ikke etter sidebytte eller sideoppdatering. Ved siden av står «Teksten bygger på» med stilling, arbeidsgiver, CV-sitatene, svarene dine og om hvert manglende krav er besvart eller ikke nevnt i teksten. Serveren setter sammen listen fra analysen og svarene, ikke fra modellens svar. Under brevet kan det stå veiledning som ikke er del av søknaden. «← Endre svar eller tekstvalg» går tilbake til steg 2. Teksten på steg 3 er uendret til du trykker «Lag tekst» igjen og det lykkes. Har du endret svar eller teksttype siden teksten ble laget, står «Teksten ble laget før du endret svar eller tekstvalg. …» over brevet.

I mock-modus bruker teksten bare demosvarene som står ved hvert svarfelt, for eksempel «Jeg har ikke førerkort» eller «Jeg øvelseskjører til klasse B» i testpar 1. Skriver du noe annet, står svaret i «Teksten bygger på», og veiledningen sier «Mock brukte ikke svaret ditt om <krav>.»

## Testdata i mock-modus

Mock-modus har fire fiktive testpar. **Testfilene ligger i prosjektmappen du klonet**. Hvert testpar har en egen mappe med `cv.txt` og `annonse.txt`. Tabellen viser også **PDF-versjonen av CV-en**, med full sti og direkte lenke:

| Testpar | CV (TXT) | Annonse (TXT) | CV (PDF) |
|---|---|---|---|
| 1 – mangler sertifikat | [`tests/fixtures/job-applications/01-mangler-sertifikat/cv.txt`](tests/fixtures/job-applications/01-mangler-sertifikat/cv.txt) | [`annonse.txt`](tests/fixtures/job-applications/01-mangler-sertifikat/annonse.txt) | [`tests/testgrunnlag/pdf/01-mangler-sertifikat.pdf`](tests/testgrunnlag/pdf/01-mangler-sertifikat.pdf) |
| 2 – mangler verktøy | [`tests/fixtures/job-applications/02-mangler-verktoy/cv.txt`](tests/fixtures/job-applications/02-mangler-verktoy/cv.txt) | [`annonse.txt`](tests/fixtures/job-applications/02-mangler-verktoy/annonse.txt) | [`tests/testgrunnlag/pdf/02-mangler-verktoy.pdf`](tests/testgrunnlag/pdf/02-mangler-verktoy.pdf) |
| 3 – studieprosjekt dekker krav | [`tests/fixtures/job-applications/03-studieprosjekt-dekker-krav/cv.txt`](tests/fixtures/job-applications/03-studieprosjekt-dekker-krav/cv.txt) | [`annonse.txt`](tests/fixtures/job-applications/03-studieprosjekt-dekker-krav/annonse.txt) | [`tests/testgrunnlag/pdf/03-studieprosjekt-dekker-krav.pdf`](tests/testgrunnlag/pdf/03-studieprosjekt-dekker-krav.pdf) |
| 4 – alle krav dekket | [`tests/fixtures/job-applications/04-alle-krav-dekket/cv.txt`](tests/fixtures/job-applications/04-alle-krav-dekket/cv.txt) | [`annonse.txt`](tests/fixtures/job-applications/04-alle-krav-dekket/annonse.txt) | [`tests/testgrunnlag/pdf/04-alle-krav-dekket.pdf`](tests/testgrunnlag/pdf/04-alle-krav-dekket.pdf) |

De øvrige [testscenarioene](tests/testgrunnlag/README.md) ligger i **`tests/testgrunnlag/scenarioer/`**:

- **T-8:** `tests/testgrunnlag/scenarioer/t8-bare-vilkar/` og `tests/testgrunnlag/scenarioer/t8-kompetanse-og-vilkar/`. Begge har `cv.txt` og `annonse.txt`.
- **T-9:** `tests/testgrunnlag/scenarioer/t9-uten-krav/`, med [CV](tests/testgrunnlag/scenarioer/t9-uten-krav/cv.txt) og [grunnannonse](tests/testgrunnlag/scenarioer/t9-uten-krav/annonse.txt). Annonsevariantene ligger i **[`tests/testgrunnlag/scenarioer/t9-uten-krav/varianter/`](tests/testgrunnlag/scenarioer/t9-uten-krav/varianter/)**. Bruk samme T-9-CV når du prøver en variant med manglende eller tvetydig tittel/arbeidsgiver.

Slik bruker du et testpar i appen:

1. Velg testpar i tabellen over. Åpne CV-en fra kolonnen **CV (TXT)**, **kopier hele teksten** og lim den inn i CV-feltet i steg 1. Alternativt kan du bruke PDF-en i kolonnen **CV (PDF)**: velg «Last opp fil» i CV-kortet, finn fila og trykk «Les inn filen». Kontroller at teksten vises i CV-feltet.
2. Åpne annonsen i kolonnen **Annonse (TXT)** på **samme tabellrad som CV-en**, **kopier hele teksten** og lim den inn i annonsefeltet. For **T-8/T-9** velger du i stedet `cv.txt` og `annonse.txt` i den aktuelle mappen under `tests/testgrunnlag/scenarioer/`, slik stiene i T-8-/T-9-avsnittet over viser.
3. Trykk «Analyser kravene», kontroller stilling og arbeidsgiver, og fyll inn feltene appen ber om før du trykker igjen.

Mock-adapteren velger testparets scenario når CV og annonse har de samme ordene i samme rekkefølge som testparet, **og** hvert CV-sitat i fasiten står ordrett i CV-teksten. I annonsen gjør ulike mellomrom og linjeskift derfor ingenting. I CV-en gjør de det bare utenfor sitatene: et ekstra mellomrom eller linjeskift inne i et sitat gir det faste eksempelet. All annen tekst får et fast eksempel fra testpar 1, merket «Teksten din er ikke analysert. Dette er et fast eksempel med fiktivt innhold.» Overskriften viser da stillingen og arbeidsgiveren fra eksempelet, ikke dine. Test hele kjerneflyten med de fire originalparene som innlimt tekst, TXT og PDF og begge teksttypene (24 kombinasjoner); denne testen teller også modellkallene. Den andre kommandoen kjører T-8/T-9-scenarioene med begge teksttypene:

```sh
uv run pytest tests/test_kjerneflyt.py
uv run pytest tests/test_steg_3.py -k "test_t8 or test_t9"
```

## Kjente begrensninger i steg 1–3

- Omlasting før kvittering testes i nettleseren for steg 2 og 3, og fokus ved feil for steg 1 (se «Nettlesertester»). «Kopier tekst» testes i nettleseren, også når utklippstavlen avviser (se «Nettlesertester»).
- Uten JavaScript står dialogen «Erstatt teksten» i siden i stedet for over den. «Behold teksten» lukker den også da. Når dialogen vises, er adressen `/tekst` (svaret på skjemaet), så en sideoppdatering ber om å sende skjemaet på nytt og viser dialogen igjen, uten modellkall.
- I mock-modus signeres brevet alltid med navnet i testparet. API-adapteren (story 4.1) signerer med navnet fra CV-en når den finner et tydelig navn, og ellers med «Vennlig hilsen [ditt navn]».
- «Lager tekst …», sperren mot dobbelttrykk i nettleseren og samspillet med autolagringen har ingen automatisk test i repoet.
- Endringer du har skrevet i steg 1, men ikke sendt med en knapp, går tapt når du bruker en lenke til et annet steg.
- Tidsgrensen for PDF-lesing (10 sekunder) sjekkes før og etter uttrekk av hver side. Et resultat som passerer fristen avvises. Et påbegynt uttrekk fra én tung side kan kjøre ferdig.
- Serveren avviser skjemaer over 2,5 MB under mottak. Siden viser da sist lagrede innhold. Kort ned teksten eller velg en mindre fil før du sender på nytt.
- Appen finner bare stillingstittel og arbeidsgiver fra merkede linjer («Stillingstittel:», «Arbeidsgiver:») eller en førstelinje på formen «Tittel – Arbeidsgiver». I førstelinjen godtas et arbeidsgivernavn med stor forbokstav og et avsluttende virksomhetsord som «kommune» eller «AS». Navn på formen «Hotell Testvik» godtas også. En formulering som «Molde kommune søker ny kollega» fylles ikke inn. Andre arbeidsgivere, og alt annet appen ikke finner, fyller du inn selv. Kontroller også funnene.

## Konfigurasjon

Appen starter i **mock-modus** uten noen konfigurasjon, uten API-nøkkel og uten at data sendes ut av maskinen. Vil du endre noe, kopierer du eksempelfilen. `.env` er utenfor Git og skal aldri committes.

```sh
cp .env.example .env              # macOS, Linux og Git Bash
Copy-Item .env.example .env       # Windows PowerShell
```

| Variabel | Standard | Betydning |
|---|---|---|
| `SUPERSOKER_MODE` | `mock` | `mock` bruker ferdiglagde svar. `api` velger OpenAI-adapteren. Brukeren må bekrefte leverandørvarselet. Ordinær oppstart har ingen betalt transport. |
| `SUPERSOKER_DATABASE` | `data/supersoker.db` | Hvor kontodatabasen ligger. Mappen opprettes automatisk. |
| `OPENAI_API_KEY` | tom | Nøkkel til språkmodellen. Kreves i `api`-modus, og appen stopper ved oppstart hvis den mangler. |
| `SUPERSOKER_OPENAI_MODELL` | `gpt-6.1-terra` | Gruppen støttet Terra i Teams 27.11.2026 som erstatning for `gpt-5-mini`, som stenges 11.12.2026. Modell-ID og priser ble kontrollert før det ene godkjente kallet; eventuelle senere betalte kall krever ny godkjenning og pris-/budsjettkontroll. Vanlig API-oppstart er sperret. |

**Modellstatus per 10. desember 2026:** Gruppen vedtok i Teams 27. november å velge `gpt-6.1-terra` som erstatning for `gpt-5-mini`, støttet av Helle og Elisabeth. Terra ble kontrollert som tilgjengelig i Playground, og ett **kontrollert ekte analysekall** av det fiktive testparet P01 ble gjennomført via separat CLI 10.12.2026 (kjøre-commit `c1bace5`). **T-2 besto med 4/4 krav riktige**; OpenAI Analytics viste **1 forespørsel, 987 tokens og 0,0021 USD** registrert forbruk. Dette er ikke den opprinnelige 36-operasjonsserien, og vanlig API-modus i appen er fremdeles sperret. Den konservative reservasjonen var 366 øre; faktisk forbruk og Teams-logg dokumenteres i [testrapporten](_bmad-output/implementation-artifacts/testrapport.md), med lokal avstemming gjennomført og siste Excel-kopi bekreftet lastet opp til Teams 10.12.2026 (Teams-filen er ikke lest tilbake via integrasjon). Modellens listepriser ved kontrollen var **1,00 USD/1M inputtokens** og **5,00 USD/1M outputtokens**; se [offisiell modellside](https://developers.openai.com/api/docs/models/gpt-6.1-terra) og [stengingsoversikt](https://developers.openai.com/api/docs/deprecations).

### Simulert budsjettsperre

Kjør `uv run --locked python -m app.models.simuler_budsjett` fra en interaktiv terminal. Oppgi fiktivt tildelt beløp, avstemt forbruk og uavklart eksponering i hele øre. Øvelsen reserverer 11 fiktive øre for ett simulert kall og avslutter. Den lokale tildelingen utløper med prosessen.

I vanlig API-modus vises «API-modus er ikke åpnet for betalte kall ennå». Webrutene skiller mellom manglende verifisert kostnadsdekning og et bekreftet restbudsjett som er for lite. Den separate terminaløvelsen oppgir bare at simulert tildeling eller reservasjon ble avvist. Se [AD-6 og planen for #38](_bmad-output/implementation-artifacts/spec-gh-36-api.md#oppfølging-av-pr-78).

Mock er standard, og ingenting sendes ut av maskinen uten `SUPERSOKER_MODE=api`. Heller ikke `api`-modus gjør betalte kall: vanlig oppstart har ingen betalt transport, og budsjettsperren avviser kall uten verifisert kostnadsdekning. Det ene godkjente ekte analysekallet i v1 **ble gjennomført 10.12.2026** utenom appen via `app/ett_ekte_kall_cli.py` (vedtak 20), godt innenfor 100-kronersrammen. Bare ansvarlig nøkkelholder brukte en API-nøkkel i lokal, Git-ignorert `.env`; ingen nøkkel deles eller legges i repoet. Eventuelle nye betalte kall krever ny uttrykkelig godkjenning (AD-6 i [arkitekturen](_bmad-output/planning-artifacts/architecture/supersoker-v1/ARCHITECTURE-SPINE.md)).

## Tester og kodestil

```sh
uv run pytest                       # kjør testene
uv run ruff check .                 # sjekk kodestil
uv run ruff format --check .        # sjekk formatering
```

Testene krever hverken nøkkel eller nettverk. Ruff gjelder bare Python-filene i `app/`, `tests/` og `tests_nettleser/`. `tests/test_steg_3_kopiering.py` og `tests/test_lagring_js.py` kjører `app/static/steg_3.js` og `lagring.js` i Node.js (`tests/js/`, ingen pakker å installere) og hoppes over hvis `node` ikke finnes. På Windows hoppes 8 tester i `tests/test_api.py` over, fordi de bare gjelder låsfila som prosesslåsen bruker på Linux og macOS. Den niende testen, symlenkekontrollen i `tests/test_ett_ekte_kall_cli.py`, hoppes over når Windows-miljøet ikke tillater opprettelse av symlenker. På Windows er det derfor forventet at 9 tester hoppes over.

### Nettlesertester

`tests_nettleser/` kjører kjerneflyten med testpar 1 i en ekte nettleser (headless Chromium): innlogging, analyse, svar i steg 2 og teksten i steg 3, kopiering av teksten (også når nettleseren nekter), fokus ved stegbytte og ved feil, at et svar eller en redigering av teksten som ikke er lagret ennå, overlever en sideoppdatering, og dialogene «Erstatt teksten» og «Endre CV eller annonse» (fokus, Escape og at resten av siden er sperret). Appen startes automatisk i mock-modus på `127.0.0.1` med en midlertidig database, så du skal ikke starte den selv. Testene krever ingen nøkkel, og forespørsler utenfor testserveren stoppes.

Nettlesertestene ligger i en egen avhengighetsgruppe, `nettleser`, så `uv sync` og `uv run pytest` virker uten nettleser. Derfor må **alle** kommandoene under ha med `--group nettleser`. Første gang lastes Playwright-pakkene og Chromium ned (ca. 200 MB til sammen).

Installer Chromium én gang:

```sh
uv run --group nettleser playwright install chromium              # Windows og macOS
uv run --group nettleser playwright install --with-deps chromium  # Linux (installerer også systempakker, kan be om sudo-passord)
```

`--with-deps` installerer systempakkene med `apt` og virker derfor på Debian, Ubuntu og lignende distribusjoner. På andre Linux-distribusjoner må Chromiums systempakker installeres på annen måte.

Kopieringstesten gir nettleseren lov til å bruke utklippstavlen og skriver dit, så innholdet i utklippstavlen din kan bli erstattet mens testene kjører.

Kjør testene:

```sh
uv run --group nettleser pytest tests_nettleser
```

Regel for gruppa: PR-er som endrer `app/templates/` eller `app/static/`, kjører også nettlesertestene før PR, så fokus og autolagring ikke brytes uten at noen merker det.

## Planlegging og prosess

Prosjektet er styrt med BMAD, og dokumentene brukes og oppdateres underveis. Rekkefølgen under er fra idé til kode:

| Hva | Hvor |
|---|---|
| Product brief, med tilbakemelding fra faglærer | [`briefs/brief-supersoker-2026-09-16/`](_bmad-output/planning-artifacts/briefs/brief-supersoker-2026-09-16/brief.md) |
| PRD med krav (FR og NFR), testkrav (T) og vedtak (§9) | [`prd.md`](_bmad-output/planning-artifacts/prds/prd-supersoker-2026-11-03/prd.md) og [tilbakemelding fra faglærer](_bmad-output/planning-artifacts/prds/prd-supersoker-2026-11-03/tilbakemelding-prd.md) |
| Arkitektur og teststrategi | [`ARCHITECTURE-SPINE.md`](_bmad-output/planning-artifacts/architecture/supersoker-v1/ARCHITECTURE-SPINE.md) og [`teststrategi.md`](_bmad-output/planning-artifacts/architecture/supersoker-v1/teststrategi.md) |
| UX: utseende og oppførsel | [`DESIGN.md`](_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/DESIGN.md), [`EXPERIENCE.md`](_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/EXPERIENCE.md) og [samlet designforslag](_bmad-output/planning-artifacts/ux/samlet-forslag/README.md) |
| Epics og stories, koblet til krav og GitHub-issues | [`epics.md`](_bmad-output/planning-artifacts/epics.md) |
| Arbeidsfordeling og tidsplan fram til innlevering | [`arbeidsfordeling-2026-12-03.md`](_bmad-output/implementation-artifacts/arbeidsfordeling-2026-12-03.md) |
| Status per story | [`sprint-status.yaml`](_bmad-output/implementation-artifacts/sprint-status.yaml) |
| Spesifikasjon per PR og utsatt arbeid | [`implementation-artifacts/`](_bmad-output/implementation-artifacts/) og [`deferred-work.md`](_bmad-output/implementation-artifacts/deferred-work.md) |
| Testkjøringer, mutasjoner, manuelle kontroller og kostnader | [`testrapport.md`](_bmad-output/implementation-artifacts/testrapport.md) |
| Refleksjonsrapport | [`docs/refleksjonsrapport/`](docs/refleksjonsrapport/refleksjonsrapport.md) |
| Modellkontrakt (JSON-eksempler) | [`tests/fixtures/modellkontrakt/`](tests/fixtures/modellkontrakt/) |
| Oppgaver, pull requests og gjennomganger | [issues](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues) og [pull requests](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pulls) |
| Hva KI-en ble bedt om, hva som ble avvist eller rettet, og hva som gjenstår | [`.logs/`](.logs/), én mappe per gruppemedlem med `issues.md` for åpne punkter |

Vedtak om krav og teknologi står i PRD-en (§9) og i arkitekturdokumentet. Funn i KI-generert kode og hvordan de ble rettet står i spesifikasjonene (avsnittet «Implementation Notes» og «Review Triage Log») og i loggene.

## Mappestruktur

| Mappe eller fil | Innhold |
|---|---|
| `app/` | Selve appen: `main.py` (oppstart), `config.py` (innstillinger), `accounts.py` (kontoer i SQLite), `sessions.py` (økter og CSRF-vern), `application.py` (reglene for arbeidsflyten), `documents.py` (grenser, lesing av TXT/PDF og stillingsfelt), `gap_analyse.py` (validering av gap-analyse, CV-sitater og svar), `soknadstekst.py` (validering av generert tekst, kildegrunnlag og veiledning), `operasjoner.py` (vern mot dupliserte modellkall og sene svar), `models/` (modellgrensesnittet og mock-adapteren), `routes/` (sider, innlogging og steg, og `lagring.py` med det steg 2 og 3 har felles for lagring underveis), `templates/` (HTML-maler, med Jinja-makroer i `templates/makroer/`) og `static/` (stilarket `stil.css`, `handlingslinje.js`, `lagring.js` (felles lagring underveis), `steg_2-lagring.js`, `steg_3.js` og `dialog.js` (åpner dialoger modalt)) |
| `tests/` | Automatiske tester. `tests/fixtures/job-applications/` har fire fiktive testpar med fasit, og `tests/fixtures/testbruker.json` har testbrukeren. Begge er appdata, ikke bare testdata. `tests/komponentside.py` og `tests/maler/` viser alle felles komponenter samlet. `tests/js/` har selen som kjører JavaScript i Node. |
| `tests_nettleser/` | Nettlesertester av kjerneflyten med Playwright. Kjøres med egen kommando, se «Nettlesertester». |
| `data/` | Kontodatabasen. Opprettes ved oppstart og er utenfor Git. |
| `pyproject.toml`, `uv.lock`, `.python-version` | Avhengigheter, verktøyoppsett og Python-versjonen. `uv.lock` låser versjonene. |
| `.env.example` | Eksempel på miljøvariabler uten hemmeligheter |
| `_bmad-output/planning-artifacts/` | Product brief, PRD og UX ([samlet designforslag](_bmad-output/planning-artifacts/ux/samlet-forslag/README.md)) |
| `_bmad-output/implementation-artifacts/` | Spesifikasjoner for det som bygges, koblet til issues, og testrapporten, statusfila og arbeidsfordelingen |
| `docs/` | Refleksjonsrapporten og skjermbildene i README |
| `.docs/` | [Sensorveiledningen](.docs/sensorveiledning.md) |
| `.logs/` | Sesjonslogger per gruppemedlem: hva som ble gjort, og hva som gjenstår |
| `_bmad/`, `.claude/` | BMAD-rammeverket og oppsett for KI-assistenten |
| `.impeccable/config.json` | Unntak for designsjekken i Impeccable-pluginet, hvert med begrunnelse (f.eks. papirbakgrunnen #F6F1E8 som gruppa valgte, og falske alarmer kontrollert på skjermbilde) |

Nye sider legges i `app/routes/` (én fil per funksjon) og maler i `app/templates/`.

## Ny side med grunnmalen

Utseende og oppførsel står i [DESIGN.md](_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/DESIGN.md) og [EXPERIENCE.md](_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/EXPERIENCE.md). `base.html` gir den faste siderammen: «Hopp til innhold», mock-stripen (bare i mock-modus), toppfeltet og innholdet. En side fyller bare blokkene den trenger:

```jinja
{% extends "base.html" %}
{% from "makroer/sideoverskrift.html" import sideoverskrift %}
{% from "makroer/tekstfelt.html" import tekstfelt %}
{% from "makroer/melding.html" import melding %}

{% set aktivt_steg = 1 %}

{% block title %}CV og annonse – Supersøker{% endblock %}

{% block content %}
{{ sideoverskrift("Legg inn CV-en", "og annonsen.", overtittel="Steg 1 av 3") }}
<form id="grunnlag" method="post">
  {# Meldingen får fokus bare når ingen felt har feilen #}
  {% if feilmelding %}
    {% call melding("feil", autofokus=not (cvfeil or annonsefeil)) %}{{ feilmelding }}{% endcall %}
  {% endif %}
  {# Ellers får det første ugyldige feltet fokus #}
  {{ tekstfelt("cv", "CV-tekst", "cv", flerlinje=true,
               verdi=cv, feil=cvfeil, teller=10000, autofokus=cvfeil) }}
  {{ tekstfelt("annonse", "Annonsetekst", "annonse", flerlinje=true,
               verdi=annonse, feil=annonsefeil, teller=10000,
               autofokus=annonsefeil and not cvfeil) }}
</form>
{% endblock %}

{% block handlingslinje %}
<button class="knapp-primar" type="submit" form="grunnlag">Analyser kravene <span aria-hidden="true">→</span></button>
{% endblock %}
```

| Del | Bruk |
|---|---|
| Blokker | `title` (alltid: «&lt;Stegets navn&gt; – Supersøker». Med `feil_i_tittel` sann settes «Feil: » foran, så skjermleseren sier fra om feilen når siden lastes), `bruker` (e-postadresse og «Logg ut»), `content`, `sidekolonne`, `modellfeil` (nederst i hovedkolonnen), `handlingslinje` og `skript`. En tom blokk gir ingen tom beholder. |
| `aktivt_steg`, `steg_lenker` | `aktivt_steg` (1–3) viser stegindikatoren. `steg_lenker` er `{nummer: url}`, og et annet steg med lenke vises som fullført. Settes i malen eller sendes fra ruten. Nøklene er tall. Piler i knapper og lenker legges i `<span aria-hidden="true">`, så de ikke leses opp. |
| `sideoverskrift` | Sidens ene `h1`. Valg: `aksent`, `overtittel`, `ingress` og `autofokus`. |
| `tekstfelt` | `id`, `etikett` og `navn`, og ved behov `type` eller `flerlinje`, `verdi`, `hjelpetekst`, `feil`, `teller` (tegngrensen), `readonly`, `autofokus` og `attributter` (f.eks. `autocomplete`, `rows`, `data-*`). Passord skrives aldri tilbake, og feltet får aldri `maxlength`. Attributter som makroen selv styrer (bl.a. `type`, `value`, `id` og `class`), hoppes over i `attributter`. |
| `melding` | `"feil"`, `"info"` eller `"bekreftelse"`, med innhold via `call`. Valg: `tittel` (uthevet første setning), `id`, `rolle` og `autofokus`. |
| `dialog` | Fra `makroer/dialog.html`: `id`, `tittel`, `forklaring`, `trygt_valg` (knappeteksten som lukker uten å sende noe) og `fokus_etter` (id-en som får fokus når dialogen lukkes). Handlingen, f.eks. en `knapp-primar`, gis via `call`. Last `/static/dialog.js` på siden, så åpnes dialogen modalt. Uten JavaScript står den i siden. |
| Handlingslinje | Ligger utenfor skjemaet. Koble primærknappen til med `form="<skjema-id>"`. |
| Fokus | Slå på `autofokus` for `h1` ved stegbytte. Ved feil slås den på for det første ugyldige feltet, og for feilmeldingen bare når ingen felt har feilen. Aldri for `h1` ved vanlig lasting, for da kommer ikke «Hopp til innhold» først. |
| Lenker | Alle lenker på en side må ha klassen `lenke`, eller en knappeklasse (`knapp-primar`, `knapp-sekundar`). En lenke uten klasse får nettleserens blå og lilla farger. |

Knapper, kort og merker er CSS-klasser i `app/static/stil.css`. Fargeverdier står bare i `:root` der. Komponentsiden viser klassene i bruk (`tests/maler/komponentside.html`). Start den slik, og åpne <http://127.0.0.1:8001/komponenter> (`?steg=1` og `?steg=3` viser stegindikatoren på de andre stegene):

```sh
uv run python -m tests.komponentside
```

## Medlemmer

- Miranda Eriksen Larsen
- Helle Hoggen Nybø
- Elisabeth Kirkeland Orlien
