// Floating "Scroll down" button on every page. Near the bottom it becomes "Back to top".
(function () {
  const b = document.createElement("button");
  b.type = "button"; b.className = "scroll-fab"; b.id = "scrollFab";
  b.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg><span class="lbl">Scroll down</span>';
  document.body.appendChild(b);
  const lbl = b.querySelector(".lbl");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const room = () => document.documentElement.scrollHeight - innerHeight;
  const atEnd = () => scrollY >= room() - 120;
  function update() {
    b.hidden = room() < 120;
    const end = atEnd();
    b.classList.toggle("up", end);
    lbl.textContent = end ? "Back to top" : "Scroll down";
    b.setAttribute("aria-label", end ? "Back to top" : "Scroll down");
  }
  b.addEventListener("click", () => scrollTo({ top: atEnd() ? 0 : scrollY + innerHeight * 0.85, behavior: reduce ? "auto" : "smooth" }));
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  addEventListener("load", update);
  update();
})();
