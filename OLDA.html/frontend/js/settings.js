// Settings page: menu panel, gray/dark mode, remove account, customer care, feedback form.
(function () {
  const { CARE_PHONE = "", CARE_EMAIL = "" } = window.OLDA_CONFIG || {};
  const $ = (id) => document.getElementById(id);

  const btns = document.querySelectorAll("[data-sec]");
  function open(name) {
    document.querySelectorAll(".set-sec").forEach((s) => (s.hidden = s.id !== "sec-" + name));
    btns.forEach((b) => b.setAttribute("aria-selected", String(b.dataset.sec === name)));
  }
  btns.forEach((b) => b.addEventListener("click", () => open(b.dataset.sec)));

  const modeBtns = document.querySelectorAll("[data-mode]");
  function paint() { modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === OLDA_THEME.get()))); }
  modeBtns.forEach((b) => b.addEventListener("click", () => { OLDA_THEME.set(b.dataset.mode); paint(); }));
  paint();

  $("delBtn").addEventListener("click", async () => {
    const m = $("delMsg"); m.className = ""; m.textContent = "";
    if ($("delConfirm").value.trim() !== "DELETE") { m.className = "err"; m.textContent = "Type DELETE exactly to confirm."; return; }
    try {
      await api("/auth/account", { method: "DELETE", body: JSON.stringify({ confirm: "DELETE" }) });
      m.className = "ok"; m.textContent = "Your account was removed. Taking you home...";
      setTimeout(() => (location.href = "../index.html"), 2000);
    } catch (e) {
      m.className = "err"; m.textContent = e.status === 401 ? "Please sign in first, then come back to remove your account." : e.message;
    }
  });

  const care = [];
  if (/^\+?[0-9 ]{8,16}$/.test(CARE_PHONE)) care.push(["Call us", "tel:" + CARE_PHONE.replace(/ /g, ""), CARE_PHONE]);
  if (/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(CARE_EMAIL)) care.push(["Email us", "mailto:" + CARE_EMAIL, CARE_EMAIL]);
  if (care.length) {
    const body = $("careBody"); body.textContent = "";
    care.forEach(([label, href, text]) => {
      const a = document.createElement("a"); a.className = "btn btn-line"; a.href = href; a.textContent = label + ": " + text;
      body.appendChild(a); body.appendChild(document.createElement("br"));
    });
  }

  // feedback form -> /api/support/feedback (emailed to the OLDA owner)
  $("fbForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = $("fbMsg").value.trim(), err = $("fbErr"), ok = $("fbOk"), btn = e.submitter;
    ok.textContent = ""; err.textContent = "";
    if (msg.length < 10) { err.textContent = "Please write at least 10 characters."; $("fbMsg").setAttribute("aria-invalid", "true"); return; }
    $("fbMsg").setAttribute("aria-invalid", "false");
    btn.classList.add("busy"); btn.disabled = true;
    try {
      await api("/support/feedback", { method: "POST", body: JSON.stringify({ name: $("fbName").value, contact: $("fbContact").value, message: msg }) });
      ok.className = "ok"; ok.textContent = "Thank you! Your feedback was sent to OLDA.";
      $("fbForm").reset();
    } catch (x) { err.textContent = x.message; }
    finally { btn.classList.remove("busy"); btn.disabled = false; }
  });

  const h = location.hash.slice(1);
  if (["mode", "account", "care", "feedback"].includes(h)) open(h);
})();
