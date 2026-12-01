---
title: 'Redigere og kopiere teksten (story 3.3)'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '2360aea4114b14a2d17148522af7923eef0293bb'
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Teksten på steg 3 er skrivebeskyttet og kan ikke kopieres med en knapp, så kjerneflyten slutter ikke.

**Approach:** Gjør brevet redigerbart med løpende lagring i økten (story 1.8 for teksten), og legg til «Kopier tekst», «Før du sender», ingressen og teksten under arket (story 3.3, issue #34). Grenen `gh-34-rediger-og-kopier` bygger på `gh-34-lag-tekst` (PR #74 er ikke merget).

**Decisions:**
- Underagenter brukes i hele kjøringen (Helle 2026-12-01).
- Til dialogen i story 3.4 er bygget, spør steg 2 i siden (ikke modal) før egenredigert tekst erstattes: «Du har redigert teksten. Lager du ny, erstattes endringene dine.» med «Behold teksten» og «Lag ny tekst». Serverregelen gjenbrukes i 3.4 (Helle 2026-12-01).
- Redigert tekst har en grense på 10 000 tegn, med teller og «Teksten er over 10 000 tegn. Kort den ned.» (ny tekst). For lang tekst blir stående i feltet og lagres ikke (Helle 2026-12-01).
- Brevarket får 1,5 px `feltkant` (Helle 2026-12-01). DESIGN.md oppdateres, og de to åpne punktene om brevarket lukkes.

## Boundaries & Constraints

**Always:**
- Akseptansekriteriene for story 3.3, og for story 1.8 der de gjelder teksten. Meldinger ordrett fra EXPERIENCE.md. Bare tokener fra DESIGN.md.
- Serveren tar bare imot en lagring med gjeldende tekstvisning og høyere sekvens enn sist mottatt. En sen lagring, eller en lagring til en erstattet tekst, endrer ingenting.
- Hver godtatt ny lagring kaller `registrer_aktivitet`. Duplikater, avviste lagringer, sideoppdatering og kopiering gjør det ikke.
- En omlasting rett før kvitteringen viser siste redigering uten modellkall (AD-4, T-10).
- En generert tekst publiseres bare hvis den redigerte teksten har samme versjon som da kallet startet (AD-4). Mislykkes kallet, beholdes teksten med egne endringer.
- Egenredigert betyr at teksten i arket er ulik den genererte.
- Teksten kuttes aldri. `no-store` på alt, og teksten logges aldri og legges ikke i nettleserlagring, cookie eller URL.
- Fokus ved feil som oppdages i nettleseren: aldri flytt fokus mens brukeren skriver. Stoppes et stegbytte, går fokus til det ugyldige feltet, ellers til feilmeldingen. Det gjelder steg 2 og 3. Ved feil ved sidelasting slås `autofocus` på for feltet, ellers meldingen, og da ikke for `h1`. Aldri på `h1` ved vanlig lasting.

**Never:**
- Varselet om eldre tekst og den modale dialogen med fokusfelle og Escape (story 3.4). Story 3.5.
- Nye avhengigheter, endringer i mock eller modellgrensesnitt, nedlasting av teksten.
- Samordning mellom flere faner.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Lagring med JavaScript | JSON med CSRF, visning, ny sekvens, tekst | 204, teksten står ved omlasting, én aktivitet | – |
| Vanlig skjema | Samme felter, CRLF | 303 til `/tekst`, linjeskift normalisert | – |
| Duplikat | Samme sekvens og innhold | 204/303, ingen ny aktivitet | – |
| Sen eller utdatert | Eldre sekvens, annet innhold med samme sekvens, gammel visning | Nyeste tekst blir stående | 409. HTML viser lagret tekst med melding og fokus på den |
| Omlasting før kvittering | Ventecookie for sekvens som ikke er mottatt | `GET /tekst` venter og viser den nye teksten | Etter fristen: sist lagrede tekst og lagringsfeilen med fokus |
| For lang tekst | Over 10 000 tegn | Ikke lagret, teksten blir stående i feltet | JSON 422 med meldingen. HTML 422 med teksten i feltet og fokus på det |
| «Lag tekst» over egen tekst | Teksten er redigert, svar eller teksttype er endret | Intet kall. Steg 2 spør. «Lag ny tekst» starter kallet, «Behold teksten» går til steg 3 | Endres teksten før svaret, spørres det på nytt |
| Ugyldig innsending | Manglende eller ikke-tekstlig felt, ugyldig UTF-8 | Ingen endring | 400/422/409, aldri 500 |
| For stor forespørsel | Over 200 000 byte | Ingen endring | JSON: 400 med lagringsfeilen. HTML: CSRF-siden |
| Utløpt, utlogget eller feil CSRF | – | Ingen endring, ingen aktivitet | 401 til innlogging / 403 |
| Lagring mens «Lag tekst» pågår | Teksten endres under kallet | Ingenting publiseres, redigeringen beholdes | 409 på steg 2 |
| Kopiering | Nettleseren tillater det | Bare feltets innhold, «Kopiert …» ved teksten, «Kopier teksten» hakes av | – |
| Kopiering sperret | Utklippstavlen mangler eller avviser | Hele teksten markeres, feltet får fokus, Ctrl+C-meldingen vises | – |
| Redigering etter kopiering | Brukeren skriver | Bekreftelsen fjernes, punktet åpnes igjen | – |

</frozen-after-approval>

## Code Map

- `app/routes/steg_3.py` -- `tekst_side`, `lag_tekst` (publiseringssjekken under låsen, linje 130–142).
- `app/routes/steg_2.py` -- `motta_svar` (sekvens, duplikat), `les_svar` (200 000 byte, JSON/skjema), `_sekvens`, ventingen i `gap_analyse_side` (`VENTER_COOKIE`), `LAGRINGSFEIL`. Mønsteret gjenbrukes; flytt det felles til en egen modul, ikke kopier.
- `app/sessions.py` -- `Svarlagring` er en generell sekvenslagring (gi den et generelt navn og gjenbruk). `LagetTekst` forblir uforanderlig, fordi operasjonen mellomlagrer resultatet; redigert tekst og dens sekvens legges i `Arbeidsomrade`. `_fjern` må varsle begge lagringene.
- `app/application.py` -- `forkast_analyse` må også forkaste redigeringen. Regler for teksten hører hjemme her (AD-1).
- `app/operasjoner.py` -- uendret. Et ferdig resultat med samme nøkkel gjenbrukes uten nytt kall.
- `app/static/steg_2-lagring.js` -- kø, ventecookie, `keepalive`, `pagehide`, lenkeventing, 401/409. Kjernen gjøres felles for steg 2 og 3. JSON-formen for svar er uendret.
- `app/static/handlingslinje.js` -- dekker allerede brevfeltet.
- `app/templates/steg_3.html`, `makroer/tekstfelt.html`, `makroer/melding.html`, `makroer/sideoverskrift.html` (`ingress`) -- brevfeltet er `readonly`. Huskelisteklassene finnes i `stil.css`.
- `app/static/stil.css` linje 490–509 -- brevarket; regelen for skrivebeskyttet brev brukes etterpå bare av komponentsiden og av «Lager tekst …».
- `tests/test_steg_3.py` (hjelpere øverst; linje 202–222 forutsetter skrivebeskyttet brev uten knapp), `tests/test_steg_2_lagring.py` (mønster for styrt sen lagring og ventende omlasting; patcher `steg_2.les_svar` og `steg_2.asyncio`), `tests/styrt_modell.py`.

## Tasks & Acceptance

**Execution:**
- [x] `app/sessions.py`, `app/application.py` -- redigert tekst med egen lagringsfølge per generert tekst, egenredigert-regel og lengderegel; nytt resultat gir ny visning, forkasting og øktslutt rydder
- [x] `app/routes/lagring.py` (ny, felles for steg 2 og 3), `steg_2.py`, `steg_3.py` -- `POST /tekst/lagre` (JSON og skjema), ventende `GET /tekst`, publiseringssjekk mot tekstversjonen, og bekreftelsen i steg 2 før egen tekst erstattes (bundet til tekstversjonen brukeren så)
- [x] `app/static/lagring.js` (ny, felles), `steg_2-lagring.js` (kobles til den, med fokus ved stoppet stegbytte), `steg_3.js` (ny) -- lagringsstatus, ventende lenker, kopiering, huskeliste og feilfokus. JSON bygges slik at feltnavnene er skjemaets
- [x] `app/templates/steg_3.html`, `stil.css` -- ingress, redigerbart brev, status og feil, teksten under arket, kopieringsmelding ved teksten (`role="status"`), «Før du sender», «Kopier tekst»; uten JavaScript skjules «Kopier tekst», og en «Lagre teksten»-knapp vises
- [x] `tests/test_steg_3.py` (eller ny `tests/test_tekstlagring.py`), oppdater gamle -- radene i matrisen. Hver lagringsregel testes med JSON slik skriptet sender det, og med vanlig skjema. T-10 med styrt, forsinket lagring og simulert klokke. Ingen test påstår at JavaScript er kjørt
- [x] `README.md`, `deferred-work.md` (manuelle nettlesersteg: kopiering, sperret kopiering, omlasting før kvittering, fokus ved feil), EXPERIENCE.md (fjern merknaden om ingressen i 3.3, før nye tekster), DESIGN.md (kant på brevarket), `.logs/helle-hoggen-nybo/issues.md`. Kantregelen i `stil.css` og kontrasttesten (`tests/test_stil.py`) følger med

**Acceptance Criteria:**
- Given steg 3, when siden vises, then står ingressen under overskriften, brevet er redigerbart med etiketten «Søknadsbrev» eller «Forslag til formuleringer», og under står teksten om at den slettes ved utlogging.
- Given steg 3, when siden vises, then har «Før du sender» to råd uten sirkler og «Kopier teksten» med tom stiplet sirkel og «Gjenstår», og handlingslinjen har «Kopier tekst» som eneste primærknapp.
- Given en lagring pågår, when brukeren skriver, then vises «Lagrer …» og deretter «Lagret i økten», og et stegbytte venter på kvitteringen.
- Given en redigert tekst, when brukeren går til steg 2 og tilbake uten å endre noe og trykker «Lag tekst», then vises den redigerte teksten uten modellkall.
- Given veiledning, when teksten kopieres, then er veiledningen ikke med.

## Implementation Notes

## Spec Change Log

## Review Triage Log

Runde 1, 2026-12-01. Lag: blindgjennomgang (B), kanttilfeller (K) og hull i verifiseringen (V). Ingen funn krevde endring i intensjonen. Rettingene er sendt til samme underagent som implementerte.

| Funn | Dom | Rute | Belegg |
|---|---|---|---|
| B1: For lang tekst gir den generelle «Vent litt …»-feilen, selv om grensemeldingen står ved feltet | medium | patch | Bekreftet: `feilmelding` i `steg_3.js` gir den generelle teksten for `problem.felt`, og venting hjelper ikke. |
| B2: Omlasting etter avvist lagring gir «Vent litt …» og viser sist lagrede tekst | low | avvist | Stemmer, og samme mønster som steg 2. Teksten «ikke lagret» er riktig, og brukeren ser grensen. Rettingen krever en ny tilstand i ventecookien. |
| B3: Ingen advarsel ved 90 % av grensen på steg 3 | low | avvist | Brevet er om lag 1 500 tegn, og grensen er 10 000. Aksepten ber bare om teller og melding. |
| B4: Gjentatt kode i ruter, `_kan_vises` og tre steder med tusenskille | low | delvis patch | `_kan_vises` er død kode (se V3), og fjernes. Resten er ulikt nok (egne svar og statuskoder), og tusenskillet følger `tekstfelt`-makroen. |
| B5: Vanlig mellomrom i telleren kan brytes midt i tallet | low | avvist | Samme som `tekstfelt`-makroen og steg 2. |
| B6: Haken «Kopier teksten» huskes ikke etter sideoppdatering, og tomt felt gir ingen melding | low | patch (README) | Vedtatt i specen. README sier det nå uttrykkelig. Tomt felt flytter fokus, som er en bevisst avgrensning. |
| B7: Testfilen henter private hjelpere fra `test_steg_3.py`, og ett testnavn har «ø» | low | patch (navn) | Navnet rettes. Importen følger mønsteret i `test_steg_3.py`, som henter fra `test_steg_1.py`. |
| B8: Ingen kontrasttest for kanten på brevarket | false | avvist | `KANTPAR` i `tests/test_stil.py` har allerede `feltkant` mot `hvit`, `kort`, `papir` og `mangler-flate`. |
| B9: Nye punkter i `issues.md` lenker til gammel logg | medium | patch (ved sesjonslogg) | Bekreftet. Lenkene rettes når loggen for denne økten finnes. |
| B10: Manuelle nettlesersteg kan ikke gjentas | medium | patch | Oppføringen får nummererte steg med forventet resultat, som oppføringen for «Lag tekst». |
| B11: README og EXPERIENCE.md har uklare setninger og en dobbel mellomrom | low | patch | Direkte rettinger. |
| B12: Navnet `normaliser_linjeskift` er et alias | false | avvist | Aliaset fantes fra før (baseline) og er ikke del av denne endringen. |
| B13: Etter 409 lagres ingenting før siden lastes på nytt | low | patch (deferred-work) | Samme mønster som steg 2. Meldingen sier hva brukeren kan gjøre. Beskrivelsen av flere faner skjerpes. |
| V1: Sekvens og visning i siden er aldri kontrollert mot serveren | medium | patch | Bekreftet: alle tester lager egne sekvenser. En feil ville fått nettleseren til å begynne på 1 etter hver omlasting. |
| V2: Linjeskift først i teksten er ikke testet gjennom siden | medium | patch | Bekreftet: `brevtekst` fjerner det første linjeskiftet i alle tester. |
| V3: `_kan_vises` kan aldri gi usann i skjemastien | low | patch | Skjemaet dekodes strengt, og JSON gir 422 først. Dermed død kode. |
| V4: Vanlig skjema uten feltet `brev` er ikke testet | low | patch | Direkte test. |
| V5: `modell is None` mister `bekreftet_erstatning` | low | patch | Samme som K4. |
| K1: Lenker blokkeres etter 409 | low | avvist | Samme mønster som steg 2: meldingen sier at siden må oppdateres, og blokkeringen vern mot å miste det som ikke er lagret. |
| K2: En feil i `feilmelding` avviser løftet i klikkbehandleren | false | avvist | Hele løkka i `lagre()` ligger i `try`, så det kan ikke avvises. |
| K3: «Kopiert» vises selv om teksten endres mens kopieringen pågår | low | patch | Bekreftet, og rettingen er tre linjer. |
| K4: «Prøv igjen» spør på nytt når modellen mangler | low | patch | Bekreftet i koden. Treffes bare uten oppsatt modell, men rettingen er en parameter. |
| K5 og K6: Overskriftsfokus og lagringsfeil på steg 2 kan begge få autofocus | low | patch | Betingelsen mangler `lagringsfeil`. Brudd på regelen om aldri `h1` ved feil ved sidelasting. |
| K7: Lagring uten endret innhold under «Lag tekst» gir «utdatert» | low | avvist | Versjonen er bevisst bundet til lagringsfølgen (AD-4), og «Lag tekst» på nytt gjenbruker resultatet uten nytt kall. |

## Design Notes

- Samme mekanisme som svarene i steg 2: visningstoken, stigende sekvens, ventecookie med bare visning og sekvens, `keepalive` og `pagehide`. Steg 3 får egen cookie med `Path=/tekst`.
- Kopiering bruker `navigator.clipboard.writeText` og ingen utgått reserveløsning. Haken er bare i siden og nullstilles ved sidebytte, som bekreftelsen. Kopierer brukeren hele feltet selv (Ctrl+C), hakes punktet også av. Et tomt felt kopieres ikke; fokus går til feltet.
- Ny tekst for utdatert vanlig skjema på steg 3: «Siden er utdatert. Her ser du teksten som er lagret. Kontroller den før du fortsetter.» «Lagre teksten» er ny og vises bare uten JavaScript.

## Verification

**Commands:**
- `uv run pytest` -- expected: alle består
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: ingen funn

**Manual checks (if no CLI):**
- Edge ved 1024 og 1440 px med engangsskript utenfor repoet: faktisk JSON-kropp, omlasting med forsinket lagring, kopiering tillatt og sperret, fokus ved stoppet stegbytte, at handlingslinjen ikke dekker brevet, uten JavaScript.
