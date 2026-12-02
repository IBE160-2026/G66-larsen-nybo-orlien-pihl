const leverandorvarsel = document.getElementById("leverandorvarsel");
const avbrytLeverandor = document.getElementById("leverandor-avbryt");
if (typeof leverandorvarsel.showModal === "function") {
  leverandorvarsel.close();
  leverandorvarsel.showModal();
  avbrytLeverandor.focus();
  leverandorvarsel.addEventListener("cancel", (hendelse) => {
    hendelse.preventDefault();
    if (!leverandorvarsel.querySelector("button[value='send-og-analyser']").disabled) {
      avbrytLeverandor.form.requestSubmit(avbrytLeverandor);
    }
  });
}
