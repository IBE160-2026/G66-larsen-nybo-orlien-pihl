# Designmerknad om luft i base.html

## 2026-12-10 kl. 11:01 — Helle Hoggen Nybø

### Oppgave
Sjekke merknaden fra designsjekken (impeccable, regelen `cramped-padding`) om for lite luft inni en boks i `app/templates/base.html`. Hvis den stemmer, skulle den rettes på en egen gren.

### Plan
- Kjøre `impeccable detect` på `app/templates/base.html` for å finne elementet merknaden gjelder.
- Sammenligne med CSS-en i `app/static/stil.css` på `origin/main`.
- Bekrefte i den ferdige siden: sjekke ut `origin/main` i en midlertidig worktree, starte komponentsiden (`uv run python -m tests.komponentside`) og kjøre detect mot `http://127.0.0.1:8001/komponenter`.

### Resultat
- Merknaden gjelder `.handlingslinje` («children flush against bg on all sides»), ikke mock-stripen som loggen [felles-mal-og-css](995-2026-11-26-12-17-24-felles-mal-og-css.md) gjettet på. Mock-stripen har 7 px luft over og under. Regelen krever minst 4,2 px ved 14 px tekst, så den er innenfor.
- Merknaden er falsk. Detektoren leste den rå Jinja-malen, der handlingslinjen bare inneholder `{{ handlingslinje_blokk }}`. På main har `.handlingslinje-innhold` `padding-block: 16px` og `padding-inline: var(--marg)` (24 px, 40 px på brede skjermer) via `.bredde`.
- Detect mot den ferdige komponentsiden, med handlingslinjen synlig, ga ingen `cramped-padding`. De andre funnene der (kort i kort, kursiv seriff, papirfarge) gjelder testmalen eller tidligere vedtak og hører ikke til denne oppgaven.
- Ingen gren laget og ingen kode endret. Den midlertidige worktreen er fjernet og serveren stoppet.

### Åpne punkter
- Avgjør om det falske `cramped-padding`-funnet for `.handlingslinje` i `base.html` skal legges som unntak i `.impeccable/config.json` (på egen gren), så designsjekken slutter å melde det.
