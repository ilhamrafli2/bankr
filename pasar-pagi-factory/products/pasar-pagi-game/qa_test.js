/* QA harness: loads the real <script> from index.html under a minimal fake DOM
   and exercises the actual start/serve/pause code paths. Run: node qa_test.js */
"use strict";
const fs = require("fs"), path = require("path"), assert = require("assert");

const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const m = html.match(/<script>([\s\S]*?)<\/script>/);
assert(m, "script block found");
assert(!/https?:\/\//.test(html), "no external URLs (offline self-contained)");
assert(!/<script[^>]+src=|<link[^>]+href=|<img/.test(html), "no external script/link/img tags");
console.log("PASS self-contained: no external URLs/tags");

/* ---- minimal fake DOM ---- */
class El {
  constructor(tag) {
    this.tagName = tag; this.children = []; this.style = {}; this.attrs = {};
    this._text = ""; this._html = ""; this.handlers = {}; this.offsetWidth = 100;
    const set = new Set();
    this.classList = {
      add: c => set.add(c), remove: c => set.delete(c),
      toggle: (c, force) => { if (force === undefined) force = !set.has(c); force ? set.add(c) : set.delete(c); },
      contains: c => set.has(c)
    };
    if (tag === "titleScreen") set.add("hidden"); // not used; ids handled below
  }
  set textContent(v) { this._text = String(v); } get textContent() { return this._text; }
  set innerHTML(v) { this._html = String(v); if (!v) this.children = []; } get innerHTML() { return this._html; }
  appendChild(c) { this.children.push(c); return c; }
  setAttribute(k, v) { this.attrs[k] = v; } getAttribute(k) { return this.attrs[k]; }
  addEventListener(ev, fn) { (this.handlers[ev] = this.handlers[ev] || []).push(fn); }
  querySelector() { return new El("span"); }
  remove() {}
  click() { (this.handlers.click || []).forEach(f => f({ preventDefault() {} })); }
}
const byId = {};
global.document = {
  getElementById(id) { if (!byId[id]) { byId[id] = new El("div"); if (id === "gameScreen" || id === "pauseOverlay" || id === "endOverlay") byId[id].classList.add("hidden"); } return byId[id]; },
  createElement(tag) { return new El(tag); },
  querySelectorAll() { return []; },
  addEventListener(ev, fn) { this._key = fn; },
  body: new El("body")
};
global.window = global;
global.innerWidth = 1000; global.innerHeight = 800;
const store = {};
global.localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };

eval(m[1]); // runs the real game script (buildShelf, listeners, window.PasarPagi)
const G = global.PasarPagi;
assert(G && G.ITEMS.length === 10, "10 shelf items exposed");
console.log("PASS script loads under fake DOM, 10 items:", G.ITEMS.map(i => i.id).join(","));

/* ---- pure logic ---- */
assert.strictEqual(G.basketMatches({ chili: 2, egg: 1 }, { chili: 2, egg: 1 }), true);
assert.strictEqual(G.basketMatches({ chili: 2 }, { chili: 1 }), false, "missing qty");
assert.strictEqual(G.basketMatches({ chili: 2 }, { chili: 3 }), false, "too many");
assert.strictEqual(G.basketMatches({ chili: 2 }, { chili: 2, fish: 1 }), false, "extra item");
assert.strictEqual(G.basketMatches({ chili: 2 }, {}), false, "empty");
console.log("PASS basketMatches: exact/missing/over/extra/empty");

const r = G.computeReward({ fish: 1, coffee: 1 }, 3, 1.0); // base 24, speed +12, combo +6
assert.deepStrictEqual([r.base, r.patienceBonus, r.comboBonus, r.coins], [24, 12, 6, 42]);
assert.strictEqual(r.score, 42 * 10 + 75);
const r0 = G.computeReward({ egg: 1 }, 0, 0);
assert.deepStrictEqual([r0.coins, r0.score], [4, 40]);
console.log("PASS computeReward math:", JSON.stringify(r));

let seed = 42; const rng = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
for (const day of [1, 2, 3, 5, 8]) {
  for (let i = 0; i < 200; i++) {
    const o = G.makeOrder(day, rng), kinds = Object.keys(o).length;
    assert(kinds >= 2 && kinds <= 5, "kinds in range day " + day);
    for (const k in o) assert(o[k] >= 1 && o[k] <= 3, "qty in range");
  }
}
console.log("PASS makeOrder bounds: 1000 seeded orders across days 1-8");

const d1 = G.freshState(1), d3 = G.freshState(3);
assert(d3.target > d1.target && d3.timeLeft < d1.timeLeft, "difficulty scales");
console.log(`PASS difficulty scaling: day1 target=${d1.target} time=${d1.timeLeft}s -> day3 target=${d3.target} time=${d3.timeLeft}s`);

/* ---- real code paths via captured click handlers ---- */
byId.startBtn.click();                       // startDay(1)
let S = G.getState();
assert(S && S.day === 1 && Object.keys(S.order).length >= 2, "game started with an order");
assert.strictEqual(byId.gameScreen.classList.contains("hidden"), false);
console.log("PASS start button -> day 1, first order:", JSON.stringify(S.order), "customer:", S.customer.name);

S.basket = Object.assign({}, S.order);       // perfect basket
const t0 = S.timeLeft;
byId.serveBtn.click();                       // real serve()
S = G.getState();
assert(S.served === 1 && S.combo === 1 && S.coins > 0 && S.score > 0, "perfect serve rewards");
assert(S.timeLeft > t0, "+2s time bonus applied");
console.log(`PASS perfect serve: coins=${S.coins} score=${S.score} combo=${S.combo} time ${t0.toFixed(1)}->${S.timeLeft.toFixed(1)}s`);

const coinsBefore = S.coins, t1 = S.timeLeft;
S.basket = { chili: 99 };                    // definitely wrong
byId.serveBtn.click();
S = G.getState();
assert(S.combo === 0 && S.coins === coinsBefore, "wrong serve: combo reset, no coins");
assert(Math.abs((t1 - S.timeLeft) - 5) < 0.01, "wrong serve: -5s penalty");
console.log(`PASS wrong serve: combo reset, -5s (time ${t1.toFixed(1)}->${S.timeLeft.toFixed(1)}s), coins unchanged`);

S.basket = {}; byId.serveBtn.click();        // empty basket: message only, no penalty
assert(Math.abs(G.getState().timeLeft - S.timeLeft) < 0.01, "empty serve no penalty");
console.log("PASS empty-basket serve: no penalty");

byId.pauseBtn.click(); assert.strictEqual(G.getState().paused, true);
assert.strictEqual(byId.pauseOverlay.classList.contains("hidden"), false);
byId.resumeBtn.click(); assert.strictEqual(G.getState().paused, false);
console.log("PASS pause/resume overlay");

/* balance simulation: perfect play, day 1 target reachable well within timer */
seed = 7; let coins = 0, combo = 0, serves = 0;
while (coins < d1.target && serves < 60) {
  const o = G.makeOrder(1, rng);
  coins += G.computeReward(o, combo, 0.7).coins; combo++; serves++;
}
console.log(`PASS balance sim: day-1 target ${d1.target} reached in ${serves} perfect serves (${coins} coins) — feasible in ${d1.timeLeft}s`);
assert(serves <= 14, "target reachable with reasonable serve count");

console.log("\nALL QA CHECKS PASSED");
process.exit(0);
