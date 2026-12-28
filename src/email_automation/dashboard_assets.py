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
      --bg: #f4f7fc;
      --bg-accent-1: rgba(36, 87, 197, 0.08);
      --bg-accent-2: rgba(21, 122, 79, 0.06);
      --header-bg: rgba(255, 255, 255, 0.86);
      --nav-bg: rgba(251, 252, 254, 0.82);
      --nav-active-bg: #e6eefb;
      --nav-active-border: #c5d6f4;
      --nav-active-ink: #163f96;
      --panel: rgba(255, 255, 255, 0.88);
      --panel-head: rgba(248, 250, 253, 0.86);
      --panel-soft: #eef3f8;
      --row-hover: rgba(36, 87, 197, 0.04);
      --control-bg: rgba(255, 255, 255, 0.94);
      --chip-bg: rgba(255, 255, 255, 0.84);
      --chip-active-bg: #e6eefb;
      --chip-active-border: #7ea3e6;
      --chip-active-ink: #163f96;
      --chip-count-active-bg: rgba(36, 87, 197, 0.14);
      --line: #d7dee8;
      --ink: #1e293b;
      --muted: #526176;
      --blue: #2457c5;
      --primary-bg: #2457c5;
      --primary-border: #2457c5;
      --danger-bg: #b42318;
      --green: #126b44;
      --red: #a92016;
      --amber: #8a5000;
      --status-green-bg: #e9f7ef;
      --status-blue-bg: #eaf0ff;
      --status-red-bg: #fff0ed;
      --status-amber-bg: #fff4df;
      --notice-bg: #fff8e8;
      --notice-border: #f1d08b;
      --notice-ink: #694100;
      --info-bg: rgba(234, 240, 255, 0.72);
      --info-border: rgba(36, 87, 197, 0.22);
      --info-ink: #1f3d7a;
      --toast-bg: rgba(255, 255, 255, 0.96);
      --shadow: 0 8px 24px rgba(32, 41, 56, 0.08);
      --focus-ring: #2457c5;
    }

    @media (prefers-color-scheme: dark) {
      :root {
        color-scheme: dark;
        --bg: #0b1220;
        --bg-accent-1: rgba(59, 130, 246, 0.16);
        --bg-accent-2: rgba(16, 185, 129, 0.08);
        --header-bg: rgba(15, 23, 42, 0.8);
        --nav-bg: rgba(15, 23, 42, 0.62);
        --nav-active-bg: rgba(59, 130, 246, 0.22);
        --nav-active-border: rgba(96, 165, 250, 0.48);
        --nav-active-ink: #dbeafe;
        --panel: rgba(15, 23, 42, 0.78);
        --panel-head: rgba(30, 41, 59, 0.68);
        --panel-soft: rgba(30, 41, 59, 0.88);
        --row-hover: rgba(96, 165, 250, 0.08);
        --control-bg: rgba(15, 23, 42, 0.88);
        --chip-bg: rgba(30, 41, 59, 0.72);
        --chip-active-bg: rgba(59, 130, 246, 0.26);
        --chip-active-border: rgba(96, 165, 250, 0.68);
        --chip-active-ink: #eff6ff;
        --chip-count-active-bg: rgba(96, 165, 250, 0.24);
        --line: rgba(148, 163, 184, 0.24);
        --ink: #e8eef7;
        --muted: #9eb0c7;
        --blue: #60a5fa;
        --primary-bg: #2563eb;
        --primary-border: #3b82f6;
        --danger-bg: #dc2626;
        --green: #4ade80;
        --red: #f87171;
        --amber: #fbbf24;
        --status-green-bg: rgba(34, 197, 94, 0.16);
        --status-blue-bg: rgba(59, 130, 246, 0.18);
        --status-red-bg: rgba(239, 68, 68, 0.18);
        --status-amber-bg: rgba(245, 158, 11, 0.18);
        --notice-bg: rgba(120, 53, 15, 0.34);
        --notice-border: rgba(251, 191, 36, 0.42);
        --notice-ink: #fde68a;
        --info-bg: rgba(30, 58, 138, 0.28);
        --info-border: rgba(96, 165, 250, 0.3);
        --info-ink: #dbeafe;
        --toast-bg: rgba(15, 23, 42, 0.94);
        --shadow: 0 12px 32px rgba(2, 6, 23, 0.44);
        --focus-ring: #60a5fa;
      }
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(circle at 12% 0%, var(--bg-accent-1), transparent 36%),
        radial-gradient(circle at 92% 10%, var(--bg-accent-2), transparent 32%),
        var(--bg);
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
      background: var(--header-bg);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
    }

    h1, h2, h3, p { margin: 0; }
    h1 { font-size: 18px; font-weight: 760; }
    h2 { font-size: 15px; font-weight: 720; }
    h3 { font-size: 13px; font-weight: 720; }
    small { color: var(--muted); }

    nav {
      border-bottom: 1px solid var(--line);
      background: var(--nav-bg);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
    }

    [role="tablist"] {
      display: flex;
      gap: 6px;
      overflow-x: auto;
      padding: 10px 14px;
    }

    [role="tab"] {
      flex: 0 0 auto;
      white-space: nowrap;
      color: var(--ink);
      background: transparent;
      border-color: transparent;
    }

    [role="tab"][aria-selected="true"] {
      background: var(--nav-active-bg);
      border-color: var(--nav-active-border);
      color: var(--nav-active-ink);
      text-decoration: underline;
      text-decoration-thickness: 3px;
      text-underline-offset: 6px;
    }

    [role="tab"]:focus-visible,
    [role="tabpanel"]:focus-visible {
      outline: 3px solid var(--focus-ring);
      outline-offset: 2px;
    }

    .workspace {
      min-width: 0;
      padding: 22px 24px 40px;
    }

    .toolbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
    }

    .toolbar-title {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 10px;
      min-width: 0;
    }

    .actions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }

    #sent-order { width: auto; }

    .actions input[data-search] {
      width: 210px;
      max-width: 100%;
      min-width: 160px;
    }

    .grid {
      display: grid;
      gap: 14px;
    }

    .stats {
      grid-template-columns: repeat(6, minmax(120px, 1fr));
      margin-bottom: 12px;
    }

    .stat, .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
      border-radius: 10px;
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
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
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      background: var(--panel-head);
    }

    .panel-body { padding: 16px; }

    .scope-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-height: 26px;
      padding: 3px 10px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: var(--chip-bg);
      color: var(--ink);
      font-size: 12px;
      font-weight: 650;
      white-space: nowrap;
    }

    .scope-pill strong {
      font-weight: 760;
      color: var(--blue);
    }

    .filter-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px 12px;
      margin-bottom: 10px;
      padding: 10px 12px;
      border: 1px solid var(--line);
      border-radius: 10px;
      background: var(--panel);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
    }

    .filter-chips {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }

    .filter-chip {
      min-height: 30px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: var(--chip-bg);
      color: var(--ink);
      font-size: 12px;
      font-weight: 650;
      gap: 6px;
      transition: background 120ms ease, border-color 120ms ease, color 120ms ease;
    }

    #filter-bar-queue .filter-chips { min-width: 0; max-width: 100%; }
    #filter-bar-queue .filter-chip { max-width: 100%; white-space: normal; overflow-wrap: anywhere; }

    .filter-chip:hover {
      background: var(--row-hover);
      border-color: var(--chip-active-border);
    }

    .filter-chip.active {
      background: var(--chip-active-bg);
      border-color: var(--chip-active-border);
      color: var(--chip-active-ink);
    }

    .chip-count {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 18px;
      height: 18px;
      padding: 0 5px;
      border-radius: 999px;
      background: var(--panel-soft);
      color: var(--muted);
      font-size: 11px;
      font-weight: 760;
      line-height: 1;
    }

    .filter-chip.active .chip-count {
      background: var(--chip-count-active-bg);
      color: var(--chip-active-ink);
    }

    .filter-reset {
      min-height: 30px;
      padding: 4px 10px;
      font-size: 12px;
      font-weight: 650;
      color: var(--muted);
      background: transparent;
      border-color: var(--line);
    }

    .filter-reset:hover:not(:disabled) {
      color: var(--ink);
      background: var(--row-hover);
    }

    .filter-reset:disabled {
      opacity: 0.48;
      cursor: default;
    }

    .meta-note {
      margin-bottom: 14px;
      padding: 9px 12px;
      border: 1px solid var(--info-border);
      border-radius: 9px;
      background: var(--info-bg);
      color: var(--info-ink);
      font-size: 12px;
      line-height: 1.45;
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
    }

    .results-summary {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 9px 14px;
      border-top: 1px solid var(--line);
      border-bottom: 1px solid var(--line);
      background: var(--panel-head);
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
    }

    .results-summary:first-child {
      border-top: 0;
    }

    .table-wrap {
      width: 100%;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }

    .table-wrap table {
      min-width: 680px;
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
      background: var(--panel-head);
      font-weight: 700;
    }

    tr:hover td { background: var(--row-hover); }

    button, input, select, textarea {
      font: inherit;
      border-radius: 7px;
      border: 1px solid var(--line);
    }

    button:focus-visible,
    a.button:focus-visible,
    input:focus-visible,
    select:focus-visible,
    textarea:focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }

    button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 36px;
      padding: 7px 11px;
      font-weight: 700;
      background: var(--control-bg);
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
      background: var(--control-bg);
      color: var(--ink);
      font-weight: 700;
      text-decoration: none;
    }

    button.primary {
      color: #ffffff;
      background: var(--primary-bg);
      border-color: var(--primary-border);
    }

    button.danger {
      color: #ffffff;
      background: var(--danger-bg);
      border-color: var(--danger-bg);
    }

    button:disabled {
      opacity: 0.55;
      cursor: wait;
    }

    input, select, textarea {
      width: 100%;
      padding: 9px 10px;
      background: var(--control-bg);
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

    .status.sent, .status.approved, .status.ready, .status.opt-in, .status.in-queue { color: var(--green); background: var(--status-green-bg); }
    .status.new { color: var(--blue); background: var(--status-blue-bg); }
    .status.error, .status.suppressed, .status.opt-out { color: var(--red); background: var(--status-red-bg); }
    .status.unsubscribe, .status.skip { color: var(--amber); background: var(--status-amber-bg); }

    .notice {
      margin-bottom: 16px;
      padding: 12px 14px;
      border: 1px solid var(--notice-border);
      border-radius: 8px;
      color: var(--notice-ink);
      background: var(--notice-bg);
    }

    .empty {
      padding: 24px 18px;
      color: var(--muted);
      text-align: center;
    }

    .empty-actions {
      margin-top: 10px;
      display: flex;
      justify-content: center;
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
      background: var(--toast-bg);
      color: var(--ink);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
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
      nav {
        position: sticky;
        top: 0;
        z-index: 8;
      }
      .stats { grid-template-columns: repeat(2, minmax(120px, 1fr)); }
      .split, .form-grid { grid-template-columns: 1fr; }
      header { position: static; align-items: flex-start; flex-direction: column; }
      .workspace { padding: 16px 14px 36px; }
      .actions input[data-search] { width: 100%; min-width: 0; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { transition: none !important; scroll-behavior: auto !important; }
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
    <nav>
      <div id="tabs" role="tablist" aria-label="Dashboard sections" aria-orientation="horizontal"></div>
    </nav>
    <section class="workspace">
      <div id="notice"></div>
      <section id="view" role="tabpanel" tabindex="0"></section>
    </section>
  </main>
  <div id="toast" class="toast" role="status" aria-live="polite"></div>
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
    const OPT_IN_VALUES = new Set(["yes", "y", "true", "1", "opt-in", "opted-in", "subscribed"]);
    const OPT_OUT_VALUES = new Set(["no", "n", "false", "0", "opt-out", "unsubscribed", "unsubscribe"]);
    const REPLY_STATUS_ORDER = ["new", "approved", "ready", "skip", "closed", "suppressed"];
    const REPLY_SELECT_OPTIONS = ["new", "approved", "ready", "skip", "closed"];

    let state = null;
    let currentTab = "overview";
    const search = {};
    let sentOrder = "file";
    const filters = {
      queue: "all",
      contacts: "all",
      replies: "all"
    };
    let currentFilteredReplies = [];

    const $ = (selector) => document.querySelector(selector);
    const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[char]));
    const normalizeEmail = (value) => String(value ?? "").trim().toLowerCase();
    const statusClass = (value) => String(value ?? "").trim().toLowerCase().replace(/[^a-z0-9-]+/g, "-") || "unspecified";

    function toast(message) {
      const node = $("#toast");
      node.textContent = message;
      node.classList.add("show");
      window.setTimeout(() => node.classList.remove("show"), 2600);
    }

    function captureFocusState() {
      const active = document.activeElement;
      if (!active || !active.matches) return null;
      if (active.matches("#sent-order")) return { kind: "sent-order" };
      if (active.matches("[data-search]")) {
        return {
          kind: "search",
          tab: active.dataset.search,
          start: typeof active.selectionStart === "number" ? active.selectionStart : null,
          end: typeof active.selectionEnd === "number" ? active.selectionEnd : null,
          dir: active.selectionDirection || "none"
        };
      }
      if (active.matches("[data-filter-tab]")) {
        return {
          kind: "filter",
          tab: active.dataset.filterTab,
          value: active.dataset.filterValue
        };
      }
      return null;
    }

    function restoreFocusState(saved) {
      if (!saved) return;
      if (saved.kind === "sent-order") $("#sent-order")?.focus();
      if (saved.kind === "search") {
        const input = document.querySelector(`[data-search="${saved.tab}"]`);
        if (!input) return;
        input.focus();
        if (saved.start !== null && saved.end !== null && typeof input.setSelectionRange === "function") {
          try {
            input.setSelectionRange(saved.start, saved.end, saved.dir);
          } catch {
            // Ignore selection errors on unsupported input types.
          }
        }
        return;
      }
      if (saved.kind === "filter") {
        const match = Array.from(document.querySelectorAll(`[data-filter-tab="${saved.tab}"]`))
          .find((button) => button.dataset.filterValue === saved.value);
        if (match) match.focus();
      }
    }

    function getQueueEmailSet() {
      const queueRows = Array.isArray(state?.queue) ? state.queue : [];
      const set = new Set();
      queueRows.forEach((row) => {
        const email = normalizeEmail(row?.email);
        if (email) set.add(email);
      });
      return set;
    }

    function isInQueue(row, queueSet) {
      const email = normalizeEmail(row?.email);
      return Boolean(email) && queueSet.has(email);
    }

    function contactOptInState(row) {
      const value = String(row?.opt_in ?? "").trim().toLowerCase();
      if (!value) return "unspecified";
      if (OPT_OUT_VALUES.has(value)) return "opt-out";
      if (OPT_IN_VALUES.has(value)) return "opt-in";
      return "unspecified";
    }

    function contactFilterCounts(rows, queueSet) {
      const counts = { all: rows.length, "opt-in": 0, "opt-out": 0, unspecified: 0, suppressed: 0, "in-queue": 0 };
      rows.forEach((row) => {
        counts[contactOptInState(row)] += 1;
        if (row?.suppressed) counts.suppressed += 1;
        if (isInQueue(row, queueSet)) counts["in-queue"] += 1;
      });
      return counts;
    }

    function contactMatchesFilter(row, filterValue, queueSet) {
      if (filterValue === "opt-in") return contactOptInState(row) === "opt-in";
      if (filterValue === "opt-out") return contactOptInState(row) === "opt-out";
      if (filterValue === "unspecified") return contactOptInState(row) === "unspecified";
      if (filterValue === "suppressed") return Boolean(row?.suppressed);
      if (filterValue === "in-queue") return isInQueue(row, queueSet);
      return true;
    }

    function contactOptInBadge(row) {
      const raw = String(row?.opt_in ?? "").trim();
      const kind = contactOptInState(row);
      const label = raw || "blank";
      const title = kind === "opt-in"
        ? "Recorded opt-in value (check Queue column for exact send queue membership)"
        : kind === "opt-out"
          ? "Recorded opt-out value"
          : "Blank or unrecognized opt_in value (not opted in)";
      return `<span class="status ${kind}" title="${escapeHtml(title)}">${escapeHtml(label)}</span>`;
    }

    function replyStatusKey(row) {
      const raw = String(row?.status ?? "").trim().toLowerCase();
      return raw ? `source:${raw}` : "blank";
    }

    function replyStatusLabel(key) {
      return key === "blank" ? "Not recorded" : key.slice(7);
    }

    function replyStatusCounts(rows) {
      const counts = new Map();
      rows.forEach((row) => {
        const key = replyStatusKey(row);
        counts.set(key, (counts.get(key) || 0) + 1);
      });
      return counts;
    }

    function replyFilterOptions(rows, activeFilter) {
      const counts = replyStatusCounts(rows);
      const keys = new Set(counts.keys());
      if (activeFilter && activeFilter !== "all") keys.add(activeFilter);

      const ordered = [];
      REPLY_STATUS_ORDER.forEach((status) => {
        if (keys.has(status)) {
          ordered.push(status);
          keys.delete(status);
        }
      });
      const hasBlank = keys.has("(blank)");
      keys.delete("blank");
      Array.from(keys).sort().forEach((status) => ordered.push(status));
      if (hasBlank) ordered.push("blank");

      return [
        { value: "all", label: "All", count: rows.length },
        ...ordered.map((key) => ({ value: key, label: replyStatusLabel(key), count: counts.get(key) || 0 }))
      ];
    }

    function queueConsentKey(row) {
      const raw = String(row?.consent_source ?? "").trim().toLowerCase();
      return raw ? `source:${raw}` : "blank";
    }

    function queueFilterOptions(rows, activeFilter) {
      const counts = new Map();
      rows.forEach((row) => {
        const key = queueConsentKey(row);
        counts.set(key, (counts.get(key) || 0) + 1);
      });
      const keys = new Set(counts.keys());
      if (activeFilter && activeFilter !== "all") keys.add(activeFilter);
      const hasBlank = keys.delete("blank");
      const ordered = Array.from(keys).sort();
      if (hasBlank) ordered.push("blank");
      return [
        { value: "all", label: "All", count: rows.length },
        ...ordered.map((key) => ({ value: key, label: key === "blank" ? "Not recorded" : key.slice(7), count: counts.get(key) || 0 }))
      ];
    }

    function queueRowsFiltered() {
      const active = filters.queue || "all";
      const base = active === "all"
        ? (state.queue || [])
        : (state.queue || []).filter((row) => queueConsentKey(row) === active);
      return filtered(base, "queue");
    }

    function replyStatusSelect(row) {
      const recorded = String(row?.status ?? "").trim().toLowerCase();
      const options = [...REPLY_SELECT_OPTIONS];
      let prefix = "";
      if (!recorded) {
        prefix = `<option value="" selected disabled>blank (unrecorded)</option>`;
      } else if (!options.includes(recorded)) {
        options.unshift(recorded);
      }
      const label = row?.email || row?.message_id || "reply";
      return `<select data-reply-status aria-label="Reply status for ${escapeHtml(label)}" data-message-id="${escapeHtml(row.message_id)}" data-email="${escapeHtml(row.email)}">
        ${prefix}${options.map((status) => `<option value="${escapeHtml(status)}" ${status === recorded ? "selected" : ""}>${escapeHtml(status)}</option>`).join("")}
      </select>`;
    }

    function queueScopePill() {
      const queueRows = Array.isArray(state?.queue) ? state.queue : [];
      const totalContacts = Number(state?.stats?.contacts ?? (state?.contacts || []).length);
      return `<span class="scope-pill" title="Exact count of addresses in the current send queue snapshot">Queue scope: <strong>${escapeHtml(queueRows.length)}</strong> / ${escapeHtml(totalContacts)}</span>`;
    }

    function queueScopeNote(includeSnapshotCount = true) {
      const queueRows = Array.isArray(state?.queue) ? state.queue : [];
      const totalContacts = Number(state?.stats?.contacts ?? (state?.contacts || []).length);
      const eligibleStat = Number(state?.stats?.eligible_contacts ?? queueRows.length);
      const parts = [];
      if (includeSnapshotCount) {
        parts.push(`${queueRows.length} in queue snapshot`);
      }
      parts.push(`of ${totalContacts} contact${totalContacts === 1 ? "" : "s"}`);
      if (eligibleStat !== queueRows.length) {
        parts.push(`${eligibleStat} opted-in & unsuppressed before sent/limit exclusions`);
      }
      return parts.join(" · ");
    }

    function queueScopeDetails() {
      return queueScopeNote(true);
    }

    function hasActiveFilters(tab) {
      const term = String(search[tab] || "").trim();
      const activeChip = tab in filters ? (filters[tab] || "all") : "all";
      return Boolean(term) || activeChip !== "all";
    }

    function renderFilterBar(tab, ariaLabel, options, activeValue) {
      const resetDisabled = hasActiveFilters(tab) ? "" : " disabled";
      return `<div class="filter-bar" id="filter-bar-${escapeHtml(tab)}">
        <div class="filter-chips" role="group" aria-label="${escapeHtml(ariaLabel)}">
          ${options.map((option) => {
            const active = option.value === activeValue;
            return `<button type="button" class="filter-chip${active ? " active" : ""}" data-filter-tab="${escapeHtml(tab)}" data-filter-value="${escapeHtml(option.value)}" aria-pressed="${active ? "true" : "false"}">${escapeHtml(option.label)} <span class="chip-count">${escapeHtml(option.count)}</span></button>`;
          }).join("")}
        </div>
        <button type="button" class="filter-reset" data-reset-tab="${escapeHtml(tab)}"${resetDisabled}>Reset filters</button>
      </div>`;
    }

    function updateFilterControls(tab) {
      const activeValue = tab in filters ? (filters[tab] || "all") : "all";
      document.querySelectorAll(`[data-filter-tab="${tab}"]`).forEach((button) => {
        const active = button.dataset.filterValue === activeValue;
        button.classList.toggle("active", active);
        button.setAttribute("aria-pressed", active ? "true" : "false");
      });
      const resetDisabled = !hasActiveFilters(tab);
      const barReset = document.querySelector(`#filter-bar-${tab} [data-reset-tab="${tab}"]`);
      if (barReset) barReset.disabled = resetDisabled;
    }

    function emptyState(message, { showReset = false, tab = "", resetLabel = "Reset filters" } = {}) {
      const button = showReset && tab
        ? `<div class="empty-actions"><button type="button" class="filter-reset" data-reset-tab="${escapeHtml(tab)}" data-reset-focus-search="true">${escapeHtml(resetLabel)}</button></div>`
        : "";
      return `<div class="empty"><p>${escapeHtml(message)}</p>${button}</div>`;
    }

    function wireResetButtons(root) {
      if (!root) return;
      root.querySelectorAll("[data-reset-tab]").forEach((button) => {
        button.addEventListener("click", () => {
          resetTab(button.dataset.resetTab, button.dataset.resetFocusSearch === "true");
        });
      });
    }

    function wireFilterButtons(tab) {
      const bar = $(`#filter-bar-${tab}`);
      if (!bar) return;
      bar.querySelectorAll("[data-filter-tab]").forEach((button) => {
        button.addEventListener("click", () => {
          filters[tab] = button.dataset.filterValue;
          updateFilterControls(tab);
          updateTabResults(tab);
        });
      });
      wireResetButtons(bar);
    }

    function resetTab(tab, focusSearch = false) {
      search[tab] = "";
      if (tab in filters) {
        filters[tab] = "all";
      }
      const input = document.querySelector(`[data-search="${tab}"]`);
      if (input) input.value = "";
      updateFilterControls(tab);
      updateTabResults(tab);
      if (focusSearch && input) input.focus();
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

    function tabButtons() {
      return Array.from(document.querySelectorAll('#tabs [role="tab"]'));
    }

    function setRovingTab(target) {
      tabButtons().forEach((button) => {
        button.tabIndex = button === target ? 0 : -1;
      });
    }

    // Scroll only the tablist so the rest of the page does not move.
    function revealTab(button) {
      const list = $("#tabs");
      const bounds = list.getBoundingClientRect();
      const box = button.getBoundingClientRect();
      const gutter = 14;
      if (box.left < bounds.left + gutter) {
        list.scrollLeft -= bounds.left + gutter - box.left;
      } else if (box.right > bounds.right - gutter) {
        list.scrollLeft += box.right - bounds.right + gutter;
      }
    }

    // Manual activation: arrows move focus only, because opening a section
    // rebuilds the panel and would discard unsaved form or template text.
    function handleTabKeydown(event) {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const buttons = tabButtons();
      const index = buttons.indexOf(event.target);
      if (index < 0) return;
      let next;
      if (event.key === "ArrowRight") next = (index + 1) % buttons.length;
      else if (event.key === "ArrowLeft") next = (index - 1 + buttons.length) % buttons.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = buttons.length - 1;
      else return;
      event.preventDefault();
      buttons[next].focus({ preventScroll: true });
    }

    function createTabs() {
      const list = $("#tabs");
      list.innerHTML = tabs.map(([id, label]) =>
        `<button type="button" role="tab" id="tab-${id}" data-tab="${id}" aria-controls="view">${label}</button>`
      ).join("");
      tabButtons().forEach((button) => {
        button.addEventListener("click", () => {
          if (currentTab !== button.dataset.tab) {
            currentTab = button.dataset.tab;
            render();
          }
          revealTab(button);
        });
      });
      list.addEventListener("keydown", handleTabKeydown);
      list.addEventListener("focusin", (event) => {
        setRovingTab(event.target);
        revealTab(event.target);
      });
      list.addEventListener("focusout", (event) => {
        if (!list.contains(event.relatedTarget)) setRovingTab($(`#tab-${currentTab}`));
      });
    }

    // Buttons are created once and then updated in place so focus survives renders.
    function renderTabs() {
      if (!tabButtons().length) createTabs();
      const buttons = tabButtons();
      buttons.forEach((button) => {
        const selected = button.dataset.tab === currentTab;
        button.classList.toggle("active", selected);
        button.setAttribute("aria-selected", selected ? "true" : "false");
      });
      setRovingTab(buttons.find((button) => button === document.activeElement) || $(`#tab-${currentTab}`));
      $("#view").setAttribute("aria-labelledby", `tab-${currentTab}`);
    }

    function metric(label, value) {
      return `<div class="stat"><small>${escapeHtml(label)}</small><strong>${escapeHtml(value)}</strong></div>`;
    }

    function statusBadge(value) {
      const raw = String(value ?? "").trim();
      const label = raw || "blank";
      const cls = raw ? statusClass(raw) : "unspecified";
      return `<span class="status ${escapeHtml(cls)}">${escapeHtml(label)}</span>`;
    }

    function table(rows, columns, emptyText, emptyOptions = {}) {
      if (!rows.length) {
        return emptyState(emptyText, emptyOptions);
      }
      return `<div class="table-wrap"><table><thead><tr>${
        columns.map((column) => `<th${column.width ? ` style="width:${escapeHtml(column.width)}"` : ""}>${escapeHtml(column.label)}</th>`).join("")
      }</tr></thead><tbody>${
        rows.map((row, index) => `<tr>${columns.map((column) => `<td>${column.render(row, index)}</td>`).join("")}</tr>`).join("")
      }</tbody></table></div>`;
    }

    function downloadLink(kind) {
      return `<a class="button" href="/download/${kind}?token=${encodeURIComponent(token)}">Download CSV</a>`;
    }

    function searchInput(tab) {
      return `<input type="search" aria-keyshortcuts="/ Escape" title="/ to focus search, Esc to clear" data-search="${escapeHtml(tab)}" aria-label="Search ${escapeHtml(tab)}" autocomplete="off" placeholder="Search ${escapeHtml(tab)}" value="${escapeHtml(search[tab] || "")}">`;
    }

    function handleSearchKeydown(event) {
      if (event.key !== "/" && event.key !== "Escape") return;
      if (event.defaultPrevented || event.repeat || event.isComposing ||
          event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;

      const input = $(`#view input[data-search="${currentTab}"]`);
      if (!input || input.disabled || input.closest("[hidden], [inert], details:not([open])")) return;
      if (event.key === "/") {
        if (!event.target?.closest || event.target.isContentEditable || event.target.closest("input, textarea, select, button, [role=button], [role=textbox]")) return;
        event.preventDefault();
        input.focus();
      } else if (event.target === input && document.activeElement === input && input.value) {
        event.preventDefault();
        input.value = "";
        input.dispatchEvent(new Event("input", { bubbles: true }));
      }
    }

    document.addEventListener("keydown", handleSearchKeydown);

    function wireSearch() {
      document.querySelectorAll("[data-search]").forEach((input) => {
        input.addEventListener("input", () => {
          const tab = input.dataset.search;
          search[tab] = input.value;
          updateFilterControls(tab);
          updateTabResults(tab);
        });
      });
    }

    function filtered(rows, tab) {
      const term = String(search[tab] || "").toLowerCase().trim();
      if (!term) return rows;
      return rows.filter((row) => JSON.stringify(row).toLowerCase().includes(term));
    }

    function matchSummaryHtml(tab, visibleCount, loadedCount, totalCount, extra = "") {
      const parts = [];
      if (hasActiveFilters(tab) || visibleCount !== loadedCount) {
        parts.push(`Showing ${visibleCount} of ${loadedCount} loaded`);
      } else {
        parts.push(`${loadedCount} loaded`);
      }
      if (totalCount > loadedCount) {
        parts.push(`${totalCount} total`);
      }
      if (extra) parts.push(extra);
      const resetHtml = hasActiveFilters(tab) && !(tab in filters)
        ? `<button type="button" class="filter-reset" data-reset-tab="${escapeHtml(tab)}" data-reset-focus-search="true">Reset search</button>`
        : "";
      return `<div class="results-summary" aria-live="polite"><span>${escapeHtml(parts.join(" · "))}</span>${resetHtml}</div>`;
    }

    function contactsRowsFiltered() {
      const queueSet = getQueueEmailSet();
      const base = (state.contacts || []).filter((row) => contactMatchesFilter(row, filters.contacts || "all", queueSet));
      return { rows: filtered(base, "contacts"), queueSet };
    }

    function repliesRowsFiltered() {
      const active = filters.replies || "all";
      const base = active === "all"
        ? (state.replies || [])
        : (state.replies || []).filter((row) => replyStatusKey(row) === active);
      return filtered(base, "replies");
    }

    function wireReplyRowActions(root) {
      if (!root) return;
      root.querySelectorAll("[data-reply-status]").forEach((select) => {
        select.addEventListener("change", () => updateReplyStatus(select.dataset.messageId, select.dataset.email, select.value));
      });
      root.querySelectorAll("[data-suppress-email]").forEach((button) => {
        button.addEventListener("click", () => suppressReply(button.dataset.suppressEmail, button.dataset.messageId));
      });
    }

    function updateTabResults(tab) {
      const container = $(`#results-${tab}`);
      if (!container) return;

      if (tab === "queue") {
        const allRows = state.queue || [];
        const rows = queueRowsFiltered();
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No queued recipients match the current filters or search (0 of ${allRows.length} shown).`
          : "No eligible queued recipients.";
        container.innerHTML = matchSummaryHtml("queue", rows.length, allRows.length, allRows.length, queueScopeNote(false))
          + table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Company", render: (row) => escapeHtml(row.company) },
            { label: "Consent", render: (row) => escapeHtml(row.consent_source) }
          ], message, { showReset: noMatch, tab: "queue", resetLabel: "Reset filters" });
        wireResetButtons(container);
        return;
      }

      if (tab === "contacts") {
        const allRows = state.contacts || [];
        const totalContacts = Number(state?.stats?.contacts ?? allRows.length);
        const { rows, queueSet } = contactsRowsFiltered();
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No contacts match the current filters or search (0 of ${allRows.length} shown).`
          : "No contacts CSV found. Run email-auto init.";
        container.innerHTML = matchSummaryHtml("contacts", rows.length, allRows.length, totalContacts, queueScopeDetails())
          + table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Company", render: (row) => escapeHtml(row.company) },
            { label: "Opt In", width: "106px", render: (row) => contactOptInBadge(row) },
            { label: "Consent", render: (row) => escapeHtml(row.consent_source) },
            { label: "Suppressed", width: "110px", render: (row) => row.suppressed ? statusBadge("suppressed") : "" },
            { label: "Queue", width: "96px", render: (row) => isInQueue(row, queueSet) ? `<span class="status in-queue" title="Exact match in current send queue snapshot">In queue</span>` : `<small>—</small>` }
          ], message, { showReset: noMatch, tab: "contacts", resetLabel: "Reset filters" });
        wireResetButtons(container);
        return;
      }

      if (tab === "replies") {
        const allRows = state.replies || [];
        const totalReplies = Number(state?.stats?.replies ?? allRows.length);
        const rows = repliesRowsFiltered();
        currentFilteredReplies = rows;
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No replies match the current filters or search (0 of ${allRows.length} shown).`
          : "No replies collected yet.";
        container.innerHTML = matchSummaryHtml("replies", rows.length, allRows.length, totalReplies)
          + table(rows, [
            { label: "Status", width: "148px", render: (row) => replyStatusSelect(row) },
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Category", width: "110px", render: (row) => statusBadge(row.category || "reply") },
            { label: "Subject", render: (row) => escapeHtml(row.subject) },
            { label: "Preview", render: (row) => escapeHtml(row.ai_draft || row.body_preview || row.body || "") },
            { label: "Action", width: "104px", render: (row) => `<button type="button" data-suppress-email="${escapeHtml(row.email)}" data-message-id="${escapeHtml(row.message_id)}">Suppress</button>` }
          ], message, { showReset: noMatch, tab: "replies", resetLabel: "Reset filters" });
        wireReplyRowActions(container);
        wireResetButtons(container);
        return;
      }

      if (tab === "sent") {
        const allRows = state.sent || [];
        const totalSent = Number(state?.stats?.sent_log_rows ?? allRows.length);
        const rows = orderedSentRows(filtered(allRows, "sent"));
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No sent log entries match the current search (0 of ${allRows.length} shown).`
          : "No sends logged yet.";
        container.innerHTML = matchSummaryHtml("sent", rows.length, allRows.length, totalSent)
          + table(rows, [
            { label: "Status", width: "100px", render: (row) => statusBadge(row.status) },
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Subject", render: (row) => escapeHtml(row.subject) },
            { label: "Sent At", render: (row) => escapeHtml(row.sent_at) },
            { label: "Error", render: (row) => escapeHtml(row.error) }
          ], message, { showReset: noMatch, tab: "sent", resetLabel: "Reset search" });
        wireResetButtons(container);
        return;
      }

      if (tab === "suppression") {
        const allRows = state.suppression || [];
        const totalSuppressed = Number(state?.stats?.suppressed ?? allRows.length);
        const rows = filtered(allRows, "suppression");
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No suppressed addresses match the current search (0 of ${allRows.length} shown).`
          : "No suppressed addresses.";
        container.innerHTML = matchSummaryHtml("suppression", rows.length, allRows.length, totalSuppressed)
          + table(rows, [
            { label: "Email", render: (row) => escapeHtml(row.email) },
            { label: "Reason", width: "120px", render: (row) => escapeHtml(row.reason) },
            { label: "Source", width: "130px", render: (row) => escapeHtml(row.source) },
            { label: "Created", render: (row) => escapeHtml(row.created_at) },
            { label: "Notes", render: (row) => escapeHtml(row.notes) }
          ], message, { showReset: noMatch, tab: "suppression", resetLabel: "Reset search" });
        wireResetButtons(container);
        return;
      }

      if (tab === "schedules") {
        const allRows = state.schedules || [];
        const rows = filtered(allRows, "schedules");
        const noMatch = allRows.length > 0 && rows.length === 0;
        const message = noMatch
          ? `No schedules match the current search (0 of ${allRows.length} shown).`
          : "No schedules.";
        container.innerHTML = matchSummaryHtml("schedules", rows.length, allRows.length, allRows.length)
          + table(rows, [
            { label: "Name", render: (row) => escapeHtml(row.name) },
            { label: "Run At", render: (row) => escapeHtml(row.run_at) },
            { label: "Every Min", width: "96px", render: (row) => escapeHtml(row.interval_minutes) },
            { label: "Enabled", width: "96px", render: (row) => statusBadge(row.enabled === 1 ? "ready" : "closed") },
            { label: "Command", render: (row) => escapeHtml(JSON.parse(row.args_json || "[]").join(" ")) }
          ], message, { showReset: noMatch, tab: "schedules", resetLabel: "Reset search" });
        wireResetButtons(container);
      }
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
        <p class="meta-note"><strong>${escapeHtml(queueScopeDetails())}.</strong> Recorded opt-in/opt-out fields are shown as stored; blank or unrecognized values are not opted in, and opt-outs or suppression override opt-in. Only addresses in the Send Queue snapshot are queued for CLI outreach. This dashboard is review-only and does not send emails.</p>
        <div class="split">
          <div class="panel">
            <div class="panel-head"><h2>Recent Replies</h2></div>
            ${table(state.replies.slice(0, 6), [
              { label: "Status", width: "100px", render: (row) => statusBadge(row.status) },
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
      const options = queueFilterOptions(state.queue || [], filters.queue || "all");
      $("#view").innerHTML = `
        <div class="toolbar">
          <div class="toolbar-title"><h2>Send Queue</h2>${queueScopePill()}</div>
          <div class="actions">${searchInput("queue")}</div>
        </div>
        ${renderFilterBar("queue", "Filter queue by consent source", options, filters.queue || "all")}
        <p class="meta-note">Exact send queue snapshot from opted-in, non-suppressed, not-yet-sent contacts. Opt-outs and suppression always override opt-in. This dashboard is review-only and does not send emails.</p>
        <div class="panel">
          <div id="results-queue"></div>
        </div>`;
      wireFilterButtons("queue");
      updateTabResults("queue");
      wireSearch();
    }

    function renderContacts() {
      const queueSet = getQueueEmailSet();
      const counts = contactFilterCounts(state.contacts || [], queueSet);
      const options = [
        { value: "all", label: "All", count: counts.all },
        { value: "opt-in", label: "Opt-in", count: counts["opt-in"] },
        { value: "opt-out", label: "Opt-out", count: counts["opt-out"] },
        { value: "unspecified", label: "Blank / other", count: counts.unspecified },
        { value: "suppressed", label: "Suppressed", count: counts.suppressed },
        { value: "in-queue", label: "In queue", count: counts["in-queue"] }
      ];
      $("#view").innerHTML = `
        <div class="toolbar">
          <div class="toolbar-title"><h2>Contacts</h2>${queueScopePill()}</div>
          <div class="actions">${searchInput("contacts")}${downloadLink("contacts")}</div>
        </div>
        ${renderFilterBar("contacts", "Filter contacts by recorded status", options, filters.contacts || "all")}
        <p class="meta-note">Counts reflect recorded CSV fields only (blank or unrecognized opt_in values are not opted in). Opt-in does not guarantee eligibility: suppression, opt-outs on duplicate rows, and prior sends exclude contacts. Only rows marked <strong>In queue</strong> match the exact current Send Queue snapshot.</p>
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
          <div id="results-contacts"></div>
        </div>`;
      $("#contact-add").addEventListener("click", addContact);
      $("#contacts-import").addEventListener("click", importContacts);
      wireFilterButtons("contacts");
      updateTabResults("contacts");
      wireSearch();
    }

    function renderReplies() {
      const options = replyFilterOptions(state.replies || [], filters.replies || "all");
      $("#view").innerHTML = `
        <div class="toolbar">
          <div class="toolbar-title"><h2>Replies</h2></div>
          <div class="actions">
            ${searchInput("replies")}
            ${downloadLink("replies")}
            <button id="approve-filtered" type="button">Approve Filtered</button>
            <button id="draft-filtered" type="button">Draft Filtered</button>
            <button id="preview-reply" type="button">Preview Response</button>
          </div>
        </div>
        ${renderFilterBar("replies", "Filter replies by recorded status", options, filters.replies || "all")}
        <p class="meta-note">Filter chips show actual recorded reply statuses with counts. Changing a status or using the explicit buttons above only updates local review data—no emails are sent from the dashboard.</p>
        <div class="panel">
          <div id="results-replies"></div>
        </div>
        <div class="panel">
          <div class="panel-head"><h2>Response Preview</h2></div>
          <div class="panel-body"><div id="reply-preview-output" class="preview"></div></div>
        </div>`;
      $("#approve-filtered").addEventListener("click", () => approveFiltered(currentFilteredReplies));
      $("#draft-filtered").addEventListener("click", () => draftFiltered(currentFilteredReplies));
      $("#preview-reply").addEventListener("click", previewReply);
      wireFilterButtons("replies");
      updateTabResults("replies");
      wireSearch();
    }

    function sentTime(value) {
      // Reject loose dates and calendar overflow that Date.parse silently normalizes.
      const text = String(value ?? "").trim();
      const match = /^([0-9]{4}-[0-9]{2}-[0-9]{2})(?:[T ]([01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9](?:[.][0-9]+)?)?(?:Z|[+-][0-9]{2}:?[0-9]{2})?)?$/.exec(text);
      if (!match) return Infinity;
      const time = Date.parse(text.replace(" ", "T"));
      if (!Number.isFinite(time) || new Date(match[1]).toISOString().slice(0, 10) !== match[1]) return Infinity;
      return sentOrder === "newest" ? -time : time;
    }

    function orderedSentRows(rows) {
      if (sentOrder === "file") return rows;
      if (sentOrder === "subject" || sentOrder === "status") {
        return rows.slice().sort((a, b) => String(a[sentOrder] ?? "").localeCompare(
          String(b[sentOrder] ?? ""), undefined, { sensitivity: "base" }));
      }
      return rows.map(row => ({ row, key: sentTime(row.sent_at) }))
        .sort((a, b) => a.key - b.key).map(item => item.row);
    }

    function renderSent() {
      $("#view").innerHTML = `
        <div class="toolbar"><h2>Sent Log</h2><div class="actions">
          ${searchInput("sent")}
          <select id="sent-order" aria-label="Sort sent log" aria-describedby="sent-order-note">
            <option value="file">File order</option>
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
            <option value="status">Status A–Z</option>
            <option value="subject">Subject A–Z</option>
          </select>
          ${downloadLink("sent")}
        </div></div>
        <p class="meta-note" id="sent-order-note">Sorting affects only loaded rows on screen. Exports are unchanged.</p>
        <div class="panel">
          <div id="results-sent"></div>
        </div>`;
      const order = $("#sent-order");
      order.value = sentOrder;
      order.addEventListener("change", () => {
        sentOrder = order.value;
        updateTabResults("sent");
      });
      updateTabResults("sent");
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
          <div id="results-suppression"></div>
        </div>`;
      $("#suppress-add").addEventListener("click", suppressManual);
      updateTabResults("suppression");
      wireSearch();
    }

    function renderSchedules() {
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
          <div id="results-schedules"></div>
        </div>`;
      $("#schedule-add").addEventListener("click", addSchedule);
      updateTabResults("schedules");
      wireSearch();
    }

    function render() {
      const savedFocus = captureFocusState();
      renderTabs();
      const renderers = {
        overview: renderOverview,
        queue: renderQueue,
        contacts: renderContacts,
        replies: renderReplies,
        sent: renderSent,
        templates: renderTemplates,
        suppression: renderSuppression,
        schedules: renderSchedules
      };
      renderers[currentTab]();
      restoreFocusState(savedFocus);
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
