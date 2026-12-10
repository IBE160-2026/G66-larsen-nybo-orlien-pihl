# #38 – kontroll før første ekte modellkall (oppdatert 9. desember 2026)

**Status: SPERRET. Dette dokumentet er ingen godkjenning av API-trafikk.**

Formålet er å samle manuelle beslutninger og testbevis før en eventuell kjøring innenfor gruppas plan 8.–11. desember. Ingen opprettelse av API-nøkkel i repoet, automatisk transportkobling eller betalte kall er gjort. Internt mål er fortsatt ferdig gruppeprosjekt 14. desember, med innlevering 15. desember.

## Kontrollert og dokumentert

| Emne | Observasjon | Kilde/bevis |
|---|---|---|
| Mock-standard | `Settings.mode` har standardverdien `mock`; normal API-app får en `ApiAdapter` uten transport eller kostnadstak | `app/config.py`, `app/main.py`, offline-testene i PR #137 |
| Isolert HTTPS | `send_https` i `app/models/https_prosess.py` er flettet inn via godkjent PR #99, men ikke aktivert ved ordinær oppstart | PR #99 |
| Sperret serveroppstart | PR #122 er merget; sperret budsjett injiseres i appen under mock-oppstart med én OS-låst levetid. Etter review: 860 pytest besto, 8 Unix-skip, Ruff grønn; ingen aktiv ekte transport | PR #122, merge 7.12, `854193b` |
| Offline koblingssperre | PR #137 er godkjent av Elisabeth og merget. Fem målrettede tester på grenen besto; kontroll med #139 på `main` `1b01311` gav 20 målrettede, 966 totale bestått / 8 Unix-skip / Ruff grønn | PR #137, merge 8.12, `e7af0b0` |
| CV-personvern | PR #124 ble godkjent av Helle, endret etter review og merget. Integrert head `55c5d9a` fikk 946 bestått, 8 Unix-skip, og Ruff grønn. Tvetydige adresseopplysninger fjernes konservativt; smal unntaksregel for eksplisitt teknologierfaring | PR #124, merge 8.12, `1b01311` |
| Testdata | Fire testpar med fiktiv CV, stillingsannonse og fasit; ingen reelle CV-er | `tests/fixtures/job-applications/README.md` |
| Manuell avstemming | PR #139 er godkjent av Helle og merget. Den legger til **kun offline** tallkontroll og fiktiv serverlevetid; kan tildele et reelt `Budsjett` med fiktive øre, men er **ikke** autorisasjon for live HTTPS-kall. Før live kreves én manuelt autorisert vei uten konkurrerende simuleringer | PR #139, merge 8.12, `3e70b38` |
| Offline fullintegrasjon | PR #147 bruker falsk transport, fiktiv nøkkel og OS-lås; **973 passed / 8 Unix-hopp**, Ruff grønn på egen gren. PR-en venter på Elisabeths review. PR #148 gir bare konservativ beregningsplan og er godkjent av Helle, **merget 9.12** (`3152bed`) | PR #147, PR #148 |
| Foreløpig API-utlegg og bankbevis | 5,00 USD forhåndsbetalt, 6,25 USD betalt inkl. 1,25 USD avgift. Miranda viste 09.12 et **skjermbilde fra Nordea** med OpenAI-kortbelastning **63,40 NOK**, opprinnelig **6,25 USD**, kurs **10,144**, transaksjonsdato **04.12.2026** og bokføringsdato **07.12.2026**. Dette samsvarer med utleggsraden; skjermbildet er kontrollert visuelt, **ikke hentet direkte fra bankintegrasjon**. Automatisk påfylling er oppgitt av. Forutsatt ingen andre utgifter gjenstår **36,60 kr** til *nye utlegg*, ikke som fri API-tildeling. Ingen ekte modellkall er dokumentert | Brukerens Nordea-skjermbilde i samtalen 09.12, OpenAI-kvittering og Excel-fanen `Utlegg`. Verifiser fortsatt at rett Teams-versjon og leverandørforbruk er avstemt før autorisering; bank-/kortdetaljer og skjermbilde legges ikke i Git |

## Modell- og priskontroll (må avklares)

