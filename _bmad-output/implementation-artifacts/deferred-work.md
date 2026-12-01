- source_spec: spec-gh-28-felles-mal-og-css.md
  summary: Handlingslinjen skal aldri dekke fokusert innhold, heller ikke flerlinjefelt (CV, annonse, brev, svar). Løses med JavaScript i #31, #33 og #34.
  evidence: EXPERIENCE.md krever det, men Chromium ruller et flerlinjefelt bare til markøren. Ved Tab ble opptil 192 av 358 px dekket, og 28 av 96 px i et kort svarfelt, aldri hele feltet. JavaScript er utenfor #28. Utsettelsen er vedtatt av Helle 2026-11-26.
  status: Løst for CV- og annonsefeltet i #31 (`app/static/handlingslinje.js`, 2026-11-30). Brevet (#34) gjenstår.
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Gruppa velger skjermlesertekst for et åpent punkt i huskelisten som ikke er et krav (tom sirkel), og EXPERIENCE.md oppdateres før #31 og #34 bruker det.
  evidence: DESIGN.md har tom stiplet sirkel for slike punkter, men EXPERIENCE.md har bare «Dokumentert», «Mangler dokumentasjon» og «Gjort». «Kopier teksten» høres da ut som et råd. Alvorlighet medium (granskning BH13).
  status: Løst 2026-11-30 (#31). Teksten er «Gjenstår» (valgt av Helle), og EXPERIENCE.md er oppdatert.
- source_spec: `spec-gh-28-felles-mal-og-css.md`
  summary: Vurder om brevarket skal ha synlig kant, i DESIGN.md og i #34 eller #37.
  evidence: Koden følger DESIGN.md. Kort mot papir er omtrent 1,1:1, og DESIGN.md bruker ellers `feltkant` der en kant viser at noe kan fylles ut (granskning BH10).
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
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Svarene i steg 2 lagres ikke, så de forsvinner ved navigering og sideoppdatering. Må løses med story 1.8 og 2.8 før «Lag tekst» (#34) kan bruke dem.
  evidence: Lagring av svar er holdt utenfor #31. Svarfeltene kan fylles ut, og siden varsler etter #70 om at svarene ikke lagres. Det samme tapet gjelder tekst i steg 1 som ikke er sendt når brukeren følger en lenke.
  status: Svarlagring i steg 2 er implementert i serverøkten med automatisk lagring og vanlig skjema som reserve. Uinnsendt tekst i steg 1 gjenstår som eget punkt.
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
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: `test_steg_2_overskriftsfokus_…` og andre tester i `tests/test_gap_analyse.py` kaller `create_app()` uten innstillinger og leser lokal `.env`.
  evidence: Kommer fra PR #51 og #59. Prøvd 2026-11-30: med `SUPERSOKER_MODE=api` uten nøkkel i `.env` feiler 12 tester. `tests/conftest.py` peker databasen til en midlertidig fil, så den vanlige databasen røres ikke (G10, B16).
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Avvik fra AD-2 og NFR-1: lenkene mellom stegene teller ikke som aktivitet og flytter ikke fokus til `h1`. Skriving uten innsending teller heller ikke.
  evidence: `GET` kan ikke skilles fra sideoppdatering. Økten kan utløpe mens brukeren leser eller skriver. Vurderes med story 1.8 (G11, B11).
  status: Delvis løst 2026-12-01 (#35). Stegindikatoren lenker med `?via=steg`. `app/stegnavigasjon.py` registrerer aktivitet, gir overskriften fokus og omdirigerer (303) til adressen uten parameteren, så en sideoppdatering ikke teller. Testet i `tests/test_stegnavigasjon.py`. Knappen «← Til CV og annonse» i steg 2 bruker samme parameter. Gjenstår: skriving uten innsending teller ikke (story 1.8), og tilbakeknappen i steg 3 (#34).
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: «Prøv igjen» etter ugyldig modellsvar og deaktivert «Analyserer …» under analysen er ikke bygget.
  evidence: EXPERIENCE.md krever begge. De hører til story 1.9 (PR #64) (B12).
  status: Delvis løst 2026-12-01 (PR #70). «Prøv igjen» vises etter ugyldig modellsvar og adapterfeil, og adapterfeilen er testet i `test_adapterfeil_gir_trygg_melding_og_eksplisitt_retry`. Sluttkontrollen av #66 la til deaktivert «Analyserer …» med statusregion og «Prøv igjen» ved tidsavbrudd. Forløpet er verifisert med styrt modelltest og tastatur i nettleser.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Steg 2 sier ikke på siden at svarene går tapt, og «Lag tekst» er deaktivert uten forklaring.
  evidence: Alvorlighet medium (B13). Forsvinner når lagring (story 1.8 og 2.8) og steg 3 (#34) er bygget. Er de ikke ferdige før levering, trengs et varsel.
  status: Delvis løst 2026-12-01 (PR #70). Steg 2 sier nå at svarene ikke lagres eller brukes, når analysen har krav som mangler dokumentasjon. Varselet og hjelpeteksten dekkes nå av regresjonstest i begge visningsmoduser. Ved innføring av svarlagring ble teksten oppdatert til å forklare lagring i aktiv økt og at svarene foreløpig ikke brukes i søknadsteksten. «Lag tekst» kommer fortsatt i #34.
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
  status: Løst for analysen i steg 1 2026-12-01 (PR #70): modellgrunnlaget er uforanderlig, og økt og revisjon sjekkes før resultatet publiseres. Testet i `test_sent_modellsvar_kan_ikke_publiseres`. «Lag tekst» (#34) gjenstår.
- source_spec: spec-pr64-operasjoner.md
  summary: Samordne adapterens tidsavbrudd med fristen for operasjonen og duplikater som venter.
  evidence: Den eksisterende operasjonsfristen forkaster svar ved retur, mens et pågående adapterkall og ventende duplikater har egne ventetider.
