// Order links (Slim Box, Pixel LED, Digital Marketing "Get Started Today", order buttons).
(function () {
  const url = (window.OLDA_CONFIG || {}).ORDER_FORM_URL || "";
  const ok = /^https:\/\/(docs\.google\.com\/forms|forms\.gle)\//.test(url);
  document.querySelectorAll("#orderLink, .js-order").forEach((a) => {
    if (ok) { a.href = url; return; }
    a.setAttribute("aria-disabled", "true");
    a.title = "Order link not set yet";
    a.addEventListener("click", (e) => e.preventDefault());
  });
})();
