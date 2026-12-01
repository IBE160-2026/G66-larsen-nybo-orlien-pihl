---
title: 'Steg 1: CV og annonse, filinnlesing, tittel og arbeidsgiver (issue #31, story 2.2–2.5)'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: '9b67a3338f5f116930d9105badd703d4e9cdf941'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-supersoker-2026-11-25/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Forsiden sier bare «Appen er under bygging». Brukeren kan ikke legge inn CV eller annonse, så ingen del av kjerneflyten kan prøves i appen.

**Approach:** Bygg steg 1 på `/` etter story 2.2–2.5: CV limt inn eller lest fra TXT/PDF, innlimt annonse, kontroll med meldinger ved feltene, bekreftet stillingstittel og arbeidsgiver, og «Last inn eksempel (testpar 1)» i mock. Andre «Analyser kravene» kobles minimalt til mock-analysen og steg 2. Alt lagres bare i RAM-økten, og de nye rutene kaller `registrer_aktivitet`.

## Boundaries & Constraints

**Always:** PRD går foran EXPERIENCE.md og DESIGN.md, som går foran epics. Meldinger brukes ordrett. Bare eksisterende tokens, ingen nye farger, skrifter eller knappestiler. Alt valideres på serveren og virker uten JavaScript. Grenser: fil 2 000 000 byte, CV og annonse 10 000 tegn hver (linjeskift teller ett). Brukerens tekst kuttes aldri. Appen gjetter aldri tittel eller arbeidsgiver. CV-tekst, annonse og filinnhold havner aldri i logger, URL-er, nettleserlagring eller på disk etter forespørselen. Hver ny rute sjekker først økt, så CSRF (`csrf_token`/`csrf_gyldig`, kompatibelt med PR #63). Ingen modellkall ved GET, filinnlesing, eksempel eller første «Analyser kravene».

**Vedtak (Helle 2026-11-30):**
1. **Kobling til steg 2:** neste «Analyser kravene» med bekreftet grunnlag kjører mock-analysen, validerer med `valider_analyse` (mot testpar 1-CV-en ved eksempelmerknad, og med stillingsfelt etter AD-5) og viser `vis_steg_2` på `GET /gap-analyse`. `fokuser_overskrift` sendes bare ved selve stegbyttet, og demosvarene går gjennom brukstilfellene (AD-1). Grenen til PR #59 (`miranda-issue33-oppfolging`) merges inn i vår gren før koblingen bygges, og #59 skal merges til `main` før PR-en for #31. Midlertidig avvik fra AD-4: steg 1 låses ikke, og til story 3.5 forkastes analysen når CV, annonse eller stilling faktisk endres. Uendret grunnlag gir ikke nytt kall.
2. **Huskeliste:** et åpent punkt uten krav leses opp som «Gjenstår».
3. **Nye tekster** (merkes «ny» i EXPERIENCE.md): «Vi fant ikke én tydelig stillingstittel i annonsen. Den trengs i overskriften og i teksten.» og «Vi fant ikke én tydelig arbeidsgiver i annonsen. Den trengs i overskriften og i teksten.»; etikettene «Stillingstittel» og «Arbeidsgiver»; «Kontroller at det stemmer, og trykk «Analyser kravene» igjen.»; filvelgeren «Velg CV-fil (TXT eller PDF)»; knappen «Les inn filen»; «Velg en fil før du leser den inn.»; «Filen er større enn 2 MB. Velg en mindre fil, eller lim inn teksten.» (ukjent filnavn).
4. **Opplastet tekst over 10 000 tegn** avvises med «For lang tekst» i CV-kortet, og tidligere CV-tekst beholdes (FR-4). Innlimt tekst over grensen beholdes i feltet med feltfeil.
5. **Eksempel over egen tekst:** har CV- eller annonsefeltet annen tekst enn eksemplet, spør siden først, også uten JavaScript: «Feltene har allerede tekst. Eksempelet erstatter den.» med «Behold teksten» og «Last inn eksempelet».

**Never:** Rette funn 1–4 i PR #62 eller andre #35-punkter (utløpsparameter, `rydd`, bakgrunnsjobb, `repr`). Autolagring og `lagringsstatus` (story 1.8). Duplikatsperre og «Prøv igjen» (PR #64). Lagring av svar, «Lag tekst», steg 3, låst steg 1 og «Endre CV eller annonse»-dialogen. OCR og DOC/DOCX. Filopplasting av annonsen.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Fil leses | TXT (UTF-8, med/uten BOM) eller tekstbasert PDF, også med feil endelse | Teksten i redigerbart CV-felt; PDF gir påminnelsen | Innholdet avgjør |
| Lang fil | Uttrekk over 10 000 tegn | «For lang tekst» i CV-kortet | Gammel CV-tekst beholdes |
| Feil format | Binærfil som ikke er PDF | «Feil filformat» med filnavn i CV-kortet | Gammel CV-tekst beholdes |
| Uleselig | Korrupt/kryptert PDF, tom fil, ikke-UTF-8 `.txt`, over parsergrensene | «Uleselig fil» | Ingen feildump |
| Skannet | PDF uten tekst | «Skannet PDF» | Beholdes |
| For stor | Fil over 2 000 000 byte; samlet forespørsel over mottaksgrensen | «For stor fil», eller teksten for ukjent filnavn (vedtak 3); norsk side, aldri rå JSON | Stoppes under mottak, også uten `Content-Length` |
| Tomt/blankt | CV eller annonse | Feltfeil, fokus på første ugyldige felt, 422 | Innholdet beholdes |
| For lang | Over 10 000 tegn (10 000 godtas) | «For lang tekst» ved feltet | Kuttes ikke |
| Første kontroll | Gyldig CV og annonse | «Stilling og arbeidsgiver» under annonsen; funne verdier utfylt; fokus på første tomme felt, ellers tittel | Ingen analyse |
| Annonse endret | Delen vist, annonsen endret | Feltene leses på nytt, delen vises igjen | Ingen analyse |
| Blank stilling | Tom tittel/arbeidsgiver ved neste trykk | «Tom tittel / arbeidsgiver» ved feltet | Ingen analyse |
| Tvetydig | De seks T-9-variantene og grunnannonsen | Funn som i `fasit.json`; `null` gir tomt felt | N/A |
| Eksempel | Mock, tomme felt eller bare eksempeltekst | CV og annonse fra testpar 1, status «Eksempel lastet inn» | API-modus: ingen knapp, direkte POST avvises |
| Eksempel over egen tekst | Annen tekst i et felt | Spørsmålet i vedtak 5; ingenting erstattes før «Last inn eksempelet» | Det innsendte beholdes |
| Analyse | Bekreftet, uendret grunnlag | 303 til steg 2, `h1` får fokus én gang; testpar gir sitt resultat | N/A |
| Egen tekst | Mock, ukjent grunnlag | «Egen tekst i mock» øverst i steg 2 | N/A |
| Ugyldig analyse | Valideringen avviser | «Ugyldig analyse» over handlingslinjen, med fokus | Inndata beholdes, ingen delresultat |
| Tilbake og uendret | Analyse finnes, samme grunnlag | Til steg 2 uten nytt kall; stegindikatoren lenker dit | N/A |
| Tilbake og endret | CV, annonse eller stilling endret | Analysen forkastes; endret annonse gir ny stillingskontroll | N/A |
| Direkte steg 2 | `GET /gap-analyse` uten analyse | 303 til `/` | N/A |
| Ikke innlogget/utløpt | GET eller POST | 303 til innlogging, utløpsmelding som før | Ingenting lagres |
| CSRF feil | POST | 403-siden | Ingenting lagres, ingen aktivitet |
| Aktivitet | Gyldig POST etter 29 min / GET etter 29 min | POST forlenger økten; GET gjør ikke | N/A |

</frozen-after-approval>

## Code Map

- `app/main.py` -- `create_app`; kobler på ruter og middleware
- `app/sessions.py` -- `Arbeidsomrade` (har `cv`, `annonse`; mangler stillingsfelt), `finn_okt`, `Okter.registrer_aktivitet`, `er_utlopt`, `csrf_token`, `csrf_gyldig`, `sett_cookie`. Hold endringen liten: #63 og #64 endrer samme fil
- `app/routes/auth.py` -- `avvis_csrf` gjenbrukes
- `app/routes/pages.py`, `app/templates/index.html` -- dagens forside; erstattes av steg 1. Utløpsredirecten legges i en felles hjelper, så rettingen av #62 punkt 2 bare treffer ett sted
- `app/routes/steg_2.py`, `templates/steg_2.html` -- skriptet for handlingslinjen flyttes herfra. PR #59 (godkjent, umerget) endrer begge og legger til `fokuser_overskrift`
- `app/templates/base.html`, `makroer/` -- gjenbruk `tekstfelt`, `melding`, `sideoverskrift`, blokkene `sidekolonne` og `handlingslinje`
- `app/static/stil.css` -- har `inndata-kort`, `to-kolonner`, `sideboks`, `huskeliste`, `merke-*`; mangler `veksler`
- `app/models/mock.py` -- `TESTPAR`, `EKSEMPELMERKNAD`, `_velg_scenario` (Mirandas fil; små endringer)
- `app/gap_analyse.py` -- `valider_analyse`, ferdig; endres ikke
- `tests/test_maler.py` -- `les`/`Element` for strukturtester. `tests/test_okter.py` -- `Klokke`, innloggingshjelper. `tests/test_pages.py` -- forventer dagens forside
- `tests/testgrunnlag/pdf/`, `scenarioer/t9-uten-krav/` -- testdata; endres ikke
- Starlette 1.10.0 lukker spolede filer ved parserfeil og avbrutt mottak, FastAPI etter ruten. Ingen total grense for filer; tekstdeler over 1 MB gir 400 med engelsk JSON

## Tasks & Acceptance

**Execution:**
- [x] Grenen -- merge `origin/miranda-issue33-oppfolging` inn før koblingen til steg 2
- [x] `pyproject.toml`, `uv.lock`, `tests/test_mock_adapter.py` -- legg til pypdf, fjern `importorskip`
- [x] `app/documents.py` -- grenser, TXT/PDF-uttrekk med parsergrenser, gjenkjenning av tittel og arbeidsgiver
- [x] `app/application.py` -- brukstilfellene: lagre grunnlag, lese fil, laste eksempel, kontrollere, analysere og forkaste utdatert analyse (AD-1)
- [x] `app/models/mock.py` -- offentlig funksjon for testpar 1 som eksempel; `EKSEMPELMERKNAD` lik teksten i EXPERIENCE.md
- [x] `app/sessions.py` -- stillingsfelt, stegtilstand og analyse i `Arbeidsomrade`
- [x] `app/routes/steg_1.py`, `pages.py`, `main.py` -- GET `/`, POST `/steg-1`, `registrer_aktivitet`, mottaksgrense, felles `no-store` utenom `/static`; slett `index.html`
- [x] `app/routes/steg_2.py` -- `GET /gap-analyse` med `no-store`; demosvarene kommer som argument, ikke fra mock-importen
- [x] `app/templates/steg_1.html`, `static/stil.css` -- kort, veksler, sidekolonne, stillingsdel, handlingslinje
- [x] `app/static/handlingslinje.js`, `steg_2.html` -- felles skript som holder fokusert flerlinjefelt synlig
- [x] `tests/test_documents.py`, `tests/test_steg_1.py`, `tests/test_pages.py` -- hver rad i matrisen, og testene under
- [x] `README.md`, `EXPERIENCE.md`, `epics.md`, `deferred-work.md` -- scenarioer for alle fire testpar, mappetabell, nye tekster og «Gjenstår», én merketekst i story 2.1, avviket fra AD-4 og at huskelistevalget er løst

**Acceptance Criteria:**
- Gitt de fire test-PDF-ene lest av appen sammen med testparets annonse, når mock velger scenario, så treffer hver sitt testpar uten eksempelmerknad.
- Gitt en vellykket, feilet eller avbrutt opplasting over 1 MB, når forespørselen er ferdig, så er alle midlertidige filer lukket og slettet.
- Gitt en CV-markør som limes inn, lastes opp og feiler i parseren, når loggene leses, så finnes den ikke.
- Gitt brukerne A og B, når A sender GET og POST, også med ekstra felt som peker på B, så leses og endres bare As arbeidsområde.
- Gitt steg 1, når det vises uten feil, så har bare riktige elementer `autofocus`, og siden har én `h1`, egen `<title>` og aktivt steg 1.
- Gitt vinduer på 1024 og 1440 px i nettleser, når man tabber gjennom siden, så dekker handlingslinjen aldri fokusert felt, og siden ruller ikke sideveis.

## Implementation Notes

**Rekkefølge (2026-11-30):** Alt som ikke trengte PR #59, ble bygget først. Koblingen ble bygget etter at grenen til #59 var merget inn (11c8930, se endringsloggen). #59 må merges til `main` før PR-en for #31.

**Valg underveis:**
- Økten tar vare på analysen sammen med grunnlaget den ble laget av (`Analysert`) og scenarioet (AD-5). «Uendret» avgjøres ved å sammenligne verdiene, så en endring forkaster analysen uansett hvilken knapp den kom med. Det er ingen egne revisjonsnumre.
- Overskriftsfokus ved stegbytte bruker det samme engangsfeltet som ellers styrer fokus. Det settes av «Analyser kravene». En lenke til steg 2 eller tilbake til steg 1 gir ikke fokus på `h1`, fordi `GET` ikke kan skilles fra sideoppdatering.
- API-modus har ingen adapter. «Analyser kravene» viser da «Manglende nøkkel eller ugyldig oppsett» fra EXPERIENCE.md, og mock brukes aldri i stedet.
- En avvist analyse og manglende adapter svarer med 502 og steg 1, med meldingen over handlingslinjen.
- Skjemaet leses i ruten med `max_part_size` lik mottaksgrensen, så lang innlimt tekst gir feltfeil og ikke Starlettes engelske JSON.
- Når mottaksgrensen passeres, er CSRF-tokenet ikke lest. Svaret (413) lagrer ingenting og teller ikke som aktivitet.
- `no-store` settes av en mellomvare på alt utenom `/static`.
- Steg 1 har ingen tegntellere. Skissen har ingen, og en teller uten skript ville vist gammelt tall.

**Funn underveis:**
- Testen for pypdfs dekomprimeringsgrense feilet først, fordi testsiden manglet skrift, så pypdf aldri pakket ut innholdet. Feilen lå i testen, ikke i appen.
- Den første testen av loggene besto også uten loggsperren, så den viste ingenting. Den fikk en PDF der pypdf siterer innhold fra fila i en advarsel, og feiler nå uten sperren.
- Nettleserkontrollen viste at knappene i eksempelspørsmålet sto inntil hverandre, så fokusringen overlappet. Rettet i `stil.css`. Testene fanget det ikke.
- `steg_2.html` (PR #51) hadde ingen «Logg ut», som EXPERIENCE.md krever på alle sider etter innlogging. Lagt til da siden fikk en rute.
- Mistanke om at Enter på et valgkort ville sende svarskjemaet uten mottaker ble prøvd i Edge, med og uten JavaScript. Ingenting ble sendt, så ingenting er endret.
- For koblingen ble ti sikringer fjernet én om gangen (blant annet forkasting, sperren mot nytt kall, eksempel-CV-en i sitatkontrollen og at API-modus ikke bruker mock). `tests/test_steg_1.py` slo ut hver gang.

**Kontroll i nettleser:** Edge uten vindu, styrt av engangsskript med Playwright (ikke lagt i repoet), ved 1024×700, 1024×560, 1440×900 og uten JavaScript. Steg 1: Tab og Shift+Tab, fokus ved feil, stillingsdel og eksempelspørsmål, Enter, veksler, opplasting, for store filer (også 30 MB mot uvicorn) og ingen sidelengs rulling. Steg 2 og koblingen: fokus ved stegbytte, Tab og Shift+Tab, høyt og for langt svar over handlingslinjen, begge veier mellom stegene, at uendret tekst fra tekstfelt og PDF ikke gir nytt kall, modellfeilen og «Logg ut». Skjermleser og andre nettlesere er ikke testet.

## Spec Change Log

- **2026-11-30, endret av Helle (valg A):** i vedtak 1 sto «PR #59 må være merget først». PR #59 er godkjent, men hadde en konflikt i mappetabellen i `README.md` og var ikke merget. Siden koden alt er gjennomgått, merges grenen hennes inn hos oss, og konflikten løses her. Mirandas gren endres ikke. Dermed slipper vi at koblingen venter, og at fokus ved stegbytte og demosvarene må ettermonteres. **Behold:** #59 merges til `main` før PR-en for #31, ellers kommer endringene hennes inn gjennom vår PR.

- **2026-11-30, etter granskingen, valgt av Helle:**
  - **Funn:** `finn_stilling` ga «Oslo», «2027» og «hjemmekontor» som arbeidsgiver, i strid med FR-9. Årsaken var regelen i designnotatene.
  - **Endret:** regelen «navnet går igjen i annonsen» er fjernet, og leddet må ha stor forbokstav og et virksomhetsord. To nye designnotater: valgt, ikke innlest fil, og merkelappen på eksempelsitatene.
  - **Unngår:** forhåndsutfylt feil arbeidsgiver, en fil som forkastes stille, og eksempelsitater merket som brukerens egne.
  - **Avvik fra arbeidsflyten:** koden rulles ikke tilbake og bygges ikke på nytt. Endringen er på få linjer og rettes målrettet.
  - **Behold:** merkede linjer går foran, tittel med « / » er tvetydig, og alle fasitene for testparene og T-9 gjelder uendret.
- **2026-11-30, godkjent av Helle:** i API-modus uten adapter vises «Manglende nøkkel eller ugyldig oppsett», og mock brukes aldri. Uendret grunnlag går til steg 2 uten meldingen fra story 2.6.

## Review Triage Log

**Runde 1, 2026-11-30.** G = grensetilfeller, B = Blind Hunter (i rekkefølgen de ble levert), V = verifiseringshull. «Gjenskapt» betyr kjørt og sett. Etter rettingene besto 482 tester, og nettleserkontrollene i Edge hadde ingen feil.

| Nr. | Funn | Vurdering | Vei | Begrunnelse |
|---|---|---|---|---|
| G1 | Dobbelttrykk på første «Analyser kravene» tømmer stillingsfeltene | medium | patch | Gjenskapt: 303 og så 422 med tom tittel. Rettet med test. |
| G2 | Enter på et valgkort i steg 2 sender GET-ruten en POST | maybe-false | defer (ville vært medium) | Egen prøve i Edge, med og uten JavaScript: ingenting sendes. Firefox og WebKit er ikke installert. Avgjøres ved prøve i Firefox. |
| G3 | GET /steg-1 gir engelsk 405-JSON | low | forkastet | Gjenskapt, men krever at brukeren åpner adressen til en feilvisning på nytt. Rettingen krever en ny rute. |
| G4 | For lang innlimt tekst gir melding om for stor fil | low | forkastet | Krever over 2,5 millioner tegn. Matrisen foreskriver meldingen, og en annen krever ny tekst. |
| G5 | Et tregt uttrekk kan overskrive nyere arbeid | medium | defer | Stemmer ut fra koden. Vern mot sene svar er story 1.9 (PR #64), som intensjonen holder utenfor. |
| G6 | Ord som «hjemmekontor» godtas som arbeidsgiver | medium | bad_spec, rettet målrettet | Gjenskapt. Samme årsak som B5. Helle valgte å stramme inn regelen. |
| G7 | Et stedsnavn som går igjen, godtas som arbeidsgiver | medium | bad_spec, rettet målrettet | Gjenskapt med «Oslo». Samme gruppe som G6. |
| G8 | PDF etter en BOM leses som tekst | low | patch | Gjenskapt: PDF-kildekoden havnet som tekst. Direkte retting med test. |
| G9 | Stor utpakket PDF-tekst har ingen samlet grense | low | forkastet | pypdf begrenser hver strøm, og tidsbudsjettet sjekkes mellom sidene. Ikke påvist, og rettingen er et nytt vern. |
| G10 | En test kaller create_app() og leser lokal .env | low | defer | git blame: testen kommer fra PR #59, ikke fra denne storyen. |
| G11 | GET /gap-analyse registrerer ikke aktivitet | low | defer | Matrisen sier at GET ikke teller. Avviket fra AD-2 var ikke ført som utsatt. Samme gruppe som B11. |
| B1 | Steg 2 viser eksempelsitater som «Fra CV-en din» | medium | hull i intensjonen, avklart og rettet | Stemmer i malen. Helle valgte «Fra eksempel-CV-en». |
| B2 | Merknaden om egen tekst mangler utheving | low | patch | EXPERIENCE.md har uthevet første setning. |
| B3 | README sier at mellomrom og linjeskift ikke betyr noe | medium | patch | Gjenskapt: doble mellomrom i CV-en gir eksempelet for alle fire testpar. |
| B4 | README lover vilkår som mock aldri gir | low | patch | mock.py returnerer alltid en tom liste. |
| B5 | Appen gjetter arbeidsgiver, i strid med FR-9 | medium | bad_spec, rettet målrettet | Gjenskapt med «Oslo», «2027», «hjemmekontor» og «ungdomsskole». Årsaken var en regel i designnotatene. |
| B6 | En valgt, ikke innlest fil forkastes stille | medium | hull i intensjonen, avklart og rettet | Stemmer i skriptet og ruten. Helle valgte å stoppe med melding. |
| B7 | Lang innlimt tekst gir filfeil | low | forkastet | Samme påstand og begrunnelse som G4. |
| B8 | En treg opplasting kan overskrive nyere arbeid | medium | defer | Samme gruppe som G5. |
| B9 | PDF-avvisninger sier ikke hva som er galt | low | forkastet | Matrisen foreskriver «Uleselig fil», også over parsergrensene. Meldingene oppgir PRD-ens grenser. |
| B10 | Endret annonse sletter rettede stillingsfelt | low | forkastet | Matrisen og story 2.4 krever ny lesing. Delen vises igjen med forklaring før analyse. |
| B11 | Avvik fra AD-2 og NFR-1 er ikke ført, og aktivitet registreres før handlingen kontrolleres | low | defer | Avvikene sto bare i implementeringsnotatene. Den siste delen er falsk: spesifikasjonen sier at hver CSRF-gyldig POST teller. |
| B12 | «Prøv igjen» og «Analyserer …» mangler og er ikke ført | low | defer | Hører til story 1.9 (PR #64). |
| B13 | Steg 2 varsler ikke at svar går tapt | medium | defer | Lagring er holdt utenfor intensjonen (story 1.8 og 2.8). Et varsel krever ny tekst. |
| B14 | Statusmeldinger etter omdirigering leses kanskje ikke opp | maybe-false | defer (ville vært medium) | Avgjøres ved prøve med skjermleser. |
| B15 | Nettleseroppførselen har ingen test som kan kjøres igjen | medium | defer | Skriptene ligger utenfor repoet. Et testoppsett krever en ny avhengighet som gruppa må velge. Samme gruppe som V1 og V2. |
| B16 | En ny test avhenger av lokal .env | low | defer | Samme gruppe som G10. |
| B17 | Duplisert melding, duplisert no-store og misvisende alias | low | patch (alias forkastet) | De to dupliseringene er fjernet. Å bytte aliaset krever endring i gap_analyse.py bare for et navns skyld. |
| B18 | Brukstilfellene er bundet til mock-adapteren | low | forkastet | En annen adapter gir scenario None, så grenen er da uten virkning. Demosvarene vises bare i mock. |
| V1 | Ingen test dekker at handlingslinjen ikke skjuler felt | medium | defer | Forhåndsverifisert av laget. Krever nettlesertest. |
| V2 | Nettleserskriptet i steg 1 kan fjernes uten at testene feiler | medium | defer | Forhåndsverifisert. Samme gruppe som V1. |
| V3 | Ingen test av malen for for stor fil | low | patch | Forhåndsverifisert. Test lagt til. |
| V4 | Huskelisten testes ikke med for lang tekst | low | patch | Forhåndsverifisert. Test lagt til. |
| V5 | Utløp under for stor opplasting testes ikke | medium | patch | Forhåndsverifisert. Test lagt til. |
| V6 | Ingen test av at steg 1 setter CSRF-informasjonskapselen | medium | patch | Forhåndsverifisert. Test lagt til. |
| V7 | no-store settes to steder | low | patch | Samme gruppe som B17. |

## Design Notes

- **Ett skjema** (`multipart/form-data`) med knappenavnet `handling`, så all tekst følger med ved hver handling. Enter i tittel- og arbeidsgiverfeltet skal utløse analyseknappen, ikke filknappen. Vellykkede handlinger gir 303 (oppdatering sender ikke på nytt); valideringsfeil gir 422 og lagrer teksten.
- **Aktivitet:** hver CSRF-gyldig POST fra en aktiv økt teller, også med feltfeil. GET teller aldri. En GET-lenke i stegindikatoren kan ikke skilles fra oppdatering og teller derfor ikke.
- **Veksleren** gjelder bare CV (FR-7) og vises bare med JavaScript; uten vises tekstfelt og filvelger samtidig. Lest fil erstatter CV-teksten.
- **Stillingsfelt:** merkede linjer (`Stillingstittel:`, `Arbeidsgiver:`), ellers første linje delt ved siste « – ». Siste ledd godtas bare når det har stor forbokstav og inneholder et virksomhetsord (AS, ASA, SA, kommune, kontor, barnehage, skole, hotell). Tittel med « / » er tvetydig. Ellers tomt.
- **Valgt, ikke innlest fil:** «Analyser kravene» stopper med «Du har valgt en fil, men ikke lest den inn. Trykk «Les inn filen» først.» i CV-kortet, med og uten JavaScript. Å bytte til «Lim inn tekst» fjerner filvalget.
- **Eksempel i steg 2:** er analysen det faste eksempelet, merkes sitatene «Fra eksempel-CV-en».
- **PDF-grenser:** høyst 20 sider, tidsbudsjett sjekket mellom sidene, og pypdfs egne dekomprimeringsgrenser. Én tung side kan ikke avbrytes; det dokumenteres.
- **For store filer:** nettleseren sjekker størrelsen først, så meldingen får filnavnet og fokus. Serveren har samme grense, og mottaksgrensen er omtrent 2,5 MB.
- **Merketekst:** story 2.1 og 2.5 er uenige; EXPERIENCE.md går foran.
- **Felles avhengighet** for innlogging og CSRF er ikke valgt av gruppa, så rutene kaller begge sjekkene.
- **Grenen** bygger på #62, der funn 1–4 ikke er rettet. PR-en for #31 merges etter #62.

## Verification

**Commands:**
- `uv run pytest` -- expected: alle består, ingen hoppet over på grunn av pypdf
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: ingen funn

**Manual checks:**
- Nettleser ved 1024 og 1440 px: tastatur, fokus ved feil og stillingsdel, veksler, huskeliste, opplasting med og uten JavaScript.
