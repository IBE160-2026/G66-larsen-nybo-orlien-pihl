---
title: 'Isolert HTTPS-transport med tidsbegrenset DNS for #38'
type: 'feature'
created: '2026-12-03'
status: 'draft'
baseline_commit: '42415ecfd5449b4644408027d42033c7434620e1'
---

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
- **Ikke gjennomført:** `uv run pytest`, Ruff, full installasjon, Windows-test og nettleser-/integrasjonstest fra prosjektgrenen. Kontroll av isolert komponent er ikke bevis for full app.
- En hengende falsk arbeider simulerer blokkeringsatferden, men tester ikke `socket.getaddrinfo` eller sertifikater mot en faktisk leverandør. Ekte HTTPS er ikke utløst.

## Sikkerhetsforutsetninger og videre arbeid

1. La en annen gruppedeltaker gjennomgå den nye prosesskoden, spesielt Windows `spawn`, terminering/rydding, feilveier og at ingen hemmeligheter logges.
2. Kjør `uv run pytest tests/test_https_prosess.py`, hele `uv run pytest`, Ruff og de relevante testene på både Windows og Linux. Vis at ingen child-prosess overlever ved DNS-heng.
3. Etter at #82 er kontrollert og integrert, lag **egen eksplisitt terminaloppstart** som holder AD-6-prosesslåsen i hele serverens levetid og gir `ApiAdapter` denne transporten, en godkjent modell og dokumentert budsjettak. Ordinær oppstart skal fortsatt være sperret.
4. Før ekte kall: verifiser gruppas 100-kronersgrense, modell/pris/tokenkategorier, valuta/avgift, faktisk tidligere forbruk, databehandling, nøkkeltilbakekalling og testparene. Ingen automatisk opplåsing basert på at testene besto.
5. Fullfør #38 etter PRD §8 med fasitvurdering av fire testpar og begge tekstvalg i tre påfølgende runder. Alle forsøk og utgifter dokumenteres.

Del-PR-en **oppfyller ikke NFR-8 alene** og må ikke føre til at #36 eller #38 lukkes.
