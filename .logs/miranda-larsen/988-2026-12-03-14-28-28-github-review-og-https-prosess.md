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

## 2026-12-07 kl. 14:58 — Miranda Larsen (etterført arbeid 5.–7. desember)

### Oppgave

Følge opp #38 med sporbare, isolerte sikkerhetsrettelser og tester før eventuell bruk av ekte språkmodell. Etterføre faktiske GitHub-resultater som ikke var innført i sesjonsloggen; dette er en retrospektiv oppsummering, ikke påstand om at alle handlingene ble utført samtidig.

### Plan

- Beholde falske modelltilkoblinger og fiktive CV-er i tester, og skille hver PR fra `main`.
- Følge opp uavhengige reviewfunn, kjøre målrettede og fulle Windows-tester med separat `--basetemp`, og kontrollere Ruff.
- Dokumentere kontrollert oppstart, låsing og budsjettsperre separat fra reell API-autorisasjon.
- Flette bare endringer som er gjennomgått etter gruppas regler.

### Resultat

- **PR #99 – isolert HTTPS-transport:** Elisabeth gjennomgikk og godkjente rettelsene. PR-en ble merget 6. desember; `main` fikk commit `953e24a`. Transporten er fortsatt **ikke** koblet til betalt oppstart.
- **PR #124 – CV-personvern:** rettet adresse- og navnerensing, også tvetydige linjer der personvernhensyn ble prioritert; Windows-kontroll av PR-branch på head `8f3ce49` ga **923 bestått, 8 forventede Unix-hopp**, og Ruff/formatering besto. PR-en er åpen og venter på Helles endelige uavhengige review; disse testtallene gjelder ikke `main`.
- **PR #122 – sperret mock-serveroppstart:** isolert serverlevetid og OS-prosesslås ble testet. Elisabeths review 7. desember krevde at appen fikk samme sperrede budsjett, samt en egen test av `main()`. Begge ble rettet i `app/main.py`, `app/terminaloppstart.py` og `tests/test_terminaloppstart.py` (head `0cf8ee6`). Windows: **5 målrettede tester besto; full suite 860 bestått og 8 Unix-hopp; Ruff besto; 3 filer formatert korrekt**. Elisabeth opplyste uttrykkelig at ny gjennomgang ikke var nødvendig dersom de to funnene ble rettet. Reviewen ble avsluttet med begrunnelse, og PR #122 ble merget 7. desember i `854193b`.
- **PR #137 – offline sperrematrise:** utvidet med tester for manglende pristak og budsjett. På branch `eb26088`: **5 målrettede og 892 fulle tester bestått, 8 Unix-hopp, Ruff besto**. Åpen, ikke merget og ikke godkjent av et annet gruppemedlem.
- **PR #139 – manuell simulert avstemming:** utkast som bygger på #122, med kun fiktive øre og sperret serverlevetid. **15 målrettede tester besto; full branch-kjøring 874 bestått og 8 Unix-hopp; Ruff besto**. Tildeling i denne teststrukturen er **ikke** lovlig å bruke som faktisk betalingsautorisasjon. Etter merge av #122 må grenen samordnes mot nyere `main` før videre review.
- **PR #138 – preflight:** egen kontrolliste før ekte modelltest, fortsatt utkast. OpenAI API-prosjektet hadde **5,00 USD forhåndsbetalt kreditt**, automatisk påfylling av og kvittering på **6,25 USD inkl. avgift** (oppgitt i issue #38); kroner må avstemmes i Teams. Ingen nøkkel er delt i Git, og **ingen ekte betalte modellkall er gjennomført**.

### Åpne punkter

- Helles gjennomgang av #124; uavhengig gjennomgang og samordning av #137/#139. Ingen av disse kan regnes som flettet fordi den lokale testen er grønn.
- Ekte #38 krever sikker og eksplisitt kobling av godkjent transport, kontrollert modell/pris/tokenramme, avstemming, dokumentert personverngjennomgang og gruppeautorisasjon før første betalte kall.
- Installerbar mock-versjon, manuelle tilgjengelighetstester og full testserie mot ekte modell må dokumenteres separat. Den siste serien er **ikke** utført.

## 2026-12-08 kl. 19:09 — Miranda Larsen (GitHub-oppfølging)

### Oppgave

Følge opp uavhengige sikkerhetsreviews, flette kun godkjente offline-endringer og oppdatere kontrollpunktene før eventuell ekte modelltesting.

### Plan

- Kontrollere review- og merge-status for #137/#139 og presisere Helles spørsmål om de to ulike testløpene.
- Skille faktisk utførte Windows-tester fra dokumentert live-verifikasjon, og oppdatere #38-kontrollisten og kostnadsgrunnlaget uten å aktivere ekte API.

### Resultat

- **PR #124 (CV-personvern):** Helles godkjente personvernrettelser ble merget 08.12, merge `1b01311`. Full Windows-integrasjonstest før merge: **946 passed, 8 forventede Unix-skips**, 0 feil.
- **PR #137 (offline API-sperre):** Elisabeth ga APPROVED 08.12 etter egne målrettede tester og mutasjonskontroll. PR-en ble merget i `main`, merge `e7af0b0`.
- **PR #139 (fiktiv avstemming):** Helle ga APPROVED 08.12 med ett spørsmål om overlapp mellom interaktiv `simulert_tildeling(terminal)` og separat deterministisk `kontroller_avstemming` / offline `simulert_avstemt_serverlevetid`. Forskjellene og risiko ved å bruke fiktiv tildeling mot ekte transport er dokumentert i PR-kommentar og oppdatert PR-beskrivelse **før merge**. PR-en ble merget, commit `3e70b38`.
- **Siste samlede Windows-kontroll før begge merge-ene:** På `main` `1b01311` med kun de tre filene fra #137/#139 kopiert inn i separat worktree: **20 målrettede bestått, hele pytest 966 passed / 8 Unix-skips / 0 feil, Ruff check og format bestått**. Dette er ikke en ny full test etter merge-commiten `3e70b38` og ikke en live modelltest.
- **PR #138 – preflight:** Oppdatert med alle mergebeslutninger, kostnadskontroll, manuelle sperrer og skillet mellom simulering og ekte autorisasjon. Markert Ready for review og Elisabeth forespurt. **Ingen modelltilgang eller faktiske priser i kode ble aktivert**.
- **OpenAI-utlegg:** 5,00 USD forhåndsbetalt, 6,25 USD totalt betalt inkl. 1,25 USD avgift. Miranda oppga faktisk kortbelastning **63,40 kr**, ikke uavhengig verifisert i denne økten. Hvis eneste utlegg gjenstår **36,60 kr** av 100-kronersrammen til nye kjøp. Teams-kopien og leverandørforbruk må kontrolleres separat før ekte test.
- Oppdatert GitHub-issue #38 med dokumenterte sperrer og fremdrift. **Ingen ekte API-kall, nøkkel eller betalt modellforbruk.**

### Åpne punkter

- PR #138 trenger dokumentgjennomgang. Ekte modellkall i #38 krever eget gjennomgått autorisert terminaloppsett med én OS-prosess, avstemt Teams-/leverandørregnskap, kontrollert modell/priser, personvern og eksplisitt gruppebeslutning.
- CI/Unix-testene som hoppes over på Windows, uavhengig installasjon (#40) og manuell tilgjengelighet (#37) må dokumenteres av gruppa. Grønn pytest er ikke bevis for disse.
