# Modellvalg for Supersøker – vedtak 27. november 2026

**Status:** Dokumentasjon etterført 9. desember 2026. Gjelder kun **valg av modell-ID**, ikke en autorisasjon til betalte API-kall.

## Beslutning og kilde

I gruppas Teams-samtale **27. november 2026** foreslo **Miranda** `gpt-6.1-terra` som modell for Supersøker. **Helle og Elisabeth støttet forslaget**. Kilden er skjermbildet fra Teams som Miranda la fram ved gjennomgangen 8. desember. Selve skjermbildet er ikke kopiert inn i Git-repoet.

Modellen som opprinnelig ble satt som standard, `gpt-5-mini`, avvikles **11. desember 2026**, før prosjektets innleveringsfrist 15. desember. OpenAIs [deprecation-liste](https://developers.openai.com/api/docs/deprecations) anbefaler `gpt-6.1-terra` som erstatning. Valget samsvarer dermed både med gruppas vedtak og leverandørens migrasjonsanbefaling.

PR **#146** byttet `app/config.py` til vedtatt modell, ble godkjent av Helle 8.12 og ble merget 9.12 (merge `d77b8f4`). **Standardmodus er fortsatt mock**. Ingen ekte HTTPS-kall ble aktivert av denne endringen.

## Kostnadsplan (illustrasjon, ikke godkjent maksimum)

Offisiell **Standard** tekstpris kontrollert 9.12.2026: **1,00 USD per million inndatatokens og 5,00 USD per million utdatatokens**. Sjekk alltid gjeldende pris og alle relevante fakturerbare kategorier i prosjektet før autorisering.

| Post | Regneeksempel |
|---|---|
| Antall operasjoner per serie | 4 fiktive testpar × 3 runder × (1 analyse + 2 tekstvalg) = **36** |
| Antatt normalforbruk per kall | 6 000 input + 2 000 output |
| Antatt pris per kall | (6 000 × 1 + 2 000 × 5)/1 000 000 = **0,016 USD** |
| Antatt pris per serie | 36 × 0,016 = **0,576 USD ≈ 6,34 kr** ved 11 kr/USD, før eventuell avgift |
| Tre slike serier | **19,01 kr** før eventuell avgift |
| Testet konservativ maksimal reservasjon | **366 øre per kall** ved inputtak 256 000, outputtak 2 000, 11 kr/USD og avgiftsfaktor 1,25 |
| 36 slike maksreservasjoner | **131,76 kr** – over hele gruppas 100-kronersramme |

**Viktig forskjell:** Det forventede tokenforbruket på 6,34 kr per serie er **ikke** et maksimum. Ved feil, timeout eller ukjent fakturering beholdes hele reserverte beløpet som uavklart. Vi kan derfor ikke forhåndsgodkjenne 36 kall eller frigjøre reserverte øre basert på forventet forbruk alene. Faktiske pris- og valutaforutsetninger må avstemmes mot leverandør og Teams før **hver** autorisert operasjon.

## Kontostatus og gjenstående avklaringer

Miranda kontrollerte 8.12 visuelt i OpenAI Platform at organisasjonen **Himolde** og prosjektet **Supersøker** viste **5,00 USD forhåndsbetalt kreditt**, **0,00 USD registrert forbruk i desember**, `gpt-6.1-terra` i modellvelgeren og **ingen API-nøkler** i prosjektets nøkkelliste. Synlig modellvalg er **ikke** en gjennomført API-forespørsel eller bekreftelse på API-rettigheter ved kjøring. Utlegget er oppgitt til **6,25 USD / 63,40 NOK**, men kontroll av faktisk bank-/Teams-avstemming gjenstår. Forhåndsbetalt kreditt er ikke det samme som forbrukt kreditt.

Det gjenstår uavhengig review av en **egen live-kjørevei** som låser én OS-prosess, binder pris/verifisert modell og avstemt budsjett til samme adapter, holder nøkkelen privat, sender bare fiktive testpar og stopper på usikre verdier. De godkjente offline-PR-ene #146 og #148, eller grønn pytest, gir **ikke** lov til å starte betalte kall.

**Til innlevering:** Hvis autorisasjon, pris eller korrekt databehandling ikke kan dokumenteres innen fristen, behold mock-versjonen som stabil leveranse og rapporter at ekte modelltesting ikke ble gjennomført.

Kilder: [PRD §8](../planning-artifacts/prds/prd-supersoker-2026-11-03/prd.md), [kontrolliste PR #138](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/138), [modellsiden](https://developers.openai.com/api/docs/models/gpt-6.1-terra), [deprecations](https://developers.openai.com/api/docs/deprecations).
