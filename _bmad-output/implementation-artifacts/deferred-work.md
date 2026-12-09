- source_spec: spec-gh-28-felles-mal-og-css.md
  summary: Handlingslinjen skal aldri dekke fokusert innhold, heller ikke flerlinjefelt (CV, annonse, brev, svar). Løses med JavaScript i #31, #33 og #34.
  evidence: EXPERIENCE.md krever det, men Chromium ruller et flerlinjefelt bare til markøren. Ved Tab ble opptil 192 av 358 px dekket, og 28 av 96 px i et kort svarfelt, aldri hele feltet. JavaScript er utenfor #28. Utsettelsen er vedtatt av Helle 2026-11-26.
  status: Løst for CV- og annonsefeltet i #31 (`app/static/handlingslinje.js`, 2026-11-30). Steg 3 bruker det samme skriptet for brevet (#34, 2026-12-01).
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Gruppa velger skjermlesertekst for et åpent punkt i huskelisten som ikke er et krav (tom sirkel), og EXPERIENCE.md oppdateres før #31 og #34 bruker det.
  evidence: DESIGN.md har tom stiplet sirkel for slike punkter, men EXPERIENCE.md har bare «Dokumentert», «Mangler dokumentasjon» og «Gjort». «Kopier teksten» høres da ut som et råd. Alvorlighet medium (granskning BH13).
  status: Løst 2026-11-30 (#31). Teksten er «Gjenstår» (valgt av Helle), og EXPERIENCE.md er oppdatert.
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Vurder om brevarket skal ha synlig kant, i DESIGN.md og i #34 eller #37.
  evidence: Koden følger DESIGN.md. Kort mot papir er omtrent 1,1:1, og DESIGN.md bruker ellers `feltkant` der en kant viser at noe kan fylles ut (granskning BH10).
  status: Løst 2026-12-01 (#34). Brevarket har 1,5 px `feltkant`, vedtatt av Helle. DESIGN.md og `stil.css` er oppdatert.
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Kontroller i nettleser (#37) hvilke farger komponentene faktisk pares med, og at tilstandsreglene i stilarket virker.
  evidence: Kontrasttestene bruker en håndskrevet liste over fargepar. Blekk tekst på blekk knapp besto alle testene. Tilstandsregler kan slettes uten at testene slår ut når klassen finnes i andre selektorer (granskning VG3 og VG4).
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Test at malene ikke har egne fargeverdier (`style` og `<style>`), når `steg_2.html` er flyttet over til de felles klassene.
  evidence: Testen leser i dag bare `stil.css`. Innført nå ville den feilet på `<style>` i `steg_2.html` fra PR #51 (granskning BH15b).

- source_spec: `_bmad-output/implementation-artifacts/spec-gh-30-konto.md`
  summary: `GET /logg-ut` gir FastAPI-ens engelske 405-svar i stedet for en norsk feilside.
  evidence: Rutene aksepterer bare POST. Brukeren kan treffe det via en gammel lenke eller ved å skrive adressen.

- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Midlertidig avvik fra AD-4 til story 3.5. Steg 1 låses ikke etter analyse, og analysen forkastes når CV, annonse eller stilling faktisk endres.
  evidence: Besluttet av Helle 2026-11-30. Låst steg 1 og dialogen «Endre CV eller annonse» hører til story 3.5. Uendret grunnlag gir ikke nytt kall, og går til steg 2 uten meldingen «Endre CV-en eller annonsen før du analyserer på nytt.» (story 2.6), som hører til den låste flyten.
  status: Løst 2026-12-03 (#34, story 3.5, `spec-gh-34-endre-cv-eller-annonse.md`). Steg 1 er låst så lenge det finnes en analyse. «Endre CV eller annonse» i steg 1 og steg 2 åpner dialogen, og «Forkast og endre» forkaster analyse, svar og tekst i én operasjon. Serveren husker det forkastede grunnlaget, så uendret ny analyse gir meldingen og intet kall. `_forkast_utdatert_analyse` er fjernet.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Svarene i steg 2 lagres ikke, så de forsvinner ved navigering og sideoppdatering. Må løses med story 1.8 og 2.8 før «Lag tekst» (#34) kan bruke dem.
  evidence: Lagring av svar er holdt utenfor #31. Svarfeltene kan fylles ut, og siden varsler etter #70 om at svarene ikke lagres. Det samme tapet gjelder tekst i steg 1 som ikke er sendt når brukeren følger en lenke.
  status: Svarlagring i steg 2 er implementert i serverøkten med automatisk lagring og vanlig skjema som reserve. Fra #34 bruker «Lag tekst» svarene, og hele skjemaet følger med kallet. Uinnsendt tekst i steg 1 gjenstår som eget punkt.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Når en ekte modelladapter kobles til (epic 4), må kallet kjøres utenfor hendelsesløkka, økt og revisjon sjekkes på nytt før analysen publiseres (AD-4, PR #64), og leverandørfeil få egne meldinger.
  evidence: «Analyser kravene» kaller adapteren synkront. Det holder for mock, som svarer lokalt. Bare `UgyldigAnalyse` og manglende adapter håndteres.
  status: Delvis løst 2026-12-01 (PR #70). Kallet kjører utenfor hendelsesløkka, økt og revisjon sjekkes før analysen publiseres, og en feil fra adapteren gir en fast norsk melding med «Prøv igjen». Konfigurasjonsfeil får en trygg melding uten «Prøv igjen» etter sluttkontrollen av #66. Gjenstår: koble en ekte adapter til feilkategoriene og gi egne meldinger for øvrige leverandørfeil (epic 4).
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Stillingstittel og arbeidsgiver har ingen egen lengdegrense. Gruppa bør velge en før feltene sendes til en språkmodell.
  evidence: Bare mottaksgrensen på 2 500 000 byte begrenser dem. Verken PRD-en eller spesifikasjonen setter en grense.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Tidsbudsjettet for PDF-lesing kan ikke avbryte én tung side.
  evidence: Budsjettet sjekkes før og etter uttrekket av hver side (etter #70, testet i `test_pdf_avvises_nar_siste_side_passerer_tidsbudsjettet`), så et resultat etter fristen avvises. En påbegynt side kjører likevel ferdig. Filgrensen, sidegrensen og pypdfs egne dekomprimeringsgrenser begrenser skaden. En hard grense krever uttrekk i en egen prosess.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Opplasting mangler revisjonssjekk, så et tregt filuttrekk kan overskrive nyere CV-tekst og forkaste en nyere analyse.
  evidence: `_les_fil` sjekker bare at økten er den samme etter uttrekket. Løses med vernet mot sene svar (story 1.9, PR #64). Alvorlighet medium (G5, B8).
  status: Løst 2026-12-01 (PR #70). Etter uttrekket sjekkes økt, revisjon og seneste gyldige innsending under øktlåsen, og utdaterte skjemaer og uttrekk avvises med 409. Testet i `test_sen_filinnlesing_bevarer_nyere_cv_og_analyse` og `test_gammel_post_som_leses_sist_overskriver_ikke_nyere_skjema`.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Prøv Enter på et valgkort i steg 2 i Firefox. Skjemaet har ingen innsendingsknapp og ingen mottaker før «Lag tekst» er bygget.
  evidence: Medium, ikke verifisert (G2). Edge sender ingenting. Sender en annen nettleser skjemaet, får brukeren engelsk 405-JSON. En deaktivert innsendingsknapp i skjemaet vil hindre det.
  status: Delvis løst 2026-12-01 (#34). Skjemaets første knapp er nå skjult og deaktivert. Testet i HTML-en, men ikke prøvd i Firefox.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: `test_steg_2_overskriftsfokus_…` og andre tester i `tests/test_gap_analyse.py` kaller `create_app()` uten innstillinger og leser lokal `.env`.
  evidence: Kommer fra PR #51 og #59. Prøvd 2026-11-30: med `SUPERSOKER_MODE=api` uten nøkkel i `.env` feiler 12 tester. `tests/conftest.py` peker databasen til en midlertidig fil, så den vanlige databasen røres ikke (G10, B16).
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Avvik fra AD-2 og NFR-1: lenkene mellom stegene teller ikke som aktivitet og flytter ikke fokus til `h1`. Skriving uten innsending teller heller ikke.
  evidence: `GET` kan ikke skilles fra sideoppdatering. Økten kan utløpe mens brukeren leser eller skriver. Vurderes med story 1.8 (G11, B11).
  status: Delvis løst 2026-12-01 (#35). Stegindikatoren lenker med `?via=steg`, bygget av `steglenke()`. `app/stegnavigasjon.py` registrerer aktivitet, gir overskriften fokus og omdirigerer (303) til adressen uten parameteren, så en sideoppdatering ikke teller. Bare de tre stegsidene behandles, og en forespørsel fra en annen side (`Sec-Fetch-Site: cross-site`) teller ikke som aktivitet. Testet i `tests/test_stegnavigasjon.py`. Knappen «← Til CV og annonse» i steg 2 og «← Endre svar eller tekstvalg» i steg 3 bruker samme parameter. Skriving teller som aktivitet når autolagringen lagrer: i steg 2 fra PR #72, og i steg 3 når PR #77 er merget (story 1.8).
- source_spec: Helles review av PR #75 (3.12.2026)
  summary: Fire småpunkter i stegnavigasjonen som ikke blokkerte merge.
  evidence: (1) Forespørsler uten `Sec-Fetch-Site` (eldre nettlesere) regnes som fra appen og teller som aktivitet. (2) Omdirigeringen dekoder query som latin-1 og koder på nytt som UTF-8, så rå, ikke-prosentkodede UTF-8-byte blir dobbeltkodet. Gjelder bare håndlagde adresser. (3) `steglenke()` legger `?via=steg` etter et eventuelt `#fragment`. Ingen kall bruker fragment i dag. (4) Lenkesjekken i `steg_2-lagring.js` (opprinnelse og sti) har ingen automatisk test.
  status: Ikke rettet. Helle vurderte alle fire som ikke-blokkerende. (4) kontrolleres manuelt i story 5.3: ekstern lenke, `<a>` uten `href`, og klikk i stegindikatoren mens en lagring pågår.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: «Prøv igjen» etter ugyldig modellsvar og deaktivert «Analyserer …» under analysen er ikke bygget.
  evidence: EXPERIENCE.md krever begge. De hører til story 1.9 (PR #64) (B12).
  status: Delvis løst 2026-12-01 (PR #70). «Prøv igjen» vises etter ugyldig modellsvar og adapterfeil, og adapterfeilen er testet i `test_adapterfeil_gir_trygg_melding_og_eksplisitt_retry`. Sluttkontrollen av #66 la til deaktivert «Analyserer …» med statusregion og «Prøv igjen» ved tidsavbrudd. Forløpet er verifisert med styrt modelltest og tastatur i nettleser.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Steg 2 sier ikke på siden at svarene går tapt, og «Lag tekst» er deaktivert uten forklaring.
  evidence: Alvorlighet medium (B13). Forsvinner når lagring (story 1.8 og 2.8) og steg 3 (#34) er bygget. Er de ikke ferdige før levering, trengs et varsel.
  status: Løst 2026-12-01 (#34). «Lag tekst» er aktiv, svarene brukes, og hjelpetekstene sier ikke lenger at de ikke brukes. Testet i `test_hjelpetekstene_i_steg_2_stemmer_med_at_svarene_brukes`.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Kontroller med skjermleser at «Eksempelet er lagt inn» og PDF-påminnelsen leses opp etter omdirigeringen.
  evidence: Medium, ikke verifisert (B14). Meldingene har `role="status"`, men står i siden ved lasting, og da leses de ofte ikke opp. Tas i #37.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Fokus, handlingslinje, veksler og filsjekk i nettleseren har ingen test i repoet. Gruppa bør velge et nettlesertestverktøy eller føre en datert manuell testplan.
  evidence: `handlingslinje.js` og skriptet i `steg_1.html` kan fjernes uten at `uv run pytest` feiler. Kontrollene er gjort med engangsskript. Viktig for kriterium 3 (B15, V1, V2).
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Med det faste eksempelet sier steg 2 fortsatt «Står ikke i CV-en din» og «dokumentert i CV-en», selv om det gjelder eksempel-CV-en.
  evidence: Sitatene er nå merket «Fra eksempel-CV-en», og merknaden står øverst. Resten krever nye tekster, som ikke er valgt.

- source_spec: spec-pr63-csrf.md
  summary: Skill levetiden til det anonyme CSRF-skjemaet fra økttokenet.
  evidence: Den eksisterende delte cookien kan ugyldiggjøre før-innloggingsskjema i en annen fane og brukes på nytt som anonymt token etter utløp. Den gir ingen godkjenning i øktbundet modus uten en aktiv økt.
- source_spec: spec-pr63-csrf.md
  summary: Bruk samme øktoppslag for innlogget visning og skjematoken.
  evidence: De eksisterende doble oppslagene på forsiden og feilsiden kan gi innlogget visning med utløpt token dersom økten forsvinner mellom oppslagene.
  status: Delvis løst 2026-12-01 (PR #70). Steg 1 og steg 2 tar tokenet fra det samme øktoppslaget. `avvis_csrf` slår fortsatt opp økten to ganger.

- source_spec: spec-pr64-operasjoner.md
  summary: Koble modellinndata, økt og revisjon sammen ved snapshot, og sjekk dem igjen før ruten viser resultatet.
  evidence: Operasjonstjenesten mottar en ferdig callback. De kommende rutene må unngå at callbacken fanger gamle inndata før registrering, og at et allerede returnert resultat vises etter utløp eller revisjonsbytte.
  status: Løst for analysen i steg 1 2026-12-01 (PR #70): modellgrunnlaget er uforanderlig, og økt og revisjon sjekkes før resultatet publiseres. Testet i `test_sent_modellsvar_kan_ikke_publiseres`. Løst for «Lag tekst» 2026-12-01 (#34): analyse, svar og tekstvalg sammenlignes også, fordi nye svar ikke øker revisjonen. Testet i `test_sent_tekstsvar_publiseres_aldri`.
- source_spec: spec-pr64-operasjoner.md
  summary: Samordne adapterens tidsavbrudd med fristen for operasjonen og duplikater som venter.
  evidence: Den eksisterende operasjonsfristen forkaster svar ved retur, mens et pågående adapterkall og ventende duplikater har egne ventetider.
- source_spec: `spec-gh-34-lag-tekst.md`
  summary: «Vennlig hilsen [ditt navn]» for en CV uten navn (FR-16, del av story 3.1) er ikke bygget. Utsettes til API-adapteren (story 4.1). Vedtatt av Helle 2026-12-01.
  evidence: Mock signerer med navnet i testparet, også ved fast eksempel, og mock-formuleringene skulle ikke endres i #34. Serveren kontrollerer ikke signaturen. Story 3.1 er derfor ikke helt oppfylt.
- source_spec: `spec-gh-34-lag-tekst.md`
  summary: Veiledningen om besvarte krav fra modellkontrakten («Du har svart at …») bygges ikke.
  evidence: Den kan ikke utledes regelbasert av grunnlaget. I mock får brukeren i stedet vite hvilke svar mock ikke brukte. Vurderes med story 4.1.
- source_spec: `spec-gh-34-lag-tekst.md`
  summary: Navigering med lenker og stegindikatoren teller ikke som aktivitet og flytter ikke fokus til `h1`. Tas sammen med story 1.7 og tilgjengelighetskontrollen (#37).
  evidence: AD-2 sier at navigasjon via stegkontrollene teller, og EXPERIENCE.md at fokus går til `h1` ved stegbytte. `GET /`, `GET /gap-analyse` og `GET /tekst` skiller ikke en lenke fra en sideoppdatering. Fantes fra #31 (granskning B2 og B3, alvorlighet medium). En bruker som bare leser og blar mellom stegene i 30 minutter, logges ut og mister alt.
- source_spec: `spec-gh-34-lag-tekst.md`
  summary: Ventetilstanden for «Lag tekst» og samspillet med autolagringen har ingen automatisk test. Kontrolleres manuelt til nettlesertesten i story 5.2.
  evidence: >-
    Repoet kan ikke kjøre JavaScript (granskning V2 og B12, alvorlighet medium). Manuelle steg i mock med testpar 1:
    (1) Skriv et demosvar og trykk «Lag tekst» straks: teksten på steg 3 inneholder svaret.
    (2) Mens kallet pågår: knappen viser «Lager tekst …», svarfeltene er skrivebeskyttet, og et nytt trykk gjør ingenting. Lokalt går det for fort til å se uten at kallet gjøres tregt.
    (3) Gå tilbake med nettleserens tilbakeknapp: knappene virker igjen.
    (4) Bytt til «Forslag til formuleringer», trykk «Lagre svar» og last siden på nytt: valget står.
    (5) Skriv i et svarfelt og trykk stegindikatoren til steg 3 straks: svaret er lagret når du går tilbake.
- source_spec: `spec-gh-34-lag-tekst.md`
  summary: Serveren kontrollerer ikke innholdet i teksten. Før en ekte modell kobles til (story 4.1), må det avgjøres hvordan ubesvarte krav, tittel, arbeidsgiver og CV-eksempel kontrolleres.
  evidence: «Kravet er utelatt fra teksten» og «Ikke nevnt i teksten» bygger bare på om kravet er besvart. For mock er utdataene faste og testet mot de fire testparene. En ekte modell kan nevne et ubesvart krav uten at siden sier fra (granskning B8, alvorlighet medium). AD-5 krever kontroll mot fasit og brevsjekkliste.

- source_spec: `spec-gh-34-rediger-og-kopier.md`
  summary: Ventetilstand, kopiering, omlasting før kvittering og fokus ved feil i steg 3 har ingen automatisk test. Kontrolleres manuelt, i flere nettlesere og med skjermleser, til nettlesertesten i story 5.2 (#37).
  evidence: >-
    `uv run pytest` tester server og HTML, ikke nettleseren. Engangsskript utenfor repoet (Edge 1024 og 1440 px via DevTools-protokollen, 2026-12-01) ga forventet resultat på alle stegene under unntatt Windows sitt tillegg av CRLF i utklippstavlen. Skriptene er ikke i repoet. Ikke prøvd: Firefox og skjermleser (opplesing av «Lagrer …», kopieringsmeldingen og «Gjenstår»). Manuelle steg i mock med testpar 1, på steg 3 etter «Lag tekst»:
    (1) Kopiering tillatt: skriv i brevet og trykk «Kopier tekst». Forventet: «Kopiert. Lim inn teksten der du skriver søknaden.» vises under arket, «Kopier teksten» i «Før du sender» er hakket av («Gjort»), og lim inn gir bare brevteksten, uten veiledningen.
    (2) Kopiering sperret: nekt utklippstavlen i nettleseren og trykk «Kopier tekst». Forventet: hele teksten er markert, feltet har fokus, og «Nettleseren tillot ikke kopiering. Teksten er markert – trykk Ctrl+C.» vises. Ctrl+C hakker av punktet.
    (3) Omlasting før kvittering: gjør lagringen treg (f.eks. nettverksstrupe i utviklerverktøyene), skriv, og last siden på nytt straks. Forventet: siden venter kort og viser siste redigering, uten ny tekst fra modellen. Når lagringen aldri kommer fram innen 3 sekunder: sist lagrede tekst, «Endringen er ikke lagret ennå. Vent litt før du går videre eller laster siden på nytt.» og fokus på meldingen.
    (4) Fokus ved stoppet stegbytte: skriv, slå av nettverket og trykk «← Endre svar eller tekstvalg». Forventet: byttet venter, siden blir stående, og fokus går til lagringsfeilen. Fokus flyttes aldri mens du skriver. Slå nettverket på igjen og trykk lenken på nytt: lagringen sendes på nytt, og byttet går gjennom. Henger lagringen uten svar, regnes den som feilet etter 10 sekunder.
    (7) Rask omlasting med mange redigeringer: skriv, last straks på nytt og gjenta, i Edge og Firefox. Forventet: siste redigering står, eller siden sier at den ikke er lagret. Et brev over ca. 30 000 byte (ca. 8 000 emojier) sendes uten `keepalive`, og siste redigering kan da gå tapt ved umiddelbar omlasting. Siden sier fra, og det er bevisst: to `keepalive`-kall over 64 KiB avvises av nettleseren.
    (5) For lang tekst: lim inn mer enn 10 000 tegn. Forventet: telleren og «Teksten er over 10 000 tegn. Kort den ned.» står ved feltet, teksten kuttes ikke, og fokus blir i feltet. Trykk stegindikatoren: byttet stoppes, feltet får fokus, og det kommer ingen «ikke lagret ennå» i tillegg. Etter omlasting står den sist lagrede teksten.
    (6) Uten JavaScript: slå av JavaScript og åpne steg 3. Forventet: «Kopier tekst» finnes ikke, «Lagre teksten» vises, og et trykk lagrer teksten og viser den igjen.
- source_spec: `spec-gh-34-rediger-og-kopier.md`
  summary: Midlertidig avvik: i stedet for den modale dialogen i story 3.4 spør steg 2 i siden før egenredigert tekst erstattes.
  evidence: Vedtatt av Helle 2026-12-01. Spørsmålet har «Behold teksten» (lenke til steg 3) og «Lag ny tekst» (knapp med `erstatt` bundet til tekstversjonen brukeren så). Story 3.4 bytter det mot dialogen med fokusfelle og Escape og gjenbruker serverregelen.
  status: Løst 2026-12-03 (#34, story 3.4, `spec-gh-34-endre-svar-og-teksttype.md`). Steg 2 viser dialogen «Erstatt teksten» (`makroer/dialog.html`, `static/dialog.js`), modal med `showModal()`. «Behold teksten» og Escape lukker den uten å forlate steg 2, og fokus går til «Lag tekst →». Uten JavaScript står dialogen i siden, og «Behold teksten» lukker den (`form method="dialog"`). Serverregelen er uendret.
- source_spec: `spec-gh-34-rediger-og-kopier.md`
  summary: Samordning mellom flere faner for teksten er ikke bygget. Sekvensen er per visning, så to faner mot samme tekst avviser hverandre med 409.
  evidence: Valgfritt etter AD-4 og holdt utenfor 3.3. Den fanen som får 409, viser lagret tekst med melding. Etter 409 lagrer JavaScript ikke flere endringer før siden lastes på nytt, og en oppdatering forkaster da det som ikke er lagret.
- source_spec: `spec-5-2-nettlesertest-kjerneflyt.md`
  summary: Kopiering av teksten og T-10 i steg 3 mangler i nettlesertestene.
  evidence: Begge avhenger av story 3.3 i PR #77, som ble merget 3.12 rett før #94. Legges til i nettlesertestene i en oppfølgings-PR. Eier: Elisabeth.
  status: Løst 2026-12-03 i oppfølgingen av 5.2 (`spec-5-2b-nettlesertest-steg-3.md`): kopiering tillatt og sperret, og T-10 i steg 3. Hver test feiler mot sin egen mutasjon.
- source_spec: `spec-5-2-nettlesertest-kjerneflyt.md`
  summary: Nettlesertestene kjøres ikke automatisk, fordi prosjektet ikke har CI.
  evidence: De er bevisst holdt utenfor `uv run pytest`, så en ren maskin uten nettleser kan kjøre standardtestene. Vernet er regelen i «Før PR» (README og epic-5-kontekst): PR-er som endrer `app/templates/` eller `app/static/`, kjører også nettlesertestene. Uverifisert alvorlighet: medium.

- source_spec: `spec-gh-37-skjermleser-feil-og-piler.md`
  summary: Statusmeldinger som vises etter en full sideinnlasting («Du ble logget ut etter 30 minutter uten aktivitet», «Eksempelet er lagt inn»), blir trolig ikke lest opp av skjermleser, av samme grunn som F-2.
  evidence: Funnet i KI-gjennomgangen av F-2-rettingen 2026-12-06. Det er informasjon, ikke feil, så «Feil: » i tittelen passer ikke. Ikke kontrollert med Skjermleser. Uverifisert alvorlighet: lav til medium. Kan kontrolleres ved å la økten utløpe og lytte på innloggingssiden.
  status: Delvis kontrollert 2026-12-06 (Elisabeth, Edge 157 og Skjermleser). «Eksempelet er lagt inn» leses opp etter sideinnlastingen, så den er ikke et funn. Utløpsmeldingen på innloggingssiden er ikke kontrollert.
- source_spec: none
  summary: `uv run --no-cache tests/testgrunnlag/kontroller.py` feiler på `main` med «Endret kilde: tests/fixtures/job-applications/README.md», fordi README-en til testparene ble endret med vilje i #27 og #56 etter at sjekksummen ble registrert i `kildegrunnlag.json`.
  evidence: Funnet 2026-12-06 da F-4 endret T-8-fasiten. Testdataene er uendret. Bare README-en avviker. Gruppa velger om sjekksummen skal registreres på nytt med begrunnelse, eller om README-en skal ut av kildekontrollen. Påvirker ikke `uv run pytest`. Alvorlighet: lav, men sensor kan kjøre kommandoen fra kontrollrapporten.

## Deferred from: code review of spec-gh-36-api.md (2026-12-05)

Fra gjennomgangen av PR #124. Alle punktene finnes også på `main` og er ikke innført av PR-en.

- source_spec: `spec-gh-36-api.md`
  summary: Eldre funn: CV uten blanklinje mistet «Python 3, 2020 Oslo kommune».
  evidence: På eldre main og e26ff4d ble slik datert erfaring feilaktig fjernet. Den nye konservative hvitlisten i PR #124 bevarer akkurat denne typen tydelig teknologierfaring, også uten blanklinje. Andre tvetydige erfaringslinjer kan fortsatt forsvinne, i tråd med dokumentert personvernvalg. Etter endringene 08.12 avventer ny pytest-kjøring.
  status: Tidligere eksempel rettet i PR #124, men ikke endelig merget eller fullverifisert per 08.12.
- source_spec: `spec-gh-36-api.md`
  summary: Et navn som bare følges av en telefonlinje, uten CV-tittel, adresse eller e-post, blir ikke gjenkjent. Navnet sendes da til modellen.
  evidence: `_cv_navn("Ola Nordmann\nTlf 91234567\n\nErfaring\nx")` gir `None` både på main og i PR-en. Alvorlighet: medium.
- source_spec: `spec-gh-36-api.md`
  summary: Flere kontaktformater fanges ikke.
  evidence: Telefonnummer uten etikett (`+47 912 34 567`), adresse uten komma eller over to linjer, `Tel`, `Mob.`, `Fødselsnummer` uten kolon, `CV – Ola Nordmann`, og navn i en annen kasus i brødteksten fordi `str.replace` skiller mellom store og små bokstaver. Alvorlighet: medium.
- source_spec: `spec-gh-36-api.md`
  summary: Kvadratisk backtracking i `_POSTADRESSE`.
  evidence: En linje på 10 000 sifre tar omtrent 3,4 s per kall til `_grunnlag` (3,45 s på main og 3,44 s i PR-en). Den kan holde en arbeidstråd opptatt. Alvorlighet: medium.
- source_spec: `spec-gh-36-api.md`
  summary: Personvernheuristikken i CV-rensingen er ikke dokumentert som en beslutning.
  evidence: Den tidligere løsningen brukte et unntak for postnumre 1900–2099. Det er fjernet i PR #124: Elisabeth anbefalte personvern først i review av #125, og Helle støttet beslutningen i review av #124 den 7.12.2026. Adresselignende linjer fjernes uansett postnummer, med et smalt unntak for tydelig datert teknologierfaring. Noen legitime erfaringslinjer vil dermed gå tapt, for eksempel «Kotlin 1, 2021 Oslo kommune» og «Prosjektleder 2, 2019 Bergen». Dette er et dokumentert, bevisst kompromiss. Den formelle beslutningen bør i tillegg føres i gruppas endelige planleggingsdokumenter.
  status: Beslutningsgrunnlag dokumentert i review og spec per 08.12; formaliseres ved endelig PRD-/arkitekturgjennomgang.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-5-installasjonstest-runde-2.md`
  summary: Rett README for A2 (PDF-ene til testparene i `tests/testgrunnlag/pdf/` med full sti og lenke) og M1 (uklar setning om T-8/T-9 i punkt 2 under «Testdata i mock-modus»), på egen gren med issue og PR.
  evidence: Installasjonstest runde 2 (09.12.2026, `bebdbb9`): testansvarlig fant ikke PDF-ene, og punkt 2 var uklart. Se testrapport.md, Runde 2.
- source_spec: `_bmad-output/implementation-artifacts/spec-5-5-installasjonstest-runde-2.md`
  summary: Sjekk om README sier før oppstart at mock-modus ikke trenger `.env` (konfigurasjonsraden i del 1 er «Ikke registrert» i begge runder).
  evidence: Testansvarlig kunne ikke svare i ettertid; NFR-7-feltet er bare delvis fylt ut.
