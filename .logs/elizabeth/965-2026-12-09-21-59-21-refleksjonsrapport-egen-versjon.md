# Refleksjonsrapport: egen versjon med egne ord

## 2026-12-09 kl. 21:59 — Elisabeth Kirkeland Orlien

### Oppgave
Gruppa har avtalt at alle skriver alle punktene i refleksjonsrapporten med egne ord, og at versjonene slås sammen til slutt. Elisabeth ville ha hjelp på vei: et skjelett etter malen, og gjennomgang punkt for punkt uten at KI skriver teksten.

### Plan
- Bruke den utdelte malen (`reflection-report-template.md` i Nedlastinger) og overskriftene i den felles rapporten.
- Lage en egen arbeidsfil på en ny branch i arbeidstreet utenfor OneDrive (`C:\Users\janso\g66-refleksjon`).
- Under hvert punkt: spørsmålene fra malen, ordbudsjett (ca. 4 500 ord totalt) og stikkord med kilder fra repoet, som slettes før sammenslåingen.
- Elisabeth skriver. KI sjekker fakta, teller ord og foreslår språkrettinger, og markerer eventuelle innholdsforslag som «[KI-forslag]».

### Resultat
- Branch `refleksjon-elisabeth-egen-versjon` fra `main` (`7512489`), fil `docs/refleksjonsrapport/elisabeth.md`. Pushet til GitHub.
  - `dff9874`: skjelett med malens spørsmål, ordbudsjett og stikkord.
  - `ad5fd3c`: Elisabeths 7.4 (498 ord) kopiert inn fra `refleksjon-7-4-elisabeth` (`3bc6cac`), uten UTKAST-merket.
  - `80dd842`: 2.1 skrevet av Elisabeth (91 ord). Målgruppen («studenter») og skillet mellom manglende dokumentasjon og manglende kompetanse ble kontrollert mot PRD §1–2.
  - `58e40aa`: 2.2 skrevet av Elisabeth (273 ord). KI foreslo innhold om Git og KI-bruk, markert som [KI-forslag]. Elisabeth skrev det om med egne ord og la selv til vurderingen av review-regelen (sikkerhetsnett, men venting) og BMAD-avsnittet. På hennes ønske rettet KI til slutt «enig» til «enige», «Etter den» til «Etter at den», og la inn tomme linjer mellom avsnittene.
- Arbeidsfordelingen fra 23.11. (foreslått av Claude, godtatt av gruppa, issues #21–#42) er kontrollert mot loggen `989-…-arbeidsfordeling.md`.

- Avslutning av kvelden: #156 godkjent etter at Miranda fjernet dagsstatusen (`966cf51`). #114 (story 5.3), godkjent av Miranda, merget av Elisabeth (`3c49943`). Miranda valgte alternativ A i #38 og laget #160 (sperret lokal CLI for ett kontrollert modellkall, 434 linjer). Review er bedt fra Elisabeth.
- Review av #160 tatt samme kveld: godkjent med krav om `uv run ruff format .` før merge. Slått sammen med `main` (`3c49943`): de nye testene 6 bestått og 1 hoppet over (symlenke på Windows), hele suiten 1005 bestått og 9 hoppet over, `ruff check` uten feil, `ruff format --check` feiler på én linje i `tests/test_ett_ekte_kall_cli.py`. Små kommentarer: dobbel `kontroller_forste_kall`, miljøvariabler for modus og modell kan overstyre `.env`, utskrift av analysen i strid med testjournalen, og README-lenke. Godkjenningen gjelder koden, ikke autorisasjon av kallet. (uv-installasjonen i midlertidig arbeidstre krevde `UV_LINK_MODE=copy`.)

### Åpne punkter
- Fortsett med 2.3 Teknologi og verktøy. Deretter 2.4, 3, 4, 5, 6, 7.1–7.3, og til slutt oppdatering av 7.4.
- Commit `3bc6cac` på `refleksjon-7-4-elisabeth` (nedkorting av 2.2–3.3 og funnene fra 6.12.) er ikke pushet.
