// Lagring underveis, felles for steg 2 og 3 (AD-4). Hver innsending har en stigende sekvens, og
// serveren avviser en eldre sekvens. En kort cookie markerer innsendingen, så en omlasting kan
// vente på den. Et stegbytte venter på kvitteringen, og forsøker lagringen på nytt hvis den feilet.

// En innsending som ikke er besvart innen dette, regnes som feilet, så et stegbytte ikke henger.
const TIDSAVBRUDD = 10_000; // ms

// Nettleseren tillater bare ca. 64 KiB i pågående keepalive-forespørsler til sammen. En innsending
// holder seg under halvparten, så den som pågår og den ekstra ved pagehide får plass samtidig.
const KEEPALIVE_GRENSE = 30_000; // byte

window.Lagring = {
  // valg: url, csrf, visning, nesteSekvens, cookieNavn, cookieSti, feil (elementet for
  // lagringsfeilen, med tabindex="-1"), standardfeil, bygg() (feltene i en innsending),
  // status(tekst), ferdig() (valgfri), feilmelding(problem), ventLenke(lenke) og fokus(problem).
  opprett(valg) {
    const cookieValg = "; Path=" + valg.cookieSti + "; SameSite=Strict" +
      (location.protocol.slice(0, -1) === "https" ? "; Secure" : "");
    let sekvens = valg.nesteSekvens - 1;
    let nyeste;
    let sendt;
    let arbeid;
    let problem = null;
    let lagret = true;
    let utdatert = false;

    function marker(innsending) {
      return valg.cookieNavn + "=" + valg.visning + "." + innsending.sekvens;
    }

    function send(innsending) {
      const body = JSON.stringify(innsending);
      return fetch(valg.url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
        keepalive: new Blob([body]).size < KEEPALIVE_GRENSE,
        signal: AbortSignal.timeout(TIDSAVBRUDD),
      });
    }

    function start() {
      arbeid ??= lagre().finally(() => { arbeid = undefined; });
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
            const funnet = await respons.json();
            if (innsending !== nyeste) continue;
            problem = funnet;
            valg.feil.textContent = valg.feilmelding(funnet);
            valg.status("Ikke lagret");
            if (respons.status === 409) {
              utdatert = true;
              sendt = nyeste;
              return;
            }
            continue;
          }

          lagret = true;
          problem = null;
          valg.status("Lagret i økten");
          valg.ferdig?.();
          valg.feil.textContent = "";
          if (document.cookie.split("; ").includes(marker(innsending))) {
            document.cookie = valg.cookieNavn + "=" + cookieValg + "; Max-Age=0";
          }
        } catch {
          if (innsending === nyeste) {
            problem = null;
            valg.feil.textContent = valg.standardfeil;
            valg.status("Ikke lagret");
          }
        }
      }
    }

    document.addEventListener("click", async (hendelse) => {
      const lenke = hendelse.target.closest("a");
      if (hendelse.defaultPrevented || !lenke || hendelse.button !== 0 ||
          hendelse.ctrlKey || hendelse.metaKey || hendelse.shiftKey || hendelse.altKey ||
          !valg.ventLenke(lenke) || (lagret && !arbeid)) return;

      hendelse.preventDefault();
      // Feilet lagringen uten svar fra serveren (nettverk eller tidsavbrudd), sendes den nyeste
      // innsendingen på nytt, med samme sekvens og innhold. Serveren tar den som duplikat hvis
      // den første kom fram, så det kan ikke overskrive noe nyere. Et svar med feilmelding
      // sendes ikke på nytt, for det ville gitt det samme svaret.
      if (!lagret && !arbeid && problem === null && nyeste) {
        sendt = undefined;
        valg.status("Lagrer …");
        start();
      }
      await arbeid;
      if (lagret) {
        location.assign(lenke.href);
        return;
      }
      // Fokus flyttes bare her, når et stegbytte stoppes, og aldri mens brukeren skriver. Står
      // feilen ved et felt, hjelper det ikke å vente, så den generelle meldingen settes ikke da.
      const felt = valg.fokus(problem);
      if (!felt && !valg.feil.textContent) valg.feil.textContent = valg.standardfeil;
      (felt || valg.feil).focus();
    });

    // En nyere redigering kan ennå stå bak en pågående innsending når nettleseren laster på nytt.
    window.addEventListener("pagehide", () => {
      if (nyeste && sendt !== nyeste) send(nyeste).catch(() => {});
    });

    return {
      // Planlegger en innsending av alt som står i feltene nå
      planlegg() {
        if (utdatert) return;
        nyeste = { csrf: valg.csrf, visning: valg.visning, sekvens: String(++sekvens), ...valg.bygg() };
        document.cookie = marker(nyeste) + cookieValg + "; Max-Age=30";
        valg.status("Lagrer …");
        lagret = false;
        start();
      },

      // Et vanlig skjema med alle feltene tar over fra ventende lagringer. Det nye sekvensnummeret
      // gjør en forsinket autolagring utdatert, og en omlasting venter på denne innsendingen.
      reserver() {
        const ny = ++sekvens;
        document.cookie = marker({ sekvens: ny }) + cookieValg + "; Max-Age=30";
        nyeste = sendt = undefined;
        lagret = true;
        return String(ny);
      },
    };
  },
};