- **Gruppas tidligere modellvedtak (Teams, 27.11.2026):** Miranda foreslo **`gpt-6.1-terra`**, og både Helle og Elisabeth støttet valget. `gpt-5-mini` avvikles **11.12.2026**; offisiell deprecation-side anbefaler Terra. **PR #146 ble godkjent av Helle og merget 9.12** (merge `d77b8f4`): standardmodell er nå Terra, men **mock er fortsatt standard**, og ingen ekte transport er aktivert. 15 målrettede tester, 968 fulltester, 8 forventede Unix-hopp og Ruff var grønne på PR #146. Kilder: https://developers.openai.com/api/docs/deprecations og https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/146
- **Terra standardpris kontrollert 08.12.2026:** **1,00 USD / 1 million inputtokens**, **5,00 USD / 1 million outputtokens** og **0,05 USD / 1 million cached inputtokens** på Standard-tjenesten. Dette er **ikke** bevis for at Terra er aktiv i Supersøker-prosjektets konto, eller at riktig pris gjelder alle fakturerbare kategorier. Prosjektets faktiske tilgang og modell-ID må verifiseres før prisgodkjenning og ny modellserie. Kilde: https://developers.openai.com/api/docs/pricing
- Verifiser maksimal pris for alle aktuelle token-/tjenestekategorier, faktisk tillatt tokenbudsjett (inkludert resonnering/output), oppdaterte priser og eventuelle regionale pristillegg. Verifiser at `Kostnadstak.input_tokens` dekker adapterens konservative byte-/tokentak; ingen fiktive prisverdier kan brukes i produksjon.
- Dokumenter konservativ NOK/USD-kurs, faktisk avgift, avstemt utgift og uavklart eksponering i Teams. At 5 USD er forhåndsbetalt, betyr **ikke** at 5 USD er forbrukt i modellkall.
- Kortbelastningen **63,40 kr** er nå kontrollert **visuelt mot bankkvittering fra Nordea som Miranda delte 09.12**: opprinnelig 6,25 USD, valutakurs 10,144, transaksjon 04.12 og bokført 07.12. Dette er **ikke** en direkte banktilkobling eller en verifikasjon av at riktig regnearkversjon og bevis er lagret i Teams. Betaling 6,25 USD og API-kreditt 5,00 USD er andre størrelser enn faktisk modellforbruk (ingen ekte kall dokumentert). Før videre kjøp må total utgift fortsatt være innen 100 kr.
- **Modell- og kontokontroll 8.12:** OpenAI Platform viste organisasjonen Himolde, prosjektet Supersøker, 5,00 USD kreditt, 0,00 USD registrert modellforbruk i desember, Terra i Playground-modellvelgeren og 0 prosjekt-API-nøkler. Dette verifiserer kontovisningen, **ikke** en vellykket API-forespørsel eller gjeldende full pris-/tokenautorisasjon.
- **Prisgrense:** PRD §8-oppfølging #151 forklarer at eksempelprisen 6,34 kr per 36-kallsserie **før eventuell avgift** ikke er en maksgrense. Konservativ testet øretildelingsplan i #148 regner **366 øre per kall** med testforutsetningene 256 000 inndatatokens, 2 000 utdatatokens, 11 kr/USD og avgiftsfaktor 1,25. 36 uavklarte reservasjoner er **131,76 kr** – over hele 100-kronersrammen. Derfor kan ingen automatisk fullserie godkjennes basert på forventet forbruk.
- **Reviewbeslutning for #139 (Helle, 8.12):** eksisterende `simulert_tildeling` i `budget.py` tester interaktiv terminalbekreftelse; `kontroller_avstemming` validerer fiktive øre uten sideeffekter, og `simulert_avstemt_serverlevetid` øver OS-låst prosess. Disse må ikke gjenbrukes som betalingsautorisasjon. Den ekte kjøreveien er ikke implementert.
- Dagens håndfaste beløp og faktisk saldo skal hentes fra leverandørens prosjektregnskap og Teams på testdagen, ikke fra denne teksten.

## Må være oppfylt før autorisert kjøring

