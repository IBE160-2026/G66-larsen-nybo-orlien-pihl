# Testjournal for ekte modell – Supersøker, #38

**Opprettet:** 9. desember 2026  
**Status: KLAR SOM MAL – INGEN EKTE KALL UTFØRT.**  
**Kildekrav:** PRD §8 (T-2, T-3, SM-3, SM-5, reserveregelen), NFR-6/NFR-8; [fiktive testpar](../../tests/fixtures/job-applications/README.md); [teststrategi](../planning-artifacts/architecture/supersoker-v1/teststrategi.md).  
**Dokumentasjonsregel:** Testloggen inneholder **bare test-ID, vurderinger, versjons- og kostnadsmetadata**. Ikke lim inn rå CV-er, modellpayload, brukersvar eller API-nøkler i rapport, Git, Teams eller terminalutskrifter.

## 1. Før første betalte kall – faktisk dokumentasjon må fylles ut

De fleste tekniske sikkerhetstestene er utført **offline**. Ingen av følgende felt skal automatisk krysses av fordi pytest eller et testskript er grønt.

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

**Status: IKKE KJØRT.** For pilot registreres bare nødvendige metadata, ikke råmodellinnhold.

| Felt | Registrert resultat |
|---|---|
| Dato og ansvarlig | — |
| Faktisk modell, prosjekt og API-/promptversjon | — |
| Git-commit og uavhengig godkjent live-oppstart | — |
| Fiktivt testpar og operasjon | — |
| Forhåndsgodkjent tildeling og **maksimal reservasjon** (øre) | — |
| Antall transportforsøk (forventning: nøyaktig 1) | — |
| Responskode/status og T-2/T-3-vurdering | — |
| Sluttkostnad verifisert hos OpenAI og avstemt i Teams (øre) | — |
| Eventuell uavklart eksponering etter forsøk (øre) | — |
| Beslutning: STOPP / godkjenn videre | **STOPP – ingen pilot gjennomført** |

**Stopp umiddelbart** ved ukjent saldo, pris, modelladgang, nøkkelstatus, personvern, uavklart fakturering eller mer enn ett transportforsøk. Slett aldri en kostnadsreservasjon bare fordi et kall feilet, timet ut eller ga en HTTP-feil. Først uavhengig dokumentert oppgjør kan avklare eksponering.

## 5. Kostnadsoversikt – før/etter hver operasjon

Regnskapsoversikten i Teams er primær oversikt for prosjektets utlegg. Denne tabellen inneholder bare metadata som kan kontrolleres mot Teams og leverandøren.

| Dato / operasjons-ID | Utlegg betalt NOK totalt | Tilgjengelig forhåndsbetalt USD-kreditt | Verifisert faktisk modellforbruk / USD eller øre | Uavklart belastning (øre) | Nye kjøp innen 100 NOK? | Kontrollert av |
|---|---|---|---|---|---|---|
| Før første pilot (bankbelastning kontrollert 9.12; Teams/API ikke avstemt) | 63,40 NOK visuelt bankkontrollert | 5,00 USD vist 8.12 | 0,00 USD vist i desember 8.12 | Ukjent før aktuell avstemming | Ikke besluttet | — |
| Etter pilot | — | — | — | — | — | — |
| Etter R1 | — | — | — | — | — | — |
| Etter R2 | — | — | — | — | — | — |
| Etter R3 | — | — | — | — | — | — |

**Illustrasjon – ikke gjeldende tillatelse:** Ved Terra Standard-tekstpriser 1 USD/M input og 5 USD/M output og anslått 6 000/2 000 tokens per kall er et 36-kallseksempel **0,576 USD**, omtrent **6,34 NOK før eventuell avgift** ved 11 NOK/USD. Men den separate konservative testgrensen **366 øre per kall** kan gi **131,76 NOK** i 36 uavklarte reservasjoner – mer enn hele 100-kronersrammen. Kontrollér den *aktuelle* modellen, faktisk fakturerbare tokenkategorier og budsjettet manuelt før **hvert** kall; en antatt gjennomsnittskostnad er ikke autorisasjon.

## 6. Sluttvurdering til testrapporten

| Konklusjon | Verdi |
|---|---|
| Ekte modelltest gjennomført? | **Nei** |
| Antall faktisk utførte operasjoner i denne journalen | **0 / 36** |
| Antall beståtte runder | **0 – ikke vurdert** |
| Nye, verifiserte betalte modellkostnader ført | **Ingen** |
| Avvik / uløste krav | Live-kjørevei, særskilt godkjenning, faktisk pris/konto/budsjettavstemming; manuell T-2/T-3-fasitvurdering |
| Hva rapporteres dersom testen ikke blir godkjent innen fristen? | Stabil mock-versjon leveres; ekte modelltest merkes **ikke utført** med årsak, ikke «bestått» |

**Bruk:** Når autorisert modellkjøring faktisk begynner, fyll journalen fortløpende. Oppsummer deretter **kun verifiserte** resultater i [testrapport.md](testrapport.md) og oppgave [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38). Ingen 36-kallsserie er autorisert av opprettelsen av dette dokumentet.
