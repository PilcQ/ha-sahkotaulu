// Loads the cards in Chromium while a pretend Home Assistant starts. node tests/card.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const file = process.argv[2] || new URL("../custom_components/sahkotaulu/frontend/sahkotaulu-cards.js", import.meta.url);
const source = readFileSync(file, "utf8");
const STRATEGY = "ll-strategy-dashboard-sahkotaulu";

const browser = await chromium.launch();
const page = await browser.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));

async function load(body) {
  await page.goto("about:blank");
  await page.setContent(`<!DOCTYPE html><html lang="fi"><body>${body}</body></html>`);
  await page.addScriptTag({ type: "module", content: source });
}

/** What the picker offers, and which of it the registry in use really has. */
const state = () => page.evaluate((strategy) => {
  const offered = (window.customCards || []).map((c) => c.type);
  return { offered, missing: [...offered, strategy].filter((tag) => !customElements.get(tag)) };
}, STRATEGY);

const tests = {
  // Home Assistant replaces window.customElements when it starts. A card defined before that
  // is lost and shows "Configuration error"
  async "every card is in the registry that Home Assistant takes into use"() {
    await load("<home-assistant></home-assistant>");
    assert.deepEqual((await state()).offered, [], "registered before Home Assistant was ready");
    await page.evaluate(() => {
      const first = window.customElements, own = new Map();
      const next = {
        get: (tag) => own.get(tag),
        define(tag, cls) { own.set(tag, cls); first.define(tag, cls); },
        whenDefined: (tag) => first.whenDefined(tag),
      };
      Object.defineProperty(window, "customElements", { value: next, configurable: true, writable: true });
      customElements.define("home-assistant", class extends HTMLElement {});
    });
    await page.waitForFunction(() => window.customStrategies?.length, null, { timeout: 5000 });
    const { offered, missing } = await state();
    assert.ok(offered.includes("sahkotaulu-card"));
    assert.deepEqual(missing, []);
  },

  async "a page without Home Assistant gets the cards at once"() {
    await load("<main></main>");
    const { offered, missing } = await state();
    assert.ok(offered.includes("sahkotaulu-card"));
    assert.deepEqual(missing, []);
  },
};

let failed = 0;
for (const [name, run] of Object.entries(tests)) {
  try {
    await run();
    assert.deepEqual(errors.splice(0), []);
    console.log(`ok   ${name}`);
  } catch (err) {
    failed += 1;
    console.log(`FAIL ${name}\n     ${err.message.slice(0, 1500)}`);
  }
}
await browser.close();
process.exit(failed ? 1 : 0);
