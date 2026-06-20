from __future__ import annotations


DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Auto Response Email</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f5f7fb;
      --panel: #ffffff;
      --panel-soft: #eef3f8;
      --line: #d7dee8;
      --ink: #202938;
      --muted: #617084;
      --blue: #2457c5;
      --green: #157a4f;
      --red: #b42318;
      --amber: #9a5b00;
      --shadow: 0 8px 24px rgba(32, 41, 56, 0.08);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 14px;
      line-height: 1.5;
    }

    header {
      position: sticky;
      top: 0;
      z-index: 10;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      min-height: 68px;
      padding: 12px 24px;
      background: rgba(255, 255, 255, 0.92);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(14px);
    }

    h1, h2, h3, p { margin: 0; }
    h1 { font-size: 18px; font-weight: 760; }
    h2 { font-size: 15px; font-weight: 720; }
    h3 { font-size: 13px; font-weight: 720; }
    small { color: var(--muted); }

    main {
      display: grid;
      grid-template-columns: 220px minmax(0, 1fr);
      min-height: calc(100vh - 68px);
    }

    nav {
      padding: 18px 14px;
      border-right: 1px solid var(--line);
      background: #fbfcfe;
    }

    nav button {
      width: 100%;
      justify-content: flex-start;
      margin-bottom: 6px;
      color: var(--ink);
      background: transparent;
      border-color: transparent;
    }

    nav button.active {
      background: #e6eefb;
      border-color: #c5d6f4;
      color: #163f96;
    }

    .workspace {
      min-width: 0;
      padding: 22px 24px 40px;
    }

    .toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 18px;
    }

    .actions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }

    .grid {
      display: grid;
      gap: 14px;
    }

    .stats {
      grid-template-columns: repeat(6, minmax(120px, 1fr));
      margin-bottom: 18px;
    }

    .stat, .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
      border-radius: 8px;
    }

    .stat {
      min-height: 84px;
      padding: 14px;
    }

    .stat strong {
      display: block;
      margin-top: 6px;
      font-size: 24px;
      line-height: 1;
    }

    .panel {
      overflow: hidden;
      margin-bottom: 16px;
    }

    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      background: #fbfcfe;
    }

    .panel-body { padding: 16px; }

    table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }

    th, td {
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      overflow-wrap: anywhere;
    }

    th {
      font-size: 12px;
      color: var(--muted);
      background: #fbfcfe;
      font-weight: 700;
    }

    tr:hover td { background: #f8fbff; }

    button, input, select, textarea {
      font: inherit;
      border-radius: 7px;
      border: 1px solid var(--line);
    }

    button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 36px;
      padding: 7px 11px;
      font-weight: 700;
      background: #ffffff;
      color: var(--ink);
      cursor: pointer;
    }

    a.button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 36px;
      padding: 7px 11px;
      border-radius: 7px;
      border: 1px solid var(--line);
      background: #ffffff;
      color: var(--ink);
      font-weight: 700;
      text-decoration: none;
    }

    button.primary {
      color: #ffffff;
      background: var(--blue);
      border-color: var(--blue);
    }

    button.danger {
      color: #ffffff;
      background: var(--red);
      border-color: var(--red);
    }

    button:disabled {
      opacity: 0.55;
      cursor: wait;
    }

    input, select, textarea {
      width: 100%;
      padding: 9px 10px;
      background: #ffffff;
      color: var(--ink);
    }

    textarea {
      min-height: 220px;
      resize: vertical;
      font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
      line-height: 1.45;
    }

    label {
      display: grid;
      gap: 6px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
    }

    .form-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(120px, 1fr));
      gap: 12px;
      align-items: end;
    }

    .split {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(280px, 0.72fr);
      gap: 16px;
      align-items: start;
    }

    .status {
      display: inline-flex;
      align-items: center;
      min-height: 24px;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 780;
      background: var(--panel-soft);
      color: var(--muted);
      white-space: nowrap;
    }

    .status.sent, .status.approved, .status.ready { color: var(--green); background: #e9f7ef; }
    .status.new { color: var(--blue); background: #eaf0ff; }
    .status.error, .status.suppressed { color: var(--red); background: #fff0ed; }
    .status.unsubscribe { color: var(--amber); background: #fff4df; }

    .notice {
      margin-bottom: 16px;
      padding: 12px 14px;
      border: 1px solid #f1d08b;
      border-radius: 8px;
      color: #694100;
      background: #fff8e8;
    }

    .empty {
      padding: 22px;
      color: var(--muted);
      text-align: center;
    }

    .preview {
      min-height: 220px;
      padding: 14px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #0f172a;
      color: #e5e7eb;
      white-space: pre-wrap;
      overflow: auto;
      font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
      font-size: 12px;
    }

    .toast {
      position: fixed;
      right: 18px;
      bottom: 18px;
      max-width: 420px;
      padding: 12px 14px;
      border-radius: 8px;
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
      background: #ffffff;
      transform: translateY(120px);
      opacity: 0;
      transition: 160ms ease;
      z-index: 40;
    }

    .toast.show {
      transform: translateY(0);
      opacity: 1;
    }

    .hide { display: none !important; }

    @media (max-width: 980px) {
      main { grid-template-columns: 1fr; }
      nav {
        position: sticky;
        top: 68px;
        z-index: 8;
        display: flex;
        gap: 6px;
        overflow-x: auto;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      nav button {
        width: auto;
        white-space: nowrap;
        margin: 0;
      }
      .stats { grid-template-columns: repeat(2, minmax(120px, 1fr)); }
      .split, .form-grid { grid-template-columns: 1fr; }
      header { align-items: flex-start; flex-direction: column; }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Auto Response Email</h1>
      <small id="project-path"></small>
    </div>
    <div class="actions">
      <button id="refresh-button" class="primary" type="button">Refresh</button>
    </div>
  </header>
  <main>
    <nav id="tabs"></nav>
    <section class="workspace">
      <div id="notice"></div>
      <section id="view"></section>
    </section>
  </main>
  <div id="toast" class="toast"></div>
  <script>
    window.DASHBOARD_TOKEN = "__TOKEN__";
  </script>
  <script>
    const token = window.DASHBOARD_TOKEN;
    const tabs = [
      ["overview", "Overview"],
      ["queue", "Queue"],
      ["contacts", "Contacts"],
      ["replies", "Replies"],
      ["sent", "Sent"],
      ["templates", "Templates"],
      ["suppression", "Suppression"],
      ["schedules", "Schedules"]
    ];
    let state = null;
    let currentTab = "overview";
    const search = {};

    const $ = (selector) => document.querySelector(selector);
    const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[char]));

    function toast(message) {
      const node = $("#toast");
      node.textContent = message;
      node.classList.add("show");
      window.setTimeout(() => node.classList.remove("show"), 2600);
    }

    async function api(path, options = {}) {
      const response = await fetch(path, {
        ...options,
        headers: {
          "Content-Type": "application/json",
          "X-Dashboard-Token": token,
          ...(options.headers || {})
        }
      });
      const text = await response.text();
      let payload = {};
      if (text) {
        try { payload = JSON.parse(text); } catch { payload = { error: text }; }
      }
      if (!response.ok) {
        throw new Error(payload.error || `Request failed: ${response.status}`);
      }
      return payload;
    }

    async function loadState() {
      state = await api("/api/state");
      $("#project-path").textContent = state.project_root;
      renderNotice();
      render();
    }

    function renderNotice() {
      const notice = $("#notice");
      if (!state.issues.length) {
        notice.innerHTML = "";
        return;
      }
      notice.innerHTML = `<div class="notice">${state.issues.map(escapeHtml).join("<br>")}</div>`;
    }

    function renderTabs() {
      $("#tabs").innerHTML = tabs.map(([id, label]) =>
        `<button type="button" class="${id === currentTab ? "active" : ""}" data-tab="${id}">${label}</button>`
      ).join("");
      document.querySelectorAll("[data-tab]").forEach((button) => {
        button.addEventListener("click", () => {
          currentTab = button.dataset.tab;
          render();
        });
      });
    }

    function metric(label, value) {
      return `<div class="stat"><small>${escapeHtml(label)}</small><strong>${escapeHtml(value)}</strong></div>`;
    }

    function statusBadge(value) {
      const normalized = String(value || "new").toLowerCase();
      return `<span class="status ${escapeHtml(normalized)}">${escapeHtml(value || "new")}</span>`;
    }

    function table(rows, columns, emptyText) {
      if (!rows.length) {
        return `<div class="empty">${escapeHtml(emptyText)}</div>`;
      }
      return `<table><thead><tr>${columns.map((column) => `<th>${escapeHtml(column.label)}</th>`).join("")}</tr></thead><tbody>${
        rows.map((row, index) => `<tr>${columns.map((column) => `<td>${column.render(row, index)}</td>`).join("")}</tr>`).join("")
      }</tbody></table>`;
    }

    function downloadLink(kind) {
      return `<a class="button" href="/download/${kind}?token=${encodeURIComponent(token)}">Download CSV</a>`;
    }

    function searchInput(tab) {
      return `<input data-search="${tab}" placeholder="Search" value="${escapeHtml(search[tab] || "")}">`;
    }

    function wireSearch() {
      document.querySelectorAll("[data-search]").forEach((input) => {
        input.addEventListener("input", () => {
          search[input.dataset.search] = input.value;
          render();
        });
      });
    }

    function filtered(rows, tab) {
      const term = String(search[tab] || "").toLowerCase().trim();
      if (!term) return rows;
      return rows.filter((row) => JSON.stringify(row).toLowerCase().includes(term));
    }

    function renderOverview() {
      const s = state.stats;
      $("#view").innerHTML = `
        <div class="grid stats">
          ${metric("Contacts", s.contacts)}
          ${metric("Eligible", s.eligible_contacts)}
          ${metric("Suppressed", s.suppressed)}
          ${metric("Sent", s.sent)}
          ${metric("Replies", s.replies)}
          ${metric("Approved", s.approved_replies)}
        </div>
        <div class="split">
          <div class="panel">
            <div class="panel-head"><h2>Recent Replies</h2></div>
            ${table(state.replies.slice(0, 6), [
              { label: "Status", render: (row) => statusBadge(row.status) },
              { label: "Email", render: (row) => escapeHtml(row.email) },
              { label: "Subject", render: (row) => escapeHtml(row.subject) },
              { label: "Preview", render: (row) => escapeHtml(row.body_preview || row.body || "") }
            ], "No replies collected yet.")}
          </div>
          <div class="panel">
            <div class="panel-head"><h2>Preview Outreach</h2></div>
            <div class="panel-body">
              <div class="form-grid">
                <label>Subject <input id="overview-subject" value="${escapeHtml(state.defaults.subject)}"></label>
                <label>Limit <input id="overview-limit" type="number" min="1" value="1"></label>
                <button id="overview-preview" class="primary" type="button">Preview</button>
              </div>
              <div id="overview-preview-output" class="preview" style="margin-top: 12px;"></div>
            </div>
          </div>
        </div>`;
      $("#overview-preview").addEventListener("click", previewOutreach);
    }

    function renderQueue() {
      const rows = filtered(state.queue, "queue");
      $("#view").innerHTML = `
        <div class="toolbar">
          <h2>Send Queue</h2>
          <div class="actions">${searchInput("queue")}</div>
        </div>
        <div class="panel">
          ${table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Company", render: (row) => escapeHtml(row.company) },
            { label: "Consent", render: (row) => escapeHtml(row.consent_source) }
          ], "No eligible queued recipients.")}
        </div>`;
      wireSearch();
    }

    function renderContacts() {
      const rows = filtered(state.contacts, "contacts");
      $("#view").innerHTML = `
        <div class="toolbar">
          <h2>Contacts</h2>
          <div class="actions">${searchInput("contacts")}${downloadLink("contacts")}</div>
        </div>
        <div class="panel">
          <div class="panel-body">
            <div class="form-grid">
              <label>Email <input id="contact-email" placeholder="person@example.com"></label>
              <label>First name <input id="contact-first"></label>
              <label>Last name <input id="contact-last"></label>
              <label>Company <input id="contact-company"></label>
              <label>Opt in <select id="contact-opt-in"><option value="yes">yes</option><option value="no">no</option></select></label>
              <label>Consent source <input id="contact-consent" placeholder="Signup, referral, event"></label>
              <label>Notes <input id="contact-notes"></label>
              <button id="contact-add" class="primary" type="button">Add Contact</button>
            </div>
            <div class="form-grid" style="margin-top: 12px;">
              <label>Import CSV <input id="contacts-import-file" type="file" accept=".csv,text/csv"></label>
              <label>Mode <select id="contacts-import-mode"><option value="append">append new</option><option value="replace">replace file</option></select></label>
              <button id="contacts-import" type="button">Import Contacts</button>
            </div>
          </div>
          ${table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Company", render: (row) => escapeHtml(row.company) },
            { label: "Opt In", render: (row) => statusBadge(row.opt_in || "no") },
            { label: "Consent", render: (row) => escapeHtml(row.consent_source) },
            { label: "Suppressed", render: (row) => row.suppressed ? statusBadge("suppressed") : "" }
          ], "No contacts CSV found. Run email-auto init.")}
        </div>`;
      $("#contact-add").addEventListener("click", addContact);
      $("#contacts-import").addEventListener("click", importContacts);
      wireSearch();
    }

    function renderReplies() {
      const rows = filtered(state.replies, "replies");
      $("#view").innerHTML = `
        <div class="toolbar">
          <h2>Replies</h2>
          <div class="actions">
            ${searchInput("replies")}
            ${downloadLink("replies")}
            <button id="approve-filtered" type="button">Approve Filtered</button>
            <button id="draft-filtered" type="button">Draft Filtered</button>
            <button id="preview-reply" type="button">Preview Response</button>
          </div>
        </div>
        <div class="panel">
          ${table(rows, [
            { label: "Status", render: (row) => `<select data-reply-status data-message-id="${escapeHtml(row.message_id)}" data-email="${escapeHtml(row.email)}">
              ${["new", "approved", "ready", "skip", "closed"].map((status) => `<option value="${status}" ${status === (row.status || "new") ? "selected" : ""}>${status}</option>`).join("")}
            </select>` },
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Category", render: (row) => statusBadge(row.category || "reply") },
            { label: "Subject", render: (row) => escapeHtml(row.subject) },
            { label: "Preview", render: (row) => escapeHtml(row.ai_draft || row.body_preview || row.body || "") },
            { label: "Action", render: (row) => `<button type="button" data-suppress-email="${escapeHtml(row.email)}" data-message-id="${escapeHtml(row.message_id)}">Suppress</button>` }
          ], "No replies collected yet.")}
        </div>
        <div class="panel">
          <div class="panel-head"><h2>Response Preview</h2></div>
          <div class="panel-body"><div id="reply-preview-output" class="preview"></div></div>
        </div>`;
      document.querySelectorAll("[data-reply-status]").forEach((select) => {
        select.addEventListener("change", () => updateReplyStatus(select.dataset.messageId, select.dataset.email, select.value));
      });
      document.querySelectorAll("[data-suppress-email]").forEach((button) => {
        button.addEventListener("click", () => suppressReply(button.dataset.suppressEmail, button.dataset.messageId));
      });
      $("#approve-filtered").addEventListener("click", () => approveFiltered(rows));
      $("#draft-filtered").addEventListener("click", () => draftFiltered(rows));
      $("#preview-reply").addEventListener("click", previewReply);
      wireSearch();
    }

    function renderSent() {
      const rows = filtered(state.sent, "sent");
      $("#view").innerHTML = `
        <div class="toolbar"><h2>Sent Log</h2><div class="actions">${searchInput("sent")}${downloadLink("sent")}</div></div>
        <div class="panel">
          ${table(rows, [
            { label: "Status", render: (row) => statusBadge(row.status) },
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Subject", render: (row) => escapeHtml(row.subject) },
            { label: "Sent At", render: (row) => escapeHtml(row.sent_at) },
            { label: "Error", render: (row) => escapeHtml(row.error) }
          ], "No sends logged yet.")}
        </div>`;
      wireSearch();
    }

    function renderTemplates() {
      $("#view").innerHTML = `
        <div class="split">
          <div class="panel">
            <div class="panel-head"><h2>Outreach Template</h2><button id="save-outreach" class="primary" type="button">Save</button></div>
            <div class="panel-body"><textarea id="outreach-template">${escapeHtml(state.templates.outreach)}</textarea></div>
          </div>
          <div class="panel">
            <div class="panel-head"><h2>Reply Template</h2><button id="save-reply" class="primary" type="button">Save</button></div>
            <div class="panel-body"><textarea id="reply-template">${escapeHtml(state.templates.reply)}</textarea></div>
          </div>
        </div>`;
      $("#save-outreach").addEventListener("click", () => saveTemplate("outreach", $("#outreach-template").value));
      $("#save-reply").addEventListener("click", () => saveTemplate("reply", $("#reply-template").value));
    }

    function renderSuppression() {
      const rows = filtered(state.suppression, "suppression");
      $("#view").innerHTML = `
        <div class="toolbar"><h2>Suppression List</h2><div class="actions">${searchInput("suppression")}${downloadLink("suppression")}</div></div>
        <div class="panel">
          <div class="panel-body">
            <div class="form-grid">
              <label>Email <input id="suppress-email" placeholder="person@example.com"></label>
              <label>Reason <input id="suppress-reason" value="manual"></label>
              <label>Notes <input id="suppress-notes"></label>
              <button id="suppress-add" class="danger" type="button">Suppress</button>
            </div>
          </div>
          ${table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Reason", render: (row) => escapeHtml(row.reason) },
            { label: "Source", render: (row) => escapeHtml(row.source) },
            { label: "Created", render: (row) => escapeHtml(row.created_at) },
            { label: "Notes", render: (row) => escapeHtml(row.notes) }
          ], "No suppressed addresses.")}
        </div>`;
      $("#suppress-add").addEventListener("click", suppressManual);
      wireSearch();
    }

    function renderSchedules() {
      const rows = filtered(state.schedules, "schedules");
      $("#view").innerHTML = `
        <div class="toolbar"><h2>Schedules</h2><div class="actions">${searchInput("schedules")}</div></div>
        <div class="panel">
          <div class="panel-body">
            <div class="form-grid">
              <label>Name <input id="schedule-name" value="Daily collect"></label>
              <label>Run at <input id="schedule-run-at" type="datetime-local"></label>
              <label>Interval minutes <input id="schedule-interval" type="number" min="0" value="0"></label>
              <label>Command <input id="schedule-command" value="collect --since-days 1"></label>
              <button id="schedule-add" class="primary" type="button">Add Schedule</button>
            </div>
          </div>
          ${table(rows, [
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Run At", render: (row) => escapeHtml(row.run_at) },
            { label: "Every Min", render: (row) => escapeHtml(row.interval_minutes) },
            { label: "Enabled", render: (row) => statusBadge(row.enabled === 1 ? "ready" : "closed") },
            { label: "Command", render: (row) => escapeHtml(JSON.parse(row.args_json || "[]").join(" ")) }
          ], "No schedules.")}
        </div>`;
      $("#schedule-add").addEventListener("click", addSchedule);
      wireSearch();
    }

    function render() {
      renderTabs();
      const renderers = {
        overview: renderOverview,
        contacts: renderContacts,
        replies: renderReplies,
        sent: renderSent,
        templates: renderTemplates,
        suppression: renderSuppression,
        schedules: renderSchedules
      };
      renderers[currentTab]();
    }

    async function updateReplyStatus(messageId, email, status) {
      await api("/api/replies/status", {
        method: "POST",
        body: JSON.stringify({ message_id: messageId, email, status })
      });
      toast("Reply status updated");
      await loadState();
    }

    async function suppressReply(email, messageId) {
      await api("/api/suppression", {
        method: "POST",
        body: JSON.stringify({ email, reason: "manual", notes: `Suppressed from reply ${messageId || ""}` })
      });
      toast("Address suppressed");
      await loadState();
    }

    async function approveFiltered(rows) {
      const message_ids = rows.map((row) => row.message_id).filter(Boolean);
      await api("/api/replies/statuses", {
        method: "POST",
        body: JSON.stringify({ message_ids, status: "approved" })
      });
      toast(`Approved ${message_ids.length} filtered replies`);
      await loadState();
    }

    async function draftFiltered(rows) {
      const message_ids = rows.map((row) => row.message_id).filter(Boolean);
      const payload = await api("/api/drafts", {
        method: "POST",
        body: JSON.stringify({ message_ids })
      });
      toast(`Drafted ${payload.drafted} replies`);
      await loadState();
    }

    async function suppressManual() {
      await api("/api/suppression", {
        method: "POST",
        body: JSON.stringify({
          email: $("#suppress-email").value,
          reason: $("#suppress-reason").value || "manual",
          notes: $("#suppress-notes").value
        })
      });
      toast("Address suppressed");
      await loadState();
    }

    async function addContact() {
      await api("/api/contacts", {
        method: "POST",
        body: JSON.stringify({
          email: $("#contact-email").value,
          first_name: $("#contact-first").value,
          last_name: $("#contact-last").value,
          company: $("#contact-company").value,
          opt_in: $("#contact-opt-in").value,
          consent_source: $("#contact-consent").value,
          notes: $("#contact-notes").value
        })
      });
      toast("Contact added");
      await loadState();
    }

    async function importContacts() {
      const file = $("#contacts-import-file").files[0];
      if (!file) {
        toast("Choose a CSV file first");
        return;
      }
      const csv = await file.text();
      const payload = await api("/api/contacts/import", {
        method: "POST",
        body: JSON.stringify({ csv, mode: $("#contacts-import-mode").value })
      });
      toast(`Imported ${payload.imported} contacts`);
      await loadState();
    }

    async function addSchedule() {
      const localValue = $("#schedule-run-at").value;
      if (!localValue) {
        toast("Choose a run time");
        return;
      }
      const runAt = new Date(localValue).toISOString();
      await api("/api/schedules", {
        method: "POST",
        body: JSON.stringify({
          name: $("#schedule-name").value,
          run_at: runAt,
          interval_minutes: Number($("#schedule-interval").value || 0),
          command: $("#schedule-command").value
        })
      });
      toast("Schedule added");
      await loadState();
    }

    async function saveTemplate(kind, content) {
      await api("/api/templates", {
        method: "POST",
        body: JSON.stringify({ kind, content })
      });
      toast("Template saved");
      await loadState();
    }

    async function previewOutreach() {
      const output = $("#overview-preview-output");
      output.textContent = "Preparing preview...";
      try {
        const payload = await api("/api/preview/outreach", {
          method: "POST",
          body: JSON.stringify({
            subject: $("#overview-subject").value,
            limit: Number($("#overview-limit").value || 1)
          })
        });
        output.textContent = payload.preview || "No eligible contacts.";
      } catch (error) {
        output.textContent = error.message;
      }
    }

    async function previewReply() {
      const output = $("#reply-preview-output");
      output.textContent = "Preparing preview...";
      try {
        const payload = await api("/api/preview/reply", {
          method: "POST",
          body: JSON.stringify({ limit: 1 })
        });
        output.textContent = payload.preview || "No eligible replies.";
      } catch (error) {
        output.textContent = error.message;
      }
    }

    $("#refresh-button").addEventListener("click", () => loadState().then(() => toast("Dashboard refreshed")));
    loadState().catch((error) => {
      $("#view").innerHTML = `<div class="notice">${escapeHtml(error.message)}</div>`;
    });
  </script>
</body>
</html>
"""
