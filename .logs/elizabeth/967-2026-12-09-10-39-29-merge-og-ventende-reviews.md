# Merge av godkjente PR-er og reviews som venter på Elisabeth

## 2026-12-09 kl. 10:39 — Elisabeth Kirkeland Orlien

### Oppgave
Finne ut hva som venter på Elisabeth og stopper de andre, og merge de godkjente PR-ene #134, #136 og #143.

### Plan
- Hente PR-er der review er bedt fra Elisabeth, egne åpne PR-er og issues som er tildelt henne.
- Sjekke om Miranda har fulgt opp «changes requested» på #118.
- Merge de godkjente PR-ene med merge-commit, slik gruppa gjør ellers.

### Resultat
- #134 (F-2 og F-3) er merget av Elisabeth (`cf932c1`). #136 og #143 var allerede merget av Miranda kl. 09:31–09:32 (`79d698b`, `0ef2c12`).
- #118: Miranda har fulgt opp Elisabeths «changes requested» fra 4.12. med sju commits og en kommentar punkt for punkt 9.12., og venter på ny review.
- Review bedt fra Elisabeth, ingen review ennå: #138 (61 linjer, bare dokumentasjon), #147 (211), #152 (343) og #153 (169), alle for #38 (ekte modell).
- Punktet fra 8.12. om at #134 og #136 ventet på Miranda er lukket i issues.md.
- Ny review av #118: godkjent på GitHub. Alle fire punktene fra 4.12. er fulgt opp. Ingen rester av de gamle meldingene (`git grep`). #118 slått sammen med `main` (`cf932c1`) i et midlertidig arbeidstre: 989 bestått, 8 hoppet over, ruff uten feil, ingen konflikt. To små kommentarer: testnavnet lover «uten nytt modellkall» uten å sjekke det, og «eller starte i mock-modus» er tvetydig.
- Review av #147 og #152 (#38): begge slått sammen med `main` (`cf932c1`) gir 144 bestått og 8 hoppet over i de berørte testfilene, ruff uten feil. #147 fikk «be om endringer»: `app/offline_api_oppstart.py` er en test-hjelper med fiktiv nøkkel, modell og priser og bør ligge under `tests/`. #152 er godkjent med tre små kommentarer (sen import, privat `_tildel`, kode i `app/` som leser `tests/fixtures/`).
- Felles funn: ingenting i appen bruker `terminaloppstart`, `manuell_avstemming`, `forste_kall_kontroll`, `offline_api_oppstart` eller `enkeltkall` (ca. 800 linjer). #147 og #152 lager to ulike veier mot samme mål.
- Review av #138 (kontrolliste før ekte kall) og #153 (Terra-testjournal): begge godkjent. Fasiten i journalen stemmer med `fasit.json`, lenkene virker, og det er ingen konflikt. Kommentarer på #138: utdatert status for #147, unødvendige bankdetaljer og formuleringen «i samtalen». Kommentar på #153: journalen planlegger 36 operasjoner, men koden i #152 kan bare kjøre én analyse av P01, og 36 × 366 øre går over 100-kronersrammen.

### Åpne punkter
- Når #118 er merget: før F-1 som rettet i testrapporten og ta #114 ut av utkast.
- Gruppa må bestemme om #38 kjøres før 11.12. (én pilot eller ingen ekte kjøring). Hvis ikke, må PRD §8 (vedtak 4) få et dokumentert avvik, og PRD og README må si at modulene for ekte kjøring er forberedelse til senere, så de ikke leses som død kode.
