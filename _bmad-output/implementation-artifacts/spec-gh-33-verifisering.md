---
title: 'Verifisering av gap-analysen'
type: 'bugfix'
created: '2026-12-02'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Avtalt oppdrag for #33">

## Intent

Mock faller tilbake til testpar 1 for de fiktive T-8- og T-9-scenarioene. Koble de eksisterende dataene til adapteren slik at den integrerte flyten kan verifisere kompetanse, vilkår, tomtilstander og avklarte stillingsfelt. Bruk begge tekstvalg og behold merket fallback for ukjent tekst. Kjør eksisterende regresjonstester for analysefeil, svarlagring og øktutløp. Verifiser steg 1–3 med lokal mock i Edge ved 1024 og 1440 px.

</frozen-after-approval>

## Implementation Notes

- Mock bruker fasitene i `tests/testgrunnlag/scenarioer/`. T-9-variantene deler CV og kravliste og bruker tittel og arbeidsgiver fra bekreftet grunnlag. T-8 bruker vilkårsteksten fra fasiten i en egen liste.
- Gjennomgangen førte til tydeligere bruksanvisning, sjekk av CV-fakta i T-8-teksten og tester som avviser samtlige blanke avklaringer fra T-9-fasiten før analyse.
- 393 målrettede tester besto før gjennomgangsrettelsene. Etter rettelsene besto 26 tester for T-8 og T-9. Hodeløs Edge 158.0.4370.45 besto ved 1024 × 768 og 1440 × 768 med lokal mock og simulert klokke.
- Hele pytest-pakken besto med 681 tester. Ruff-lint, Ruff-formatering og `git diff --check` besto.
- T-2 mot ekte modell og manuell skjermleseropplesing i #37 gjenstår.
