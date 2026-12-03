# GitHub-gjennomgang og isolert HTTPS-transport

## 2026-12-03 kl. 14:28 — Miranda Larsen

### Oppgave

Kontrollere reell status for Supersøker og gå videre med oppgavene Miranda har ansvar for, uten å kutte vedtatt V1-omfang eller aktivere betalte modellkall før sikkerheten er verifisert.

### Plan

- Kontrollerte åpne og nylig mergede PR-er, issues, sprintstatus og gjeldende arbeidsfordeling.
- Utførte uavhengig kode-/diffgjennomgang av Helles PR #97 opp mot story 3.4.
- Startet første avgrensede del av #38 på egen gren fra `main`: en isolert HTTPS-prosess som ikke er koblet til appen.
- Lagde fiktive regresjonstester og kontrollerte kildefilene før publisering.

### Resultat

- **Review:** Publiserte `APPROVE` for Helles PR #97 på commit `7017690`; kontroll av modal, tekstgrunnlag, serverbekreftelse og rapporterte tester. Helle eier merge. De 792 pytest og 5 nettlesertestene var forfatterens rapporterte resultater; de ble ikke kjørt av Miranda her.
- **Transportkode:** `app/models/https_prosess.py` på grenen `miranda-38-isolert-https-prosess`, start fra `main` `42415ec`. Fast HTTPS-vert/rute, TLS-verifisering, én POST uten automatisk retry/redirect, maks 100 000 svarbyte og underprosess som termineres ved tidsfrist eller heng.
- **Tester:** `tests/test_https_prosess.py` med fiktive data og ingen ekstern trafikk. Seks isolerte tester besto lokalt på Linux/Python 3.13.5 med minimal `Modellresponsfeil`-stub. Git-blob-hashene for begge filene på GitHub ble sammenlignet med de lokalt testede filene og var identiske. Dette er **ikke** resultat fra fullstendig prosjektmiljø.
- **Spec:** `spec-gh-38-https-prosess.md` beskriver at komponenten er inaktiv og ikke oppfyller hele #38.
- Ingen ekte API-nøkler, betaling, anrop eller modelltester. Ingen merge av andres PR-er.

### Åpne punkter

- Før komponenten kan tas i bruk: full `uv run pytest` og Ruff, uavhengig review og Windows-/Linux-test av `spawn` og prosessopprydding. Simulert heng er ikke en faktisk DNS-test.
- #38 trenger fremdeles sikker terminaloppstart med AD-6-prosesslås i hele serverens levetid, godkjent modell, pris-/tokenvalidering, kostnadsavstemming og eksplisitt kontrollert tilkobling av HTTPS-transport.
- Gjennomfør PRD §8 med fire testpar, begge tekstvalg og tre påfølgende beståtte runder, dokumentert innenfor 100 kr. Mock-tester erstatter ikke ekte modelltest.
