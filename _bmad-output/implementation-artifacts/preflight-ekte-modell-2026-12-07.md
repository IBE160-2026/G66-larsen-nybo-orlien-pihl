# #38 – kontroll før første ekte modellkall (7. desember 2026)

**Status: SPERRET. Dette dokumentet er ingen godkjenning av API-trafikk.**

Formålet er å samle manuelle beslutninger og testbevis før den planlagte kjøringen 8.–11. desember, uten å opprette API-nøkkel i repoet, koble transporten automatisk eller gjøre betalte kall.

## Kontrollert og dokumentert

| Emne | Observasjon | Kilde/bevis |
|---|---|---|
| Mock-standard | `Settings.mode` har standardverdien `mock`; normal API-app får en `ApiAdapter` uten transport eller kostnadstak | `app/config.py`, `app/main.py`, offline-testene i PR #137 |
| Isolert HTTPS | `send_https` i `app/models/https_prosess.py` er flettet inn via godkjent PR #99, men ikke aktivert ved ordinær oppstart | PR #99 |
| Sperret serveroppstart | PR #122 har bare mock-oppstart med prosesslås; 859 pytest besto, 8 Unix-skip, og Ruff var grønn på Windows | PR #122 (utkast) |
| Offline koblingssperre | PR #137 har 3 målrettede tester, 890 beståtte totalt, 8 Unix-skip, Ruff grønn; ingen ekte kall | PR #137 (utkast) |
| CV-personvern | PR #124 har 923 beståtte tester, 8 Unix-skip; etterfulgt av ren Ruff-formateringscommit | PR #124 (venter på annen gruppedeltakers review) |
| Testdata | Fire testpar med fiktiv CV, stillingsannonse og fasit; ingen reelle CV-er | `tests/fixtures/job-applications/README.md` |
| Foreløpig API-utlegg | 5,00 USD forhåndsbetalt kreditt, betalt 6,25 USD inkl. anslått avgift, autolading av | Faktura/kvittering og fanen `Utlegg` i Teams; verifiser faktisk NOK-debitering separat |

## Modell- og priskontroll (må avklares)

- `app/config.py` har **`gpt-5-mini`** som standard modell-ID. OpenAIs offisielle modellside markerer nå modellen som **Deprecated**. Oppført standard tekstpris: **0,25 USD / 1 million inputtokens**, **2,00 USD / 1 million outputtokens** og **0,025 USD / 1 million cached inputtokens**. Kilde kontrollert 07.12.2026: https://developers.openai.com/api/docs/models/gpt-5-mini
- Prisinformasjonen er **ikke** bevis for at modellen er tilgjengelig på prosjektets API-konto. Velg og verifiser eksakt støttet modell-ID og Responses-kompatibilitet *før* prisgodkjenning. Endring av modell krever at hele seriegrunnlaget og kostnadsberegningen vurderes på nytt.
- Verifiser maksimal pris for alle aktuelle token-/tjenestekategorier, faktisk tillatt tokenbudsjett (inkludert resonnering/output), oppdaterte priser og eventuelle regionale pristillegg. Verifiser at `Kostnadstak.input_tokens` dekker adapterens konservative byte-/tokentak; ingen fiktive prisverdier kan brukes i produksjon.
- Dokumenter konservativ NOK/USD-kurs, faktisk avgift, avstemt utgift og uavklart eksponering i Teams. At 5 USD er forhåndsbetalt, betyr **ikke** at 5 USD er forbrukt i modellkall.
- Dagens håndfaste beløp og faktisk saldo skal hentes fra leverandørens prosjektregnskap og Teams på testdagen, ikke fra denne teksten.

## Må være oppfylt før autorisert kjøring

- [ ] En ansvarlig har kontrollert og eksplisitt godkjent modell, pris, maks tokenkategori, valuta, avgift og faktisk budsjettgrunnlag innen gruppas **100 kr**.
- [ ] Nåværende Teams-forbruk og alle uavklarte reservasjoner er avstemt mot leverandørens bruks-/fakturadata. Tilgjengelig forhåndsbetalt saldo og kostnadskvittering er holdt atskilt.
- [ ] Tidligere API-server er stengt. Én oppstart holder OS-prosesslås under hele levetiden, med én worker og uten reload; både reserve- og krasj-/restart-tilfellene er testet.
- [ ] Ekte transport er bare koblet til den autoriserte terminalinngangen; normal oppstart forblir mock/sperret. Ingen automatiske retries.
- [ ] Egen `.env` med API-nøkkel finnes **bare lokalt** hos ansvarlig; aldri i GitHub, chat, logger, Teams eller kopierte testresultater. Tilbakekalling er planlagt.
- [ ] PR #122, #124 og eventuell reell transportinnkobling har nødvendig **uavhengig PR-review** fra et annet gruppemedlem etter gruppas vedtak 3.12.
- [ ] Personvernkontroll med bare fiktive data er dokumentert. Fritekstfelter og signatur kontrolleres før utsending.
- [ ] Manuell tillatelse til første betalte kall er gitt etter komplett tørrkjøring. Ingen kildekode eller test skal kunne autorisere seg selv ved å passere.

## Testserie – etter at alle punktene er avkrysset

Fire fiktive testpar fra `tests/fixtures/job-applications` × tre runder. Vedtak 4/12 krever begge tekstvalg; for hver runde/par planlegges én analyse og to tekstgenereringer (**36 operasjoner totalt**) når brukerflyten og budsjettet tillater det. Ikke start automatisk; gjennomfør først én manuelt kontrollert operasjon og avstem kostnaden.

For hvert forsøk: dato, eksakt modell-ID, git-commit, prompt-/skjemaversjon, testpar, runde, operasjon, fasitvurdering (krav, direkte CV-sitat, negasjoner og oppdiktede påstander), responstype, feil/timeout, antatt maksimal kostnad og *senere dokumentert* faktisk kostnad. Registrer i `_bmad-output/implementation-artifacts/testrapport.md` og avstem i Teams.

**Ved ukjent saldo, pris, modelltilgang, samtykke eller sikkerhetsstatus: AVBRYT. Ikke oppgi ekte nøkkel eller kjør testserie.**

Kilder i repoet: `_bmad-output/implementation-artifacts/spec-gh-36-api.md` (avsnitt «Før #38 kan autoriseres»), `_bmad-output/implementation-artifacts/spec-gh-38-https-prosess.md`, `_bmad-output/implementation-artifacts/arbeidsfordeling-2026-12-03.md`, `tests/fixtures/job-applications/README.md`.
