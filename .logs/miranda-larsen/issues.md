
# Åpne punkter

- [x] 2026-11-27 [Modellgrensesnitt og mock-adapter](994-2026-11-25-20-16-31-modellgrensesnitt-og-mock-adapter.md) — Vis hvilke demosvar mock støtter i brukergrensesnittet, eller gi beskjed når et svar utelates. (Løst i PR #59, merget 01.12.2026: støttede svar og forklaring av utelatte svar vises i steg 2.)
- [x] 2026-11-27 [Modellgrensesnitt og mock-adapter](994-2026-11-25-20-16-31-modellgrensesnitt-og-mock-adapter.md) — Koble T-8 og T-9 til mock-adapteren etter PR #48. (Løst og verifisert 2026-12-02 i [oppfølgingen av #33](993-2026-11-26-08-01-20-gap-analyse.md).)
- [ ] 2026-11-25 [Modellgrensesnitt og mock-adapter](994-2026-11-25-20-16-31-modellgrensesnitt-og-mock-adapter.md) — Koble adapteren til brukstilfellene og vis eksempelmerknaden med riktig kildegrunnlag. Følg opp API-adapter og modusvalg i modellflyten ved senere integrasjon. Full nettleserdekning for T-1 og T-3 gjenstår.
- [x] 2026-11-27 [Supersøker – gap-analyse](993-2026-11-26-08-01-20-gap-analyse.md) — Etter merge av PR #52, flytt steg 2 til fellesmalen, fjern den lokale stegindikatoren og kontroller at handlingslinjen ikke dekker fokuserte svarfelt. Verifiser fokus, varsler og svarstatus i nettleser og med skjermleser i den integrerte flyten. (Fellesmal og nettleserkontroll løst 2026-11-27. Skjermleser følges opp nedenfor.)

- [ ] 2026-11-27 [Supersøker – gap-analyse](993-2026-11-26-08-01-20-gap-analyse.md) — [#37](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/37): Verifiser at skjermleseren annonserer «Svar lagt til» første gang og etter tømming og nytt svar, uten gjentakelser under skriving. Kontroller forhåndsutfylt status, serverfeilfokus, feltfeil og grensevarsler i den integrerte søknadsflyten.

- [x] 2026-11-26 [Supersøker – gap-analyse](993-2026-11-26-08-01-20-gap-analyse.md) — Koble steg 2 til bekreftet grunnlag fra #31, råanalyse og eksempelgrunnlag fra #32 og aktiv økt med revisjoner fra #35. Verifiser integrert navigasjon, feilflyt og visning ved 1024 og 1440 px. (Løst i main og verifisert 2026-12-02.)

- [x] 2026-11-24 [Modellkontrakt for Supersøker V1](994-2026-11-24-19-00-27-modellkontrakt-supersoker-v1.md) — Miranda og gruppa gjennomgår kontraktforslaget i issue #22 før det låses for implementasjon. (Løst: PR #47 er merget, og issue #22 er lukket med alle tre kriterier avkrysset.)

- [x] 2026-11-15 [BMAD kommunikasjonsspråk](997-2026-11-15-10-17-19-bmad-kommunikasjonssprak.md) — Konsept 1 – Stegvis veiviser er godkjent for bygging, men satt på vent under BMAD-rettelsen. Konsept 2 og 3 avventer godkjenning av konsept 1. (Løst 2026-11-15: arbeidet gjenopptatt og konsept 1 levert; videre vurdering følges i punktene under.)

- [x] 2026-11-15 [Supersøker konsept 1](996-2026-11-15-10-50-00-supersoker-konsept-1.md) — Miranda skal prøve og vurdere konsept 1 før eventuell oppstart av konsept 2 og 3. (Erstattet 2026-11-15 av Mirandas nye oppdrag: konsept 1 beholdes uendret, mens konsept 2/3 lages som visuelle forslag. Ingen endelig retning er valgt.)

- [ ] 2026-11-15 [Supersøker – visuelle konsepter](995-2026-11-15-11-14-00-supersoker-visuelle-konsepter.md) — Miranda/gruppa skal sammenligne de tre visuelle forslagene og velge eller presisere en retning før videre design- eller utviklingsarbeid.

- [ ] 2026-11-15 [Supersøker konsept 1](996-2026-11-15-10-50-00-supersoker-konsept-1.md) — Full manuell tilgjengelighetskontroll, fysisk mobil og innliming i en annen app er ikke gjennomført; vurderes før konseptet brukes som endelig designgrunnlag.

- [x] 2026-11-15 [Supersøker – testgrunnlag](997-2026-11-15-17-54-38-supersoker-testgrunnlag.md) — BMAD-oppstart og norsk språkverdi verifisert. Testgrunnlag for T-8, T-9, fire PDF-varianter til T-1 og sporbarhetsmatrise T-1–T-10 laget; datakontroller består. App-/KI-testing er eget gjenstående punkt nedenfor. (Løst 2026-11-15.)

- [ ] 2026-11-15 [Supersøker – testgrunnlag](997-2026-11-15-17-54-38-supersoker-testgrunnlag.md) — Miranda skal gjennomgå de nye fasitene, scenarioene og PDF-ene før materialet tas videre. Visuell PDF-kontroll og appens PDF-parser er ikke testet.

- [ ] 2026-11-03 [PRD Supersøker – revisjon](998-2026-11-03-14-45-00-prd-supersoker-revisjon.md) — PRD er nå `final` (revidert 2026-11-12). Startverdiene i PRD §10 må fortsatt bekreftes eller justeres gjennom arkitektur og testing før berørte implementeringsvalg låses.

- [ ] 2026-11-03 [PRD Supersøker – revisjon](998-2026-11-03-14-45-00-prd-supersoker-revisjon.md) — Fullfør samlet PRD §8-verifikasjon (T-1–T-10), uavhengig installasjon og eventuell avtalt ekte modellserie. Mock- og app-tester er gjennomført på bestemte grener og `main` (887 passed / 8 Unix-skip på `953e24a` 07.12); dette er **ikke** dokumentasjon på ekte modelltest, skjermleser eller ren installasjon.

- [ ] 2026-11-07 [PRD Supersøker – revisjon](998-2026-11-03-14-45-00-prd-supersoker-revisjon.md) — Arkitekturen må definere øvrig brukeraktivitet, midlertidig lagring og tallfestede grenser/tidsavbrudd; konkret kostnadsplan må foreligge før betalte modellserier.


- [x] 2026-11-24 [Supersøker V1 – arkitektur](994-2026-11-24-17-43-07-supersoker-v1-arkitektur.md) — Samordne endelig JSON-kontrakt og felles testpareksempler i #22. (Løst via PR #47 og lukket issue #22; senere adapter- og integrasjonstester spores separat.)
- [ ] 2026-11-24 [Supersøker V1 – arkitektur](994-2026-11-24-17-43-07-supersoker-v1-arkitektur.md) — Verifiser bevilgning og avstemming på tvers av maskiner og omstarter, leverandørvilkår og konservativ kostnadsberegning før betalt API-modus.
- [ ] 2026-11-24 [Supersøker V1 – arkitektur](994-2026-11-24-17-43-07-supersoker-v1-arkitektur.md) — Røykprøv avhengighetssettet ved implementering og verifiser siste redigering ved umiddelbar reload i T-10.
- [ ] 2026-11-24 [Supersøker V1 – arkitektur](994-2026-11-24-17-43-07-supersoker-v1-arkitektur.md) — Verifiser størrelsesgrenser og opprydding etter standard FastAPI-opplasting i T-5.
- [ ] 2026-11-25 [Supersøker V1 – arkitektur](994-2026-11-24-17-43-07-supersoker-v1-arkitektur.md) — Bekreft Miranda som ansvarlig for Teams-oversikten og testing i #36 og #38. Legg oppsummering av avstemte kostnader og testresultater i repoet i #38 etter betalt testing.

- [x] 2026-12-01 [Feilretting i PR #62](992-2026-12-01-07-30-53-feilretting-pr62-okter.md) — Rett og regresjonstest øktopprydding, utløpsmelding, lifespan, README og repr. (Løst 2026-12-01 i PR #67.)
- [x] 2026-11-30 [Gap-analyse – oppfølging av #33](993-2026-11-26-08-01-20-gap-analyse.md) — Verifiser integrert steg 2 etter #31, #34 og #35, med fokus, mock-svar, feil/retry, revisjoner og T-8/T-9. (Løst 2026-12-02 med pytest og Edge.)
- [ ] 2026-12-02 [Gap-analyse – oppfølging av #33](993-2026-11-26-08-01-20-gap-analyse.md) — T-2 mot ekte modell gjenstår før #33 kan avsluttes. Kontroller krav, statuser, relevans og ordrette sitater mot fasit for de fire originalparene. Skjermleser følges i det eksisterende punktet for #37.

- [x] 2026-12-01 [Verifisering av PR #66](991-2026-12-01-08-47-36-verifisering-pr66.md) — Bind filuttrekk og modellkall til økt og revisjon, håndter adapterfeil og håndhev PDF-fristen også på siste side. (Løst i PR #70 og #71, merget til Helles #66 og videre til main 01.12.2026. Betalt leverandørtransport/DNS-frist er et separat åpent punkt i #36/#38.)

- [x] 2026-12-03 [GitHub-review og HTTPS-prosess](988-2026-12-03-14-28-28-github-review-og-https-prosess.md) — #99: Isolert HTTPS-transport ble verifisert og godkjent av Elisabeth, og PR #99 ble merget 06.12.2026 i `main` (`953e24a`). Dette er **ikke** fullført ekte #38; Linux-spesifikke/ende-til-ende-testforhold og trygg kobling til appen må vurderes separat.
- [ ] 2026-12-03 [GitHub-review og HTTPS-prosess](988-2026-12-03-14-28-28-github-review-og-https-prosess.md) — #38: Den isolerte transporten (#99) og sperret mock-oppstart med OS-lås (#122) er nå merget, men **ikke koblet til ekte modellmodus**. Gjenstår: godkjent transport og modell/pris, personvern, dokumentert budsjettavstemming og nøkkelkontroll, avgrenset énprosessoppstart og eksplisitt gruppebeslutning før betalte kall.
- [x] 2026-12-02 [API-adapter, leverandørvarsel og simulert budsjettsperre](990-2026-12-02-08-06-08-api-budsjettsperre.md) — Oppfølging av PR #78/#82 er gjennomgått av Helle og merget til `main` 04.12.2026. Krav om trygg, godkjent ekte modelltest følges videre som eget **åpent** punkt i #38; dette ble ikke godkjent ved merge.

- [x] 2026-12-07 [GitHub-review og HTTPS-prosess](988-2026-12-03-14-28-28-github-review-og-https-prosess.md) — #124: Helle gjennomgikk og godkjente CV-personvern. Oppfølgingspunktene ble rettet, full integrert Windows-suite på head `55c5d9a` besto med 946 tester og 8 Unix-hopp, og PR-en ble merget 08.12 som `1b01311`.
- [x] 2026-12-07 [GitHub-review og HTTPS-prosess](988-2026-12-03-14-28-28-github-review-og-https-prosess.md) — #137/#139: Elisabeth godkjente #137, Helle godkjente #139 etter dokumentert avklaring av forskjellene mellom offline testløp. Begge merget 08.12 (`e7af0b0`, `3e70b38`). Samlet test i separat worktree fra før merge: 966 bestått, 8 forventede Unix-hopp, Ruff grønn. **Ingen** autorisert live-tildeling eller ekte API-kall.
- [ ] 2026-12-07 [Sluttkontroll og refleksjonsrapport](986-2026-12-07-14-58-14-main-sluttkontroll-og-refleksjonsrapport.md) — #41/#86: Fellesutkastet er redusert til omtrent 3 557 ord, og Mirandas personlige del er fortsatt 407 ord. **Helle og Elisabeth må skrive sine egne 7.4-avsnitt**, kontrollere felles påstander og gjøre endelig ordtelling/review før levering.
- [ ] 2026-12-07 [Sluttkontroll og refleksjonsrapport](986-2026-12-07-14-58-14-main-sluttkontroll-og-refleksjonsrapport.md) — #40/#37: Uavhengig ren installasjon etter README og manuell tilgjengelighet/skjermleser må dokumenteres. Pytest på `main` alene oppfyller ikke disse punktene.

- [ ] 2026-12-08 [GitHub-review og HTTPS-prosess](988-2026-12-03-14-28-28-github-review-og-https-prosess.md) — #38/#138: Elisabeth er forespurt om gjennomgang av oppdatert preflight. Fullfør manuell Teams/OpenAI-avstemming (inkl. oppgitt **63,40 kr** kortbelastning), modell- og makspriskontroll, personvern, autorisert OS-låst énprosessoppstart og uavhengig review **før** noe ekte betalt kall. Ingen live-test utført.
