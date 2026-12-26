import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { runInNewContext } from "node:vm";

// Execute only the search helpers, without dashboard startup or API access.
const source = readFileSync(new URL("../src/email_automation/dashboard_assets.py", import.meta.url), "utf8");
const helpers = source.slice(source.indexOf("    function searchInput("), source.indexOf("    function filtered("));

test("dashboard shortcuts focus and clear only the active search", () => {
  const input = Object.assign(new EventTarget(), {
    dataset: { search: "sent" }, value: "term",
    closest: selector => selector.includes("input"),
    focus() { document.activeElement = this; },
  });
  const body = { closest: () => null };
  const document = Object.assign(new EventTarget(), {
    activeElement: body, querySelectorAll: () => [input],
  });
  const search = { sent: "term", schedules: "keep" };
  const updates = [];
  const context = {
    document, Event, search, currentTab: "overview", escapeHtml: String,
    $: selector => selector === '#view input[data-search="sent"]' ? input : null,
    updateFilterControls: tab => updates.push("controls " + tab),
    updateTabResults: tab => updates.push("results " + tab),
  };
  runInNewContext(helpers + "\nwireSearch();", context);
  assert.match(context.searchInput("sent"), /aria-keyshortcuts="\/ Escape"/);

  function press(key, target = body, flags = {}) {
    document.activeElement = target;
    let handled = false;
    context.handleSearchKeydown({ key, target, ...flags, preventDefault() { handled = true; } });
    return handled;
  }
  assert.equal(press("/"), false);
  context.currentTab = "sent";
  for (const flag of ["ctrlKey", "altKey", "metaKey", "shiftKey", "repeat", "isComposing", "defaultPrevented"]) {
    assert.equal(press("/", body, { [flag]: true }), false);
    assert.equal(press("Escape", input, { [flag]: true }), false);
  }
  for (const tag of ["input", "textarea", "select", "button"]) {
    assert.equal(press("/", { closest: selector => selector.includes(tag) }), false);
  }
  assert.equal(press("/", { ...body, isContentEditable: true }), false);
  assert.equal(press("/", {}), false);
  assert.equal(press("ArrowRight"), false);
  assert.equal(press("Escape"), false);
  assert.equal(press("/"), true);
  assert.equal(document.activeElement, input);
  assert.equal(input.value, "term");
  assert.deepEqual(updates, []);
  assert.equal(press("Escape", input), true);
  assert.equal(input.value, "");
  assert.deepEqual(search, { sent: "", schedules: "keep" });
  assert.equal(press("Escape", input), false);
  assert.deepEqual(updates, ["controls sent", "results sent"]);
});
