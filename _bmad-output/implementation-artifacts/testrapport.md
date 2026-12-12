# Testrapport – Supersøker

Rapporten samler testkjøringer, runder mot ekte modell, manuelle kontroller, installasjonstest og kostnader (se «Testrapporten» i [epics.md](../planning-artifacts/epics.md)). Den inneholder bare fiktive data. Teststrategien står i [teststrategi.md](../planning-artifacts/architecture/supersoker-v1/teststrategi.md).

## Testkjøringer

Automatiske tester i mock, kjørt med `uv run pytest` slik README beskriver. De krever verken nøkkel, nettverk eller nettleser. Nettlesertestene (story 5.2) har egen kommando og krever Chromium fra Playwright.

| Dato | Commit | Ansvarlig | Miljø | Kommando | Resultat |
|---|---|---|---|---|---|
| 2026-12-02 | `66adaea` (gren `gh-37-kjerneflyt-tester`) | Elisabeth | Windows 11, Python 3.12.11, uv 0.8.23 | `uv run pytest` | 679 bestått, 0 feilet (ca. 2 min 15 s) |
| 2026-12-02 | `66adaea` | Elisabeth | Som over | `uv run pytest tests/test_kjerneflyt.py` | 24 av 24 bestått (story 5.1) |
| 2026-12-02 | `61a0370` (gren `miranda-33-verifisering`) | Miranda | Python 3.12.14, uv-låst miljø, pypdf 7.2.0 | `uv run pytest tests/test_steg_3.py -k "test_t8 or test_t9"` | 26 T-8/T-9-tester bestått; gjennomført før senere integrasjon i `main` |
| 2026-12-02 | `61a0370` (samme gren) | Miranda | Som over | `uv run pytest` | 681 bestått, 0 feilet; Ruff lint og format besto på grenen |
| 2026-12-03 | `bc75ecb` (gren `gh-37-nettlesertest`) | Elisabeth | Windows 11, Python 3.12.11, Playwright 1.65.3, headless Chromium | `uv run --group nettleser pytest tests_nettleser` | 4 av 4 bestått, tre kjøringer på rad (ca. 6 s hver) (story 5.2) |
| 2026-12-03 | Som over | Elisabeth | Som over | `uv run pytest` | 707 bestått, 0 feilet (ca. 2 min, ingen Playwright-import). Tallet er før HTTP-testen for øktfristen ble lagt til, se story 5.2 |
| 2026-12-03 | `bc75ecb` | Elisabeth | Som over | `uv run pytest` og `uv run --group nettleser pytest tests_nettleser` | 708 bestått, 0 feilet, etter rettingene fra KI-gjennomgangen. Nettlesertestene: 4 av 4 bestått, tre kjøringer på rad |

Antallet gikk fra 679 til 707 fordi andre PR-er, blant dem #75, ble merget mellom de to kjøringene.

### Story 5.1: kjerneflyten i mock

`tests/test_kjerneflyt.py` går gjennom UJ-1 via HTTP for hvert testpar (4) × hver måte å legge inn CV-en på (innlimt, TXT, tekstbasert PDF) × begge teksttypene (2) = 24 kombinasjoner. Hver kombinasjon:

1. Starter uten innlogging og blir sendt til innloggingen, og logger inn med testbrukeren.
2. Legger inn CV-en og kontrollerer at teksten i skjemaet har de samme ordene som `cv.txt`. Limer inn annonsen.
3. Trykker «Analyser kravene» to ganger og kontrollerer at stillingstittel og arbeidsgiver er funnet i annonsen.
4. Kontrollerer at steg 2 viser testparets krav etter fasiten, og besvarer det manglende kravet med et svar mock forstår.
5. Lager teksten og kontrollerer innledningen, signatur eller punktliste, CV-sitatene og svaret i «Teksten bygger på».
6. Teller modellkall: første trykk i steg 1 er bare en kontroll, navigasjon og sideoppdatering starter ingen kall, og uendret inndata gir ingen ny analyse eller tekst. Med tekst er grunnlaget låst (FR-21), og en ny analyse avvises med 409 uten kall.

Kopiering og fokus i nettleseren dekkes av story 5.2.

**Funn under arbeidet:** Det første utkastet til testen (KI-generert) forventet at en ny analyse med uendret inndata etter at teksten var laget, skulle gå rett til steg 2. Appen svarte 409. Det var testen som tok feil: FR-21 låser grunnlaget så snart det finnes svar eller tekst. Kontrollen av uendret analyse ble flyttet til steg 2 før svarene, og låsen ble lagt til som egen kontroll.

### Story 5.2: kjerneflyten i nettleseren

`tests_nettleser/test_kjerneflyt_nettleser.py` kjører appen i mock i samme prosess (loopback, ledig port, midlertidig database, styrt klokke) og styrer headless Chromium med Playwright. Modellkallene telles på serveren med `tests/tellemodell.py`, som også brukes av story 5.1. Alle forespørsler utenfor testserveren stoppes, og testen feiler hvis det kom noen.

| Test | Hva den kontrollerer |
|---|---|
| `test_hele_flyten_fra_innlogging_til_tekst` | Innlogging, testpar 1 limt inn, «Analyser kravene» to ganger, svar på førerkortkravet, «Lag tekst». Teksten i steg 3 har innledningen og svaret, «Teksten bygger på» viser svaret. Ett analysekall og ett tekstkall. |
| `test_fokus_pa_overskriften_ved_stegbytte` | Fokus står på `h1` etter analysen, etter «Lag tekst» og etter klikk på «Gap-analyse» og «CV og annonse» i stegindikatoren. |
| `test_fokus_pa_forste_ugyldige_felt_i_steg_1` | Tom CV og annonse gir fokus og `aria-invalid="true"` på CV-feltet. Gyldig CV og tom annonse gir fokus på annonsefeltet. Ingen modellkall. |
| `test_ukvittert_svar_overlever_sideoppdatering` (T-10) | Lagringen holdes igjen på serveren til omlastingen av steg 2 har startet, og testen kontrollerer at nøyaktig én lagring måtte vente. Etter omlasting vises svaret med «Lagret i økten» og uten lagringsfeil, og lagringen er registrert som aktivitet. En ny omlasting endrer ikke `sist_aktiv` for økten. Ingen modellkall. |
| `tests/test_steg_2_lagring.py::test_reload_som_venter_til_fristen_forlenger_ikke_okten` (T-10, HTTP) | En omlasting med cookien `steg2_venter` for en lagring som aldri kommer, venter til fristen (satt til 0 i testen), viser lagringsfeilen og endrer ikke `sist_aktiv`. Feiler hvis `GET /gap-analyse` registrerer aktivitet (kontrollert med en midlertidig mutasjon). |

