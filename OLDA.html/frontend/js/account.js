// Account page: sign in (mobile + password), create account, forgot password request.
(function () {
  const $ = (id) => document.getElementById(id);
  const post = (p, b) => api(p, { method: "POST", body: JSON.stringify(b) });
  const VIEWS = ["Signin", "Signup", "Forgot", "Profile"];

  function say(t, ok) { const m = $("msg"); m.textContent = t || ""; m.className = t ? (ok ? "ok" : "err") : ""; }
  function show(v) { VIEWS.forEach((n) => ($("view" + n).hidden = n !== v)); say(""); }
  function busy(btn, on) { btn.classList.toggle("busy", on); btn.disabled = on; }
  async function run(btn, fn) { busy(btn, true); try { await fn(); } catch (e) { say(e.message); } finally { busy(btn, false); } }
  function signedIn(u) { $("whoName").textContent = u.name; $("whoContact").textContent = u.phone; show("Profile"); }

  // inline red validation
  const phoneOf = (v) => /^(?:\+?91)?([6-9]\d{9})$/.test(v.replace(/[\s-]/g, ""));
  const RULES = {
    name: (v) => (v.trim() ? "" : "Enter your name"),
    phone: (v) => (phoneOf(v) ? "" : "Enter a valid 10-digit mobile number"),
    newpw: (v) => (v.length >= 8 && /[A-Za-z]/.test(v) && /\d/.test(v) ? "" : "Use 8 or more characters with letters and numbers"),
    confirm: (v) => (v === $("suPw").value ? "" : "Passwords do not match"),
    pw: (v) => (v ? "" : "Enter your password"),
  };
  function setErr(el, msg) {
    const h = el.closest(".phone,.pw-wrap") || el;
    let p = h.nextElementSibling;
    if (!p || !p.classList.contains("field-err")) { p = document.createElement("p"); p.className = "field-err"; p.setAttribute("role", "alert"); h.after(p); }
    p.textContent = msg || ""; el.setAttribute("aria-invalid", msg ? "true" : "false");
  }
  function check(el) { const m = RULES[el.dataset.v](el.value); setErr(el, m); return !m; }
  const checkAll = (...els) => els.map(check).every(Boolean);
  document.querySelectorAll("[data-v]").forEach((i) => {
    i.addEventListener("blur", () => i.value && check(i));
    i.addEventListener("input", () => i.getAttribute("aria-invalid") === "true" && check(i));
  });

  // show/hide password
  const EYE = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M1.5 12S5.5 5 12 5s10.5 7 10.5 7-4 7-10.5 7S1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  document.querySelectorAll("input[type=password]").forEach((i) => {
    const w = document.createElement("div"); w.className = "pw-wrap"; i.before(w); w.appendChild(i);
    const b = document.createElement("button"); b.type = "button"; b.className = "pw-toggle"; b.innerHTML = EYE;
    b.setAttribute("aria-label", "Show password"); b.setAttribute("aria-pressed", "false");
    b.addEventListener("click", () => {
      const s = i.type === "password"; i.type = s ? "text" : "password";
      b.setAttribute("aria-pressed", String(s)); b.setAttribute("aria-label", s ? "Hide password" : "Show password");
    });
    w.appendChild(b);
  });

  document.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => show(b.dataset.go)));

  $("signinForm").addEventListener("submit", (e) => { e.preventDefault(); if (!checkAll($("siPhone"), $("siPw"))) return;
    run(e.submitter, async () => signedIn(await post("/auth/login", { phone: $("siPhone").value, password: $("siPw").value, remember: $("remember").checked }))); });

  $("signupForm").addEventListener("submit", (e) => { e.preventDefault(); if (!checkAll($("suName"), $("suPhone"), $("suPw"), $("suPw2"))) return;
    run(e.submitter, async () => signedIn(await post("/auth/signup", { name: $("suName").value, phone: $("suPhone").value, password: $("suPw").value, remember: $("rememberUp").checked }))); });

  $("forgotForm").addEventListener("submit", (e) => { e.preventDefault(); if (!checkAll($("fgPhone"))) return;
    run(e.submitter, async () => { await post("/support/reset-request", { phone: $("fgPhone").value });
      say("Request sent. OLDA will call this number to help you set a new password.", true); }); });

  $("logoutBtn").addEventListener("click", (e) => run(e.target, async () => { await post("/auth/logout", {}); show("Signin"); say("Signed out.", true); }));

  api("/auth/me").then(signedIn).catch(() => {
    if (location.hash === "#forgot") show("Forgot"); else if (location.hash === "#signin") show("Signin");
  });
})();
