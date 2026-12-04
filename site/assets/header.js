/* Shared header: theme button (saved as em-theme) and the report's language links (em-lang).
   The first paint already has data-theme from the inline script in <head>. */
(function () {
  var root = document.documentElement, btn = document.querySelector(".theme-btn");
  var save = function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } };

  document.querySelectorAll(".lang a[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () { save("em-lang", a.dataset.lang); });
  });
  if (!btn) return;

  function label() {
    var dark = root.dataset.theme === "dark", pt = root.lang.indexOf("pt") === 0;
    var t = dark ? (pt ? "Mudar para o modo claro" : "Switch to light mode") : (pt ? "Mudar para o modo escuro" : "Switch to dark mode");
    btn.setAttribute("aria-label", t); btn.title = t;
  }
  btn.hidden = false; label();
  btn.addEventListener("click", function () {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    save("em-theme", root.dataset.theme);
    label();
    document.dispatchEvent(new CustomEvent("em-theme"));
  });
  new MutationObserver(label).observe(root, { attributes: true, attributeFilter: ["lang"] });
})();
