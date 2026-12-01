---
title: 'Sluttkontroll av analyse i PR 66'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag">

## Intent

Gi en trygg og eksplisitt retry ved tidsavbrudd og midlertidig modellfeil. Vis konfigurasjonsfeil uten retry. Bevar økt, revisjon og engangs-ID, og vis tilgjengelig ventestatus når analyse sendes inn. Verifiser varselet om midlertidige svar, låst testmiljø og mock-flyten i to nettleserbredder. Publiser en egen fix-PR mot gh-31-cv-og-annonse.

</frozen-after-approval>

## Implementation Notes

- Felles operasjonsfrist i både start og duplikat. Timeout fullfører operasjonen med ny engangs-ID under øktlåsen. Et sent adapterresultat kan ikke endre ferdig tilstand. Den asynkrone ruten svarer ved fristen, og en løpende arbeider beholder plassen i utføreren frem til retur.
- Adapteren kan melde konfigurasjonsfeil som type. Ruten viser fast norsk tekst uten engangs-ID for konfigurasjon. Den lagrede operasjonsfeilen beholder ingen traceback, årsak eller underliggende feiltekst fra adapteren.
- Ventestatus vises etter at native skjemadata er samlet, slik at handlingen kommer med også når knappen deaktiveres. Status annonseres via role=status. Uten JavaScript sender skjemaet som før. Test for steg 2 kontrollerer varsel og felttekst med og uten tilgjengelig teksthandling.

## Review Triage Log

- Rettet. Duplikater venter uten arbeidertråd. En blokkert adapter beholder utførerkapasiteten frem til den returnerer.
- Rettet. Avbrudd før adapterstart kansellerer reservert jobb og bevarer retry-ID dersom forespørselen var en retry.
- Rettet. Ugyldige dokumentfelter viser ingen uriktig ventestatus. Retry bruker det bekreftede grunnlaget.
- Rettet. Fjernet adapterens rå feilinnhold og feilkjedens referanser fra den lagrede feilen.
- Avkreftet. Sen retur kan ikke erstatte timeout. Testen slipper den gamle arbeideren før retry og sjekker samme engangs-ID.
- Rettet. Bruker standardbibliotekets utfører og futures uten ny prosjektavhengighet.
