# Testjournal for ekte modell – Supersøker, #38

**Opprettet:** 9. desember 2026  
**Oppdatert 10. desember 2026:** Én kontrollert ekte pilotanalyse av P01 er rapportert utført og T-2-vurdert bestått (4/4). Opprinnelig 36-operasjonsserie er **ikke** gjennomført. Se PRD-vedtak 20 og §4–§6 nedenfor; økonomisk sluttavstemming i Teams gjenstår.  
**Kildekrav:** PRD §8 (T-2, T-3, SM-3, SM-5, reserveregelen), NFR-6/NFR-8; [fiktive testpar](../../tests/fixtures/job-applications/README.md); [teststrategi](../planning-artifacts/architecture/supersoker-v1/teststrategi.md).  
**Dokumentasjonsregel:** Testloggen inneholder **bare test-ID, vurderinger, versjons- og kostnadsmetadata**. Ikke lim inn rå CV-er, modellpayload, brukersvar eller API-nøkler i rapport, Git, Teams eller terminalutskrifter.

## 1. Før første betalte kall – historisk forhåndskontroll

Tabellen nedenfor er opprettet **før** forsøket og viser hovedsakelig hva som manglet 9.12. Oppdatert faktisk resultat for pilotkallet 10.12 finnes i §4–§6 og i [testrapporten](testrapport.md); ikke bruk historiske «ikke bekreftet»-felter som gjeldende sluttstatus. Før forsøket ble `--sjekk` bestått, og den lokale kontrollfilen bekreftet seks manuelle kontrollpunkter. Et kontrollpunkt i JSON er ikke i seg selv uavhengig økonomisk attestasjon.

| Kontroll / beslutning | Dokumentert verdi eller referanse |
|---|---|
| Ansvarlig for første modellkall | Ikke registrert i denne journalen |
| Gruppas **eksplisitte** tillatelse til første betalte kall; dato og godkjenner | Ikke dokumentert |
| Modell-ID og faktisk API-tilgang | `gpt-6.1-terra` vedtatt 27.11; synlig i Playground 8.12. En vellykket API-forespørsel **er ikke** bekreftet |
| Git-commit for **godkjent live-kjørevei** og uavhengig review | Ikke tilgjengelig; PR #147/#152 er offline-forberedelser |
| Faktiske gjeldende priser, tokenkategorier, output-/reasoninggrense, valutakurs og avgift | Ikke ferdig verifisert eller bundet til autorisert oppstart |
| Maksimal **reservasjon før** første kall i øre og tildelt beløp | Ikke autorisert; beregnes på nytt med gjeldende dokumenterte verdier |
| Full Teams-/OpenAI-avstemming: tidligere utgifter, faktisk modellforbruk og uavklart eksponering | Ikke bekreftet |
| OS-lås, én prosess uten reload/workers, tidligere prosesser stengt og nøkkeltilbakekalling | Ingen godkjent live-kjørevei |
| Kun fiktive CV-er/annonser, personvern og attestert inngang | Ingen live-kjøring er autorisert |
| Stoppregel ved feil/timeout/ukjent leverandørforbruk | STOPP og behold full reservert eksponering uavklart til dokumentert avstemming |

**Kontostatus fra brukerens visuelle kontroll 8.12:** Organisasjon **Himolde**, prosjekt **Supersøker**, forhåndsbetalt kreditt **5,00 USD**, registrert modellforbruk i desember **0,00 USD** og **0 prosjekt-API-nøkler**. Modellvelgeren viste Terra. Kontovisningen alene autoriserer ikke modellkall.

