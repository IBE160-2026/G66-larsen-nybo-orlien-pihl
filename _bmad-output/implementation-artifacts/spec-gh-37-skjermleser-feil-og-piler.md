---
title: 'Skjermleser: feil i sidetittelen og skjulte piler (F-2 og F-3 fra story 5.3)'
type: 'bugfix'
created: '2026-12-06'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Den manuelle kontrollen i story 5.3 (#37, Edge 157 og Windows Skjermleser, 2026-12-06) fant to feil. F-2: feil som vises etter at et skjema er sendt, leses ikke opp. Siden lastes på nytt, og `role="alert"` leses bare opp når meldingen settes inn i en side som allerede er lastet. Skjermleseren leser sidetittelen og toppen av siden. Dette bryter NFR-1 og UX-DR20. F-3: pilene → og ← i knappe- og lenkenavnene «Analyser kravene →», «← Endre CV eller annonse», «Lag tekst →» og «← Endre svar eller tekstvalg» er ikke skjult for skjermleser (UX-DR20).

**Approach:** F-2: når en side vises med en feil fra serveren, starter sidetittelen med «Feil: », for eksempel «Feil: Logg inn – Supersøker». Sidetittelen er det første skjermleseren leser når siden lastes, og dette er det kjente mønsteret fra offentlige tjenester (WCAG 3.3.1). Fokus går som før til feilen. F-3: pilene legges i `<span aria-hidden="true">`, så det tilgjengelige navnet er uten pil.

</frozen-after-approval>

## Implementation Notes

- Valg (bruker merker det ikke direkte): prefikset er fast «Feil: » foran den vanlige tittelen. Feilteksten tas ikke med i tittelen, fordi én side kan ha flere feltfeil samtidig, og fokus allerede går til den første feilen.
- `base.html` leser variabelen `feil_i_tittel`, som hver side setter på toppnivå, slik `aktivt_steg` allerede gjøres.
- Endret: `base.html` (prefikset), `logg_inn.html`, `opprett_konto.html`, `csrf_feil.html`, `steg_1.html`, `steg_2.html`, `steg_3.html` (`feil_i_tittel` og pilene), `app/routes/steg_2.py` (sender `har_feltfeil` til malen, så et lagret svar over grensen også gir «Feil: »), README (malmønsteret og tabellen).
- Skriptene i steg 1 og 2 satte knappeteksten tilbake med `textContent` ved `pageshow`, og `pageshow` kjører også når siden lastes første gang. Da ble pila vanlig tekst igjen. Nå tar skriptene vare på barnenodene og bruker `replaceChildren`.
- Tester: «Feil: » i tittelen for innlogging, registrering, CSRF, steg 1 (feltfeil, filfeil, modellfeil), steg 2 (svarfeil, svar over grensen, lagringsfeil) og steg 3 (grensefeil, utdatert, lagringsfeil). Uten feil er tittelen uendret. Nettlesertestene kontrollerer navnene «Analyser kravene», «Lag tekst» og «Endre svar eller tekstvalg» uten pil og tittelen etter feil i steg 1. Alle de nye testene feiler mot den gamle koden, og skriptrettingene er mutasjonstestet.
- Overraskelse: nettlesertestene for de to dialogene var ustabile allerede på `main` (1 av 5 kjøringer feilet). Serveren viser dialogen åpen før `dialog.js` har gjort den modal, og testen sjekket `:modal` én gang. Nå venter testen på det. 8 av 8 kjøringer består etterpå.

## Review Triage Log

- Skriptet i steg 1 gjør pila lesbar igjen ved `pageshow` — high, rettet (samme løsning som i steg 2, med nettlesertest og mutasjon).
- Ingen nettlesertest av navnene uten pil — medium, rettet for «Analyser kravene». «Endre CV eller annonse» dekkes av HTML-testen. Lenken settes ikke tilbake av noe skript.
- Lagret svar over grensen i steg 2 ga ikke «Feil: » — medium, rettet: ruten sender `har_feltfeil`.
- Statusmeldinger etter sideinnlasting — maybe-false, utsatt til `deferred-work.md`.
- Spesifikasjonen er tynn — false: dette er en «oneshot»-spec etter malen. Testrapporten oppdateres i #114.
- Epic-konteksten og sprint-status er uenige — false for denne PR-en: #131 setter 5.3 og 5.4 i sprint-status.
- README-eksempelet viste pila uten `aria-hidden` — low, rettet.
- Kommentaren i `base.html` hadde feil innrykk — low, rettet.
- Ingen test av at tittelen er uten «Feil: » i steg 1 og 3 — false: `test_steg_1_uten_feil` og `test_lag_tekst_gir_steg_3_med_overskriftsfokus_en_gang` sjekker den vanlige tittelen.
- `.en("span")` finner første span, ikke pila — low, avvist: knappene har bare én span.
