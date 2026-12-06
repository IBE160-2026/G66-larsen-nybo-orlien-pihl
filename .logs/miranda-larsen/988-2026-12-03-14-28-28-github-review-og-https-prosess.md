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

## 2026-12-04 kl. 22:30 — Miranda Larsen

### Oppgave

Følg opp Elisabeths to påkrevde testendringer i PR #99 og kjør de tre avtalte kontrollene lokalt. Første del av økten stoppet før commit og push. I oppfølgingen ba brukeren om å committe testfilen sammen med denne loggen, pushe grenen og bekrefte at PR #99 viser committen og fortsatt er åpen.

### Plan

- Leste den siste PR-gjennomgangen og opprettet et eget worktree i `.venv/pr99-https`. Bekreftet grenen `miranda-38-isolert-https-prosess` på `6c39878eb8a98fda622a65a2846baf1138ad5902` før redigering.
- Brukte den eksisterende falske HTTPS-tilkoblingen og den falske arbeidsfunksjonen, slik at kontrollene kan kjøres uten en ekte API-nøkkel eller nettverkskall.
- Kontrollerte diffen med `git diff --check`. Avgrenset committen til testfilen og sesjonsloggen etter brukerens instruks.

### Resultat

- `tests/test_https_prosess.py` sjekker nå `api.openai.com`, `ssl.CERT_REQUIRED` og `check_hostname is True` i den falske tilkoblingen. En parametrisert test krever `ValueError` for `0`, `31` og `float("nan")`.
- `uv run --locked pytest tests/test_https_prosess.py -q` ga 9 bestått på 5,50 sekunder uten advarsler. Den første testkjøringen stoppet ved oppsett på grunn av tilgang til Windows’ midlertidige mappe. De vellykkede kontrollene brukte offline-modus og lokale cache- og tempmapper.
- `uv run --locked ruff check tests/test_https_prosess.py` besto.
- `uv run --locked ruff format --check tests/test_https_prosess.py` besto. Én fil var allerede formatert.
- Full testpakke og mutasjonstester ble ikke kjørt i denne økten.

### Åpne punkter

- De bredere kontrollene for #38 står allerede i `issues.md`.
