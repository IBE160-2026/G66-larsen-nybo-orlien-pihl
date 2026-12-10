---
title: Endringsforslag – ekte modell (story 4.5, #38)
date: 2026-12-10
author: Elisabeth (med Claude Code, bmad-correct-course)
status: ført inn 10.12.2026 med tekst som gjelder begge utfall; resultatet i testrapporten fylles inn etter kallet eller stoppen 11.12. kl. 20
scope: moderat (vedtak i PRD, story og dokumentasjon; ingen ny kode)
---

# Endringsforslag: ekte modell før fristen (story 4.5, #38)

Forslaget er laget **før** utfallet av #38 er kjent. Del 4 viste først tekst for **variant A** (ett kontrollert analysekall er kjørt og dokumentert) og **variant B** (ingen ekte kjøring). Ved innføringen 10.12. ble det valgt tekst som stemmer for begge utfall («høyst ett kontrollert analysekall … utfallet står i testrapporten»), så endringene kunne gjøres med en gang i stedet for å vente til fredag. Bare resultatet i testrapporten avhenger av utfallet. Variantene står under som grunnlag.

## 1. Problemet

PRD §8 (vedtak 4) krever at alle fire testparene består mot ekte modell i tre runder på rad med begge teksttypene, til sammen 36 kall. Det er ikke mulig innen innleveringen 14.12.:

- `app/enkeltkall.py` (#152) og CLI-en i #160 kan bare kjøre **én analyse av testpar 1**. De lager ikke tekst og kjører ikke testpar 2–4.
- 36 kall à 366 øre i reservert maksbeløp er 131,76 kr, over rammen på 100 kr (NFR-6). 63,40 kr er allerede brukt på API-kreditt.
- API-modus i selve appen stopper alltid før betalte kall (FR-29), og det skal den gjøre også ved innlevering.

**Beslutningen i #38:** gruppa valgte 10.12. alternativ A (Helle, Elisabeth og Miranda svarte JA), med stopp fredag 11.12. kl. 20. Er kallet ikke kjørt og dokumentert innen da, gjelder B. Se forslaget og svarene i [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38).

## 2. Konsekvenser

| Område | Påvirkning |
|---|---|
| Epic 4 | Story 4.5 kan ikke oppfylles slik den står. Akseptansekriteriene må skrives om. Story 4.1–4.4 er uendret. |
| Epic 5 | Story 5.6 (sluttsjekk) må kontrollere at avviket er dokumentert. |
| PRD | Vedtak 4, akseptansekravet og kostnadsoverslaget i §8, NFR-8, FR-29, §7.3 og §9 (nytt vedtak 20). |
| Arkitektur | AD-6 beskriver betalt testing i #38. Den må si hva som faktisk ble kjørt. |
| UX | Ingen endring. Meldingen «API-modus er ikke åpnet for betalte kall ennå» står. |
| Kode | Ingen ny kode. Variant B: #147 lukkes eller flyttes til `tests/`. Variant A: gruppa avgjør om #147 trengs. |
| README og testrapport | «Status 2026-12-04», «Modellstatus per 8. desember» og avsnittet om API-modus må oppdateres. Testrapporten får resultatet (A) eller begrunnelsen (B) under «Kostnader» og en ny del for 4.5. |

## 3. Anbefalt vei

**Direkte justering med et nytt vedtak (vedtak 20)**, slik som vedtak 18 og 19: avviket føres inn i PRD-en med begrunnelse, og story 4.5 skrives om til det som faktisk er gjort. Det er ikke aktuelt å rulle tilbake kode eller endre MVP-målet: kjerneflyten i mock er komplett og testet.

- **Hvorfor:** sensor trekker for avvik som ikke er beskrevet og begrunnet (kriterium 2), ikke for avviket i seg selv. Et vedtak som viser vurderingen (tid, budsjett, sikkerhet) styrker kriterium 1.
- **Innsats:** ca. 1–2 timer dokumentasjon, ingen kode.
- **Risiko:** lav. Det største er at statuslinjer i README og arkitekturen glemmes. Sluttsjekk runde 2 (lørdag 12.12.) kontrollerer det.

## 4. Konkrete endringer

### 4.1 PRD §9: nytt vedtak 20

**Variant A**

| # | Vedtak | Fase | Påvirker |
|---|---|---|---|
| 20 | Akseptansekravet for ekte modell (vedtak 4) nås ikke innen innleveringen. I stedet er det kjørt ett kontrollert analysekall av testpar 1 mot `gpt-6.1-terra` via CLI-en `app/ett_ekte_kall_cli.py`, utenom appen og med gruppas skriftlige godkjenning. Resultatet er vurdert mot fasiten (T-2) og står i testrapporten. Tekstgenerering og testpar 2–4 er ikke kjørt mot ekte modell. API-modus i appen stopper fortsatt før betalte kall (FR-29). Grunner: tid til fristen, at 36 kall overstiger budsjettet på 100 kr, og at bare én nøkkelholder kan kjøre kall | v1 | NFR-6, NFR-8, FR-29, §7.3, §8, T-2, T-3 |

**Variant B**

| # | Vedtak | Fase | Påvirker |
|---|---|---|---|
| 20 | Akseptansekravet for ekte modell (vedtak 4) nås ikke, og ingen ekte modellkall er kjørt. Supersøker leveres i mock-modus. API-adapteren, leverandørvarselet, budsjettsperren og CLI-en for ett kontrollert kall er bygget og testet med simulert leverandør, som forberedelse til senere bruk. API-modus i appen stopper før betalte kall (FR-29). Grunner: tid til fristen, at 36 kall overstiger budsjettet på 100 kr, og at det kontrollerte kallet ikke ble kjørt og dokumentert innen gruppas stopp 11.12. kl. 20 | v1 | NFR-6, NFR-8, FR-29, §7.3, §8, T-2, T-3 |

Etter tabellen, i avsnittet om hvem som besluttet (begge varianter):

> Vedtak 20 ble tatt av hele gruppa i [#38](https://github.com/IBE160-2026/G66-larsen-nybo-orlien-pihl/issues/38) 10.12.2026 (alternativ A med stopp 11.12. kl. 20, ellers B), etter forslag fra Elisabeth. Utfallet ble [A/B].

Vedtak 4 i tabellen får tillegget: «Endret ved vedtak 20».

### 4.2 PRD §8: akseptansekrav for ekte modell

GAMMELT (første setning):
> **Akseptansekrav for ekte modell:** Fire av fire testpar skal bestås i tre påfølgende runder, med begge omskrivingsvalg per par.

NYTT (setningen beholdes, og et nytt avsnitt legges til):
> **Status ved innlevering (vedtak 20):** Akseptansekravet er ikke nådd. [A: Ett analysekall av testpar 1 er kjørt og vurdert mot fasiten, se testrapporten.] [B: Ingen ekte modellkall er kjørt.] Kravet står som mål for trinn 2.

Kostnadsoverslaget beholdes, med tillegg: «[A: Faktisk kostnad for det ene kallet: [X] kr, avstemt mot OpenAI [dato].] [B: Ingen kostnad utover API-kreditten på 63,40 kr.]»

### 4.3 PRD NFR-8

GAMMELT:
> Testparene kjøres også mot ekte modell etter akseptansekravet og reserveregelen i §8, og alle forsøk og …

NYTT: setningen beholdes, med tillegg: «I v1 er dette avgrenset ved vedtak 20.»

### 4.4 PRD FR-29

Tillegg under «Konsekvenser»:
> - I v1 kan API-modus velges i konfigurasjonen, men den stopper før betalte kall med meldingen «API-modus er ikke åpnet for betalte kall ennå» (vedtak 20). [A: Det ene ekte kallet ble kjørt utenom appen, via CLI-en i `app/ett_ekte_kall_cli.py`.]

### 4.5 PRD §7.3

GAMMELT:
> - Ekte modell er vurdert mot fasit, ærlighetsregelen og brevsjekklisten etter §8, innenfor 100 kr.

NYTT:
> - Ekte modell er vurdert mot fasit, ærlighetsregelen og brevsjekklisten etter §8, innenfor 100 kr. *(Avgrenset i v1 ved vedtak 20: [A: én analyse av testpar 1] [B: ikke kjørt].)*

### 4.6 Story 4.5 i `epics.md`

Tittel og brukerhistorie beholdes. Akseptansekriteriene byttes ut. De opprinnelige flyttes til en linje «Opprinnelige kriterier (før vedtak 20) står i historikken til `epics.md`».

**Variant A**

> **Gitt** at story 4.4 er verifisert med simulert leverandør, og gruppa har godkjent kallet skriftlig i #38
> **Når** én analyse av testpar 1 kjøres mot `gpt-6.1-terra` med `app/ett_ekte_kall_cli.py`
> **Så** vurderes analysen mot fasiten (T-2): krav og status, ordrette og relevante sitater, ingen oppdiktede krav
> **Og** dato, modell-ID, app- og testparversjon, resultat og avvik står i testrapporten
>
> **Gitt** kallet
> **Når** det er avstemt mot OpenAI
> **Så** står faktisk kostnad i testrapporten, og samlet forbruk er høyst 100 kr
> **Og** rapporten inneholder ingen CV-tekst eller modellsvar ut over det som trengs for å vise avvik
>
> **Gitt** at akseptansekravet i §8 ikke er nådd
> **Når** sensor leser PRD-en og testrapporten
> **Så** er avviket beskrevet og begrunnet i vedtak 20

**Variant B**

> **Gitt** at ingen ekte modellkall er kjørt innen gruppas stopp 11.12. kl. 20
> **Når** sensor leser PRD-en, README og testrapporten
> **Så** er avviket beskrevet og begrunnet i vedtak 20
> **Og** API-modulene er beskrevet som forberedelse, testet med simulert leverandør

`sprint-status.yaml`: 4.5 → `done` med kommentar «avgrenset ved vedtak 20 (PR #[nr])».

### 4.7 Arkitektur (`ARCHITECTURE-SPINE.md`)

AD-6 viser til testing i #36 og #38. Ny setning sist i AD-6: «I v1 er kjøringen mot ekte modell avgrenset ved PRD-vedtak 20: [A: ett analysekall av testpar 1 via CLI-en] [B: ingen ekte kall].» Ny linje i `.memlog.md`.

### 4.8 README

- «Status 2026-12-04» → «Status [dato]», uten «planlagt 8.–11.12». [A: «Ett kontrollert analysekall av testpar 1 er kjørt mot ekte modell, se testrapporten.»] [B: «Ingen ekte modellkall er kjørt (vedtak 20).»]
- «Modellstatus per 8. desember» og avsnittet om API-modus: samme oppdatering. «Ekte kall åpnes først i kjøringen mot ekte modell (#38)» erstattes med en henvisning til vedtak 20.

### 4.9 Testrapport

Ny del «Story 4.5: ekte modell» med enten resultatet av kallet (A) eller kort begrunnelse (B), og oppdatert «Kostnader».

## 5. Overlevering

- **Omfang:** moderat. Dokumentasjon i PRD, epics, arkitektur, README og testrapport. Ingen ny kode.
- **Ansvar:**
  - **Miranda:** utfallet av kallet, testrapporten og kostnadene (variant A). Lukk eller flytt #147.
  - **Elisabeth:** har ført inn vedtak 20 og endringene i 4.1–4.8 i én PR 10.12., med Helle og Miranda som reviewere. Oppdaterer `sprint-status.yaml` for 4.5 når #162 er merget, siden begge endrer samme linje.
  - **Helle:** review, og kontroll i sluttsjekk runde 2 (lørdag 12.12.).
- **Ferdig når:** vedtak 20 står i PRD-en med henvisning til #38, story 4.5 og `sprint-status.yaml` stemmer med det som ble gjort, ingen statuslinje i README eller arkitekturen sier «planlagt», og #38 er lukket med lenke til PR-en.
