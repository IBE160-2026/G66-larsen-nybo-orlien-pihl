# Claude Code-helsesjekk

## 2026-12-03 kl. 13:30 — Helle Hoggen Nybø

### Oppgave
Kjøre `/doctor`: kontrollere at Claude Code-oppsettet er i orden, og rydde i det som koster kontekst uten å bli brukt.

### Plan
- Lesesjekker først: installasjon og versjon, at innstillingsfilene kan leses, frontmatter i skills, bruk av skills og plugins siste 30 dager (50 økter), hook-tider, avviste kommandoer og CLAUDE.md.
- Én samlet rapport og to spørsmål: ett om opprydding og ett om tillatelser. Endringer bare etter godkjenning.

### Resultat
- Installasjonen er frisk: én native installasjon, 2.1.335, som er nyeste på latest-kanalen. Innstillingsfilene kan leses, og frontmatter i skills er gyldig.
- `.claude/settings.local.json` er opprettet. Den er gitignorert og gjelder bare denne maskinen. `skillOverrides` slår av 27 BMAD-skills som ikke er brukt på 30 dager: cis-*, agent-*-personaene og planleggingsskills som brainstorming, prfaq, spec og product-brief. Det sparer ca. 1,6k est. tokens per forespørsel. bmad-code-review, -retrospective, -sprint-planning, -correct-course, -qa-generate-e2e-tests og -architecture er beholdt til sluttfasen. Fila slettes for å angre.
- `~/.claude/settings.json`: `env.CLAUDE_CODE_SUBAGENT_MODEL = "sonnet"`, fordi general-purpose-subagenter fra BMAD-skillene sto for 45 % av forbruket på Opus, og `permissions.defaultMode = "auto"`. Sikkerhetskopi av den gamle fila: `~/.claude/settings.json.bak-doctor`.
- Slettet `~/.local/bin/claude.exe.old.*` (419 MB), en rest etter oppdateringen 2.12.
- Ingen repo-filer er endret, og CLAUDE.md er beholdt som den er. Ingen nye tillatelsesregler, fordi det ikke fantes gjentatte avvisninger.
- Oppfølging (13:37): SessionStart-hooken kommer fra `pbakaus/impeccable` på GitHub, ikke fra gruppa. For mappa `.impeccable/` er grenen `impeccable-config` laget fra `origin/main`. Commit `fa3c8ec` versjonerer `config.json` (unntakene for designsjekken med begrunnelser), legger `hook.cache.json` i `.gitignore` og nevner fila i mappestrukturen i README. PR #98 venter på gruppas godkjenning. `config.json` er lagt tilbake som usporet fil på denne grenen, så pluginet beholder unntakene.
- Loggen ble først committet og pushet på `gh-34-endre-svar-og-teksttype` (PR #97), men handler ikke om story 3.4. Den er flyttet hit til `impeccable-config` (PR #98) med cherry-pick og fjernet fra #97 med force-push. Det var Helles valg.
- Bare lokalt oppsett, ikke ført i issues.md:
  - Kjør `/mcp disable "claude.ai Claude Docs"` selv. Koblingen er ubrukt.
  - SessionStart-hooken i impeccable-pluginet når tidsgrensen på 5 s ved hver oppstart. Meld fra til utgiveren.
  - Automatiske oppdateringer er av (`autoUpdates: false`). Kjør `claude update` innimellom.

### Åpne punkter
Ingen.
