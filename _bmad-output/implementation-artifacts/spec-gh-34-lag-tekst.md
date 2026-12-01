---
title: 'Lag tekst i mock og vis «Teksten bygger på» (story 3.1 og 3.2)'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'fcdaaa783bc7162ca7c793c98c575394c2e9625b'
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Lag tekst» er deaktivert og steg 3 finnes ikke, så kjerneflyten stopper etter gap-analysen.

**Approach:** Koble «Lag tekst» til modellgrensesnittet gjennom operasjonstjenesten, valider svaret på serveren, bygg kildegrunnlag og veiledning der, og vis teksten på steg 3 med «Teksten bygger på» (story 3.1 og 3.2, issue #34).

**Decisions (Helle 2026-12-01):**
- Brukte ikke mock et svar, viser veiledningen i mock «Mock brukte ikke svaret ditt om <krav>.» (ny tekst, føres i EXPERIENCE.md). Gjelder bare mock.
- «Vennlig hilsen [ditt navn]» utsettes til API-adapteren (story 4.1) og føres i `deferred-work.md`. PR-en skriver at denne delen av 3.1 ikke er oppfylt.
- Hele specen (om lag 2300 tokens) beholdes, med 3.1 og 3.2 samlet.
- Underagenter brukes i hele kjøringen.

## Boundaries & Constraints

**Always:**
- Akseptansekriteriene for story 3.1 og 3.2 i `epics.md`. Meldinger og faste tekster ordrett fra EXPERIENCE.md. Bare tokener fra DESIGN.md.
- Publisering skjer under øktlåsen, bare når økten, revisjonen, operasjonen, analysen, svarene og teksttypen er de samme som da kallet startet.
- Kildegrunnlag og veiledning bygges av serveren fra godkjent analyse og faktiske svar. Ved `merknad` kontrolleres sitatene mot CV-en i testpar 1 (AD-5), og tekst og kildeliste merkes.
- Modellkall bare etter trykk på «Lag tekst» eller «Prøv igjen», utenfor hendelsesløkka. Brukerutløste innsendinger kaller `registrer_aktivitet`. Duplikater gjør det ikke.
- Sider og svar med arbeidsdata har `Cache-Control: no-store`. Svar og tekst logges aldri.
- Hjelpetekstene i steg 2 må stemme: ingen tekst sier at svarene ikke brukes ennå.

**Never:**
- Redigering, «Kopier tekst», «Før du sender», teksten under arket (story 3.3).
- Varselet om eldre tekst og dialogen «Erstatt teksten» (story 3.4). Låst steg 1 ut over dagens lås (story 3.5).
- Endringer i mock-formuleringene, API-adapter eller nye avhengigheter.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Lag tekst | Gyldig analyse, svar, teksttype | 303 til `/tekst`, fokus på `h1` én gang | – |
| Alt dokumentert | Testpar 4, ingen svarfelt | Tekst lages | – |
| Mock bruker ikke svaret | Svar i mock som ikke er et demosvar | Veiledning: «Mock brukte ikke svaret ditt om <krav>.», svaret står fortsatt i kildelisten | – |
| Uendret | Teksten er laget av samme analyse, svar og type | 303 til `/tekst`, intet kall | – |
| Dobbeltklikk | Samme skjema to ganger, kallet pågår | Ett kall, begge ender på `/tekst`, én aktivitet | – |
| Ugyldig svar | Over 1 000 tegn eller ukjent krav-ID | 422 på steg 2 med feltfeil, intet kall | Svar beholdes i feltet |
| Utdatert skjema | Eldre sekvens, annen visning, annet innhold med samme sekvens | 409, intet kall | «Siden er utdatert …» |
| Ukjent teksttype / feil CSRF | Manipulert skjema | Avvises, ingen endring | 409 / CSRF-side |
| Ugyldig tekstsvar | Feil struktur, feil type, tom tekst, forslag uten «- », sitat som ikke finnes i grunnlaget, annet scenario enn analysen | 502, gammel tekst beholdes | «Teksten kunne ikke brukes …» + «Prøv igjen» |
| Midlertidig feil, tidsavbrudd | Adapter kaster | 502/503, inndata beholdes | «Vi fikk ikke svar …» + «Prøv igjen», høyst ett nytt kall |
| Oppsettfeil | `modell is None` eller konfigurasjonsfeil | 502 | `MODELL_IKKE_SATT_OPP`, ingen «Prøv igjen» |
| Sent svar | Utlogging, utløp, endret svar/type/grunnlag mens kallet pågår | Intet publiseres | Innlogging, ellers 409 |
| `/tekst` uten tekst | Ingen tekst / ingen analyse / uinnlogget | 303 til `/gap-analyse` / `/` / `/logg-inn` | – |

</frozen-after-approval>

## Code Map

- `app/models/contracts.py` -- `Modelladapter.lag_tekst`, `Tekstvalg`, `GenerertTekst`. Uendret.
- `app/models/mock.py` -- `lag_tekst` virker og er testet; `eksempel()` er grunnlaget ved `merknad`.
- `app/application.py` -- `analyser_grunnlag` er mønsteret for feiloversetting og `merknad`. `forkast_analyse` må forkaste teksten.
- `app/gap_analyse.py` -- `GapAnalyse`, `valider_svar`. Mønster for en ny valideringsmodul.
- `app/sessions.py` -- `Arbeidsomrade.tekst: str` er ubrukt og erstattes av teksten og tekstvalget.
- `app/operasjoner.py` -- `kjor_asynkront`, `valider_forsok`. Uendret. Revisjonen øker bare ved nytt grunnlag, ikke ved nye svar.
- `app/routes/steg_1.py` -- `_analyser` viser publiseringskontrollen og feilmeldingene. Låsen bruker `arbeid.svar` (linje 89, 172, 185, 325).
- `app/routes/steg_2.py` -- `lagre_svar` har sekvens-, visnings- og CSRF-kontrollen som skal gjenbrukes. `svar_url` er None uten manglende krav.
- `app/templates/steg_2.html` -- hjelpetekster (linje 28, 67, 71), `lag_tekst_url`-grenene, handlingslinja.
- `app/static/steg_2-lagring.js` -- stopper alle innsendinger med `preventDefault`; lenker som venter på lagring.
- `app/main.py` -- `IngenLagring` gir allerede `no-store`; ny router registreres her.
- `tests/styrt_modell.py`, `tests/test_steg_1.py` (`til_steg_2`, linje 1063 og 1565) -- gjenbrukes; to tester forutsetter deaktivert knapp og gamle hjelpetekster.

## Tasks & Acceptance

**Execution:**
- [x] `app/soknadstekst.py` -- valider råsvaret (streng struktur, type lik valget, ikke-tom UTF-8-tekst, forslag med «- » på hver linje) og bygg uforanderlig resultat med sitater, brukersvar, manglende krav med `svar_gitt`, veiledning for ubesvarte krav (og i mock for svar mock ikke brukte) og scenario
- [x] `app/sessions.py`, `app/application.py` -- lagre tekst og tekstvalg i arbeidsområdet; brukstilfelle `lag_tekst` på et uforanderlig grunnlag (analyse, svar, valg) med sitatkontroll mot testpar 1 ved `merknad`; forkast teksten med analysen
- [x] `app/routes/steg_3.py`, `app/main.py` -- `POST /tekst` (CSRF, visning, sekvens, svar lagres før kallet, operasjon, publiseringskontroll, «Prøv igjen») og `GET /tekst`
- [x] `app/routes/steg_2.py` -- del sekvens- og svarkontrollen med steg 3, behold tekstvalget, vis modellfeil, fjern `lag_tekst_url`
- [x] `app/routes/steg_1.py` -- låsen gjelder også når det finnes tekst, og meldingene nevner teksten (FR-21); stegindikator til steg 3
- [x] `app/templates/steg_2.html`, `app/static/steg_2-lagring.js` -- aktiv «Lag tekst», skjult deaktivert førsteknapp (Enter på valgkort starter ikke kall), «Lager tekst …» med statusregion og skrivebeskyttede felt, riktige hjelpetekster, lenke til steg 3 venter på lagring
- [x] `app/templates/steg_3.html`, `app/static/stil.css` -- brevark (skrivebeskyttet i denne PR-en), veiledning utenfor arket, kildeliste i sidekolonnen, merking ved eksempel, «← Endre svar eller tekstvalg»
- [x] `tests/test_steg_3.py`, `tests/test_soknadstekst.py`, oppdater gamle tester -- alle radene i matrisen, testpar 1–4 i begge typer, de to førerkortsvarene ordrett, `no-store`, aktivitet
- [x] `README.md`, `deferred-work.md`, EXPERIENCE.md (nye tekster), `.logs/helle-hoggen-nybo/issues.md` -- oppdater status og avvik

**Acceptance Criteria:**
- Given steg 2, when siden vises, then er «Helt søknadsutkast» forhåndsvalgt i radiogruppen «Hva slags tekst vil du ha?», og «Lag tekst →» er aktiv.
- Given en laget tekst, when steg 3 vises, then viser kildelisten tittel, arbeidsgiver, hvert CV-sitat, hvert svar merket «Oppgitt av deg. Supersøker har ikke kontrollert det.», «Besvart» eller «Ikke nevnt i teksten» per manglende krav, og merketeksten om grunnlaget.
- Given et ubesvart krav, when steg 3 vises, then nevnes det ikke i teksten, og veiledningen står utenfor brevarket under «Veiledning – ikke del av søknaden».
- Given egen tekst i mock, when steg 3 vises, then er tekst og kildeliste merket som fast eksempel med eksempelets stilling.

## Implementation Notes

- Verifisert 2026-12-01: `uv run pytest` 652 bestått, `uv run ruff check .` og `uv run ruff format --check .` uten funn. Docstringen i `app/application.py` ble justert etterpå, og kontrollene ble kjørt på nytt.
- Nettleserkontroll i Edge ved 1024 og 1440 px med et engangsskript utenfor repoet (testpar 1, egen tekst og testpar 4). Tekstkallet ble gjort tregt på serversiden for å se «Lager tekst …». Eneste konsollfeil var 404 på `/favicon.ico`, som appen ikke har fra før.
- Valg gjort under implementeringen: råsvaret avviser ukjente felt. Mock kjennes igjen på at resultatet har et scenario. «Prøv igjen» med endrede svar eller nytt valg regnes som nye inndata. Et utdatert HTML-skjema til `/gap-analyse/svar` gir nå 409 (før 422), en lik gjentatt innsending godtas som duplikat, og hver ny gyldig innsending teller som aktivitet. Et uleselig eller for stort `/tekst`-skjema gir CSRF-siden. Det nye utseendet på deaktiverte knapper gjelder også «Analyserer …» i steg 1.

- Etter granskningen: seks funn er rettet. Autolagringen og «Lagre svar» sender nå teksttypen, det utdaterte skjemaet har egen melding i HTML-svaret, linjeskift rundt teksten godtas, låssjekken etter filinnlesing er testet, avvikene er merket i planene, og én README-setning er rettet. Tre funn er ført i `deferred-work.md`.
- Verifisert på nytt 2026-12-01 etter rettingene: `uv run pytest` 655 bestått, `uv run ruff check .` og `uv run ruff format --check .` uten funn. Underagenten kontrollerte lagringen av teksttype i Edge med et engangsskript (piltaster og omlasting, «Lagre svar», raskt stegbytte og «Lag tekst»). Over svargrensen lagres heller ikke teksttypen.

## Spec Change Log

## Review Triage Log

Runde 1, 2026-12-01. Lag: blindgjennomgang (B), kanttilfeller (K) og hull i verifiseringen (V). Ingen funn krevde endring i intensjonen eller ny utledning av koden.

| Funn | Dom | Rute | Belegg |
|---|---|---|---|
| V1: Låssjekken etter filinnlesingen i `_les_fil` er utestet | medium | patch | Laget søkte i testene: ingen lager tekst eller svar mens en fil leses. Uten sjekken kan en treg opplasting slette teksten uten bekreftelse (FR-21). |
| V2: Ingen automatisk test av at «Lag tekst» sender skjemaet med JavaScript | medium | defer | Laget søkte: repoet kan ikke kjøre JavaScript, og specen utelukker nye avhengigheter. |
| V3: Stoppes navigeringen, henger ventetilstanden, og `lagret` er satt for tidlig | low | avvist | Stemmer med koden, men krever at brukeren stopper et kall mock svarer på straks. Omlasting retter det, og en retting krever nye tilstander. |
| K1: Autolagring og «Lagre svar» sender ikke `tekstvalg` | medium | patch | Bekreftet: `planlegg()` sender bare `csrf`, `visning`, `sekvens` og `svar`. README og `deferred-work.md` påsto at «Lagre svar» husker valget. |
| K2: Esc eller Stopp lar «Lager tekst …» henge | low | avvist | Samme som V3. |
| K3: Avbrutt innsending forkaster ventende autolagring | low | avvist | Autolagringen sendes ved hver tasting, så vinduet er ett pågående kall. Samme begrunnelse som V3. |
| K4: Uten manglende krav økes ikke `sekvens` i nettleseren | maybe-false | avvist | Slår bare til hvis nettleseren gjenoppretter en `no-store`-side uten å hente den på nytt. Avgjøres med tilbakeknappen i flere nettlesere. Verste utfall er én 409 før neste trykk virker (low). |
| K5: 409 ber brukeren oppdatere siden, men oppdatering sender samme skjema | low | patch | Bekreftet: svaret på `POST /tekst` er allerede oppdatert, og teksten nevner bare lagring. Rettingen er en egen melding. |
| K6: Steg 3 varsler ikke om at teksten er eldre enn svarene | low | avvist | Utenfor omfanget: brukeren har lagt story 3.4 i egen PR. README sier fra. |
| K7: Uendrede svar forlenger nå økten | false | avvist | Hver innsending kommer av tasting eller et knappetrykk. Den frosne specen sier at brukerutløste innsendinger teller, og like duplikater teller fortsatt ikke. |
| B1: «Lagre svar» med JavaScript lagrer ikke teksttypen | medium | patch | Samme feil som K1. Testen sendte vanlig skjema og dekket bare veien uten JavaScript. |
| B2: Navigering med lenker teller ikke som aktivitet, men punktet er haket av | medium | defer | Bekreftet mot AD-2 og story 1.7. Fantes før denne endringen (lenkene mellom steg 1 og 2). Den feilaktige avhakingen i `issues.md` er rettet. |
| B3: Navigering med lenker flytter ikke fokus til `h1` | medium | defer | Samme årsak som B2: en GET fra stegkontrollene skilles ikke fra sideoppdatering. Fantes fra #31. |
| B4: Gjenopprettingen etter «utdatert» på `/tekst` virker ikke | low | patch | Meldingen rettes som i K5. At det utdaterte skjemaets innhold ikke vises, er med vilje, så det ikke går foran nyere svar. |
| B5: «Lager tekst …» kan henge, og lenkene er aktive under kallet | low | avvist | Som V3. Går brukeren fra siden, lenker stegindikatoren til teksten etterpå, så den er ikke skjult. |
| B6: For stort skjema til `/tekst` viser CSRF-siden | low | avvist | Krever over 200 000 byte i felter med grense på 1 000 tegn. Rettingen krever en ny feilside. |
| B7: Steg 3 ser redigerbart ut uten å si at det ikke er det | low | avvist | Midlertidig til story 3.3, som kommer i neste PR. Brevarket følger DESIGN.md, og README sier fra. |
| B8: Serveren kontrollerer ikke tekstens innhold | medium | defer | Stemmer for en ekte modell. Intensjonen gjelder mock, der utdataene er faste og testet. Hører til story 4.1. |
| B9: Forslagsliste som slutter med linjeskift, avvises | low | patch | Bekreftet: `split("\n")` gir en tom siste linje. Rettingen er direkte. |
| B10: Brukstilfellet avhenger av mockens indre | false | avvist | `lag_tekst` i mock og `ubrukte_svar` bruker samme funksjon, så de kan ikke skli fra hverandre. `Mockscenario` settes bare av mock. Den andre `dict`-en hindrer at adapteren endrer grunnlaget for kildelisten. |
| B11: Planene og kontrakten nevner ikke avvikene | medium | patch | Bekreftet: `epics.md`, tilstandstabellen i EXPERIENCE.md og kontraktens README hadde ingen merknad (kriterium 1). |
| B12: Nettleseratferden har ingen gjentakbar kontroll | medium | defer | Samme som V2. Utsettelsen får gjentakbare manuelle steg. |
| B13: README-setningen med «der» peker på feil side | low | patch | Bekreftet. Direkte retting. |

## Design Notes

- Nøkkelen er `(Modellgrunnlag, Analysert, sorterte svar, tekstvalg)`. Revisjonen fanger ikke nye svar, så publiseringen sammenligner også analyse, svar og valg.
- `/tekst` får hele skjemaet, så teksten alltid bygger på siste redigering (AD-4) uten å vente på autolagringen. En gjentatt POST med samme sekvens og likt innhold er et duplikat, ellers ville dobbeltklikk uten JavaScript vist «utdatert».
- Går brukeren tilbake og endrer svar, står gammel tekst på steg 3 med sitt eget kildegrunnlag til «Lag tekst» trykkes. Varselet kommer i 3.4.
- Ingressen på steg 3 («… juster og kopier …») legges inn i 3.3, når det stemmer.
- Veiledningssetningen er den fra kontrakteksempelet: «<krav> er et krav i annonsen. CV-en dokumenterer det ikke. Kravet er utelatt fra teksten.» Ved eksempel står «Eksempel-CV-en». Varianten for besvarte krav («Du har svart at …») kan ikke utledes regelbasert og bygges ikke.

## Verification

**Commands:**
- `uv run pytest` -- expected: alle består
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: ingen funn

**Manual checks (if no CLI):**
- Nettleser ved 1024 og 1440 px: testpar 1 og egen tekst gjennom steg 1–3 med tastatur, «Lager tekst …», fokus på `h1`, ingen sidelengs rulling.