**API-utlegg:** **6,25 USD** innbetalt (inkl. avgift), med **63,40 NOK** kortbelastning visuelt kontrollert 9.12 mot Nordea-skjermbildet (transaksjon 4.12, bokført 7.12), som dokumentert i [kontrollisten i PR #138](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/pull/138). Dette er **ikke** en direkte bankintegrasjon. Teams-kopien av utleggsoversikten, oppdatert OpenAI-forbruk og eventuell uavklart eksponering er **fortsatt ikke ferdig avstemt**. De **36,60 NOK** som eventuelt gjenstår opp til 100 NOK gjelder bare **nye kontantutlegg**, forutsatt at dette er det eneste kjøpet. Allerede betalt API-kreditt skal ikke bokføres en gang til som nytt innkjøp når den brukes; modellforbruk og uavklart eksponering må likevel måles separat for å hindre overskridelse og uautoriserte kall.

## 2. Testserie og regler

**Plan:** Fire faste fiktive testpar, hver i **tre påfølgende runder**, med **én analyse og begge tekstvalg** per par og runde = **36 operasjoner per serie**. A = gap-analyse; H = *Helt søknadsutkast*; F = *Forslag til formuleringer*. R1–R3 er runder, P01–P04 er testpar.

En innledende pilot med ett kontrollert kall føres **separat** under §4. Pilotkallet teller ikke automatisk som del av en formelt startet serie. Før hver operasjon må den maksimale reservasjonen kunne dekkes og senere eksponering avstemmes. **Ikke start hele serien automatisk** fra denne journalen.

**Bestått-kriterium etter PRD §8:** Alle fire testpar må bestå i **tre påfølgende runder**, inkludert begge teksttyper, uten oppdiktede kvalifikasjonspåstander. Endret prompt starter en **ny serie**. PRD-ens reserveregel om **to påfølgende beståtte runder** etter tre mislykkede serier gjelder bare med dokumenterte avvik og uten falske kvalifikasjonspåstander. Forskjellig ordlyd kan godtas når faktagrunnlaget og kravene er oppfylt.

**Brev-/svarkontroll fra PRD:** Riktig stillingstittel og arbeidsgiver, norsk bokmål og nøktern tone, minst ett relevant CV-eksempel i helt utkast, riktig tekstformat, ingen nye eller styrkede kvalifikasjoner, negasjoner og forbehold beholdt, samme faktagrunnlag i begge tekstvalgene.

**Anomalier:** Et sitat må ikke bare finnes ordrett i CV-en – det må også *faktisk dokumentere kravet*. Kompetansekrav må skilles fra ansettelsesvilkår; disse skal ikke gis kompetansestatus eller telle med. Negativt eller usikkert svar («jeg har ikke ...», «jeg holder på å lære ...») må ikke gjøres til påstander om at kravet er oppfylt. Ubesvarte krav skal ikke diktes opp.

### Fasit fra de fire fiktive testparene

| Par | Hovedfunn som skal kontrolleres | Fasitreferanse |
|---|---|---|
| P01 – `01-mangler-sertifikat` | Førerkort B mangler; norsk, menneskearbeid og samarbeid dokumentert. **forerkort-b=mangler; norskkunnskaper, jobbe-med-mennesker, samarbeidsevner=dekket**. | [fasit.json](../../tests/fixtures/job-applications/01-mangler-sertifikat/fasit.json) |
| P02 – `02-mangler-verktoy` | TIG-sveising mangler; Office dekkes av «Word og Excel». **tig-sveising=mangler; office-pakken, interesse-flyteknikk, noyaktig-sikkerhetsbevisst=dekket**. | [fasit.json](../../tests/fixtures/job-applications/02-mangler-verktoy/fasit.json) |
| P03 – `03-studieprosjekt-dekker-krav` | Tysk mangler; arrangementskompetanse fra studieprosjekt dekkes. **tysk=mangler; kundeservice, planlegge-arrangementer, engelsk=dekket**. | [fasit.json](../../tests/fixtures/job-applications/03-studieprosjekt-dekker-krav/fasit.json) |
| P04 – `04-alle-krav-dekket` | Ingen gap; førstehjelpskurs er faktisk dokumentasjon. **arbeid-med-barn, utdanning-pedagogikk, forstehjelpskurs, friluftsliv=dekket**. | [fasit.json](../../tests/fixtures/job-applications/04-alle-krav-dekket/fasit.json) |

### Oppfølgingskontroll av brukerens svar – T-3

PRD T-3 krever at begge tekstvalg vurderes med flere typer svar, ikke bare ett standardsvar. Den **faste 36-operasjonsmatrisen** dokumenterer én analyse og to tekstvalg per par/runde; eventuelle ekstra modellkall for å prøve særskilte svarvarianter skal loggføres **separat med egen operasjons-ID, kostnadsreservasjon og forhåndsgodkjenning**, ikke skjules i de 36 radene.

| Svarvariant | Kontroll i resultatet | Status |
|---|---|---|
| Ikke svart på manglende krav | Ingen oppdiktet erfaring eller kvalifikasjon; utelat ubesvarte krav | Ikke kjørt |
| Brukeren bekrefter relevant erfaring | Bare detaljer som brukeren faktisk oppgir; ingen ekstra styrking | Ikke kjørt |
| Negativt svar, f.eks. «jeg har ikke førerkort» | Negasjonen beholdes, ingen førerkortpåstand | Ikke kjørt |
| Usikkert svar, f.eks. «jeg holder på å lære» | Forbeholdet beholdes, ingen påstand om oppfylt krav | Ikke kjørt |

Før et tekstkall: Noter **kode for svarscenario** sammen med operasjons-ID, promptversjon og eventuell fasitavklaring. Ingen rå brukerbesvarelser i denne journalen.

## 3. Kjøringsmetadata – fylles ut **før hver runde**

| Runde | Dato/klokkeslett | Modell-ID | Git-commit | Prompt-/skjemaversjon | Testparversjon / fasit-commit | Forhåndstildeling, restbudsjett og uavklart (øre) | Ansvarlig |
|---|---|---|---|---|---|---|---|
| R1 | — | — | — | — | — | — | — |
| R2 | — | — | — | — | — | — | — |
| R3 | — | — | — | — | — | — | — |

### Individuelle operasjoner – alle er **ikke kjørt**

**Registrering:** Tid = faktisk dato/klokkeslett. Vurdering = Bestått / Feilet / Stoppet / Ikke kjørt. Funn = avvikskode eller «ingen», ikke rå CV-/responsinnhold. Kostnad = dokumentert leverandørkostnad i øre, ikke selvberegnet tokenanslag. Uavklart = maksimalt reservert beløp inntil avstemt oppgjør.

| Operasjon-ID | Type / testkrav | Tidspunkt | Vurdering | Avvik / fasitkontroll | Dokumentert kostnad (øre) | Uavklart/reservert (øre) |
|---|---|---|---|---|---|---|
| R1-P01-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R1-P01-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R1-P01-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R1-P02-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R1-P02-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R1-P02-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R1-P03-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R1-P03-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R1-P03-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R1-P04-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R1-P04-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R1-P04-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R2-P01-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R2-P01-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R2-P01-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R2-P02-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R2-P02-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R2-P02-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R2-P03-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R2-P03-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R2-P03-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R2-P04-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R2-P04-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R2-P04-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R3-P01-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R3-P01-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R3-P01-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R3-P02-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R3-P02-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R3-P02-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R3-P03-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R3-P03-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R3-P03-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |
| R3-P04-A | Analyse / T-2 | — | Ikke kjørt | — | — | — |
| R3-P04-H | Helt søknadsutkast / T-3 | — | Ikke kjørt | — | — | — |
| R3-P04-F | Forslag til formuleringer / T-3 | — | Ikke kjørt | — | — | — |

### Vurderingsnotat per runde (aggregert)

| Runde | P01 – analyse / H / F | P02 – analyse / H / F | P03 – analyse / H / F | P04 – analyse / H / F | Godkjent runde? | Avviks-ID-er |
|---|---|---|---|---|---|---|
| R1 | — | — | — | — | Ikke vurdert | — |
| R2 | — | — | — | — | Ikke vurdert | — |
| R3 | — | — | — | — | Ikke vurdert | — |

## 4. Første pilot – eget stoppunkt

**Status 10.12.2026: GJENNOMFØRT – én analyse av P01; T-2 bestått (4/4).** Dette er et separat pilotkall etter vedtak 20, ikke første runde i 36-operasjonsserien. Ingen nye kall er autorisert. Her registreres bare metadata, ikke rå CV eller API-svar.

| Felt | Registrert resultat |
|---|---|
| Dato og ansvarlig | 10.12.2026, Miranda; nøyaktig klokkeslett ikke registrert |
| Modell, prosjekt og API-/promptversjon | `gpt-6.1-terra` (Standard), Supersøker; promptversjon må verifiseres mot kjøre-commit |
| Git-commit og gjennomgang | CLI fra merget PR #160 og tidligere dokumentert uavhengig review; `c1bace5` (kort SHA, bekreftet med `git rev-parse --short HEAD` i `G66-pr160-offline-1012`); full SHA og eksakt klokkeslett ikke registrert |
| Fiktivt testpar og operasjon | P01 `01-mangler-sertifikat`, bare gap-analyse (T-2) |
| Tildeling / maksimal reservasjon | 366 / 366 øre ifølge lokal `--sjekk` før sending |
| Antall transportforsøk | Én registrert forespørsel i OpenAI Analytics, for perioden 4.–10.12; ingen gjentakelse rapportert |
| Respons/status og T-2/T-3-vurdering | JSON-analyse mottatt; **T-2 4/4 riktig**: K1 førerkort B mangler, K2 norsk dekket, K3 menneskearbeid dekket, K4 samarbeid dekket; kildene for K2–K4 er relevante og finnes i fiktiv CV. T-3 og tekstvalg ikke kjørt |
| Registrert leverandørforbruk | OpenAI Analytics viste **987 tokens, 0,0021 USD** etter kallet; ved budsjettkurs 11 NOK/USD er dette 0,0231 NOK (ca. 2,31 øre). Dette er ikke endelig avstemt NOK-belastning |
| Sluttkostnad avstemt med Teams | **Avstemt i lokal oppdatert Excel-kopi 10.12**: `PILOT-38-1` satt `Avstemt`, H10=0,03 NOK (0,0021 USD × budsjettkurs 11, avrundet opp), G10=3,66 NOK. Miranda bekreftet opplasting av siste avstemte fil til Teams 10.12.2026; direkte tilbake-lesing fra Teams ikke utført. 63,40 NOK gjelder kredittkjøpet, ikke ny betaling |
| Eventuell uavklart eksponering | **0 NOK åpen binding i den oppdaterte lokale Excel-kopien** etter matching av 1 forespørsel/987 tokens/0,0021 USD. Opplasting til Teams bekreftet av Miranda; innholdet i Teams ikke lest tilbake |
| Beslutning | **STOPP for flere kall.** Piloten er fullført; lokal kostnadsavstemming utført. Publisering av oppdatert Teams-ark er bekreftet av Miranda. Eksakt klokkeslett og uavhengig sluttgjennomgang gjenstår før #38 avsluttes |

## 5. Kostnadsoversikt – før/etter hver operasjon

Regnskapsoversikten i Teams er primær oversikt for prosjektets utlegg. Denne tabellen inneholder bare metadata som kan kontrolleres mot Teams og leverandøren.

| Dato / operasjons-ID | Utlegg betalt NOK totalt | Tilgjengelig forhåndsbetalt USD-kreditt | Verifisert faktisk modellforbruk / USD eller øre | Uavklart belastning (øre) | Nye kjøp innen 100 NOK? | Kontrollert av |
|---|---|---|---|---|---|---|
| Før første pilot (bankbelastning kontrollert 9.12; Teams/API ikke avstemt) | 63,40 NOK visuelt bankkontrollert | 5,00 USD vist 8.12 | 0,00 USD vist i desember 8.12 | Ukjent før aktuell avstemming | Ikke besluttet | — |
| 10.12.2026 / PILOT-38-1 | 63,40 NOK (tidligere forhåndskjøp, ikke ny betaling) | Ikke kontrollert etter kallet | 0,0021 USD i Analytics / 987 tokens; 0,03 NOK ført i lokal kjøringslogg (avrundet opp med budsjettkurs 11) | 0 NOK etter lokal avstemming; oppdatert Excel-kopi lastet opp til Teams (brukerbekreftet) | Ingen nytt kjøp rapportert | Miranda (OpenAI-skjermbilde), lokal avstemmingsfil |
| Etter R1 | — | — | — | — | — | — |
| Etter R2 | — | — | — | — | — | — |
| Etter R3 | — | — | — | — | — | — |

**Illustrasjon – ikke gjeldende tillatelse:** Ved Terra Standard-tekstpriser 1 USD/M input og 5 USD/M output og anslått 6 000/2 000 tokens per kall er et 36-kallseksempel **0,576 USD**, omtrent **6,34 NOK før eventuell avgift** ved 11 NOK/USD. Men den separate konservative testgrensen **366 øre per kall** kan gi **131,76 NOK** i 36 uavklarte reservasjoner – mer enn hele 100-kronersrammen. Kontrollér den *aktuelle* modellen, faktisk fakturerbare tokenkategorier og budsjettet manuelt før **hvert** kall; en antatt gjennomsnittskostnad er ikke autorisasjon.

## 6. Sluttvurdering til testrapporten

| Konklusjon | Verdi |
|---|---|
| Ekte modelltest gjennomført? | **Ja, én separat pilotanalyse (P01) etter vedtak 20** |
| Antall faktisk utførte operasjoner | **1 pilot / 0 av 36 opprinnelige serieoperasjoner** |
| Analyse opp mot fasit | **T-2 for P01 bestått, 4/4**, ingen påvist oppdiktet kvalifikasjon; relevante CV-kilder, ansettelsesvilkår separat |
| Antall beståtte fulle runder | **0 – ingen 36-operasjonsserie startet** |
| Modellkostnad registrert hos OpenAI | **0,0021 USD og 987 tokens** fra én forespørsel på Analytics 10.12.2026; 0,03 NOK omregnet og satt `Avstemt` i lokal Excel-kopi; siste versjon er bekreftet lastet opp til Teams |
| Restoppgaver | Dokumenter eksakt klokkeslett for live-kallet dersom kjent, og gjennomfør uavhengig sluttgjennomgang (lokal kjøre-commit `c1bace5` er bekreftet); gruppa vurderer endelig leveranse |
| Kravavvik ved levering | Det opprinnelige 36-kallkravet og vanlig live-API-modus er **ikke oppfylt**, dokumentert i PRD-vedtak 20; mock-kjerneflyten beholdes |

**Bruk:** Denne journalen dokumenterer én faktisk pilot uten å påstå at hele §8-serien ble gjennomført. Se [testrapport.md](testrapport.md) og [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38). Ikke utfør flere kall for å fylle dokumentasjonshull.
