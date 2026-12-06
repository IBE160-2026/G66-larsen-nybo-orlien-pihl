# Story 5.3: manuell kontroll og rettinger

## 2026-12-06 kl. 10:57 — Elisabeth Kirkeland Orlien

### Oppgave
Gjennomføre sjekklisten M-1–M-19 for story 5.3 (#37) i Edge med Skjermleser, føre resultatet i testrapporten og rette det som ble funnet. Elisabeth ba også om flere oppgaver mens hun ventet på review, om råd om å slå sammen logger, og om en gjennomgang av refleksjonsrapporten.

### Plan
- M-1–M-15 manuelt i Edge 157 med Skjermleser. M-15-tekstene hentet med Playwright-skript og vurdert av Elisabeth. M-16–M-19 kontrollert med skript i Chromium, med lagringen holdt igjen.
- Resultatene og funnene ført i testrapporten på branchen til #114.
- F-2 og F-3 rettet med `bmad-build` (oneshot): [spec-gh-37-skjermleser-feil-og-piler.md](../../_bmad-output/implementation-artifacts/spec-gh-37-skjermleser-feil-og-piler.md), med uavhengig KI-gjennomgang (Blind Hunter).
- F-4 som PRD-vedtak 18. Kildekontrollen for testgrunnlaget rettet (valg A: README-en tas ut av kontrollen).

### Resultat
- **#114** (f27ee7e): M-1–M-5 og M-8–M-14 OK, M-16–M-19 OK med skript, M-7 kan ikke vurderes i mock. Nye funn:
  - F-2: feil etter innsending leses ikke opp, fordi `role="alert"` ikke leses opp ved sideinnlasting.
  - F-3: pilene i knappenavnene er ikke skjult for skjermleser.
  - F-4: to tomtilstander sier ikke hva brukeren kan gjøre videre.
- **#134** (branch `gh-37-skjermleser-feil-og-piler`, 217766d..05d3431, reviewer Miranda):
  - «Feil: » settes foran sidetittelen når siden viser en feil fra serveren (`feil_i_tittel` i `base.html`).
  - Pilene ligger i `aria-hidden`.
  - Skriptene i steg 1 og 2 bruker `replaceChildren`, så pila ikke blir lesbar igjen.
  - Feil i KI-kode funnet i gjennomgangen: steg 1-skriptet gjorde pila lesbar ved `pageshow`. Rettet og mutasjonstestet.
  - Nettlesertestene for dialogene var ustabile på `main` (1 av 5 kjøringer). De venter nå på `:modal` (8 av 8 består).
  - Elisabeth bekreftet rettingen med Skjermleser, og det er notert i en kommentar på PR-en. «Eksempelet er lagt inn» blir lest opp, så den er ikke et funn.
  - 875 tester og 9 nettlesertester består.
- **#135** (branch `gh-37-f4-tomtilstander`, reviewer Helle):
  - Vedtak 18 i PRD-en, med begrunnelse i `.memlog.md`.
  - Nye tekster i `EXPERIENCE.md`, epics, `app/gap_analyse.py` og T-8-fasiten.
  - Ny test: tomtilstandene står ordrett som i meldingstabellen. 878 tester består.
- **#136** (branch `gh-37-kildekontroll-uten-readme`, dd22b5c, reviewer Miranda):
  - `kontroller.py` feilet på `main` på sjekksummen for README-en til testparene. Nå sjekkes bare de 12 datafilene.
  - En endret CV-fil avvises fortsatt. Kontrollen består også sammen med #135.
- **Logger:** Elisabeth anbefalt å ikke slå sammen eksisterende logger, fordi det bryter lenker og gir inntrykk av dokumentasjon i etterkant. Heretter skal hun ha én loggfil og én logg-PR per økt.
- **Refleksjonsrapporten** (#86, Mirandas versjon), dette må gjøres:
  - Utdatert: status i 2.1 (04.12, #99 og 5.3), 2.4 fase 3 (valget ble tatt 23.11, PR #19 og vedtak 15) og 2.4 fase 7 (5.3 er gjennomført).
  - Mangler: 3.2 finnes ikke (nummereringen hopper fra 3.1 til 3.3), og to [FYLL INN]-felt i 2.2 og 3.1.
  - Nye eksempler til 3.3 og 4.2 (fra i dag): F-2 viser at automatiske tester ikke er nok. F-3 viser at KI-gjennomgang fant feil i KI-kode. Den ustabile testen fantes også på `main`. F-4 viser at plandokumentene oppdateres.
  - Statusene i 2.1 og 2.4 oppdateres til slutt, etter #38.
- **Etter at loggen ble skrevet:** Helle godkjente #131 og #135, og begge er merget.
  - Helles tre forslag i #135 ble tatt med før merge: «Velg hva slags tekst du vil ha», samme ord som valget i steg 2, ført i `.memlog.md`. Kontrollskriptet sjekker hele T-8-teksten. Overflødig assert er fjernet.
  - Prøvd sammen med #136: kontrollen består, og en feil T-8-tekst avvises.
  - En stash midt i en prøvesammenslåing tok med seg filer fra #136. Disse ble tilbakestilt for hånd før commit.
  - Konflikten i `deferred-work.md` i #134 er løst ved å beholde begge punktene (878 tester består).

### Åpne punkter
- Når #134 og #114 er merget: før F-2 og F-3 som rettet i testrapporten. F-4 kan føres som rettet nå (#135 er merget). Når #118 er rettet og merget: F-1. Ta så #114 ut av utkast.
- Kryss av kildekontroll-punktet i `deferred-work.md` når #136 er merget.
- Meldingen om utløpt økt på innloggingssiden er ikke kontrollert med Skjermleser (utsatt i `deferred-work.md`).
- Refleksjonsrapporten: skriv eget designbidrag i 2.2 og 3.2 (samarbeid), og legg inn eksemplene fra i dag, etter at #86 er merget.
