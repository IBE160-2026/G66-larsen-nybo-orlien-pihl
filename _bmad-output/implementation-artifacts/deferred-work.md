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
  summary: Koble steg 1 til gap-analysen etter at PR #59 er merget (beslutning 1 i spesifikasjonen). PR-en for #31 er ikke ferdig før dette er gjort.
  evidence: PR #59 var godkjent, men umerget og i konflikt 2026-11-30. I dag lagrer et gyldig andre «Analyser kravene» bare inndataene og viser steg 1 igjen.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Midlertidig avvik fra AD-4, som gjelder fra koblingen bygges. Steg 1 låses ikke, og fram til story 3.5 forkastes analysen når CV, annonse eller stilling faktisk endres.
  evidence: Besluttet av Helle 2026-11-30. Låst steg 1 og dialogen «Endre CV eller annonse» hører til story 3.5. Uendret grunnlag skal ikke gi nytt kall.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Bytt det innebygde skriptet for handlingslinjen i `steg_2.html` med `static/handlingslinje.js` etter PR #59.
  evidence: Skriptet finnes midlertidig to steder. `steg_2.html` er ikke endret i #31 for å unngå konflikt med PR #59.
- source_spec: `spec-gh-31-cv-og-annonse.md`
  summary: Tidsbudsjettet for PDF-lesing kan ikke avbryte én tung side.
  evidence: Budsjettet sjekkes mellom sidene. Filgrensen, sidegrensen og pypdfs egne dekomprimeringsgrenser begrenser skaden. En hard grense krever uttrekk i en egen prosess.
