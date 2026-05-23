// Small helper to access DOM elements by ID.
const $ = (id) => document.getElementById(id);

// Central fetch helper for all backend API calls.
async function jsonFetch(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.error || "Request failed");
  return data;
}

// Prevent HTML injection when rendering API responses.
function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

// Check backend and database status using /health.
async function loadHealth() {
  const box = $("healthBox");
  try {
    const data = await jsonFetch("/health");
    box.className = "health-line ok";
    box.innerHTML = `<span class="health-dot"></span><div><strong>System Online</strong><small>Database Connected</small></div>`;
  } catch (error) {
    box.className = "health-line bad";
    box.innerHTML = `<span class="health-dot"></span><div><strong>System Offline</strong><small>Database Unavailable</small></div>`;
  }
}

// Render the latest orchestrator result.
function renderResult(data) {
  $("resultBox").className = "";
  $("resultBox").innerHTML = `
    <div>
      <span class="badge">${escapeHtml(data.intent)}</span>
      <span class="badge">${escapeHtml(data.agent)}</span>
    </div>
    <div class="confidence">${Math.round((data.confidence || 0) * 100)}% confidence · ${escapeHtml(data.status)}</div>
    <div class="response-text">${escapeHtml(data.response)}</div>
    <div class="meta-box"><strong>Request ID:</strong><br>${escapeHtml(data.request_id)}</div>
    ${data.used_memory?.length ? `<div class="meta-box"><strong>Injected Memory:</strong><br>${data.used_memory.map(escapeHtml).join("<br>")}</div>` : ""}
  `;
}

// Send user message to the /request endpoint.
async function runOrchestrator() {
  const userId = $("userId").value.trim();
  const message = $("message").value.trim();
  if (!userId || !message) {
    alert("Please enter both User ID and request message.");
    return;
  }

  const btn = $("runBtn");
  btn.disabled = true;
  btn.textContent = "Running...";
  try {
    const data = await jsonFetch("/request", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, message }),
    });
    renderResult(data);
    await loadAudit();
  } catch (error) {
    $("resultBox").className = "empty";
    $("resultBox").textContent = error.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Run Orchestrator";
  }
}

// Load append-only audit logs from SQLite.
async function loadAudit() {
  const list = $("auditList");
  try {
    const logs = await jsonFetch("/audit?limit=10");
    if (!logs.length) {
      list.className = "list empty";
      list.textContent = "No audit logs found.";
      return;
    }
    list.className = "list";
    list.innerHTML = logs.map((log) => `
      <div class="audit-item">
        <div class="audit-top">
          <span>${escapeHtml(log.intent)} · ${escapeHtml(log.agent)}</span>
          <span>${escapeHtml(log.created_at)}</span>
        </div>
        <strong>${escapeHtml(log.request)}</strong>
        <div>${escapeHtml(log.response)}</div>
        <div class="small">User: ${escapeHtml(log.user_id)} · Confidence: ${Math.round((log.confidence || 0) * 100)}% · Status: ${escapeHtml(log.status)}</div>
      </div>
    `).join("");
  } catch (error) {
    list.className = "list empty";
    list.textContent = error.message;
  }
}

// Render STM and LTM memory only after manual search.
function renderMemory(data) {
  const box = $("memoryBox");
  const items = [...(data.stm || []), ...(data.ltm || [])];
  if (!items.length) {
    box.className = "empty";
    box.textContent = "No memory found for this user.";
    return;
  }
  box.className = "";
  box.innerHTML = `
    <div class="memory-title">Memory for ${escapeHtml(data.user_id)}</div>
    ${items.map((item) => `
      <div class="memory-item">
        <div class="memory-type">${escapeHtml(item.memory_type)} · Significance ${escapeHtml(item.significance)}</div>
        <div>${escapeHtml(item.content)}</div>
        <div class="small">${escapeHtml(item.created_at)}</div>
      </div>
    `).join("")}
  `;
}

// Search memory by typed User ID.
async function loadMemory() {
  const userId = $("memoryUserId").value.trim();
  if (!userId) {
    alert("Please enter a User ID to load memory.");
    return;
  }
  const data = await jsonFetch(`/memory/${encodeURIComponent(userId)}`);
  renderMemory(data);
}

// Clear only memory records; audit logs remain unchanged.
async function clearMemory() {
  const userId = $("memoryUserId").value.trim();
  if (!userId) {
    alert("Please enter a User ID to clear memory.");
    return;
  }
  if (!confirm(`Clear memory for ${userId}? Audit logs will remain.`)) return;
  await jsonFetch(`/memory/${encodeURIComponent(userId)}`, { method: "DELETE" });
  $("memoryBox").className = "empty";
  $("memoryBox").textContent = "Memory cleared. Audit logs remain unchanged.";
}

// Wire the dashboard buttons after the page loads.
window.addEventListener("DOMContentLoaded", () => {
  loadHealth();
  loadAudit();
  $("runBtn").addEventListener("click", runOrchestrator);
  $("refreshAuditBtn").addEventListener("click", loadAudit);
  $("loadMemoryBtn").addEventListener("click", loadMemory);
  $("clearMemoryBtn").addEventListener("click", clearMemory);
});
