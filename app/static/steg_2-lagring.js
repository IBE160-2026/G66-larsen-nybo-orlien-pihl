(() => {
  const skjema = document.getElementById("gap-svar");
  const felter = [...skjema.querySelectorAll("textarea[data-svargrense]")];
  const feil = document.getElementById("svar-lagringsfeil");
  const uryddigeFelter = new Set();

  const lagring = Lagring.opprett({
    url: skjema.action,
    csrf: skjema.elements.csrf.value,
    visning: skjema.elements.visning.value,
    nesteSekvens: Number(skjema.elements.sekvens.value),
    cookieNavn: "steg2_venter",
    cookieSti: "/gap-analyse",
    feil,
    standardfeil: feil.dataset.feilmelding,
    bygg: () => ({
      svar: Object.fromEntries(felter.map((felt) => [felt.name.slice(5, -1), felt.value])),
      tekstvalg: skjema.elements.tekstvalg.value,
    }),
    status(tekst) {
      for (const felt of uryddigeFelter) {
        document.getElementById(felt.id + "-lagring").textContent = tekst;
      }
    },
    ferdig: () => uryddigeFelter.clear(),
    // Feltmeldingen om et for langt svar står alt ved feltet
    feilmelding: (problem) => problem.krav_id
      ? feil.dataset.feilmelding
      : (problem.melding || feil.dataset.feilmelding),
    // Stien sammenlignes, så stegindikatorens ?via=steg også venter på lagringen. Opprinnelsen
    // sjekkes først, og en lenke uten href har tom opprinnelse og sti.
    ventLenke: (lenke) => lenke.hasAttribute("data-vent-pa-svar") ||
      (lenke.origin === location.origin && ["/", "/tekst"].includes(lenke.pathname)),
    // Det ugyldige svarfeltet, ellers meldingen
    fokus: (problem) => problem?.krav_id &&
      felter.find((felt) => felt.name === "svar[" + problem.krav_id + "]"),
  });

  for (const felt of felter) {
    felt.addEventListener("input", () => {
      uryddigeFelter.add(felt);
      lagring.planlegg();
    });
  }

  for (const valg of skjema.querySelectorAll('input[name="tekstvalg"]')) {
    valg.addEventListener("change", lagring.planlegg);
  }

  skjema.addEventListener("submit", (hendelse) => {
    if (hendelse.defaultPrevented) return;
    if (hendelse.submitter?.hasAttribute("data-lag-tekst")) {
      skjema.elements.sekvens.value = lagring.reserver();
      return;
    }
    hendelse.preventDefault();
    felter.forEach((felt) => uryddigeFelter.add(felt));
    lagring.planlegg();
  });
})();
