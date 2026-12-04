// Kjører app/static/steg_3.js mot en minimal falsk DOM og skriver observasjonene som JSON.
// Brukes av tests/test_steg_3_kopiering.py. Ingen avhengigheter utover Node.
import { readFileSync } from "node:fs";
import vm from "node:vm";

const kilde = readFileSync(new URL("../../app/static/steg_3.js", import.meta.url), "utf8");

function element(felter = {}) {
  const lyttere = {};
  return {
    dataset: {},
    elements: {},
    lyttere,
    hidden: false,
    textContent: "",
    className: "",
    addEventListener(type, fn) {
      (lyttere[type] ??= []).push(fn);
    },
    setAttribute() {},
    removeAttribute() {},
    replaceChildren(...barn) {
      this.barn = barn;
    },
    ...felter,
  };
}

// Kjører ett scenario: `skriv` sier hva som skjer med feltet mens writeText venter,
// `avslag` om utklippstavlen avviser eller godtar.
async function kjor({ skriv, avslag }) {
  const hendelser = [];
  const felt = element({
    value: "Min tekst",
    selectionStart: 0,
    selectionEnd: 0,
    focus() { hendelser.push("fokus"); },
    select() { hendelser.push("marker"); },
  });
  felt.dataset = { brevgrense: "10000", grensevisning: "10 000" };

  const merke = element();
  const liten = element();
  const kopierpunkt = element({
    querySelector: (velger) => (velger === ".merke" ? merke : liten),
  });
  const kopimelding = element({
    replaceChildren(...barn) { this.barn = barn; },
    barn: [],
  });
  const kopier = element({ hidden: true });
  const grensefeilboks = element();
  const grensefeil = element({
    closest: () => ({ firstElementChild: grensefeilboks }),
  });
  const feil = element();
  feil.dataset = { feilmelding: "Ikke lagret" };

  const skjema = element({ action: "/tekst/lagre" });
  skjema.elements = { csrf: { value: "t" }, visning: { value: "v" }, sekvens: { value: "1" } };

  const elementer = {
    "brev-skjema": skjema,
    brev: felt,
    "brev-lagringsfeil": feil,
    "brev-lagring": element(),
    "brev-teller": element(),
    "brev-feil": grensefeil,
    kopier,
    kopimelding,
    "kopier-punkt": kopierpunkt,
  };
  // Hver mal gir sin id når den vises, så testen ser hvilken melding som ble valgt
  const mal = (id) => element({ content: { cloneNode: () => id } });
  const document = {
    getElementById: (id) => elementer[id] ?? mal(id),
  };

  let svar;
  const navigator = {
    clipboard: {
      writeText: () => new Promise((losning, avvis) => { svar = { losning, avvis }; }),
    },
  };
  const Lagring = { opprett: () => ({ planlegg() {} }) };

  vm.runInNewContext(kilde, { document, navigator, Lagring, Array, Number, String });

  kopier.lyttere.click[0]();
  if (skriv) {
    felt.value = skriv;
    for (const fn of felt.lyttere.input) fn();
  }
  if (avslag) svar.avvis(new Error("sperret"));
  else svar.losning();
  await new Promise((fortsett) => setTimeout(fortsett, 0));

  return {
    hendelser,
    melding: kopimelding.barn[0] ?? null,
    avhaket: merke.className === "merke merke-gjort",
  };
}

const resultat = {
  avslag: await kjor({ avslag: true }),
  avslag_etter_redigering: await kjor({ avslag: true, skriv: "Min tekst, redigert" }),
  suksess: await kjor({ avslag: false }),
  suksess_etter_redigering: await kjor({ avslag: false, skriv: "Min tekst, redigert" }),
};
console.log(JSON.stringify(resultat));
