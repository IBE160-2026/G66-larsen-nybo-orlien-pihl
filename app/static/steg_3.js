// Steg 3: lagring av redigeringer, tegnteller, kopiering og huskelisten «Før du sender».
(() => {
  const skjema = document.getElementById("brev-skjema");
  const felt = document.getElementById("brev");
  const feil = document.getElementById("brev-lagringsfeil");
  const status = document.getElementById("brev-lagring");
  const teller = document.getElementById("brev-teller");
  const grensefeil = document.getElementById("brev-feil");
  const grensefeilboks = grensefeil.closest("[role=alert]").firstElementChild;
  const kopier = document.getElementById("kopier");
  const kopimelding = document.getElementById("kopimelding");
  const kopierpunkt = document.getElementById("kopier-punkt");
  const grense = Number(felt.dataset.brevgrense);

  const lagring = Lagring.opprett({
    url: skjema.action,
    csrf: skjema.elements.csrf.value,
    visning: skjema.elements.visning.value,
    nesteSekvens: Number(skjema.elements.sekvens.value),
    cookieNavn: "steg3_venter",
    cookieSti: "/tekst",
    feil,
    standardfeil: feil.dataset.feilmelding,
    bygg: () => ({ brev: felt.value }),
    status: (tekst) => { status.textContent = tekst; },
    // Meldingen om for lang tekst står alt ved feltet, og det hjelper ikke å vente
    feilmelding: (problem) => problem.melding === felt.dataset.grensemelding
      ? ""
      : (problem.melding && !problem.felt ? problem.melding : feil.dataset.feilmelding),
    // Stien, så ?via=steg på stegindikatoren også venter på lagringen. Opprinnelsen sjekkes først,
    // og en lenke uten href har tom opprinnelse og sti.
    ventLenke: (lenke) => lenke.origin === location.origin &&
      ["/", "/gap-analyse"].includes(lenke.pathname),
    // Feltet med den for lange teksten, ellers meldingen
    fokus: (problem) => problem?.felt && felt,
  });

  function oppdaterTeller() {
    const lengde = Array.from(felt.value).length;
    const forLang = lengde > grense;
    teller.textContent = String(lengde).replace(/\B(?=(\d{3})+(?!\d))/g, " ") +
      " / " + felt.dataset.grensevisning + " tegn";
    grensefeil.textContent = forLang ? felt.dataset.grensemelding : "";
    grensefeilboks.hidden = !forLang;
    if (forLang) felt.setAttribute("aria-invalid", "true");
    else felt.removeAttribute("aria-invalid");
  }

  // «Kopier teksten» i huskelisten hakes av etter kopiering og åpnes igjen når teksten endres
  function hakAv(gjort) {
    const merke = kopierpunkt.querySelector(".merke");
    merke.className = gjort ? "merke merke-gjort" : "merke merke-apen";
    merke.textContent = gjort ? "✓" : "";
    kopierpunkt.querySelector("small").textContent = gjort ? "Gjort" : "Gjenstår";
  }

  function visMelding(malId) {
    kopimelding.replaceChildren(document.getElementById(malId).content.cloneNode(true));
  }

  async function kopierTeksten() {
    if (!felt.value) {
      felt.focus();
      return;
    }
    const kopiert = felt.value;
    let sperret = false;
    try {
      await navigator.clipboard.writeText(kopiert);
    } catch {
      sperret = true;
    }
    // Brukeren skrev mens kopieringen ventet. Svaret gjelder en gammel tekst, og en markering
    // nå ville latt neste tastetrykk overskrive det brukeren nettopp skrev.
    if (felt.value !== kopiert) return;
    if (sperret) {
      // Utklippstavlen mangler eller avvises: marker hele teksten, så Ctrl+C virker
      felt.focus();
      felt.select();
      visMelding("sperret-mal");
      return;
    }
    visMelding("kopiert-mal");
    hakAv(true);
  }

  felt.addEventListener("input", () => {
    oppdaterTeller();
    kopimelding.replaceChildren();
    hakAv(false);
    lagring.planlegg();
  });

  // Kopierer brukeren hele teksten selv, regnes det som kopiering
  felt.addEventListener("copy", () => {
    if (felt.value && felt.selectionStart === 0 && felt.selectionEnd === felt.value.length) {
      hakAv(true);
    }
  });

  kopier.hidden = false;
  kopier.addEventListener("click", kopierTeksten);
})();
