/* Mood Garden — shared API + auth helper */
const API_BASE = "/api";

const Auth = {
  getAccessToken() { return localStorage.getItem("mg_access_token"); },
  getRefreshToken() { return localStorage.getItem("mg_refresh_token"); },
  getUser() {
    const raw = localStorage.getItem("mg_user");
    return raw ? JSON.parse(raw) : null;
  },
  setSession({ access_token, refresh_token, user }) {
    if (access_token) localStorage.setItem("mg_access_token", access_token);
    if (refresh_token) localStorage.setItem("mg_refresh_token", refresh_token);
    if (user) localStorage.setItem("mg_user", JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem("mg_access_token");
    localStorage.removeItem("mg_refresh_token");
    localStorage.removeItem("mg_user");
  },
  requireAuth(redirectTo = "/login.html") {
    if (!this.getAccessToken()) {
      window.location.href = redirectTo;
      return false;
    }
    return true;
  },
  requireRole(role, redirectTo = "/login.html") {
    const user = this.getUser();
    if (!this.getAccessToken() || !user || user.role !== role) {
      window.location.href = redirectTo;
      return false;
    }
    return true;
  },
};

async function apiFetch(path, { method = "GET", body, auth = true, retry = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = Auth.getAccessToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  // Auto-refresh on expired access token, then retry once.
  if (res.status === 401 && auth && retry && Auth.getRefreshToken()) {
    const refreshed = await tryRefreshToken();
    if (refreshed) return apiFetch(path, { method, body, auth, retry: false });
    Auth.clear();
    window.location.href = "/login.html";
    return null;
  }

  let data = null;
  try { data = await res.json(); } catch (e) { /* no body */ }

  if (!res.ok) {
    const err = new Error((data && data.error) || `Request failed (${res.status})`);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

async function tryRefreshToken() {
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { Authorization: `Bearer ${Auth.getRefreshToken()}` },
    });
    if (!res.ok) return false;
    const data = await res.json();
    Auth.setSession({ access_token: data.access_token });
    return true;
  } catch (e) {
    return false;
  }
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function showError(el, message) {
  if (!el) return;
  el.textContent = message;
  el.classList.remove("hidden");
}
function hideError(el) {
  if (!el) return;
  el.classList.add("hidden");
  el.textContent = "";
}

function categoryBadgeClass(category) {
  switch ((category || "").toLowerCase()) {
    case "low": return "badge-low";
    case "moderate": return "badge-moderate";
    case "high": return "badge-high";
    case "severe": return "badge-severe";
    default: return "badge-moderate";
  }
}

function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso.endsWith("Z") ? iso : iso + "Z"); // server times are UTC
  return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}
