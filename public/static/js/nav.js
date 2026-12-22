/* Renders the app sidebar into #sidenav-root, highlighting the active page */
function renderSidenav(active) {
  const root = document.getElementById("sidenav-root");
  if (!root) return;
  const user = Auth.getUser();
  const items = [
    { href: "/dashboard.html", label: "Dashboard", icon: "🏡" },
    { href: "/checkin.html", label: "Check-in", icon: "📝" },
    { href: "/chat.html", label: "AI Chat", icon: "💬" },
    { href: "/activities.html", label: "Activities", icon: "🌿" },
    { href: "/nutrition.html", label: "Nutrition", icon: "🥗" },
    { href: "/progress.html", label: "Progress", icon: "📈" },
    { href: "/profile.html", label: "Profile", icon: "⚙️" },
  ];
  root.innerHTML = `
    <a href="/dashboard.html" class="brand"><span class="brand-mark"></span> Mood Garden</a>
    ${items.map(i => `<a href="${i.href}" class="${active === i.label ? 'active' : ''}">${i.icon} ${i.label}</a>`).join("")}
    <hr class="divider" style="border-color: rgba(255,255,255,0.08); background:none;">
    <div class="small" style="color:#A9BE9E; padding: 0 14px;">${user ? escapeHtml(user.name) : ""}</div>
    <a href="#" id="logout-link">🚪 Logout</a>
  `;
  const logoutLink = document.getElementById("logout-link");
  if (logoutLink) {
    logoutLink.addEventListener("click", async (e) => {
      e.preventDefault();
      try { await apiFetch("/auth/logout", { method: "POST" }); } catch (err) { /* ignore */ }
      Auth.clear();
      window.location.href = "/login.html";
    });
  }
}

/**
 * Signature visual: renders wellness as a growing garden stem.
 * score: 0-100 wellness score (higher = healthier/taller plant, more leaves, brighter bloom)
 */
function renderGrowthMeter(containerId, score) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const pct = Math.max(4, Math.min(100, score)) / 100;
  const stemHeight = 170 * pct;
  const leafCount = score >= 80 ? 4 : score >= 60 ? 3 : score >= 40 ? 2 : score >= 20 ? 1 : 0;
  const bloom = score >= 75;
  const stemColor = score >= 60 ? "#45573F" : score >= 35 ? "#7C9473" : "#B9832C";

  const leaves = [];
  for (let i = 0; i < leafCount; i++) {
    const y = 195 - (i + 1) * (stemHeight / (leafCount + 1));
    const side = i % 2 === 0 ? 1 : -1;
    leaves.push(`
      <ellipse cx="${45 + side * 16}" cy="${y}" rx="14" ry="8"
        fill="${side === 1 ? '#7C9473' : '#A9BE9E'}"
        transform="rotate(${side * 35} ${45 + side * 16} ${y})" />
    `);
  }

  container.innerHTML = `
    <svg viewBox="0 0 90 220" xmlns="http://www.w3.org/2000/svg" aria-label="Wellness growth meter">
      <ellipse cx="45" cy="205" rx="34" ry="8" fill="#DCE3D4" />
      <line x1="45" y1="200" x2="45" y2="${200 - stemHeight}" stroke="${stemColor}" stroke-width="5" stroke-linecap="round" />
      ${leaves.join("")}
      ${bloom ? `<circle cx="45" cy="${200 - stemHeight}" r="11" fill="#D9A441" />
                 <circle cx="45" cy="${200 - stemHeight}" r="5" fill="#B9832C" />` : ""}
    </svg>
  `;
}
