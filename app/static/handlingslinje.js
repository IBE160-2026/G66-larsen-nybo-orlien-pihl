// Handlingslinjen skal aldri dekke et flerlinjefelt med fokus (EXPERIENCE.md, «Fokus»).
// scroll-padding-bottom i stilarket holder ikke: nettleseren ruller et høyt felt bare til markøren.
(() => {
  const handlingslinje = document.querySelector(".handlingslinje");

  function holdSynlig(felt) {
    requestAnimationFrame(() => {
      if (document.activeElement !== felt) return;
      const linjekant = handlingslinje.getBoundingClientRect();
      // Et manuelt forstørret felt må også få plass over handlingslinjen.
      felt.style.maxHeight = Math.max(96, window.innerHeight - linjekant.height - 16) + "px";
      const feltkant = felt.getBoundingClientRect();
      const nedreGrense = Math.min(window.innerHeight, linjekant.top);
      const overlapp = Math.ceil(feltkant.bottom + 8 - nedreGrense);
      const rulling = Math.min(overlapp, Math.floor(feltkant.top - 8));
      if (rulling > 0) window.scrollBy(0, rulling);
    });
  }

  function sjekkFokusertFelt() {
    if (document.activeElement.matches("main textarea")) holdSynlig(document.activeElement);
  }

  const storrelsesvakt = new ResizeObserver(sjekkFokusertFelt);
  storrelsesvakt.observe(handlingslinje);
  window.addEventListener("resize", sjekkFokusertFelt);
  window.addEventListener("load", sjekkFokusertFelt); // felt med autofocus har alt fokus

  for (const felt of document.querySelectorAll("main textarea")) {
    storrelsesvakt.observe(felt);
    felt.addEventListener("focus", () => holdSynlig(felt));
    felt.addEventListener("input", () => holdSynlig(felt));
  }
})();
