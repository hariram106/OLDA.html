// Fetch wrapper for the FastAPI backend. Throws Error with a readable message.
const API_BASE = "/api";
async function api(path, options = {}) {
  let res;
  try {
    res = await fetch(API_BASE + path, {
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch (e) {
    throw new Error("Cannot reach the server. Start the backend and open the site at http://127.0.0.1:8000");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    let d = data.detail;
    if (Array.isArray(d)) d = d.map((x) => String(x.msg).replace(/^Value error, /, "")).join(". ");
    const err = new Error(d || "Something went wrong (" + res.status + ")");
    err.status = res.status;
    throw err;
  }
  return data;
}
window.api = api;
