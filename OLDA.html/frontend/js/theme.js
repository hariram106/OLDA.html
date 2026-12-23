// Applies the saved Dark/Light mode before the page paints. Loaded in <head> on every page.
(function () {
  var K = "olda-theme";
  function get() { try { return localStorage.getItem(K) === "light" ? "light" : "dark"; } catch (e) { return "dark"; } }
  function apply(t) { document.documentElement.setAttribute("data-theme", t); }
  function set(t) { apply(t); try { localStorage.setItem(K, t); } catch (e) {} }
  apply(get());
  window.OLDA_THEME = { get: get, set: set };
})();
