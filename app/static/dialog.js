// Dialoger (EXPERIENCE.md, «dialog»). Serveren viser dialogen åpen i siden, så den virker uten
// JavaScript. Her åpnes den modalt: resten av siden, også «Logg ut», kan ikke brukes, fokus går til
// det trygge valget (autofocus), og Escape gjør det samme som det. Dialogen åpnes ved sidelasting,
// så nettleseren har ikke noe tidligere fokus å gå tilbake til. Derfor flyttes fokus ved «close».
(() => {
  for (const dialog of document.querySelectorAll("dialog[data-modal]")) {
    // close() under sender en close-hendelse senere. Da er dialogen åpen igjen, og den gjelder ikke.
    dialog.addEventListener("close", () => {
      if (!dialog.open) document.getElementById(dialog.dataset.fokusEtter)?.focus();
    });
    dialog.close();
    dialog.showModal();
  }

  // En handling i dialogen som sender et annet skjema, lukker den, så ventetilstanden på siden synes
  document.addEventListener("submit", (hendelse) => {
    const dialog = hendelse.submitter?.closest("dialog[data-modal]");
    if (dialog?.open && !hendelse.defaultPrevented && hendelse.target.method !== "dialog") {
      dialog.close();
    }
  });
})();
