// Panel glow follows the cursor; stats count up once when visible.
(function () {
  document.querySelectorAll(".panel").forEach((p) => {
    p.addEventListener("pointermove", (e) => {
      const r = p.getBoundingClientRect();
      p.style.setProperty("--mx", e.clientX - r.left + "px");
      p.style.setProperty("--my", e.clientY - r.top + "px");
    });
  });

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const nums = document.querySelectorAll("[data-count]");
  if (reduce || !("IntersectionObserver" in window)) return;
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      io.unobserve(en.target);
      const el = en.target;
      const end = parseFloat(el.dataset.count);
      const dec = parseInt(el.dataset.decimals || "0", 10);
      const suf = el.dataset.suffix || "";
      const t0 = performance.now();
      (function tick(t) {
        const k = Math.min((t - t0) / 1200, 1);
        const v = end * (1 - Math.pow(1 - k, 3));
        el.textContent = v.toLocaleString("en-IN", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (k === 1 ? suf : "");
        if (k < 1) requestAnimationFrame(tick);
      })(t0);
    });
  });
  nums.forEach((n) => io.observe(n));
})();