**Mutasjoner.** Hver test ble kjørt mot en midlertidig endret app for å vise at den faktisk fanger feilen. Endringene ble tilbakestilt etterpå.

| Mutasjon | Test som feilet |
|---|---|
| `autofocus` fjernet fra overskriften i `makroer/sideoverskrift.html` | `test_fokus_pa_overskriften_ved_stegbytte` (`h1` ikke fokusert) |
| Linjen som setter cookien `steg2_venter` i `planlegg()` fjernet (lå i `steg_2-lagring.js` før #77, nå i den felles `lagring.js`) | `test_ukvittert_svar_overlever_sideoppdatering` (svarfeltet tomt etter omlasting) |
| Fokus på første ugyldige felt fjernet i `routes/steg_1.py` | `test_fokus_pa_forste_ugyldige_felt_i_steg_1` (`#cv` ikke fokusert) |
| Mock lar være å ta med svaret i teksten (`models/mock.py`) | `test_hele_flyten_fra_innlogging_til_tekst` |

**Funn under arbeidet:** Den første KI-genererte T-10-testen holdt ikke lagringen igjen. Siden serveren kjører i samme prosess, rakk lagringen som regel å bli kvittert før omlastingen, så testen ville bestått også uten cookie-markeringen i `steg_2-lagring.js`. Alle tre gjennomgangslagene fant dette. Testen holder nå `POST /gap-analyse/svar` på serveren til omlastingen har startet, og kontrollerer at lagringen måtte vente på omlastingen. En lagring telles bare når den faktisk venter. Mutasjonen over viser at den nå feiler uten markeringen. Gjennomgangen fant også at `Tellemodell` var duplisert og at oppsettet kunne henge uten melding. Begge er rettet.

**Oppfølging 3.12 (etter #77):** tre tester til i `tests_nettleser/`, til sammen 9 (medregnet de to dialogtestene fra story 3.4, #34). `uv run --group nettleser pytest tests_nettleser`: 9 av 9 bestått. Hver mutasjon slo ut nøyaktig én test, den som står i tabellen.

| Test | Kontrollerer | Mutasjon som får bare denne testen til å feile |
|---|---|---|
| `test_kopier_tekst_kopierer_bare_brevet_og_hakker_av` | «Kopier tekst» gir «Kopiert. …» og hakker av «Kopier teksten». Utklippstavlen har bare brevet, ikke veiledningen som står på siden. En endring etter kopiering åpner punktet igjen og fjerner meldingen | `hakAv(false)` ved endring fjernet i `steg_3.js` |
| `test_sperret_utklippstavle_markerer_teksten_og_ber_om_ctrl_c` | Nektet utklippstavle: hele teksten er markert, feltet har fokus, meldingen ber om Ctrl+C, og punktet står som «Gjenstår». Ctrl+C hakker det så av | Avhakingen ved `copy` fjernet i `steg_3.js` |
| `test_ukvittert_redigering_i_steg_3_overlever_sideoppdatering` | `POST /tekst/lagre` holdes til omlastingen har startet. Redigeringen står etter omlasting med «Lagret i økten», uten modellkall, og en ny omlasting forlenger ikke økten | Feil cookienavn i stedet for `steg3_venter` i `steg_3.js` |

**Funn i KI-gjennomgangen av oppfølgingen (Blind Hunter, 11 funn):** Den første mutasjonen for T-10 i steg 3 var feil beskrevet. Den fjernet linjen i den felles `lagring.js` og slo derfor ut testene i både steg 2 og steg 3, ikke bare steg 3. Den er byttet mot en mutasjon som bare treffer steg 3. Testen for sperret kopiering stoppet før Ctrl+C, og en endring etter kopiering var ikke testet. Begge er lagt til. Resten var dokumentasjon og kommentarer. Alle funn står i triageloggen i `spec-5-2b-nettlesertest-steg-3.md`.

### T-8/T-9 – gap-analyse og ansettelsesvilkår i mock

PR #84 kobler de to T-8-scenarioene og T-9 med seks annonsevarianter til lokal mock, uten å endre fasitene for de fire opprinnelige testparene. Testene kontrollerer separat visning av ansettelsesvilkår, riktig opptelling og svarfelt, null krav for T-9, rettede stillingsfelt og begge tekstvalg. Den rapporterte Edge 158-kontrollen ved 1024 og 1440 px omfattet fokus, feil/retry, lagring og øktutløp; se [sesjonsloggen](../../.logs/miranda-larsen/993-2026-11-26-08-01-20-gap-analyse.md). Dette er ikke en erstatning for full nettleserkopiering i story 5.2 eller skjermlesertest i story 5.3. Tallene gjelder den oppgitte PR-commiten og er ikke en ny testkjøring på dagens `main`.

## Runder mot ekte modell

**Status 9.12.2026: Ikke gjennomført ennå** (story 4.5, #38). Ingen vellykkede eller feilede, betalte modellforsøk er registrert. Den aktuelle testplanen og 36 radene for én serie ligger i [Terra-testjournalen](testjournal-ekte-terra-2026-12-09.md). **Alle rader er «Ikke kjørt»**.

Journalen følger PRD §8 med fire fiktive testpar × tre runder × én analyse og begge tekstvalg, vurdering mot fasit, manuell brevsjekkliste, prompt-/app-/testparversjon, stopp ved ukjent kostnad og separat før-/etter-avstemming av faktisk leverandørforbruk. Den skiller mellom estimerte tokenkostnader, konservative reserverte øre og dokumenterte kontantutlegg. Det er **ikke** gitt klarsignal til første ekte kall; en gjennomgått live-kjørevei, eksplisitt gruppeautorisasjon og oppdatert Teams-/leverandøravstemming gjenstår.

## Manuelle kontroller

Story 5.3 (#37) kontrollerer NFR-1–3, UX-DR18, UX-DR20 og UX-DR21 (T-7). Elisabeth overtok storyen fra Helle 3.12 etter avtale med henne.

### Automatisk forhåndssjekk

2026-12-03, `main` på `4094246`, Windows 11, Playwright 1.65.3 med headless Chromium, mock-modus. Engangsskriptet er ikke en del av repoet. Det starter appen med en midlertidig database og gjør kravtitlene, et CV-sitat, stillingstittelen, arbeidsgiveren og et filnavn ekstra lange. Deretter måler det innlogging, steg 1 (tom, med feil, med filfeil og med stillingsfelt), steg 2 (også med svar over grensen) og steg 3 ved 900, 1024 og 1440 px, både øverst og nederst på siden.

| Kontroll | Resultat |
|---|---|
| Sidelengs rulling | Ingen ved 1024 og 1440 px. Ved 900 px ruller alle sider 124 px sidelengs, slik UX-DR21 sier. |
| Overlapp | Ingen nederst på siden. Øverst ligger innhold bak den faste handlingslinjen, som er `position: sticky`. Det er ventet: innholdet kan rulles fram, og `scroll-padding-bottom` gjør at et felt med fokus ikke havner bak linjen. |
| Avklipt innhold | Bare lange verdier i ett-linjes felt (stillingstittel og arbeidsgiver), som ruller i feltet slik tekstfelt gjør. Lange kravtitler, sitater og filnavn brytes og vises helt. |
| Kontrast (WCAG 2.1 AA) | Ingen tekst under 4,5:1, eller under 3:1 for stor tekst, i noen av tilstandene. |
| Etiketter og ARIA | Alle felt har etikett. Ingen `aria-describedby` peker på ID-er som mangler. Ugyldige felt har `aria-invalid` og peker på feilmeldingen. Feil står i `role="alert"` og status i `role="status"`. `lang="nb"`. |
| Synlig fokus | Hver tabulatorstopp på innlogging, steg 1, 2 og 3 har synlig fokusmarkering. |
| Fokus ved feil og stegbytte | Fokus står på feilmeldingen ved feil innlogging og filfeil, på første ugyldige felt ved tomme felt, og på `h1` i steg 2 og 3. |
| Meldinger mot meldingstabellen | Alle meldinger i tabellen i EXPERIENCE.md finnes ordrett i koden. Mange er satt sammen av tittel og tekst eller av to strenger. Unntaket var budsjettmeldingene fra #78 (F-1, rettet i #118). Kontrollert på nytt 2026-12-04 etter #78, #82 og #84. Leverandørvarselet stemmer ordrett. |

Forhåndssjekken kan ikke vise hva en skjermleser faktisk leser opp, om rekkefølgen er logisk, eller om meldingene er forståelige. Det kontrolleres manuelt nedenfor.

### Manuell sjekkliste

Fylles ut under kontrollen. Kolonnen «Resultat» er OK, Funn (med nummer under «Funn og rettinger») eller Ikke relevant.

**Miljø:** 2026-12-06, Elisabeth, `main` på `6b8d0b3`, Windows 11 Home, Microsoft Edge 157.0.4341.60, Skjermleser (Narrator) i Windows 11, skjerm 1536 × 864, mock-modus. M-1–M-4 ble først gjort 04.12 i nettleserpanelet i Claude-appen, og så på nytt i Edge. M-16–M-19 er kontrollert med et engangsskript i Playwright og Chromium, med lagringen holdt igjen slik som i nettlesertestene.

| Nr | Kontroll | Forventet | Resultat |
|---|---|---|---|
| M-1 | Hele flyten bare med tastatur: innlogging, «Last inn eksempel», «Analyser kravene» to ganger, svar i steg 2, tekstvalg, «Lag tekst», redigering og «Kopier tekst» | Alt kan nås og brukes, og fokus er alltid synlig | OK |
| M-2 | «Hopp til innhold» med Tab rett etter at siden er lastet | Lenken vises og flytter fokus til innholdet | OK |
| M-3 | Stegindikatoren og «← Endre …»-lenkene med tastatur | Lenkene virker, og fokus står på `h1` etter stegbytte | OK |
| M-4 | Dialogene «Erstatt teksten» og «Endre CV eller annonse» | Fokus går inn i dialogen, Tab blir i dialogen, Escape lukker, og fokus går tilbake til knappen | OK for begge dialogene. Med Tab kan fokus gå til nettleserens adressefelt, men aldri til siden bak dialogen. I nettleserpanelet i Claude-appen gikk ikke fokus tilbake etter Escape, fordi panelet selv bruker Escape |
| M-5 | Valgkortene for teksttype med piltaster og mellomrom | Valget kan endres, og valgt kort er synlig uten farge («Valgt») | OK |
| M-6 | Skjermleser: feil innlogging og tomme felt i steg 1 | Feilen leses opp, og feltet med fokus leser etikett, hjelpetekst og feil | Funn F-2: verken feil innlogging eller tomme felt i steg 1 leses opp. Skjermleser leser siden fra toppen. Rettet i #134, og kontrollert på nytt 09.12: «Feil» leses opp i begge tilfellene |
| M-7 | Skjermleser: «Analyserer …» og «Lager tekst …» | Statusen leses opp én gang | Kan ikke vurderes manuelt i mock, fordi svaret kommer for fort til å høre statusen |
| M-8 | Skjermleser: tegntelleren i steg 2 | Leses bare opp ved 90 % (900 tegn) og over grensen | OK. Leses opp ved 950 tegn og over grensen, ikke for hvert tegn |
| M-9 | Skjermleser: lagringsstatus i steg 2 og 3 | Leses bare opp ved feil, ikke ved hver vellykkede lagring | OK. Vellykket lagring er stille. Med appen stoppet leses «Endringen er ikke lagret …» opp |
| M-10 | Skjermleser: «Kopier tekst» i steg 3 | «Kopiert …» leses opp. «Kopiering sperret» er vanskelig å fremkalle manuelt, og testes i nettlesertesten fra #100 | OK |
| M-11 | Skjermleser: symboler (✓, ?, !) ved siden av ord | Symbolet leses ikke, bare ordet | OK med Skjermleser. Statussymbolene er `aria-hidden`. Pilene i fire knappenavn er det ikke (F-3, rettet i #134) |
| M-12 | 1024 og 1440 px med lange kravtitler og sitater | Ingenting overlapper eller forsvinner (forhåndssjekken over) | OK i enhetsmodus i Edge |
| M-13 | Under 1024 px (for eksempel 900 px) | Siden kan rulles sidelengs, og knappene kan nås | OK med halv skjerm (ca. 768 px) og Shift + musehjul. I enhetsmodus virket ikke sidelengs rulling med musehjul (emulert berøring). Med skript ved 900 px ruller siden 124 px, og knappene får plass |
| M-14 | Status uten farge: krav som mangler eller er dokumentert, lagringsstatus, feil | Hver status har tekst eller symbol i tillegg til farge | OK |
| M-15 | Meldinger og tomtilstander: «Ingen krav», «Alt dokumentert», «Bare vilkår» og «Uendret ny analyse» | Bokmål, ordrett som i meldingstabellen, og sier hva brukeren kan gjøre | Tekstene står ordrett som i tabellen (hentet med skript, vurdert av Elisabeth). Funn F-4: «Bare vilkår» og «Alt dokumentert» sier ikke hva brukeren kan gjøre videre. Rettet i #135 |
| M-16 | Steg 2: ekstern lenke (fra #75). Legg den inn i utviklerverktøyene (F12), for eksempel `<a href="https://example.com/">` | Lenken venter ikke på lagring og telles ikke som stegbytte | OK, kontrollert med skript i Chromium: lenken er lagt inn med JavaScript mens lagringen holdes igjen, og den venter ikke |
| M-17 | Steg 2: `<a>` uten `href` (fra #75), lagt inn på samme måte | Ingen feil i konsollen (F12) når den klikkes | OK, kontrollert med skript: ingen JavaScript-feil |
| M-18 | Steg 2: stegindikatoren mens en lagring pågår (fra #75) | Stegbyttet venter til lagringen er ferdig, og svaret er med i steg 3 | OK, kontrollert med skript: stegbyttet venter til lagringen er sluppet, og svaret er beholdt |
| M-19 | Steg 3: «← Endre svar eller tekstvalg» mens en redigering lagres | Stegbyttet venter, og redigeringen er beholdt når du kommer tilbake | OK, kontrollert med skript: stegbyttet venter på `/tekst/lagre`, og redigeringen er beholdt |

### Funn og rettinger

| Nr | Funn | Kilde | Status |
|---|---|---|---|
| F-1 | Budsjettmeldingene i API-modus avviker fra meldingstabellen (UX-DR18). Tabellen har «Kostnadsgrensen er nådd. Den som kjører appen, må åpne for nye kall. Inndataene dine er beholdt.». Koden (`app/application.py`, fra #78) viser i stedet «Det gjenstår ikke nok av budsjettet til dette kallet. Inndataene dine er beholdt.» og «API-modus er ikke åpnet for betalte kall ennå. Inndataene dine er beholdt.». Den siste står ikke i tabellen. Bare komponentsiden i `tests/maler/` bruker tabellteksten. Meldingene vises bare i API-modus. | Forhåndssjekken, sammenligning av tabell og kode | Rettet i #118 (`df6957c`, 09.12): tabellen har nå de tre meldingene fra koden, og hver melding sier hva brukeren kan gjøre («Be den som kjører appen om å …, eller starte i mock-modus»). Story 4.4 og komponentsiden viser til de nye tekstene, og en test krever handlingsråd i alle tre |
| F-2 | Feil som vises etter at skjemaet er sendt, leses ikke opp av skjermleseren (M-6). Siden lastes på nytt, og `role="alert"` leses bare opp når meldingen settes inn i en side som allerede er lastet. Skjermleser leser tittelen og toppen av siden i stedet for feilen som har fokus. Gjelder innlogging og steg 1, og sannsynligvis alle skjemaer som viser feil etter innsending. Bryter NFR-1 og UX-DR20. | M-6, Edge og Skjermleser | Rettet i #134 (`cf932c1`, 09.12): sidetittelen starter med «Feil: » på innlogging, opprett konto, CSRF-siden og steg 1–3. Testene kontrollerer tittelen. Kontrollert på nytt av Elisabeth 09.12 i Edge med Skjermleser, på `7512489` med #134: «Feil» leses opp både ved feil innlogging og ved tomme felt i steg 1 |
| F-3 | Pilene i «Analyser kravene →», «← Endre CV eller annonse», «Lag tekst →» og «← Endre svar eller tekstvalg» er ikke skjult for skjermleser (UX-DR20). Skjermleser leste dem ikke opp, men andre skjermlesere kan si «høyrepil». | M-11, skript og Skjermleser | Rettet i #134 (`cf932c1`, 09.12): pilene ligger i `<span aria-hidden="true">`, og en nettlesertest kontrollerer knappenavnet |
| F-4 | Tomtilstandene «Bare vilkår» («Vi fant ingen tydelige kompetansekrav i annonsen.») og «Alt dokumentert» sier ikke hva brukeren kan gjøre videre (NFR-3). Tekstene står ordrett i PRD-en. | M-15, vurdert av Elisabeth | Rettet i #135 (`e98fc90`, 06.12) med vedtak 18 i PRD-en: begge tekstene sier nå hva brukeren kan gjøre, og en test sammenligner dem med meldingstabellen |

## Installasjonstest

Runde 1 ble gjennomført 08.12.2026 og stoppet på avvik A1. Runde 2 ble gjennomført 09.12.2026 på commit `bebdbb9`, etter rettingen av README (#149, PR #154), og besto med ett nytt, mindre avvik (A2) og to merknader (M1, M2) (story 5.5, #40). A2, M1 og M2 ble rettet i README i PR #159 og kontrollert av Helle 10.12.2026. Planen under gjelder T-7 og NFR-7. Helle skulle teste 8.12 på en annen PC, med versjonen som lå på `main` 7.12 ([arbeidsfordelingen](arbeidsfordeling-2026-12-03.md)). Avviket fra planen er ført som vedtak 21 i [PRD §9](../planning-artifacts/prds/prd-supersoker-2026-11-03/prd.md#9-vedtak). Hver runde har egne tabeller under.

### Testplan

Planen har ingen installasjonskommandoer. Alt som gjøres på test-PC-en, skal komme fra README, ellers tester vi planen og ikke README.

**Regler**

- Bare README. Ingen hjelp fra gruppa, ingen KI-assistent og ikke egen kunnskap om prosjektet.
- Står ikke noe i README, gjetter vi ikke. Det regnes som avvik, og vi noterer hva som måtte til for å komme videre.
- Testansvarlig kjenner appen fra før. Hun har ikke skrevet installasjonsdelen av README (Forutsetninger, Installasjon og oppstart, Konfigurasjon), men har endret beskrivelsen av stegene og nettlesertestene (#97, #102) og reviewet #103. Det skal stå i resultatet.
- Noter klokkeslett før hvert steg, og la terminalvinduet stå åpent til testen er ferdig. Da kan tidene kontrolleres med `Get-History` i PowerShell. Kom til etter runde 1, der tidene ikke ble notert.

**Før start**

- [x] PR #103 (README del 2, #39) er merget til `main`
- [ ] Resten av 7.12-versjonen er merget til `main`
- [x] Commit-hashen er notert, og commit byttes ikke underveis. Gjelder runde 2: `bebdbb9`. Runde 1: ikke notert.
- [x] Test-PC-en har ikke prosjektet, uv, `.env` eller API-nøkkel fra før. Runde 1: ny Windows-bruker på Helles PC, uten prosjektmappe og `.env`. Programmer som er installert for hele PC-en, var tilgjengelige (se Resultat runde 1). Runde 2: igjen en ny Windows-bruker, og uv ble installert i den brukeren under testen.
- [x] Det som alt er installert (Git, uv, Node, Python), er notert. Runde 2: Git og Node var installert for hele PC-en, uv ble installert under testen, og Python ble ikke notert.

### Runde 1 (08.12.2026)

**1. Installasjon og oppstart.** README følges ovenfra. Én rad per steg, fylt inn underveis. «Kommando» er det som faktisk ble kjørt.

| Steg i README | Start | Slutt | Kommando | Virket? | Avvik |
|---|---|---|---|---|---|
| Introen: går det fram hva appen gjør? | – | – | – | Ikke registrert | – |
| Forutsetninger: Git | – | – | – | Ikke registrert | – |
| Forutsetninger: installer uv, åpne ny terminal | – | – | – | Ikke registrert | – |
| Forutsetninger: Node.js (valgfritt) | – | – | – | Ikke registrert | – |
| Klon repoet | Ikke notert | Ikke notert | `git clone` (full kommando ikke notert) | Ja | – |
| `uv sync` | Ikke notert | Ikke notert | `uv sync` | Ja | – |
| Start appen | Ikke notert | Ikke notert | Ikke notert | Ja | – |
| Åpne adressen: mock-stripen vises | Ikke notert | Ikke notert | – | Ja | – |
| Stopp appen med Ctrl+C | – | – | – | Ikke registrert | – |
| Konfigurasjon: går det fram før oppstart at mock-modus ikke trenger `.env`? | – | – | – | Ikke registrert | – |

**2. Kjerneflyten med testbrukeren og testpar 1** (akseptansekriteriet i story 5.5)

- [x] Logg inn med testbrukeren fra README
- [x] Steg 1: CV og annonse for testpar 1, «Analyser kravene», kontroller stilling og arbeidsgiver, send igjen
- [x] Steg 2: gap-analysen viser krav som mangler og krav med sitat fra CV-en
- [x] Steg 2: svar på kravet som mangler, velg teksttype, «Lag tekst»
- [x] Steg 3: teksten kan redigeres og lagres i økten, og «Kopier tekst» virker
- [x] Logg ut
- [x] Feil passord og én tom eller ugyldig verdi i steg 1 gir forståelige feilmeldinger
- [x] Sideoppdatering i steg 2 eller 3 beholder dataene

Feil i selve appen er ikke README-avvik, men føres som funn i en issue eller i `deferred-work.md`.

**3. Tester og kodestil**

| Fra README | Kjørt? | Resultat (bestått / hoppet over / feilet) | Tid | Avvik |
|---|---|---|---|---|
| `uv run pytest` | Nei | Ikke kjørt i runde 1 | – | – |
| Kodestil og formatering (Ruff) | Nei | Ikke kjørt i runde 1 | – | – |
| Kjerneflyttestene («Testdata i mock-modus») | Nei | Stoppet: fant ikke testdataene README viser til | Ikke notert | A1 |

**A1 – «Testdata i mock-modus» kan ikke følges.** Punkt 1 sier «Lim inn `cv.txt` fra scenariomappen», og punkt 2 sier «Lim inn `annonse.txt` fra samme mappe». Testansvarlig fant verken scenariomappen, `cv.txt` eller `annonse.txt`. Punkt 2 sier også at en for T-9 kan velge en annonse fra `varianter/`, men det går ikke fram hvor `varianter/` ligger. README sier ikke hva «scenariomappen» er, og gir ingen full sti til filene. Etter reglene gjettet hun ikke, og testen stoppet her.

Årsak, funnet etter testen: filene ligger i to ulike mapper. Testpar 1–4 ligger i `tests/fixtures/job-applications/<testpar>/`, mens T-8 og T-9 ligger i `tests/testgrunnlag/scenarioer/<scenario>/`. `varianter/` finnes bare i `tests/testgrunnlag/scenarioer/t9-uten-krav/`. README lenker bare til README-filene i de to mappene. Den nevner ikke `scenarioer/`, og den bruker ordet «scenariomappen» uten å forklare det. Retting: README bør gi full sti, f.eks. `tests/fixtures/job-applications/01-mangler-sertifikat/cv.txt`, og si hvor `varianter/` ligger. Issue #149.

- [ ] `uv run pytest` kjører uten feil, uten nøkkel og uten nettleser
- [ ] Hoppes tester over, står grunnen i README (for eksempel at Node mangler)

**4. Til slutt, valgfritt: nettlesertestene.** Tas først når kravene i story 5.5 over er sjekket, og bare hvis tid og nett tillater det. Første gang lastes rundt 200 MB ned. Resultatet registreres uansett, også «ikke kjørt» med grunn.

| Fra README | Kjørt? | Resultat eller grunn til «ikke kjørt» | Tid | Avvik |
|---|---|---|---|---|
| Installer Chromium | Nei | Ikke kjørt: valgfritt, og testen stoppet på A1 | – | – |
| Kjør nettlesertestene | Nei | Ikke kjørt: valgfritt, og testen stoppet på A1 | – | – |

#### Resultat runde 1

Feltene er de som story 5.5 og NFR-7 krever.

| Felt | Verdi |
|---|---|
| Dato | 08.12.2026 (runde 1) |
| Testansvarlig | Helle |
| Operativsystem | Windows 11 Home. Ikke en annen PC, men en ny Windows-bruker på PC-en Helle utvikler på. Prosjektmappa og `.env` fantes ikke for den brukeren. Programmer som er installert for hele PC-en, var tilgjengelige. |
| Terminal (PowerShell, Git Bash, Terminal på macOS) | PowerShell |
| Versjoner (Git, uv, Python, Node, nettleser) | Ikke notert i testbrukeren. Under Helles vanlige bruker på samme PC: Git 2.55.0, uv 0.12.9, Python 3.12.14, Node 26.7.0. uv og Python kan være andre i testbrukeren. Nettleser ikke notert. |
| Commit | Ikke notert. `main` ble klonet 08.12.2026. |
| Kommandoer | Se tabellene over |
| Tidsbruk (totalt, og til appen kjørte) | Ikke notert i runde 1 |
| Avvik | A1: «Testdata i mock-modus» kan ikke følges, fordi README ikke sier hvor scenariomappen, `cv.txt`, `annonse.txt` og `varianter/` ligger (se del 3, #149) |
| Resultat (også nettlesertestene) | Ikke bestått. Kjerneflyten med testbrukeren og testpar 1 virket, men «Testdata i mock-modus» kunne ikke følges (A1). `uv run pytest`, Ruff og nettlesertestene ble ikke kjørt. Kloning, `uv sync` og oppstart virket i en ny Windows-bruker. |

### Runde 2 (09.12.2026)

Samme plan og regler som runde 1, på commit `bebdbb9`. Det var `main` da testen ble tatt, og README-en der har med rettingen for A1 (PR #154) og forklaringen av testene som hoppes over på Windows (PR #155). Klokkeslettene er Helles egne notater. Kommandoene ble ikke skrevet ned hver for seg. Helle fulgte README, så kolonnen viser kommandoen derfra.

**1. Installasjon og oppstart**

| Steg i README | Start | Slutt | Kommando | Virket? | Avvik |
|---|---|---|---|---|---|
| Introen: går det fram hva appen gjør? | Ikke notert | Ikke notert | – | Ja | – |
| Forutsetninger: Git | Ikke notert | Ikke notert | – (installert for hele PC-en) | Ja | – |
| Forutsetninger: installer uv, åpne ny terminal | 12:54 | 12:54 | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | Ja | – |
| Forutsetninger: Node.js (valgfritt) | Ikke notert | Ikke notert | – (installert for hele PC-en) | Ja | – |
| Klon repoet | 12:54 | 12:54 | `git clone https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl.git` og `cd G66-larsen-nybo-orlien-pihl` | Ja | – |
| `uv sync` | 12:55 | 12:56 | `uv sync` | Ja | – |
| Start appen | 12:57 | 12:57 | `uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000` | Ja | – |
| Åpne adressen: mock-stripen vises | 12:57 | 12:57 | – | Ja | – |
| Stopp appen med Ctrl+C | 12:58 | 12:58 | `Ctrl+C` | Ja | – |
| Konfigurasjon: går det fram før oppstart at mock-modus ikke trenger `.env`? | – | – | – | Nei. Ikke registrert under testen; vurdert i ettertid mot README sammen med testansvarlig. Hun fant opplysningen i «Konfigurasjon» og ble ikke stoppet. | M2 |

**2. Kjerneflyten med testbrukeren og testpar 1**

- [x] Logg inn med testbrukeren fra README
- [x] Steg 1: CV og annonse for testpar 1, «Analyser kravene», kontroller stilling og arbeidsgiver, send igjen
- [x] Steg 2: gap-analysen viser krav som mangler og krav med sitat fra CV-en
- [x] Steg 2: svar på kravet som mangler, velg teksttype, «Lag tekst»
- [x] Steg 3: teksten kan redigeres og lagres i økten, og «Kopier tekst» virker
- [x] Logg ut
- [x] Feil passord og én tom eller ugyldig verdi i steg 1 gir forståelige feilmeldinger
- [x] Sideoppdatering i steg 2 eller 3 beholder dataene

Ingen feil i appen ble funnet.

**3. Tester og kodestil**

| Fra README | Kjørt? | Resultat (bestått / hoppet over / feilet) | Tid | Avvik |
|---|---|---|---|---|
| `uv run pytest` | Ja | 999 / 8 / 0. De 8 er testene i `tests/test_api.py` som README sier hoppes over på Windows. | 250,36 s, klokkeslett ikke notert | – |
| `uv run ruff check .` | Ja | «All checks passed» | 13:14 | – |
| `uv run ruff format --check .` | Ja | «63 files already formatted» | Ikke notert | – |
| `uv run pytest tests/test_kjerneflyt.py` («Testdata i mock-modus») | Ja | 24 / 0 / 0 | 13:14, 23,49 s | – |
| `uv run pytest tests/test_steg_3.py -k "test_t8 or test_t9"` («Testdata i mock-modus») | Ja | 26 / 0 / 0, 71 valgt bort av `-k` | 13:15, 18,35 s | – |
| Testdataene i «Testdata i mock-modus» kan følges | Ja, for TXT | TXT-filene til testparene ble funnet etter stiene i README. PDF-ene ble ikke funnet. | – | A2, M1 |

- [x] `uv run pytest` kjører uten feil, uten nøkkel og uten nettleser
- [x] Hoppes tester over, står grunnen i README (8 tester på Windows)

**A1 er lukket.** Stiene i README (PR #154, #149) førte fram til `cv.txt` og `annonse.txt` uten gjetting.

**A2 – PDF-ene til testparene ble ikke funnet.** README nevner `tests/testgrunnlag/pdf/` bare i en bisetning i punkt 1 under «Testdata i mock-modus», uten lenke og uten filnavn. Tabellen over testparene har bare TXT-filene. Filene finnes (`tests/testgrunnlag/pdf/01-mangler-sertifikat.pdf` til `04-alle-krav-dekket.pdf`). Testen stoppet ikke, siden innlimt tekst er nok for kjerneflyten. Retting: legg PDF-ene inn i tabellen med full sti og lenke.

**M1 – merknad, ikke avvik.** Punkt 2 sier «For andre testpar bruker du CV og annonse fra samme nummererte mappe; T-8/T-9 finnes på stiene over.» Punkt 2 handler om annonsen, men setningen nevner også CV-en. T-8/T-9-mappene er ikke nummererte, og «stiene over» sier ikke hvilke stier det gjelder. Det var uklart, men testansvarlig måtte ikke gjette. Foreslås rettet sammen med A2.

**M2 – merknad, ikke avvik.** «Installasjon og oppstart» sier ikke at mock-modus starter uten `.env` og API-nøkkel. Det står først i «Konfigurasjon», over 100 linjer etter oppstartskommandoene. En som leser ovenfra, kan lure på om en `.env` må lages før oppstart. Opplysningen finnes, og testansvarlig ble ikke stoppet. Forslag: én setning i «Installasjon og oppstart», for eksempel «Appen starter i mock-modus uten `.env` og uten API-nøkkel. Konfigurasjon er bare nødvendig for API-modus, se «Konfigurasjon».» Foreslås rettet sammen med A2 og M1.

**4. Nettlesertestene (valgfritt)**

| Fra README | Kjørt? | Resultat eller grunn til «ikke kjørt» | Tid | Avvik |
|---|---|---|---|---|
| `uv run --group nettleser playwright install chromium` | Ja | Lastet ned uten feil: Chrome for Testing 159.0.8154.6 (chromium v1255), Chrome Headless Shell v1255, FFmpeg v1013, Winldd v1007 | 13:19 | – |
| `uv run --group nettleser pytest tests_nettleser` | Ja | 9 bestått, 0 feilet | 13:19–13:20, 18,16 s | – |

#### Resultat runde 2

| Felt | Verdi |
|---|---|
| Dato | 09.12.2026 (runde 2) |
| Testansvarlig | Helle. Hun kjenner appen fra før og har vært med på README (se reglene over). |
| Operativsystem | Windows 11 Home. En ny Windows-bruker på PC-en Helle utvikler på, uten prosjektmappe og `.env`. Git og Node var installert for hele PC-en. uv installeres per bruker og ble installert i testbrukeren under testen. |
| Terminal (PowerShell, Git Bash, Terminal på macOS) | PowerShell |
| Versjoner (Git, uv, Python, Node, nettleser) | Git 2.55.0.windows.3, uv 0.13.13, Node.js v26.7.0, Chromium for nettlesertestene: Chrome for Testing 159.0.8154.6. Python og nettleseren brukt i kjerneflyten: ikke notert. |
| Commit | `bebdbb9` (merge av PR #144, 09.12.2026 12:17) |
| Kommandoer | Se tabellene over. I del 1 er det README-kommandoene, fordi kommandoene ikke ble skrevet ned hver for seg. Del 3 og 4 er notert av testansvarlig. |
| Tidsbruk (totalt, og til appen kjørte) | Til appen kjørte: ca. 3 min (12:54–12:57), med installasjon av uv. Totalt 12:54–13:20, ca. 26 min, med full testkjøring og de valgfrie nettlesertestene. |
| Avvik | A1 lukket. A2: README viser ikke tydelig hvor PDF-ene til testparene ligger. M1: uklar setning om T-8/T-9 i punkt 2 (merknad). M2: «Installasjon og oppstart» sier ikke at `.env` ikke trengs i mock-modus (merknad). |
| Begrensninger | Ikke en annen PC, men en ny Windows-bruker på samme PC, som i runde 1. Programmer installert for hele PC-en og nettverket var felles. Testansvarlig kjenner appen. Konfigurasjonsspørsmålet i del 1 ble vurdert i ettertid (M2). Python-versjonen og nettleseren i kjerneflyten ble ikke registrert, så disse NFR-7-feltene er bare delvis fylt ut. |
| Resultat (også nettlesertestene) | Bestått med ett mindre avvik (A2). Installasjon, oppstart og kjerneflyten med testbrukeren og testpar 1 virket ved å følge README. `uv run pytest` ga 999 bestått, 8 hoppet over og 0 feilet. Ruff besto. Nettlesertestene: 9 av 9 bestått. A2, M1 og M2 hindret ikke testen, siden kjerneflyten kan testes med innlimt tekst. A1 i runde 1 stoppet testen, og derfor ble den runden ikke bestått. |

### Etter testen

- [x] Tidsbruken er sammenlignet med sensors grense på 15–20 minutter. Runde 1: tidene ble ikke notert. Runde 2: appen kjørte etter ca. 3 min, med installasjon av uv. Grensen gjelder tiden til appen kjører. De valgfrie testene kommer i tillegg.
- [ ] README oppgir uv 0.8.23 og Node 22 som prøvd. Laveste versjoner som virket, er notert (fra reviewen av #103). Runde 2 viser bare at nyere versjoner også virker (uv 0.13.13, Node v26.7.0), ikke hvilke som er lavest. Merknad 10.12.2026: laveste versjoner av uv og Node er ikke prøvd. README sier «prøvd med», ikke «krever», og det stemmer med det som er testet (uv 0.8.23 og 0.13.13, Node 22 og v26.7.0).
- [x] Hvert avvik er rettet i README på egen branch med PR. A1: rettet i PR #154. A2, M1 og M2: rettet i PR #159 (#158).
- [x] De berørte stegene er gjentatt etter rettingen, og gjentaket er registrert under
- [x] Sjekklisten i #40 er krysset av, og #40 er lukket. Sjekklistene i #40 og #158 ble krysset av 10.12.2026, og begge ble lukket samme dag da PR #162 ble merget.

**Gjentak etter retting**

| Dato | Commit | Steg som ble gjentatt | Resultat |
|---|---|---|---|
| 09.12.2026 | `bebdbb9` | Hele testen (runde 2), også del 3 og 4, som ikke ble kjørt i runde 1 | Bestått. A1 lukket, A2, M1 og M2 nye (se Runde 2) |
| 10.12.2026 | `c1bace5` | README kontrollert mot A2, M1 og M2 etter PR #159: PDF-ene står i tabellen over testparene med sti og lenke, setningen om T-8/T-9 er tydelig, og «Installasjon og oppstart» sier at mock-modus starter uten `.env`. Kjerneflyten ble ikke kjørt på nytt, siden bare README er endret. | A2, M1 og M2 lukket |

## Story 4.5: ekte modell

Avgrenset ved PRD-vedtak 20 (10.12.2026, #38): høyst ett kontrollert analysekall av testpar 1 mot `gpt-6.1-terra`, via `app/ett_ekte_kall_cli.py` utenom appen. Fristen er 11.12.2026 kl. 20.

**Resultat, 10.12.2026: ett ekte analysekall er gjennomført og har returnert JSON i terminalen.**

**Kjøreversjon (bekreftet av Miranda med `git rev-parse --short HEAD`):** `c1bace5`, lokal worktree `G66-pr160-offline-1012`. Nøyaktig klokkeslett er ikke dokumentert.
 Miranda rapporterte etter bestått lokal `--sjekk` («Modell: gpt-6.1-terra; maks reservasjon: 366 øre») at den godkjente `--send`-kjøringen ga et analyssvar og returnerte til PowerShell-ledeteksten uten synlig feilmelding i det delte utdraget. Helle og Elisabeth har skriftlig godkjent høyst ett kall i #38. Dette er **ett** live-forsøk, ikke gjennomført 36-kallsserie og heller ikke aktivert API-modus i vanlig app.

**T-2 – første ekte analyse av fiktivt testpar P01 (`01-mangler-sertifikat`): BESTÅTT (4/4 kompetansekrav i denne ene analysen).** Miranda viste hele JSON-analysen fra det ene CLI-kallet. Sammenlignet med `tests/fixtures/job-applications/01-mangler-sertifikat/fasit.json` og `cv.txt`:

| Krav | Modellens status | Fasit | Kilde-/faktakontroll |
|---|---|---|---|
| K1 – Førerkort klasse B | `mangler` | `mangler` | `kilde: null`; CV dokumenterer ikke førerkort |
| K2 – Norsk | `dekket` | `dekket` | Norsk som morsmål er dokumentert og relevant |
| K3 – Arbeid med mennesker | `dekket` | `dekket` | Sykepleierstudent med uttrykt trivsel med menneskearbeid er dokumentert og relevant |
| K4 – Samarbeid | `dekket` | `dekket` | Teamarbeid er dokumentert og relevant |

**Avvik mot T-2 i denne analysen:** ingen påviste falske kvalifikasjonspåstander; ingen irrelevante eller oppdiktede kilder for de dekkede kravene. Ansettelsesvilkår ble holdt utenfor kompetansekravene. De dekkede kravene brukte andre, men like relevante kilder enn fasitens eksempler for K3 og K4. **Avgrensning:** dette er bare én T-2-analyse av P01, ikke tre runder med fire par og begge tekstvalg slik opprinnelig PRD §8 krevde.

**Ikke dokumentert:** nøyaktig klokkeslett. Prompten og testparet er versjonen i kjøre-commiten `c1bace5`. Teams-kopien for `PILOT-38-1` (0,03 NOK, 0 åpne reservasjoner) er bekreftet lastet opp av Miranda. Det kjøres ikke nye API-kall for å fylle dokumentasjonshull. Ingen API-nøkkel er lagt inn i rapporten.

## Kostnader

**Avstemt forhåndskjøp (10.12.2026):** **6,25 USD** (5,00 USD API-kreditt + 1,25 USD norsk mva.) betalt 04.12.2026, avstemt mot Teams-fanen «Utlegg» (**63,40 NOK**). Fakturareferanse og banknavn oppbevares kun i den interne kostnadsdokumentasjonen. Ikke før beløpet dobbelt ved senere forbruk av allerede betalt kreditt.

**Før kallet, kontrollert 10.12:** Supersøker viste **0,00 USD registrert API-modellforbruk** i perioden 4.–10.12, **5,00 USD tilgjengelig forhåndsbetalt saldo**, automatisk påfylling OFF. Dette er en *før*-visning, ikke forbruket etter kjøringen. **Etter kallet 10.12:** `PILOT-38-1` er rapportert gjennomført med et analyssvar. Maksimal forhåndsreservasjon var **366 øre (3,66 kr)**, utregnet fra dokumenterte forutsetninger; dette er **ikke** den faktiske leverandørkostnaden. **OpenAI Analytics etter kallet (skjermbilde 10.12, filter 4.–10.12): én registrert forespørsel, totalt 987 tokens og totalt 0,0021 USD i kostnader.** Med prosjektets kalkylekurs 11 NOK/USD tilsvarer dette ca. **0,0231 NOK (2,31 øre)**; dette er omregnet visningsforbruk, ikke en egen kortbelastning eller endelig avregnet NOK-beløp. Bildet viser samtidig prosjektlinjen «Supersoker: 0,00 USD brukt», som kan være avrundet eller gjelde en annen budsjettvisning; denne linjen er derfor ikke brukt til å overstyre totalen på 0,0021 USD. **Kostnadsavstemming i lokal oppdatert Excel-kopi (10.12):** `PILOT-38-1` er satt til `Avstemt` etter kontroll mot OpenAI Analytics (1 forespørsel, 987 tokens, 0,0021 USD). Beløpet er omregnet konservativt med prosjektets testkurs 11 NOK/USD til **0,03 NOK (avrundet opp til hele øre)** i `Avstemt (kr)`; den tidligere reservasjonen på 3,66 NOK er frigitt i loggens beregning, og åpen binding er **0 NOK**. Originalt kredittkjøp **63,40 NOK** ligger bare i fanen «Utlegg», med **36,60 NOK igjen til eventuelle nye kontantkjøp**. Beløpet 0,03 NOK er ikke en ny kortbetaling og heller ikke bankens dokumenterte faktisk vekslingskurs. **Miranda har nå bekreftet at den siste avstemte Excel-kopien er lastet opp til Teams 10.12.2026.** Den publiserte Teams-filen er ikke lest tilbake via integrasjon; sluttkontrollen bygger på den lokale avstemte Excel-kopien, OpenAI Analytics og brukerens opplastingsbekreftelse. Ingen ytterligere modellkall er autorisert. Det forhåndsbetalte kredittkjøpet på 63,40 kr er allerede ført som utlegg og skal ikke telles dobbelt.
