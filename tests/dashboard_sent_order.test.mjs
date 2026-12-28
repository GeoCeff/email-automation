import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { runInNewContext } from "node:vm";

const source = readFileSync(new URL("../src/email_automation/dashboard_assets.py", import.meta.url), "utf8");
const helpers = ["hasActiveFilters", "filtered", "matchSummaryHtml", "updateTabResults",
  "sentTime", "orderedSentRows", "renderSent"].map(name =>
  source.match(new RegExp("^    function " + name + "\\(.*?^    }$", "ms"))[0]).join("\n");

test("Sent Log sorts only displayed matches and retains file order for ties", () => {
  const sent = Object.freeze([
    { id: 1, subject: "Beta", status: "b", sent_at: "unknown" },
    { id: 2, subject: "Alpha", status: "a", sent_at: "2025-01-01T03:00:00+03:00" },
    { id: 3, subject: "beta", status: "a", sent_at: "2025-02-30" },
    { id: 4, subject: "Gamma", status: "b", sent_at: "2025-01-01T00:00:00Z" },
    { id: 5, subject: "Delta", status: "c", sent_at: "2025-01-02 00:00:00" },
    { id: 6, subject: "Echo", status: "c" },
  ].map(Object.freeze));
  const order = new EventTarget();
  const results = {};
  const elements = { "#sent-order": order, "#view": {}, "#results-sent": results };
  let shown;
  const context = {
    state: { sent, stats: { sent_log_rows: 20 } }, search: {}, filters: {},
    $: key => elements[key], escapeHtml: String, searchInput: () => "", downloadLink: () => "",
    wireSearch() {}, wireResetButtons() {}, table(rows) { shown = Array.from(rows, row => row.id); return ""; },
  };
  runInNewContext(source.match(/let sentOrder = .*?;/)[0] + "\n" + helpers + "\nrenderSent();", context);
  function check(value, expected) {
    order.value = value;
    order.dispatchEvent(new Event("change"));
    assert.deepEqual(shown, expected);
  }
  assert.equal(order.value, "file");
  assert.deepEqual(shown, [1, 2, 3, 4, 5, 6]);
  check("oldest", [2, 4, 5, 1, 3, 6]);
  check("newest", [5, 2, 4, 1, 3, 6]);
  check("status", [2, 3, 1, 4, 5, 6]);
  check("subject", [2, 1, 3, 5, 6, 4]);
  context.search.sent = "beta";
  check("newest", [1, 3]);
  assert.match(results.innerHTML, /Showing 2 of 6 loaded .* 20 total/);
  context.search.sent = "";
  context.updateTabResults("sent");
  assert.deepEqual(shown, [5, 2, 4, 1, 3, 6]);
  check("file", [1, 2, 3, 4, 5, 6]);
});
