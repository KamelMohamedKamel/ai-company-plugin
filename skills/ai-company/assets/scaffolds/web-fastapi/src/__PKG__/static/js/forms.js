export function enhanceForms(root = document) {
  for (const form of root.querySelectorAll("form[data-enhance]")) {
    const status = form.parentElement.querySelector("[data-verify-unit='ContactStatus']");
    const button = form.querySelector("button[type=submit]");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const setState = (state, text) => {
        status.dataset.verifyState = state;
        status.textContent = text;
      };
      button.disabled = true;
      setState("sending", "Sending…");
      try {
        const response = await fetch(form.dataset.enhance, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(Object.fromEntries(new FormData(form))),
        });
        if (response.status === 201) {
          form.reset();
          setState("sent", "Thanks, your message is on its way. We reply within two working days.");
        } else if (response.status === 422) {
          setState("invalid", "Please check the highlighted fields: a name, a valid email and at least 10 characters of message.");
        } else {
          setState("error", "Something went wrong on our side. Please try again in a minute.");
        }
      } catch {
        setState("error", "You seem to be offline. Check your connection and try again.");
      } finally {
        button.disabled = false;
      }
    });
  }
}
