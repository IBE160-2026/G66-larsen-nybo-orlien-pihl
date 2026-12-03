# Testrapport – Supersøker

Rapporten samler testkjøringer, runder mot ekte modell, manuelle kontroller, installasjonstest og kostnader (se «Testrapporten» i [epics.md](../planning-artifacts/epics.md)). Den inneholder bare fiktive data. Teststrategien står i [teststrategi.md](../planning-artifacts/architecture/supersoker-v1/teststrategi.md).

## Testkjøringer

Automatiske tester i mock, kjørt med `uv run pytest` slik README beskriver. De krever verken nøkkel, nettverk eller nettleser. Nettlesertestene (story 5.2) har egen kommando og krever Chromium fra Playwright.

| Dato | Commit | Ansvarlig | Miljø | Kommando | Resultat |
|---|---|---|---|---|---|
| 2026-12-02 | `66adaea` (gren `gh-37-kjerneflyt-tester`) | Elisabeth | Windows 11, Python 3.12.11, uv 0.8.23 | `uv run pytest` | 679 bestått, 0 feilet (ca. 2 min 15 s) |
| 2026-12-02 | `66adaea` | Elisabeth | Som over | `uv run pytest tests/test_kjerneflyt.py` | 24 av 24 bestått (story 5.1) |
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
| Linjen som setter cookien `steg2_venter` i `planlegg()` i `steg_2-lagring.js` fjernet | `test_ukvittert_svar_overlever_sideoppdatering` (svarfeltet tomt etter omlasting) |
| Fokus på første ugyldige felt fjernet i `routes/steg_1.py` | `test_fokus_pa_forste_ugyldige_felt_i_steg_1` (`#cv` ikke fokusert) |
| Mock lar være å ta med svaret i teksten (`models/mock.py`) | `test_hele_flyten_fra_innlogging_til_tekst` |

**Funn under arbeidet:** Den første KI-genererte T-10-testen holdt ikke lagringen igjen. Siden serveren kjører i samme prosess, rakk lagringen som regel å bli kvittert før omlastingen, så testen ville bestått også uten cookie-markeringen i `steg_2-lagring.js`. Alle tre gjennomgangslagene fant dette. Testen holder nå `POST /gap-analyse/svar` på serveren til omlastingen har startet, og kontrollerer at lagringen måtte vente på omlastingen. En lagring telles bare når den faktisk venter. Mutasjonen over viser at den nå feiler uten markeringen. Gjennomgangen fant også at `Tellemodell` var duplisert og at oppsettet kunne henge uten melding. Begge er rettet.

Kopiering av teksten og T-10 i steg 3 legges til når story 3.3 (PR #77) er på `main`.

## Runder mot ekte modell

Ikke gjennomført ennå (story 4.5, #38).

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
| Meldinger mot meldingstabellen | Alle meldinger i tabellen i EXPERIENCE.md finnes ordrett i koden. Mange er satt sammen av tittel og tekst eller av to strenger. Unntaket er «Kostnadsgrensen er nådd», som kommer med #78. |

Forhåndssjekken kan ikke vise hva en skjermleser faktisk leser opp, om rekkefølgen er logisk, eller om meldingene er forståelige. Det kontrolleres manuelt nedenfor.

### Manuell sjekkliste

Fylles ut under kontrollen. Kolonnen «Resultat» er OK, Funn (med nummer under «Funn og rettinger») eller Ikke relevant.

**Miljø:** dato, nettleser og versjon, skjermleser og versjon, skjermoppløsning.

| Nr | Kontroll | Forventet | Resultat |
|---|---|---|---|
| M-1 | Hele flyten bare med tastatur: innlogging, «Last inn eksempel», «Analyser kravene» to ganger, svar i steg 2, tekstvalg, «Lag tekst», redigering og «Kopier tekst» | Alt kan nås og brukes, og fokus er alltid synlig | |
| M-2 | «Hopp til innhold» med Tab rett etter at siden er lastet | Lenken vises og flytter fokus til innholdet | |
| M-3 | Stegindikatoren og «← Endre …»-lenkene med tastatur | Lenkene virker, og fokus står på `h1` etter stegbytte | |
| M-4 | Dialogene «Erstatt teksten» og «Endre CV eller annonse» | Fokus går inn i dialogen, Tab blir i dialogen, Escape lukker, og fokus går tilbake til knappen | |
| M-5 | Valgkortene for teksttype med piltaster og mellomrom | Valget kan endres, og valgt kort er synlig uten farge («Valgt») | |
| M-6 | Skjermleser: feil innlogging og tomme felt i steg 1 | Feilen leses opp, og feltet med fokus leser etikett, hjelpetekst og feil | |
| M-7 | Skjermleser: «Analyserer …» og «Lager tekst …» | Statusen leses opp én gang | |
| M-8 | Skjermleser: tegntelleren i steg 2 | Leses bare opp ved 90 % (900 tegn) og over grensen | |
| M-9 | Skjermleser: lagringsstatus i steg 2 og 3 | Leses bare opp ved feil, ikke ved hver vellykkede lagring | |
| M-10 | Skjermleser: «Kopier tekst» i steg 3 | «Kopiert …» leses opp. «Kopiering sperret» er vanskelig å fremkalle manuelt, og testes i nettlesertesten fra #100 | |
| M-11 | Skjermleser: symboler (✓, ?, !) ved siden av ord | Symbolet leses ikke, bare ordet | |
| M-12 | 1024 og 1440 px med lange kravtitler og sitater | Ingenting overlapper eller forsvinner (forhåndssjekken over) | |
| M-13 | Under 1024 px (for eksempel 900 px) | Siden kan rulles sidelengs, og knappene kan nås | |
| M-14 | Status uten farge: krav som mangler eller er dokumentert, lagringsstatus, feil | Hver status har tekst eller symbol i tillegg til farge | |
| M-15 | Meldinger og tomtilstander: «Ingen krav», «Alt dokumentert», «Bare vilkår» og «Uendret ny analyse» | Bokmål, ordrett som i meldingstabellen, og sier hva brukeren kan gjøre | |
| M-16 | Steg 2: ekstern lenke (fra #75). Legg den inn i utviklerverktøyene (F12), for eksempel `<a href="https://example.com/">` | Lenken venter ikke på lagring og telles ikke som stegbytte | |
| M-17 | Steg 2: `<a>` uten `href` (fra #75), lagt inn på samme måte | Ingen feil i konsollen (F12) når den klikkes | |
| M-18 | Steg 2: stegindikatoren mens en lagring pågår (fra #75) | Stegbyttet venter til lagringen er ferdig, og svaret er med i steg 3 | |
| M-19 | Steg 3: «← Endre svar eller tekstvalg» mens en redigering lagres | Stegbyttet venter, og redigeringen er beholdt når du kommer tilbake | |

### Funn og rettinger

Ingen ennå.

## Installasjonstest

Ikke gjennomført ennå (story 5.5, #40).

## Kostnader

Ingen betalte kall er gjort. Oppsummeringen fra Teams-oversikten føres her etter story 4.5.