- [ ] En ansvarlig har kontrollert og eksplisitt godkjent modell, pris, maks tokenkategori, valuta, avgift og faktisk budsjettgrunnlag innen gruppas **100 kr**.
- [ ] Nåværende Teams-forbruk og alle uavklarte reservasjoner er avstemt mot leverandørens bruks-/fakturadata. Tilgjengelig forhåndsbetalt saldo og kostnadskvittering er holdt atskilt.
- [ ] Tidligere API-server er stengt. Én oppstart holder OS-prosesslås under hele levetiden, med én worker og uten reload; både reserve- og krasj-/restart-tilfellene er testet.
- [ ] Ekte transport er bare koblet til den autoriserte terminalinngangen; normal oppstart forblir mock/sperret. Ingen automatiske retries.
- [ ] Egen `.env` med API-nøkkel finnes **bare lokalt** hos ansvarlig; aldri i GitHub, chat, logger, Teams eller kopierte testresultater. Tilbakekalling er planlagt.
- [x] PR #122 er gjennomgått av Elisabeth og merget; #124 er gjennomgått av Helle og merget. #137 og #139 har også uavhengig review og er merget.
- [ ] **En eventuell fremtidig reell transportinnkobling** og endelig sikkerhets-/kostnadsoppsett har egen uavhengig godkjenning. De eksisterende reviewene gjelder **ikke** betalt modellbruk.
- [ ] Personvernkontroll med bare fiktive data er dokumentert. Fritekstfelter og signatur kontrolleres før utsending.
- [ ] Manuell tillatelse til første betalte kall er gitt etter komplett tørrkjøring. Ingen kildekode eller test skal kunne autorisere seg selv ved å passere.

## Gjenstående konkrete sperrer per 9. desember

1. Det er **ikke** implementert en kontrollert inngang som knytter ekte `send_https`, autorisert modell-ID, gjeldende priser og avstemt budsjett til **samme** serverprosess. Gjør ikke enhets- eller integrasjonstester til live-tildeling.
2. Bekreft faktisk modelltilgang i prosjektet, gjeldende dokumenterte makspriser og alle tokenkategorier, kurs/avgift og fakturering – samt at konservativ maksimal eksponering holder seg innen **restbudsjettet**.
3. Kontroller at **Teams-kopien** av Excel-arket har bankverifisert kortbelastning **63,40 kr**, og at bankbeviset/kvitteringen er arkivert på egnet privat sted. Selve beløpet og transaksjonsdato er sjekket mot bankskjermbilde 09.12; **Teams-versjonen, leverandørens oppdaterte forbruk og eventuelle uavklarte bevilgninger er ennå ikke fullt avstemt**. Ta med alle tidligere utlegg.
4. Avklar en felles, uttrykkelig gruppebeslutning om personvern og første ekte kall. Kun fiktive testpar og aldri API-nøkkel i chat/commit.
5. En kontrollert tørrkjøring med fiktiv transport og uavhengig review av **den endelige live-oppstarten** må bestå før nøkkel gis til prosessen. Dersom dette ikke rekker fristen, lever stabil mock-versjon og dokumenter avviket.

## Testserie – etter at alle punktene er avkrysset

Fire fiktive testpar fra `tests/fixtures/job-applications` × tre runder. Vedtak 4/12 krever begge tekstvalg; for hver runde/par planlegges én analyse og to tekstgenereringer (**36 operasjoner totalt**) når brukerflyten og budsjettet tillater det. Ikke start automatisk; gjennomfør først én manuelt kontrollert operasjon og avstem kostnaden.

For hvert forsøk: dato, eksakt modell-ID, git-commit, prompt-/skjemaversjon, testpar, runde, operasjon, fasitvurdering (krav, direkte CV-sitat, negasjoner og oppdiktede påstander), responstype, feil/timeout, antatt maksimal kostnad og *senere dokumentert* faktisk kostnad. Registrer i `_bmad-output/implementation-artifacts/testrapport.md` og avstem i Teams.

**Ved ukjent saldo, pris, modelltilgang, samtykke eller sikkerhetsstatus: AVBRYT. Ikke oppgi ekte nøkkel eller kjør testserie.**

Kilder i repoet: `_bmad-output/implementation-artifacts/spec-gh-36-api.md` (avsnitt «Før #38 kan autoriseres»), `_bmad-output/implementation-artifacts/spec-gh-38-https-prosess.md`, `_bmad-output/implementation-artifacts/arbeidsfordeling-2026-12-03.md`, `tests/fixtures/job-applications/README.md`.
