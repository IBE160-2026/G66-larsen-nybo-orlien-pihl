// Kjører app/static/lagring.js mot falske nettleserobjekter og skriver observasjonene som JSON.
// Brukes av tests/test_lagring_js.py. Ingen avhengigheter utover Node.
import { readFileSync } from "node:fs";
import vm from "node:vm";

const kilde = readFileSync(new URL("../../app/static/lagring.js", import.meta.url), "utf8");
const KVOTE = 64 * 1024; // byte i pågående keepalive-forespørsler, slik nettleserne begrenser det

// Et miljø med en fetch testen styrer. Hvert kall kan besvares, avvises eller avbrytes av signalet.
function miljo({ bygg }) {
  const kall = [];
  let kvoteavvist = 0;
  let pagaende = 0; // byte i pågående keepalive-kall
  const lyttere = { click: [], pagehide: [] };
  const handlinger = { navigert: [], fokus: [], forhindret: false };

  function fetch(url, valg) {
    const kropp = JSON.parse(valg.body);
    const byte = Buffer.byteLength(valg.body);
    if (valg.keepalive && pagaende + byte > KVOTE) {
      kvoteavvist++;
      return Promise.reject(new TypeError("keepalive-kvoten er brukt opp"));
    }
    const post = { sekvens: kropp.sekvens, keepalive: valg.keepalive, tidsavbrudd: valg.signal?.ms ?? null };
    kall.push(post);
    if (valg.keepalive) pagaende += byte;
    return new Promise((losning, avvis) => {
      const ferdig = () => { if (valg.keepalive) pagaende -= byte; };
      post.svar = (respons) => { ferdig(); losning(respons); };
      post.feil = () => { ferdig(); avvis(new TypeError("nettverksfeil")); };
      valg.signal?.addEventListener("abort", () => { ferdig(); avvis(new Error("tidsavbrudd")); });
    });
  }

  const signal = (ms) => {
    const hos = [];
    return { ms, addEventListener: (_, fn) => hos.push(fn), avbryt: () => hos.forEach((fn) => fn()) };
  };
  const signaler = [];
  const AbortSignal = { timeout: (ms) => { const s = signal(ms); signaler.push(s); return s; } };

  const feil = { textContent: "", focus() { handlinger.fokus.push("feil"); } };
  const felt = { focus() { handlinger.fokus.push("felt"); } };
  const statuser = [];
  const document = {
    cookie: "",
    addEventListener: (type, fn) => lyttere[type].push(fn),
  };
  const window = { addEventListener: (type, fn) => lyttere[type].push(fn) };
  const location = {
    protocol: "http:",
    assign: (url) => handlinger.navigert.push(url),
  };

  vm.runInNewContext(kilde, { window, document, location, fetch, AbortSignal, Blob });

  const lagring = window.Lagring.opprett({
    url: "/lagre",
    csrf: "t",
    visning: "v",
    nesteSekvens: 1,
    cookieNavn: "venter",
    cookieSti: "/",
    feil,
    standardfeil: "Ikke lagret ennå",
    bygg,
    status: (tekst) => statuser.push(tekst),
    feilmelding: (problem) => problem.melding,
    ventLenke: () => true,
    fokus: (problem) => problem?.felt && felt,
  });

  async function klikk() {
    const hendelse = {
      target: { closest: () => ({ href: "/neste" }) },
      defaultPrevented: false,
      button: 0,
      preventDefault: () => { handlinger.forhindret = true; },
    };
    await Promise.all(lyttere.click.map((fn) => fn(hendelse)));
  }
  const pause = () => new Promise((fortsett) => setTimeout(fortsett, 0));
  const ok = { ok: true, status: 204 };

  return { lagring, kall, signaler, feil, statuser, handlinger, klikk, pause, ok, lyttere,
           kvoteavvist: () => kvoteavvist };
}

const kort = () => ({ brev: "Min tekst" });

// Serveren svarer aldri. Uten tidsgrense hang stegbyttet for alltid.
async function tidsavbrudd() {
  const m = miljo({ bygg: kort });
  m.lagring.planlegg();
  await m.pause();
  m.signaler[0]?.avbryt();
  await m.pause();
  const etterAvbrudd = { statuser: [...m.statuser], feil: m.feil.textContent };
  const klikket = m.klikk();
  await m.pause();
  m.kall[1]?.svar(m.ok);
  await Promise.race([klikket, m.pause()]); // henger uten tidsgrense
  return {
    tidsgrense: m.kall[0].tidsavbrudd,
    etterAvbrudd,
    sekvenser: m.kall.map((k) => k.sekvens),
    navigert: m.handlinger.navigert,
  };
}

// Nettverksfeil, og så et stegbytte: samme innsending sendes på nytt, og stegbyttet følger med.
async function nettverksfeil_og_vellykket_retry() {
  const m = miljo({ bygg: kort });
  m.lagring.planlegg();
  await m.pause();
  m.kall[0].feil();
  await m.pause();
  const klikket = m.klikk();
  await m.pause();
  m.kall[1]?.svar(m.ok);
  await Promise.race([klikket, m.pause()]); // henger uten tidsgrense
  return {
    sekvenser: m.kall.map((k) => k.sekvens),
    navigert: m.handlinger.navigert,
    feil: m.feil.textContent,
  };
}

// Feiler det på nytt, stopper stegbyttet med fokus på feilen, og det sendes ikke flere ganger.
async function nettverksfeil_to_ganger() {
  const m = miljo({ bygg: kort });
  m.lagring.planlegg();
  await m.pause();
  m.kall[0].feil();
  await m.pause();
  const klikket = m.klikk();
  await m.pause();
  m.kall[1]?.feil();
  await Promise.race([klikket, m.pause()]); // henger uten tidsgrense
  return {
    sekvenser: m.kall.map((k) => k.sekvens),
    navigert: m.handlinger.navigert,
    fokus: m.handlinger.fokus,
    feil: m.feil.textContent,
  };
}

// Et svar med feilmelding (for lang tekst) gir det samme svaret igjen, så det sendes ikke på nytt.
async function svar_med_feilmelding_sendes_ikke_pa_nytt() {
  const m = miljo({ bygg: kort });
  m.lagring.planlegg();
  await m.pause();
  m.kall[0].svar({ ok: false, status: 422, json: async () => ({ melding: "For lang", felt: "brev" }) });
  await m.pause();
  await m.klikk();
  return {
    sekvenser: m.kall.map((k) => k.sekvens),
    navigert: m.handlinger.navigert,
    fokus: m.handlinger.fokus,
  };
}

// En eldre innsending pågår når siden forlates med en nyere redigering som ikke er sendt.
async function pagehide(byte) {
  const m = miljo({ bygg: () => ({ brev: "x".repeat(byte) }) });
  m.lagring.planlegg();
  await m.pause();
  m.lagring.planlegg(); // redigert mens første innsending pågår
  for (const fn of m.lyttere.pagehide) fn();
  await m.pause();
  return {
    kall: m.kall.map((k) => ({ sekvens: k.sekvens, keepalive: k.keepalive })),
    kvoteavvist: m.kvoteavvist(),
  };
}

console.log(JSON.stringify({
  tidsavbrudd: await tidsavbrudd(),
  nettverksfeil_og_vellykket_retry: await nettverksfeil_og_vellykket_retry(),
  nettverksfeil_to_ganger: await nettverksfeil_to_ganger(),
  svar_med_feilmelding: await svar_med_feilmelding_sendes_ikke_pa_nytt(),
  pagehide_liten: await pagehide(20_000),
  pagehide_stor: await pagehide(40_000),
}));
