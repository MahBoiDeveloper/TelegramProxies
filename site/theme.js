(() => {
  const storageKey = "telegram-proxies-theme";
  const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
  let preference;

  try {
    preference = localStorage.getItem(storageKey);
  } catch {
    // The theme still works when the browser blocks storage.
  }
  if (preference !== "light" && preference !== "dark") {
    preference = null;
  }

  const currentTheme = () => preference ?? (systemTheme.matches ? "dark" : "light");
  document.documentElement.dataset.theme = currentTheme();

  document.addEventListener("DOMContentLoaded", () => {
    const control = document.querySelector(".theme-switch");
    const buttons = control.querySelectorAll("button");

    function renderTheme() {
      const theme = currentTheme();
      document.documentElement.dataset.theme = theme;
      for (const button of buttons) {
        button.setAttribute("aria-pressed", String(button.dataset.setTheme === theme));
      }
    }

    for (const button of buttons) {
      button.addEventListener("click", () => {
        preference = button.dataset.setTheme;
        renderTheme();
        try {
          localStorage.setItem(storageKey, preference);
        } catch {
          // The selection remains active for this page.
        }
      });
    }

    systemTheme.addEventListener("change", renderTheme);
    renderTheme();
    control.hidden = false;
  });
})();
