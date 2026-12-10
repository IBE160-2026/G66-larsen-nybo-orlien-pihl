# B1-vedtak i planleggingsdokumentene

## 2026-12-10 kl. 16:14 — Helle Hoggen Nybø

### Oppgave
Helle ba Claude utdype review-punktet «Dokumenter B1-beslutningen fra PR #124 (hvitliste) i planleggingsdokumentene». Etterpå skulle beslutningen føres inn på grenen `fix/review-smating`, som er laget for småting fra reviews.

### Plan
- Leste PR #124 (beskrivelse og kommentarer), `spec-gh-36-api.md`, PRD §9, AD-5 og risikotabellen i arkitekturen, og `_TYDELIG_ERFARING` i `app/models/api.py`.
- Forklarte hva B1 er, hvorfor det svekker kriterium 1 at valget bare står i PR-kommentarer og en spec, og hvor det bør føres.
- Helle rettet forslaget: Pihl er ikke en del av gruppa og skal ikke nevnes, og arbeidet skal gjøres på denne grenen og ikke på en ny.

### Resultat
Commit `67f4753` på `fix/review-smating`:
- `prd.md` §9: vedtak 19. Adresselignende linjer fjernes fra CV-en før API-kall, uansett overskrift og postnummer. Bare tydelig datert teknologierfaring beholdes, og tapte erfaringslinjer er en kjent begrensning. Avsnittet under tabellen sier hvem som besluttet: Elisabeth i #125, Miranda implementerte, og Helle støttet i #124 7.12.
- PRD-ens `.memlog.md`: begrunnelse med Helles opprinnelige forslag (unntak for 1900–2099), hvorfor det ble forkastet, og eksempler på linjer som fjernes.
- `ARCHITECTURE-SPINE.md`: AD-5 beskriver rensingen og viser til vedtak 19. Risikotabellen har fått en ny rad om tapte erfaringslinjer, med tiltak.
- Arkitekturens `.memlog.md` og `spec-gh-36-api.md` (linje 103) viser til vedtak 19.
- Lukket punktet fra 2026-12-07 i `issues.md`.

Ingen kode er endret, så det er ikke kjørt tester.

### Åpne punkter
Ingen.
