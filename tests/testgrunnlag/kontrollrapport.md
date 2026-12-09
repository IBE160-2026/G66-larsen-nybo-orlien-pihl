# Kontrollrapport – testmateriale

Første kontroll ble utført 2026-11-15 for Miranda Larsen på `miranda-testgrunnlag` med Windows/PowerShell, Python 3.12 via uv, ReportLab 4.4.5 og pypdf 6.2.0. Baselinecommit og SHA-256 for originalfilene står i [kildegrunnlag.json](kildegrunnlag.json).

## Gjennomført datakontroll

Kommandoer: `uv run --no-cache tests/testgrunnlag/kontroller.py --lag-pdf` for oppretting og kontroll, deretter `uv run --no-cache tests/testgrunnlag/kontroller.py` for kontroll uten filskriving. Resultat: exitkode 0, alle kontroller bestått. Bibliotekhenting krevde nettverk utenfor sandkassen. Dette var installasjon av kontrollverktøy, ikke et modellkall.

| Kontroll | Faktisk resultat |
|---|---|
| Kildebevaring | De 13 filene i originalmappen (README og fire CV/annonse/fasit-par) samsvarer bytevis med registrert SHA-256. PRD-en er en levende kravkilde utenfor hashkontrollen. |
| JSON | Alle fire nye JSON-filer parses uten dupliserte nøkler. Tre scenariofasiter har versjon 1 og «Ikke kjørt». |
| T-8 blandet | Tre kompetansekrav, to dokumentert, ett mangler. `Kundeservice ved disk` og `Norsk – morsmål` finnes ordrett i CV-en. Kravtekstutdrag finnes ordrett i annonsen. Bare førerkort får forventet svarfelt. |
| T-8 bare vilkår | Null kompetansekrav og gap, ingen svarfelt. Politiattest er separat uten status, kilde eller bidrag til kompetansetelling. Egen melding om ingen tydelige kompetansekrav. |
| T-9 | Grunnannonse + seks eksisterende variantfiler, alle med null krav og vilkår. Forventede avklaringsfelt, oppgitte brukersvar og sluttverdier er internt konsistente. Blanke testverdier er faktisk blanke. Avklaringer bruker også andre verdier enn grunnscenarioet; egen konkret retting av allerede funnet stilling er inkludert. |
| PDF-antall/format | Fire ukrypterte PDF-er, én A4-side hver, ingen bildeobjekter. Tekst kan leses ut med pypdf. |
| PDF-innhold | Hele tekstuttrekket fra hver PDF er lik tilhørende originale CV etter normalisering av blanktegn. Utdanning, arbeidserfaring, språk og alle dokumenterende originalfasitsitater finnes i uttrekket. |
| Norske tegn | Antallet av hvert tegn i `æøåÆØÅ` er identisk i hver original-CV og PDF-uttrekket. Tegn som ikke forekommer i originalen skal heller ikke legges til. |
| Git/PDF | Lokal `.gitattributes` behandler PDF-er som binære. De fire staged PDF-blobene er bytevis identiske med kontrollerte arbeidsfiler; ingen linjeskiftkonvertering. `git diff --cached --check` består. |
| Beskyttede filer/lenker | SHA-256 før/etter viser at alle 253 eksisterende uregistrerte filer er urørt. Alle lokale Markdown-lenker i testgrunnlaget peker til eksisterende mål. |

Gjennomlesing av de nye scenarioenes CV-er, annonser og fasiter er utført: kundeserviceerfaringen og norsk morsmål dokumenterer de to kravene; ingen opplysning dokumenterer førerkort eller politiattest. Bare-vilkår-annonsen inneholder ikke kompetansekrav. Alle T-9-annonsene tilbyr jobb/opplæring/lønn uten å stille kompetansekrav; varianter som omtaler to titler eller to arbeidsgivere angir uttrykkelig ikke hvilket alternativ som gjelder. Brukersvarene er testinput som skal gis etter avklaringsspørsmål, ikke en tillatelse til å gjette.

## Begrensning og teststatus

Ved oppfølgingen av PR #14 den 2026-11-26 besto `uv run --no-cache tests/testgrunnlag/kontroller.py` med SHA-256-kontroll av de 13 originalfilene, JSON-, PDF- og scenariokontroll. `uv run ruff check tests/testgrunnlag/kontroller.py` besto også.

2026-12-06 (Elisabeth): Kontrollen feilet på `main` fordi README-en til testparene ble endret med vilje i #27 og #56. Den er dokumentasjon, så den er tatt ut av SHA-256-kontrollen, som nå gjelder de 12 datafilene (CV, annonse og fasit i fire testpar). Etter endringen besto `uv run --no-cache tests/testgrunnlag/kontroller.py`. En endring i en CV-fil ble fortsatt avvist med «Endret kilde».

Kontrollskriptet kontrollerer testdataenes struktur og konsistens. Det tester ikke at appen viser riktige meldinger, avviser blanke felt, teller krav riktig eller genererer ærlig tekst. Beskrevne forventninger og `teststatus` i fasitene er ikke observerte appresultater.

- T-1s 24 kombinasjoner i app/mock: **Ikke kjørt**.
- T-8/T-9 analyse, avklaringsfelt, navigasjon og begge resultattyper i app/mock: **Ikke kjørt**.
- T-2/T-3 eller øvrige tester mot ekte KI: **Ikke kjørt**. Ingen modellkall eller kostnader til modelltesting.
- T-4–T-7 og T-10, inkludert feilfiler, tilgangskontroll, tilgjengelighet og annen PC: **Ikke kjørt**.
- Visuell PDF-gjennomgang i PDF-leser og appens egen PDF-parser: **Ikke kjørt**. Programmatisk fulltekstsjekk er utført som beskrevet over.

## Gjenstående arbeid

Miranda skal gjennomgå materialet før publisering. Appens testadapter/mock må senere få eksplisitt støtte for scenarioene; egen tekst i ordinær mock-modus er et fast eksempel og beviser ikke T-8/T-9. Utfør planlagt app-/KI-testing etter [sporbarhetsmatrisen](sporbarhetsmatrise.md), med resultater og avvik registrert. Grenseverdier og tidsregler følger PRD/arkitektur; denne leveransen avgjør dem ikke.
