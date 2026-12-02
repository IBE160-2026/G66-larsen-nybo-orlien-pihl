# Epic 3 Context: Ærlig søknadstekst

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren velger helt søknadsutkast eller forslag til formuleringer, får en tekst som bare bygger på CV, annonse og egne svar, ser hva den bygger på, redigerer og kopierer den, og kan gå tilbake for å endre. Dette er slutten på kjerneflyten sensor prøver i mock-modus.

## Stories

- Story 3.1: Velge teksttype og lage tekst
- Story 3.2: «Teksten bygger på» og veiledning
- Story 3.3: Redigere og kopiere teksten
- Story 3.4: Endre svar eller teksttype
- Story 3.5: Endre CV eller annonse etter analysen

## Requirements & Constraints

- Teksttype er «Helt søknadsutkast» (forhåndsvalgt) eller «Forslag til formuleringer». Valget er en radiogruppe med synlig ledetekst.
- Brevet er sammenhengende, på bokmål, med riktig tittel, arbeidsgiver og minst ett CV-eksempel, signert med navnet fra CV-en eller «Vennlig hilsen [ditt navn]». Forslagene er en liste med ett punkt per linje og «- » foran. Begge har samme faktagrunnlag.
- Teksten bygger bare på CV, annonse og svar. Ubesvarte krav nevnes ikke. Negasjoner, forbehold og nivå bevares. Ansettelsesvilkår er aldri bevis.
- «Teksten bygger på» viser tittel, arbeidsgiver, CV-sitater og svar, og for hvert manglende krav om det er besvart eller ikke nevnt. Den hevder aldri at et svar er brukt eller bekreftet.
- Veiledning ligger utenfor teksten og kopieres ikke.
- Teksten kan redigeres og kopieres. Egenredigert tekst erstattes bare etter bekreftelse og en vellykket ny generering.
- Navigasjon og sideoppdatering starter aldri modellkall. Uendret inndata etter et gyldig resultat gir ikke nytt kall. Ingen automatiske nye forsøk.
- Data ligger bare i serverens RAM og forsvinner ved utlogging eller 30 minutter uten aktivitet. Sene svar gjenoppretter aldri noe.
- Meldinger er på bokmål, sier hva som er galt og hva brukeren kan gjøre. Hele flyten virker med tastatur og ved 1024 og 1440 px.

## Technical Decisions

- Lagdeling: ruter → brukstilfeller → adaptere. Modellen nås bare gjennom grensesnittet i `app/models/contracts.py`.
- Adapteren leverer bare `resultattype` og `tekst`. Serveren validerer form og tekstvalg og bygger selv kildegrunnlag (`stilling`, `cv_sitater`, `brukersvar`, `manglende_krav` med `svar_gitt`) og en regelbasert `veiledning`. Kildepåstander fra modellen har ingen autoritet.
- Samme servervalidering i mock og API. Ved fast eksempel i mock (`merknad`) kontrolleres sitatene mot CV-en til testpar 1, og tittel og arbeidsgiver kommer fra eksempelet. Tekst og kildevisning merkes.
- Generering bindes til dokument, analyse, svar og teksttype. Resultatet publiseres atomisk bare når økten er aktiv, operasjonen er gjeldende og alle fire er uendret. Serveren registrerer operasjonen før modellarbeidet, og «Prøv igjen» bruker en engangs-ID. Låsen holdes aldri under venting på modellen.
- Gyldige brukerutløste endringer og stegbytte teller som aktivitet. Sideoppdatering, duplikater og ferdige modellsvar gjør det ikke. Sider med arbeidsdata har `Cache-Control: no-store`. CV, svar og tekst logges aldri.

## UX & Interaction Patterns

- Steg 3: overskriften «Nå gjør du teksten *til din.*», overtittel «Steg 3 av 3», sidekolonnen «Før du sender» og «Teksten bygger på», handlingslinjen «← Endre svar eller tekstvalg» og «Kopier tekst».
- Teksten står i et brevark (kortflate, serif) med etiketten «Søknadsbrev» eller «Forslag til formuleringer». Kildelisten står i sidekolonnen, med dempet merkelapp over hver oppføring og teksten i sans.
- Mens teksten lages, er primærknappen deaktivert med «Lager tekst …» (status leses opp). Fokus går til `h1` ved stegbytte. Steg 3 regnes som fullført i stegindikatoren etter første tekst.
- Meldingene står ordrett i meldingstabellen i EXPERIENCE.md. «Prøv igjen» finnes bare ved tidsavbrudd, midlertidig feil og ugyldig modellsvar.

## Cross-Story Dependencies

- Epic 3 bygger på økt, operasjonstjeneste (duplikatsperre og sene svar), godkjent gap-analyse og lagrede svar fra Epic 1 og 2.
- 3.3 trenger siden fra 3.1 og 3.2. 3.4 trenger redigeringen fra 3.3. 3.5 eies av Elisabeth (#35).
- Epic 4 kobler en ekte adapter til samme grensesnitt og validering.
