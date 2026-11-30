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
  evidence: Lagring av svar er holdt utenfor #31. Mock-hjelpeteksten sier «Svaret brukes bare i denne søknaden», og feltet ser ferdig ut. Det samme gjelder tekst i steg 1 som ikke er sendt når brukeren følger en lenke.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Når en ekte modelladapter kobles til (epic 4), må kallet kjøres utenfor hendelsesløkka, økt og revisjon sjekkes på nytt før analysen publiseres (AD-4, PR #64), og leverandørfeil få egne meldinger.
  evidence: «Analyser kravene» kaller adapteren synkront. Det holder for mock, som svarer lokalt. Bare `UgyldigAnalyse` og manglende adapter håndteres.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Stillingstittel og arbeidsgiver har ingen egen lengdegrense. Gruppa bør velge en før feltene sendes til en språkmodell.
  evidence: Bare mottaksgrensen på 2 500 000 byte begrenser dem. Verken PRD-en eller spesifikasjonen setter en grense.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Tidsbudsjettet for PDF-lesing kan ikke avbryte én tung side.
  evidence: Budsjettet sjekkes mellom sidene. Filgrensen, sidegrensen og pypdfs egne dekomprimeringsgrenser begrenser skaden. En hard grense krever uttrekk i en egen prosess.
