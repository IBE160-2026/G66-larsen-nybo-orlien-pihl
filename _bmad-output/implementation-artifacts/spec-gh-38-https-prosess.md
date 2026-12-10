---
title: 'Isolert HTTPS-transport med tidsbegrenset DNS for #38'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '42415ecfd5449b4644408027d42033c7434620e1'
---

## Oppdatert status ved sluttsjekk 10.12.2026 (#42)

Den isolerte HTTPS-underprosessen er implementert, testet og gjennomgått i #99, som er merget. `done` gjelder **transportkomponenten** i denne spesifikasjonen – ikke generell aktivering av betalt API-modus i Supersøker. #160 gir en separat, sperret CLI for høyst ett autorisert analysekall i #38; vanlig appoppstart har fortsatt ingen aktiv betalt transport. De daterte oppfølgingspunktene nedenfor er historisk del-PR-status. Ekte modellutfall må dokumenteres separat i #38 og testrapporten.

## Hensikt

Oppfylle den tekniske forutsetningen i `spec-gh-36-api.md`: et DNS-oppslag eller en HTTPS-forespørsel skal ikke kunne beholde en servertråd på ubestemt tid etter at modelloperasjonens frist er passert.

## Omfanget av denne del-PR-en

- Nytt **inaktivt** `app/models/https_prosess.py`: fast TLS-vert `api.openai.com`, fast rute `/v1/responses`, én POST, ingen automatisk retry eller omdirigering og maksimum 100 000 svarbyte.
- `multiprocessing.get_context("spawn")` isolerer nettverkskallet i en underprosess. Forelderen venter bare den angitte tiden, og terminerer/dreper og venter på barnet hvis det ikke er ferdig. En DNS-resolver som blokkerer i barnet, etterlater dermed ikke en blokkert appservertråd.
- Feil fra transporten sendes tilbake som **kategorier**, uten unntakstekster som kan inneholde nøkkel, forespørsel eller respons.
- Dette kaller **ikke** `send_https` fra `create_app()`, `ApiAdapter` eller noe HTTP-endepunkt. Vanlig Supersøker-start er uendret og betalte modellkall forblir sperret. Ingen ekte API-nøkkel er brukt.

## Bevis og teststatus

- `tests/test_https_prosess.py`: seks parametriserte isolerte tester med fiktive data og falske arbeidere. Dekker én simulert respons, en hengende prosess som termineres, transportfeil/timeout, for stor respons og fast HTTPS-vert/sti uten redirect.
- Kontrollert **lokalt** i en isolert kopi av de to nye filene med en minimal `Modellresponsfeil`-teststub og Python 3.13.5: **6 bestått**. De publiserte Git-blob-hashene er kontrollert mot nøyaktig disse filene.
- **Oppfølgingskontroll i prosjektets låste miljø på Windows (03.12):** Etter integrasjon av API-grenen #78 i egen worktree besto **6/6** tester i `tests/test_https_prosess.py`. Hele `uv run --locked pytest` ga **855 bestått, 8 hoppet over, 0 feil**. Hoppene gjelder Unix-spesifikke låsfiltester som ikke kjører på Windows. `ruff check .` var grønn og `ruff format --check .` viste **54 formaterte filer** etter en nødvendig formateringsrettelse i `https_prosess.py`. Kontrollen gjaldt den kombinerte arbeidsgrenen før senere merges på `main`, ikke en ny gjennomkjøring av nyeste `main`.
- **Oppfølging av Elisabeths review (03.–04.12):** Importfeilen mot `main` var en avhengighet til `Modellresponsfeil` i #78. #99 er nå bygget oppå #78, og #78 er senere merget til `main` 04.12. Formatavviket er rettet. Ny uavhengig godkjenning av oppdatert #99 avventes.
- **Ikke gjennomført:** Linux-kjøring av hele testen, egen nettlesertest/integrasjonstest på nyeste `main` eller en ekte DNS-/HTTPS-test mot leverandør. Denne del-PR-en dokumenterer ikke full systemtest eller betalingsklar API-modus.
- En hengende falsk arbeider simulerer blokkeringsatferden, men tester ikke `socket.getaddrinfo` eller sertifikater mot en faktisk leverandør. Ekte HTTPS er ikke utløst.

## Sikkerhetsforutsetninger og videre arbeid

1. La en annen gruppedeltaker gjennomgå den nye prosesskoden, spesielt Windows `spawn`, terminering/rydding, feilveier og at ingen hemmeligheter logges.
2. Gjenta målrettede tester og full `uv run --locked pytest` på gjeldende `main` med #99; Windows er dokumentert, Linux-kjøring gjenstår. Verifiser i tillegg prosessopprydding ved en kontrollert blokkert DNS-operasjon, ikke bare en falsk arbeider som sover.
3. #82 er integrert via #78 på `main`. En separat lokal mock-oppstart med AD-6-prosesslås og to beståtte enhetstester finnes på grenen `miranda-38-terminaloppstart`, men er **ikke** en autorisert API-oppstart. Før ekte trafikk må en eksplisitt terminaloppstart holde låsen hele serverens levetid og gi `ApiAdapter` godkjent transport, modell og dokumentert budsjettak, etter særskilt gjennomgang. Ordinær oppstart skal fortsatt være sperret.
4. Før ekte kall: verifiser gruppas 100-kronersgrense, modell/pris/tokenkategorier, valuta/avgift, faktisk tidligere forbruk, databehandling, nøkkeltilbakekalling og testparene. Ingen automatisk opplåsing basert på at testene besto.
5. Fullfør #38 etter PRD §8 med fasitvurdering av fire testpar og begge tekstvalg i tre påfølgende runder. Alle forsøk og utgifter dokumenteres.

Del-PR-en **oppfyller ikke NFR-8 alene** og må ikke føre til at #36 eller #38 lukkes.
