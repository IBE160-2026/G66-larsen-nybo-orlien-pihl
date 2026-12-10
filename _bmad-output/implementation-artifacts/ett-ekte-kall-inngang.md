# #38 – egen sperret inngang for ett ekte analysekall

**Status: IKKE AUTORISERT. Ikke bruk `--send` før uavhengig review, gruppas
uttrykkelige skriftlige tillatelse og ferdig økonomi-/sikkerhetsavstemming.**

Denne PR-en legger til `app/ett_ekte_kall_cli.py` som separat, *manuell* inngang til
allerede eksisterende `kjor_ett_analysekall` i `app/enkeltkall.py`. Ordinær
`main.py` og `terminaloppstart.py` endres ikke. Standardappen er fortsatt mock,
og vanlig API-modus har fortsatt ingen aktiv HTTPS-transport.

## Hvorfor dette er trygt som forslag, men ennå ikke godkjent for kjøring

- Ingen API-nøkkel, autorisasjon, pris eller personlige CV-er committes i GitHub.
- Én bestemt **fiktiv CV og annonse fra testpar 1** brukes etter Git-blob-sjekk i
  `enkeltkall.py`. Andre filer avvises.
- Kontrollfilen må være lokal JSON **utenfor Git-arbeidstreet**, ikke symlenke.
  Den inneholder bare tall, modellbinding og manuelle attestasjoner – **ingen nøkkel**.
- API-nøkkel leses bare fra lokal, Git-ignorert `.env`, og først etter en eksplisitt
  `--send`, positiv kostnadskontroll og interaktiv bekreftelse. Verken nøkkel,
  leverandørfeilsvar eller rå forespørsler skrives til terminalen av CLI-en.
- `--sjekk` kontrollerer tall/attestasjoner, **leser ingen nøkkel og gjør intet nettverkskall**.
- `--send` nekter å kjøre fra ikke-interaktiv terminal og krever at operatøren
  skriver nøyaktig `SEND ETT BETALT TESTKALL`.
- Ett kalt forsøk beskyttes av eksisterende OS-lås, atomisk budsjettreservasjon,
  konservativ prisgrense, fjerning av CV-kontaktfelt, isolert HTTPS-underprosess
  og ingen automatisk retry. Ved mulig leverandørkontakt markeres kostnaden
  **uavklart**, også ved feil og timeout.

**Viktig begrensning:** At noen setter `true` i kontrollfilen beviser ikke at de
seks forholdene faktisk er kontrollert. Koden kan ikke sjekke Teams, bank,
modelltilgang eller gruppas samtykke selv. Dette må verifiseres uavhengig og
dokumenteres før noen får autorisasjon til `--send`.

## Før eventuell første kjøring

1. Få **uavhengig gjennomgang og godkjenning** av PR-en og tørrkjøringen.
2. Få **særskilt skriftlig gruppetillatelse til ett betalt kall** – valg A i #38
   alene er ikke en autorisasjon til å bruke penger.
3. Kontroller i OpenAI-prosjektet at modellen `gpt-6.1-terra` faktisk er tilgjengelig,
   og kontroller gjeldende priser, alle tokenkategorier, avgifter og NOK/USD.
   Historiske estimater fra 8.–9. desember kan ikke brukes som ny godkjenning.
4. Avstem Teams-arket, bankkvitteringen, faktisk bruk, tilgjengelig kreditt og
   **alle åpne/ukjente reservasjoner**. Maksimal eksponering må være under
   gruppas 100-kronersramme, uten å forveksle kjøpt API-kreditt med forbruk.
5. Steng alle tidligere API-prosesser og opprett/bruk nøkkel **bare lokalt**.
   Bekreft at tilbakekalling av nøkkel er planlagt.
6. Bruk utelukkende de fiktive testfilene. Ingen ekte CV eller persondata.
7. Kjør først offline-testene i separat worktree, uten nøkkel:
   `uv run --locked pytest tests/test_ett_ekte_kall_cli.py tests/test_enkeltkall.py -q`,
   `uv run --locked ruff check .`, `uv run --locked ruff format --check .`
   samt full pytest før reviewgodkjenning.

## Lokal kontrollfil: eksempel på sperret utgangspunkt

Opprett en JSON-fil **utenfor repository-mappen**, for eksempel i en privat,
lokal mappe. Dette er et skjema, ikke faktiske tall eller en tillatelse:

```json
{
  "modell": "gpt-6.1-terra",
  "input_tokens": 0,
  "output_tokens": 0,
  "input_usd_per_million": "0",
  "output_usd_per_million": "0",
  "nok_per_usd": "0",
  "avgiftsfaktor": "0",
  "tildeling_ore": 0,
  "dokumentert_brukt_ore": 0,
  "uavklart_ore": 0,
  "gruppevedtak_ref": "",
  "kontrollpunkter": {
    "modelltilgang_kontrollert": false,
    "makspriser_kontrollert": false,
    "teams_og_faktura_avstemt": false,
    "testdata_personvernkontrollert": false,
    "gammel_prosess_stengt": false,
    "gruppe_godkjent_forste_kall": false
  }
}
```

Dette utgangspunktet **skal bli avvist**. Fyll inn *verifiserte* tall og
attestasjoner først når de virkelig er kontrollert. Legg aldri til
`OPENAI_API_KEY` i JSON. Den lokale `.env` må ikke deles eller committes.

Etter alle kontrollene, fra en lokal, interaktiv PowerShell-terminal:

```powershell
uv run --locked python -m app.ett_ekte_kall_cli --sjekk --kontrollfil "C:\privat\ett-kall.json"
```

**Først etter dokumentert godkjenning og oppfylt sjekkliste**, kan ansvarlig
velge `--send` i stedet for `--sjekk` og gi den ekstra interaktive
bekreftelsen. Det skal ikke gjøres av CI, tester, automatiseringer eller andre
gruppemedlemmer som ikke eier nøkkelen.

Etter forsøk: stopp, avstem leverandørforbruk og åpen reservasjon i Teams,
før resultat, modell-ID, promptversjon, tidspunkt, fasit og kostnad føres i
`testrapport.md`. Tilbakekall nøkkelen når forsøket er ferdig.

## Revisjonsgrenser

Ingen betalt modelltest er gjennomført av denne PR-en. Testene bruker fiktive
kontrolldata og feil-/ikke-interaktive situasjoner; disse tester sperringen,
ikke reell leverandørtilgang. Uavhengig sikkerhetsreview og eksplisitt
gruppetillatelse kan ikke erstattes av grønt pytest-resultat.
