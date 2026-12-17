import { enhanceForms } from "./forms.js";

document.documentElement.classList.add("js");

const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (toggle && nav) {
  const setOpen = (open) => {
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.dataset.verifyOpen = String(open);
  };
  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
  document.addEventListener("keydown", (event) => event.key === "Escape" && setOpen(false));
}

for (const el of document.querySelectorAll(".reveal")) el.classList.add("is-visible");

const year = document.querySelector("[data-year]");
if (year) year.textContent = String(new Date().getFullYear());

enhanceForms();
