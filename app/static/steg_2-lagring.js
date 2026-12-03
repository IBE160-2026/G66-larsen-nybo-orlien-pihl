(() => {
  const skjema = document.getElementById("gap-svar");
  const felter = [...skjema.querySelectorAll("textarea[data-svargrense]")];
  const feil = document.getElementById("svar-lagringsfeil");
  const visning = skjema.elements.visning.value;
  const csrf = skjema.elements.csrf.value;
  const cookieNavn = "steg2_venter";
  const cookieValg = "; Path=/gap-analyse; SameSite=Strict" +
    (location.protocol.slice(0, -1) === "https" ? "; Secure" : "");
  const uryddigeFelter = new Set();
  let sekvens = Number(skjema.elements.sekvens.value) - 1;
  let nyeste;
  let sendt;
  let arbeid;
  let lagret = true;
  let utdatert = false;

  function skrivStatus(tekst) {
    for (const felt of uryddigeFelter) {
      document.getElementById(felt.id + "-lagring").textContent = tekst;
    }
  }

  function marker(innsending) {
    return cookieNavn + "=" + visning + "." + innsending.sekvens;
  }

  function planlegg() {
    if (utdatert) return;
    nyeste = {
      csrf,
      visning,
      sekvens: String(++sekvens),
      svar: Object.fromEntries(felter.map((felt) => [felt.name.slice(5, -1), felt.value])),
      tekstvalg: skjema.elements.tekstvalg.value,
    };
    document.cookie = marker(nyeste) + cookieValg + "; Max-Age=30";
    skrivStatus("Lagrer …");
    lagret = false;
    arbeid ??= lagre().finally(() => { arbeid = undefined; });
  }

  function send(innsending) {
    const body = JSON.stringify(innsending);
    return fetch(skjema.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
      keepalive: new Blob([body]).size < 60_000,
    });
  }

  async function lagre() {
    while (sendt !== nyeste) {
      const innsending = sendt = nyeste;
      try {
        const respons = await send(innsending);
        if (innsending !== nyeste) continue;

        if (respons.status === 401) {
          location.assign("/logg-inn");
          return;
        }

        if (!respons.ok) {
          const problem = await respons.json();
          if (innsending !== nyeste) continue;
          feil.textContent = problem.krav_id
            ? feil.dataset.feilmelding
            : (problem.melding || feil.dataset.feilmelding);
          skrivStatus("Ikke lagret");
          if (respons.status === 409) {
            utdatert = true;
            sendt = nyeste;
            return;
          }
          continue;
        }

        lagret = true;
        skrivStatus("Lagret i økten");
        uryddigeFelter.clear();
        feil.textContent = "";
        if (document.cookie.split("; ").includes(marker(innsending))) {
          document.cookie = cookieNavn + "=" + cookieValg + "; Max-Age=0";
        }
      } catch {
        if (innsending === nyeste) {
          feil.textContent = feil.dataset.feilmelding;
          skrivStatus("Ikke lagret");
        }
      }
    }
  }

  for (const felt of felter) {
    felt.addEventListener("input", () => {
      uryddigeFelter.add(felt);
      planlegg();
    });
  }

  for (const valg of skjema.querySelectorAll('input[name="tekstvalg"]')) {
    valg.addEventListener("change", planlegg);
  }

  skjema.addEventListener("submit", (hendelse) => {
    if (hendelse.defaultPrevented) return;
    if (hendelse.submitter?.hasAttribute("data-lag-tekst")) {
      // Hele skjemaet følger med, så ventende autolagring trengs ikke. Det nye sekvensnummeret
      // gjør en forsinket autolagring utdatert, og en omlasting venter på denne innsendingen.
      skjema.elements.sekvens.value = String(++sekvens);
      document.cookie = marker({ sekvens }) + cookieValg + "; Max-Age=30";
      nyeste = sendt = undefined;
      lagret = true;
      return;
    }
    hendelse.preventDefault();
    felter.forEach((felt) => uryddigeFelter.add(felt));
    planlegg();
  });

  document.addEventListener("click", async (hendelse) => {
    const lenke = hendelse.target.closest("a");
    if (hendelse.defaultPrevented || !lenke || hendelse.button !== 0 ||
        hendelse.ctrlKey || hendelse.metaKey || hendelse.shiftKey || hendelse.altKey ||
        // Stien sammenlignes, så stegindikatorens ?via=steg også venter på lagringen. Opprinnelsen
        // sjekkes først, og en lenke uten href har tom opprinnelse og sti.
        !(lenke.hasAttribute("data-vent-pa-svar") ||
          (lenke.origin === location.origin && ["/", "/tekst"].includes(lenke.pathname))) ||
        (lagret && !arbeid)) return;

    hendelse.preventDefault();
    await arbeid;
    if (lagret) location.assign(lenke.href);
    else if (!feil.textContent) feil.textContent = feil.dataset.feilmelding;
  });

  // En nyere redigering kan ennå stå bak en pågående innsending når nettleseren laster på nytt.
  window.addEventListener("pagehide", () => {
    if (nyeste && sendt !== nyeste) send(nyeste).catch(() => {});
  });
})();
