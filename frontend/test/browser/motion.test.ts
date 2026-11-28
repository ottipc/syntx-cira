// @vitest-environment node
// Frame audit (architecture v2.0.3, 08.4) for the motion classes of U19: per animation frame after a trigger, exempt
// carriers (absence, origin, barrier, gate, seam, quarantine) never animate and never change; every text node keeps
// ≥ 4.5 : 1 against its opaque background; running UI animations last at most their class token + one frame; under
// reduced motion the end state is reached in the first frame.
import type { Page } from "playwright-core";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { MOTION } from "../../src/semiontics/generated/tokens";
import { EXP, snapshot } from "../helpers/snapshots";
import { consoleErrors, type Env, open, start, stop } from "./harness";

let env: Env;
beforeAll(async () => { env = await start(); }, 120000);
afterAll(async () => { await stop(env); });
const url = (v: string, q = "") => `/exp/${EXP.baseline}/${v}?tick=3${q}`;

/** class token per animation name (05.7); a carried focus frame may use motion.carry */
const TOKEN: Record<string, number> = { "mot-view-entry": MOTION.stage, "mot-focus-lock": MOTION.carry, "mot-focus-lock-svg": MOTION.carry,
  "mot-resonance": MOTION.focus, "mot-resonance-svg": MOTION.focus, "mot-tick-commit": MOTION.tick, "mot-drawer": MOTION.drawer };

interface Audit { frames: number; exemptChanged: string[]; exemptAnimated: string[]; minContrast: number; worst: string; anims: [string, number][]; first: Record<string, string> }

async function audit(p: Page, trigger: string, probe = "", frames = 24): Promise<Audit> {
  return p.evaluate(async ({ trigger, probe, frames }) => {
    const parse = (c: string): [number, number, number, number] | null => {
      let m = /^rgba?\(([\d.]+), ([\d.]+), ([\d.]+)(?:, ([\d.]+))?\)$/.exec(c);
      if (m) return [+m[1]! / 255, +m[2]! / 255, +m[3]! / 255, m[4] === undefined ? 1 : +m[4]];
      m = /^color\(srgb ([\d.e-]+) ([\d.e-]+) ([\d.e-]+)(?: \/ ([\d.]+))?\)$/.exec(c);
      return m ? [+m[1]!, +m[2]!, +m[3]!, m[4] === undefined ? 1 : +m[4]] : null;
    };
    const lum = (v: [number, number, number, number]) => { const f = (x: number) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);
      return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
    const bgOf = (e: Element): [number, number, number, number] => {
      for (let x: Element | null = e; x; x = x.parentElement) { const c = parse(getComputedStyle(x).backgroundColor); if (c && c[3] >= 1) return c; }
      return parse(getComputedStyle(document.body).backgroundColor)!;
    };
    const texts = () => [...document.querySelectorAll<HTMLElement>(".zone-c-content *")].filter((e) => e.closest("svg") === null
      && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent!.trim()) && e.getClientRects().length > 0);
    const key = (e: Element, i: number) => `${e.getAttribute("data-sem") ?? e.className}#${i}`;
    const sig = (e: Element) => { const s = getComputedStyle(e); return [s.transform, s.opacity, s.color, s.backgroundColor, s.borderTopColor, s.borderLeftColor, s.outlineColor].join("|"); };
    const exempt = () => [...document.querySelectorAll('[data-attn="exempt"]')];
    const start = new Map(exempt().map((e, i) => [key(e, i), sig(e)] as const));
    const out = { frames: 0, exemptChanged: [] as string[], exemptAnimated: [] as string[], minContrast: 99, worst: "", anims: [] as [string, number][], first: {} as Record<string, string> };
    // eslint-disable-next-line no-new-func
    new Function(trigger)();
    for (let f = 0; f < frames; f++) {
      await new Promise((r) => requestAnimationFrame(r));
      out.frames++;
      if (f === 0 && probe) { const el = document.querySelector(probe); if (el) { const s = getComputedStyle(el); out.first = { border: s.borderTopColor, stroke: s.stroke, shadow: s.boxShadow }; } }
      exempt().forEach((e, i) => {
        const k = key(e, i);
        if (e.getAnimations().length) out.exemptAnimated.push(k);
        if (start.has(k) && start.get(k) !== sig(e)) out.exemptChanged.push(k);
      });
      for (const e of texts()) {
        const c = parse(getComputedStyle(e).color); if (!c) continue;
        const b = bgOf(e), [hi, lo] = [lum(c), lum(b)].sort((x, y) => y - x) as [number, number], k = (hi + 0.05) / (lo + 0.05);
        if (k < out.minContrast) { out.minContrast = k; out.worst = `${e.tagName}.${e.className}: ${getComputedStyle(e).color} on ${b.join(",")}`; }
      }
      for (const a of document.getAnimations()) {
        const name = (a as CSSAnimation).animationName ?? "";
        if (name.startsWith("mot-")) out.anims.push([name, Number(a.effect?.getTiming().duration ?? 0)]);
      }
    }
    return out;
  }, { trigger, probe, frames });
}

const checks = (r: Audit, TOK = TOKEN) => {
  expect(r.frames).toBeGreaterThan(10);
  expect([...new Set(r.exemptAnimated)], "exempt carriers carry no animation").toEqual([]);
  expect([...new Set(r.exemptChanged)], "exempt carriers never change").toEqual([]);
  expect(r.minContrast, `text ≥ 4.5 in every frame (${r.worst})`).toBeGreaterThanOrEqual(4.5);
  for (const [n, d] of r.anims) expect(d, `${n} ≤ token + one frame`).toBeLessThanOrEqual((TOK[n] ?? 0) + 17);
};

describe("[U19] frame audit of the motion classes (08.4)", () => {
  it("MOT03 view entry (02 → 03): transform of the view block only", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"));
    const r = await audit(p, `document.querySelector('.zone-b a[href*="/TEMPORAL_STATE_EXPLORER"]').click()`);
    await p.context().close();
    checks(r);
    expect(r.anims.some(([n]) => n === "mot-view-entry")).toBe(true);
  }, 60000);

  it("MOT04 + MOT11 focus lock in 03: frame and SEM-038 settle, ink tiers on proven pairs", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"));
    await p.waitForTimeout(250);
    const r = await audit(p, `document.querySelector('[data-attribute="attr:n08/state"] .focus-handle').click()`);
    await p.context().close();
    checks(r);
    expect(new Set(r.anims.map(([n]) => n))).toEqual(new Set(["mot-focus-lock", "mot-resonance"]));
  }, 60000);

  it("MOT04 in an SVG view (02) and in tables (07)", async () => {
    for (const [v, sel] of [["TOPOLOGY_GRAPH", '[data-node="node:n08"]'], ["STRUCTURAL_GAP_INSPECTOR", '[data-focus-id="case:gate_unauthorized"] .focus-handle']] as const) {
      const p = await open(env, url(v));
      await p.waitForTimeout(250);
      const r = await audit(p, `document.querySelector('${sel}').dispatchEvent(new MouseEvent("click", { bubbles: true }))`);
      await p.context().close();
      checks(r);
      expect(r.anims.some(([n]) => n.startsWith("mot-focus-lock")), v).toBe(true);
    }
  }, 90000);

  it("MOT05 tick commit (03, t3 → t4): border confirmation on changed non-absence cells only", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"));
    await p.waitForTimeout(250);
    await p.click('[data-zone="D"] button:has-text("t4")');
    await p.waitForSelector('.state-grid[data-tick-commit]');
    const r = await p.evaluate(() => {
      const a = document.getAnimations().filter((x) => (x as CSSAnimation).animationName === "mot-tick-commit")
        .map((x) => (x.effect as KeyframeEffect).target as Element);
      return { n: a.length, onChanged: a.every((e) => e.closest("[data-changed]") !== null), onExempt: a.filter((e) => e.getAttribute("data-attn") === "exempt").length };
    });
    const again = await audit(p, "", "", 14);
    await p.context().close();
    expect(r.n).toBeGreaterThan(0);
    expect(r.onChanged).toBe(true);
    expect(r.onExempt).toBe(0);
    checks(again);
  }, 60000);

  it("MOT08 drawer: Zone E enters by transform within motion.drawer", async () => {
    const p = await open(env, url("STRUCTURAL_METRICS"));
    await p.waitForTimeout(250);
    const r = await audit(p, `[...document.querySelectorAll('.zone-c-content button')].find((b) => b.getAttribute('data-term') === 'prov.drawer')?.click()`);
    const open_ = await p.evaluate(() => !document.querySelector(".zone-e")?.hasAttribute("hidden"));
    await p.context().close();
    expect(open_).toBe(true);
    checks(r);
    expect(r.anims.some(([n]) => n === "mot-drawer")).toBe(true);
  }, 60000);

  it("reduced motion: the focus frame shows its end state in the first frame; no UI animation runs", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"), { width: 1440, height: 900 }, "reduce");
    await p.waitForTimeout(100);
    const r = await audit(p, `document.querySelector('[data-attribute="attr:n08/state"] .focus-handle').click()`, ".row-frame-focused", 12);
    const ink = await p.evaluate(() => { const d = document.createElement("i"); d.style.color = "var(--col-ink-primary)"; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; });
    await p.context().close();
    expect(r.first.border).toBe(ink);
    expect(r.anims.filter(([, d]) => d > 0), "every UI animation collapses to 0 ms").toEqual([]);
    checks(r);
  }, 60000);
});

/** V3T14: every SEM-038 carrier on screen renders one solid 1.5 px ink.secondary stroke whose inner edge lies 3 px
 *  outside its host — frame element (box), inflated rect (SVG) or echo frame (::after of the block) */
async function sem038(p: Page) {
  return p.evaluate(() => {
    const ink = (() => { const d = document.createElement("i"); d.style.color = "var(--col-ink-secondary)"; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; })();
    return [...document.querySelectorAll<Element>('[data-sem="SEM-038"]')].map((e) => {
      if (e instanceof SVGRectElement) {
        const s = getComputedStyle(e), host = e.parentElement!.querySelector<SVGRectElement>(".node-box")!;
        const gap = -Number(e.getAttribute("x")) - 0.75 - Number(getComputedStyle(host).strokeWidth.replace("px", "")) / 2;
        return { kind: "svg", w: s.strokeWidth, c: s.stroke, dash: s.strokeDasharray, gap: Math.round(gap * 100) / 100, ink };
      }
      const echo = e.hasAttribute("data-echo");
      const s = getComputedStyle(e, echo ? "::after" : null);
      const m = /^(rgba?\([^)]*\)) 0px 0px 0px ([\d.]+)px inset$/.exec(s.boxShadow);
      // host: the table row, the focusable box, or — for a row-shaped grid item (view 03) — its row header
      const h = e.closest("tr, [data-focus-id]:not(.contents)") ?? e.closest("[data-attribute]")?.querySelector(".attr") ?? e.parentElement!;
      const host = echo ? e.getBoundingClientRect() : h.getBoundingClientRect();
      const inset = parseFloat(s.top);
      const gap = echo ? -inset - (m ? parseFloat(m[2]!) : 0) : Math.round((host.top - e.getBoundingClientRect().top - (m ? parseFloat(m[2]!) : 0)) * 10) / 10;
      return { kind: echo ? "echo" : "box", w: m ? `${m[2]}px` : s.boxShadow, c: m ? m[1] : "", dash: s.borderTopStyle === "dashed" || s.outlineStyle === "dashed" ? "dashed" : "none", gap, ink };
    });
  });
}
const geometryOk = (xs: Awaited<ReturnType<typeof sem038>>) => {
  for (const x of xs) {
    expect(x.w, `${x.kind} width`).toBe("1.5px");
    expect(x.c, `${x.kind} ink`).toBe(x.ink);
    expect(x.dash, `${x.kind} never dashed`).toBe("none");
    expect(x.gap, `${x.kind} inner edge 3 px outside the host`).toBeCloseTo(3, 0);
  }
};

describe("[U20][V3T14] SEM-038 has one geometry everywhere (focus resonance, SVG, provenance echo)", () => {
  it("views 02, 03, 04, 07 with focus, and the provenance echo in 09", async () => {
    const all: Awaited<ReturnType<typeof sem038>> = [];
    for (const [v, f] of [["TOPOLOGY_GRAPH", "node:n08"], ["TEMPORAL_STATE_EXPLORER", "attr:n08/state"], ["OBSERVATION_INSPECTOR", "src:s01"],
      ["STRUCTURAL_GAP_INSPECTOR", "case:gate_unauthorized"]] as const) {
      const p = await open(env, url(v, `&focus=${encodeURIComponent(f)}`));
      await p.waitForTimeout(300);
      all.push(...await sem038(p));
      await p.context().close();
    }
    const p = await open(env, url("STRUCTURAL_METRICS"));
    await p.click('.zone-c-content button[data-term="prov.drawer"]');
    await p.hover(".echo-source button");
    await p.waitForTimeout(250);
    const echo = await sem038(p);
    const hoverOff = async () => { await p.mouse.move(0, 0); await p.waitForTimeout(50); return p.evaluate(() => document.querySelectorAll("[data-echo]").length); };
    const after = await hoverOff();
    await p.context().close();
    expect(all.some((x) => x.kind === "svg") && all.some((x) => x.kind === "box")).toBe(true);
    expect(echo.filter((x) => x.kind === "echo").length, "the echo frames the blocks drawn from the source").toBeGreaterThan(0);
    geometryOk([...all, ...echo]);
    expect(after, "the echo ends with the hover").toBe(0);
  }, 120000);
});

describe("[U20] frame audit MOT12/15/16/18", () => {
  it("MOT15 overlay chip (02): slots switch instantly, chip border confirms within motion.focus", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"));
    await p.waitForTimeout(250);
    const before = await p.evaluate(() => document.querySelectorAll('svg [data-space="O"]').length);
    const r = await audit(p, `document.querySelectorAll('.toolbar button.chip[aria-pressed]')[1].click()`, "", 12);
    const after = await p.evaluate(() => document.querySelectorAll('svg [data-space="O"]').length);
    await p.context().close();
    checks(r);
    expect(before === after, "one overlay was switched in the first frames").toBe(false);
  }, 60000);

  it("MOT16 provenance echo: SEM-038 colour settles within motion.focus; exempt carriers untouched", async () => {
    const p = await open(env, url("STRUCTURAL_METRICS"));
    await p.click('.zone-c-content button[data-term="prov.drawer"]');
    await p.waitForTimeout(250);
    const r = await audit(p, `document.querySelector('.echo-source button').click()`);
    const pinned = await p.evaluate(() => document.querySelectorAll("[data-echo]").length);
    await p.context().close();
    checks(r);
    expect(pinned, "a click pins the echo").toBeGreaterThan(0);
  }, 60000);

  it("MOT18 export: the delivered hash settles in within motion.carry", async () => {
    const p = await open(env, url("STRUCTURAL_METRICS"));
    await p.waitForTimeout(250);
    const r = await audit(p, `document.querySelector('button[data-term="action.export"]').click()`, "", 30);
    const shown = await p.evaluate(() => !!document.querySelector('[data-testid="bundle-hash"]'));
    await p.context().close();
    expect(shown).toBe(true);
    checks(r, { ...TOKEN, "mot-export": MOTION.carry });
    expect(r.anims.some(([n]) => n === "mot-export")).toBe(true);
  }, 60000);

  it("MOT12 demo cadence: a demo step change runs only view entry / focus / carry, each ≤ 200 ms", async () => {
    const p = await open(env, url("SYSTEM_FIELD_OVERVIEW"));
    await p.waitForTimeout(250);
    const r = await audit(p, `document.querySelector('.demo-bar button[data-term="action.resume_demo"], .demo-bar button[data-term="action.next"]').click()`, "", 20);
    await p.context().close();
    checks(r);
    for (const [n, d] of r.anims) { expect(["mot-view-entry", "mot-focus-lock", "mot-focus-lock-svg", "mot-resonance", "mot-resonance-svg"]).toContain(n); expect(d).toBeLessThanOrEqual(200); }
  }, 60000);
});

describe("[V2T09] reduced motion: same text and signs, nothing running", () => {
  const VIEWS = ["SYSTEM_FIELD_OVERVIEW", "TOPOLOGY_GRAPH", "TEMPORAL_STATE_EXPLORER", "OBSERVATION_INSPECTOR", "FORWARD_SWEEP_INSPECTOR",
    "INVERSE_SWEEP_INSPECTOR", "STRUCTURAL_GAP_INSPECTOR", "ARCHITECTURAL_CLOSURE_INSPECTOR", "STRUCTURAL_METRICS", "EVENT_TIMELINE"];
  it.each(VIEWS)("%s", async (v) => {
    const dom = (p: Page) => p.evaluate(() => ({ text: document.querySelector(".zone-c-content")!.textContent!.replace(/\s+/g, " ").trim(),
      sems: [...document.querySelectorAll("[data-sem]")].map((e) => e.getAttribute("data-sem")).join(","), running: document.getAnimations().filter((a) => a.playState === "running").length }));
    const n = await open(env, url(v));
    await n.waitForTimeout(400);
    const a = await dom(n);
    await n.context().close();
    const r = await open(env, url(v), { width: 1440, height: 900 }, "reduce");
    await r.waitForTimeout(400);
    const b = await dom(r);
    await r.context().close();
    expect(b.text).toBe(a.text);
    expect(b.sems).toBe(a.sems);
    expect(b.running, "no running animation under reduced motion").toBe(0);
  }, 60000);
});

describe("[V2T18] 10 s with the ambient field active: absence, provenance, barrier and seam never mutate; no looping animation on a sign", () => {
  it.each(["SYSTEM_FIELD_OVERVIEW", "TEMPORAL_STATE_EXPLORER"])("%s", async (v) => {
    // the software renderer would trip the frame budget (correctly → static); a steady rAF clock keeps the field active
    const p = await open(env, url(v), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await p.waitForTimeout(300);
    const r = await p.evaluate(async () => {
      const nodes = [...document.querySelectorAll('[data-attn="exempt"]')];
      const sig = (e: Element) => { const s = getComputedStyle(e); return [s.transform, s.opacity, s.color, s.backgroundColor, s.borderTopColor, s.outlineColor].join("|"); };
      const start = nodes.map(sig);
      let muts = 0;
      const mo = new MutationObserver((rs) => { muts += rs.length; });
      nodes.forEach((n) => mo.observe(n, { attributes: true, childList: true, characterData: true, subtree: true }));
      const changed = new Set<number>();
      const t0 = performance.now();
      while (performance.now() - t0 < 10000) { await new Promise((res) => setTimeout(res, 250)); nodes.forEach((n, i) => { if (sig(n) !== start[i]) changed.add(i); }); }
      mo.disconnect();
      const looping = document.getAnimations().filter((a) => a.effect?.getTiming().iterations === Infinity)
        .map((a) => (a.effect as KeyframeEffect).target as Element).filter((t) => t.closest("[data-sem]") !== null).length;
      return { n: nodes.length, muts, changed: changed.size, ambient: document.querySelector(".zone-c")!.getAttribute("data-ambient"), looping };
    });
    await p.context().close();
    expect(r.ambient).toBe("active");
    expect(r.n).toBeGreaterThan(0);
    expect(r.muts).toBe(0);
    expect(r.changed).toBe(0);
    expect(r.looping).toBe(0);
  }, 60000);
});

describe("[U21] MOT17 scrub ring", () => {
  it("the ring moves by transform within motion.scrub; exempt carriers untouched; snaps on rapid change", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"));
    await p.waitForTimeout(300);
    const t = await p.evaluate(async () => {
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight" }));
      await new Promise((r) => requestAnimationFrame(r)); await new Promise((r) => requestAnimationFrame(r));
      const ring = document.querySelector(".tick-ring")!;
      const tr = ring.getAnimations().map((a) => [(a as CSSTransition).transitionProperty, Number(a.effect?.getTiming().duration ?? 0)] as const);
      // rapid change: a second step while the first runs restarts from the current position, one transition per property
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight" }));
      await new Promise((r) => requestAnimationFrame(r));
      return { tr, during: ring.getAnimations().length };
    });
    const r = await audit(p, `window.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowLeft" }))`, "", 14);
    await p.context().close();
    expect(t.tr.some(([prop, d]) => prop === "transform" && d === MOTION.scrub)).toBe(true);
    expect(t.during).toBeLessThanOrEqual(2);
    checks(r);
  }, 60000);
});

describe("[U22] MOT09 metric confirmation", () => {
  it("a new verified scope draws every bar at its final width in the first frame; only the end cap confirms (≤ motion.tick)", async () => {
    const p = await open(env, url("STRUCTURAL_METRICS"));
    await p.waitForTimeout(400);
    const r = await p.evaluate(async () => {
      const btn = [...document.querySelectorAll<HTMLButtonElement>(".zone-c-content .chip")].find((b) => b.getAttribute("aria-pressed") === "false" || b.getAttribute("aria-selected") === "false");
      btn!.click();
      // wait for the new scope's block to commit
      for (let i = 0; i < 200 && !document.querySelector('[data-motion="entering"] .rational-bar'); i++) await new Promise((res) => requestAnimationFrame(res));
      const w = () => [...document.querySelectorAll<HTMLElement>(".bar-fill")].map((f) => Math.round(f.getBoundingClientRect().width));
      const first = w();
      const caps = document.getAnimations().filter((a) => (a as CSSAnimation).animationName === "mot-metric-confirm").map((a) => Number(a.effect?.getTiming().duration));
      const others = document.getAnimations().filter((a) => ((a.effect as KeyframeEffect).target as Element)?.closest?.(".rational-bar") && (a as CSSAnimation).animationName !== "mot-metric-confirm").length;
      await new Promise((res) => setTimeout(res, 300));
      return { first, last: w(), caps, others };
    });
    await p.context().close();
    expect(r.first.length).toBeGreaterThan(0);
    expect(r.first, "no growing bar (INV2-18)").toEqual(r.last);
    expect(r.caps.length).toBeGreaterThan(0);
    for (const d of r.caps) expect(d).toBe(MOTION.tick);
    expect(r.others).toBe(0);
  }, 60000);
});

describe("[V2T22] quarantine supremacy", () => {
  it("header mismatch while ambient active, focus locked, drawer open, presentation: quarantined at once, on top, ambient suspended", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER", "&focus=attr:n08/state&mode=presentation"), { width: 1920, height: 1080 }, "no-preference",
      { initScript: "steady-frames" });
    await p.waitForSelector('[data-focus-scope="active"]');
    await p.click('.zone-c-content button[data-term="prov.drawer"]');
    await p.waitForTimeout(300);
    const before = await p.evaluate(() => ({ ambient: document.querySelector<HTMLElement>(".zone-c")!.dataset.ambient, drawer: !document.querySelector(".zone-e")!.hasAttribute("hidden") }));
    // the next tick's state projection answers with the wrong tick in its header (guard mismatch)
    const tampered = JSON.stringify({ ...snapshot<Record<string, unknown> & { header: Record<string, unknown> }>(`/experiments/${EXP.baseline}/states?tick=4`),
      header: { ...snapshot<{ header: Record<string, unknown> }>(`/experiments/${EXP.baseline}/states?tick=4`).header, tick: 3 } });
    await p.route("http://127.0.0.1:8000/experiments/**/states?tick=4", (r) => r.fulfill({ status: 200, contentType: "application/json", body: tampered }));
    const r = await p.evaluate(async () => {
      const seen: { frame: number; q: boolean; ambient?: string; top?: boolean; anims?: number }[] = [];
      let frame = 0, appeared = -1;
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight" }));
      while (frame < 240) {
        await new Promise((res) => requestAnimationFrame(res)); frame++;
        const q = document.querySelector<HTMLElement>(".quarantine");
        if (q && appeared < 0) appeared = frame;
        if (q) {
          const b = q.getBoundingClientRect();
          const hit = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
          seen.push({ frame, q: true, ambient: document.querySelector<HTMLElement>(".zone-c")!.dataset.ambient, top: !!hit && q.contains(hit), anims: q.getAnimations({ subtree: true }).length });
          if (seen.length >= 3) break;
        }
      }
      // in the frame the quarantine appeared, no READY block of the old tick may be shown next to it
      return { appeared, seen, readyOld: document.querySelectorAll('[data-state="READY"][data-header-tick="3"]').length, scope: document.querySelector('[data-focus-scope="active"]') !== null };
    });
    await p.context().close();
    expect(before).toEqual({ ambient: "active", drawer: true });
    expect(r.appeared, "quarantine appeared").toBeGreaterThan(0);
    for (const s of r.seen) { expect(s.top, "nothing in Zone C painted above the quarantine").toBe(true); expect(s.anims, "MOT07: no motion").toBe(0); }
    expect(r.seen[0]!.ambient === "suspended" || r.seen[1]!.ambient === "suspended", "ambient suspended within one frame").toBe(true);
    expect(r.seen.at(-1)!.ambient).toBe("suspended");
    expect(r.readyOld, "no block of the old tick stays READY beside the quarantine").toBe(0);
    expect(r.scope, "no attenuation while quarantined").toBe(false);
  }, 60000);
});

// L3 (ADR-0009): the organism clock in the running app (LF-03 #14, LNP-21, AC-03).
describe("[L3][LF-03][LNP-21] organism clock", () => {
  const probe = (p: Page) => p.evaluate(() => new Promise<{ clock?: string; level?: string; n: number; running: number }>((res) =>
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const shell = document.querySelector<HTMLElement>(".shell")!;
      const inf = document.getAnimations().filter((a) => a.effect?.getComputedTiming().iterations === Infinity);
      res({ clock: shell.dataset.organismClock, level: shell.dataset.organismLevel, n: inf.length, running: inf.filter((a) => a.playState === "running").length });
    }))));
  it("[AC-03] default RUNNING at VL1; the pause in the Zone A control panel freezes every continuous animation within one frame; resume restores", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    const before = await probe(p);
    await p.click('[data-term="action.control"]');
    await p.click('[data-term="organism.pause"]');
    const paused = await probe(p);
    await p.click('[data-term="organism.pause"]');
    const resumed = await probe(p);
    await p.context().close();
    expect(before).toMatchObject({ clock: "RUNNING", level: "VL1" });
    expect(before.n, "continuous ambient motion exists (MOT01/02)").toBeGreaterThan(0);
    expect(before.running).toBe(before.n);
    expect(paused).toMatchObject({ clock: "PAUSED_USER", running: 0 });
    expect(resumed).toMatchObject({ clock: "RUNNING", running: before.n });
  }, 60000);
  it("[LF-15] test mode: the clock is FROZEN_TEST and no continuous animation runs", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "no-preference", { initScript: "organism-frozen" });
    const r = await probe(p);
    await p.context().close();
    expect(r).toMatchObject({ clock: "FROZEN_TEST", level: "VL1", running: 0 });
  }, 60000);
  it("[15.18] reduced motion: the effective level is VL0 and the clock STATIC_REDUCED", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "reduce");
    const r = await probe(p);
    await p.context().close();
    expect(r).toMatchObject({ clock: "STATIC_REDUCED", level: "VL0", running: 0 });
  }, 60000);
});

// L4 (ADR-0009): living signs in the running app (LF-12, SK-04, AC-12, LNP-28). VL1 is today's GUI; signs breathe at VL3.
describe("[L4][LF-12][SK-04] halo", () => {
  const VIEWS11 = ["SYSTEM_FIELD_OVERVIEW", "TOPOLOGY_GRAPH", "TEMPORAL_STATE_EXPLORER", "OBSERVATION_INSPECTOR", "FORWARD_SWEEP_INSPECTOR",
    "INVERSE_SWEEP_INSPECTOR", "STRUCTURAL_GAP_INSPECTOR", "ARCHITECTURAL_CLOSURE_INSPECTOR", "STRUCTURAL_METRICS", "SCENARIO_COMPARISON", "EVENT_TIMELINE"];
  const level = async (p: Page, l: string) => {
    await p.click('[data-term="action.control"]');
    await p.click(`input[name="organism-level"][value="${l}"]`);
    await p.click('[data-term="action.control"]');
    await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
  };
  const geometry = (p: Page) => p.evaluate(() => [...document.querySelectorAll(".zone-c-content *")].map((e) => {
    const r = e.getBoundingClientRect(); return `${e.tagName}:${r.x.toFixed(2)},${r.y.toFixed(2)},${r.width.toFixed(2)},${r.height.toFixed(2)}`; }));

  it("[L11 ext] at VL1 the pseudo slot of every living carrier is free in all eleven views, and no halo animation runs", async () => {
    const taken: string[] = [];
    for (const v of VIEWS11) {
      const p = await open(env, url(v));
      const r = await p.evaluate(() => ({
        hosts: document.querySelectorAll(".zone-c [data-vit]").length,
        taken: [...document.querySelectorAll<HTMLElement>(".zone-c [data-vit]")].filter((e) => getComputedStyle(e, "::before").content !== "none")
          .map((e) => `${e.dataset.sem}.${e.className}`),
        vital: document.getAnimations().filter((a) => /^vital-/.test((a as CSSAnimation).animationName ?? "")).length }));
      await p.context().close();
      taken.push(...r.taken.map((t) => `${v}: ${t}`));
      expect(r.vital, v).toBe(0);
    }
    expect(taken).toEqual([]);
  }, 180000);

  it("[AC-12] VL3: layout of Zone C is unchanged and the content area of every living carrier is bit-identical over the phases 0, π/2, π, 3π/2", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    const g1 = await geometry(p);
    await level(p, "VL3");
    const g3 = await geometry(p);
    expect(g3).toEqual(g1);
    const hosts = await p.evaluate(() => [...document.querySelectorAll<HTMLElement>(".zone-c [data-vit]:not(svg *)")].filter((e) => e.dataset.vitRoom === "1" && !e.querySelector("[data-vit]"))
      // the content area: whole pixels strictly inside the border box (the ring lies outside it)
      .slice(0, 8).map((e) => { const r = e.getBoundingClientRect(), x = Math.ceil(r.left), y = Math.ceil(r.top);
        return { x, y, w: Math.floor(r.right) - x, h: Math.floor(r.bottom) - y }; }));
    expect(hosts.length).toBeGreaterThan(3);
    const shots: Buffer[][] = [];
    for (const q of [0, 0.25, 0.5, 0.75]) {
      await p.evaluate((q) => { for (const a of document.getAnimations()) if (/^vital-/.test((a as CSSAnimation).animationName ?? "")) { a.pause(); a.currentTime = q * 14000; } }, q);
      await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
      shots.push(await Promise.all(hosts.map((b) => p.screenshot({ clip: { x: b.x, y: b.y, width: b.w, height: b.h } }))));
    }
    const ring = await p.evaluate(() => { const e = [...document.querySelectorAll<HTMLElement>(".zone-c [data-vit]")].find((x) => x.dataset.vitRoom === "1")!;
      return { shadow: getComputedStyle(e, "::before").boxShadow, sx: Number(e.style.getPropertyValue("--vit-sx")) }; });
    await p.context().close();
    for (let i = 1; i < shots.length; i++) for (let k = 0; k < hosts.length; k++) expect(shots[i]![k]!.equals(shots[0]![k]!), `host ${k} phase ${i}`).toBe(true);
    expect(ring.shadow).not.toBe("none");
    expect(ring.sx).toBeGreaterThanOrEqual(1);
  }, 90000);

  it("[LF-03 #3] VL3: every halo animation runs on the master period, aligned to one phase; pause stops all of them; VL1 removes them", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await level(p, "VL3");
    await p.waitForTimeout(300);
    const read = () => p.evaluate(() => document.getAnimations().filter((a) => /^vital-/.test((a as CSSAnimation).animationName ?? ""))
      .map((a) => ({ d: Number(a.effect?.getTiming().duration), ph: (Number(a.currentTime) % 14000 + 14000) % 14000, s: a.playState })));
    const run = await read();
    await p.click('[data-term="action.control"]');
    await p.click('[data-term="organism.pause"]');
    const paused = await read();
    await p.click('[data-term="organism.pause"]');
    await p.click(`input[name="organism-level"][value="VL1"]`);
    const off = await read();
    await p.context().close();
    expect(run.length).toBeGreaterThan(4);
    for (const a of run) { expect(a.d).toBe(14000); expect(a.s).toBe("running"); }
    const ph = run.map((a) => a.ph), spread = Math.max(...ph) - Math.min(...ph);
    expect(Math.min(spread, 14000 - spread), "one shared phase (ψ = 0 before L5)").toBeLessThan(50);
    expect(paused.every((a) => a.s === "paused")).toBe(true);
    expect(off).toEqual([]);
  }, 90000);

  it("[LNP-28] VL3: during the tick commit (event band) the halos of the committing carriers fold in, and come back afterwards", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await level(p, "VL3");
    const r = await p.evaluate(async () => {
      const held: number[] = [];
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight" }));
      for (let f = 0; f < 60; f++) { await new Promise((res) => requestAnimationFrame(res)); held.push(document.querySelectorAll("[data-vit-hold]").length); }
      await new Promise((res) => setTimeout(res, 600));
      return { peak: Math.max(...held), after: document.querySelectorAll("[data-vit-hold]").length };
    });
    await p.context().close();
    expect(r.peak).toBeGreaterThan(0);
    expect(r.after).toBe(0);
  }, 90000);
});

// L5 (ADR-0009): phase resonance in the running app (LF-05, MOT23/24, AC-05).
describe("[L5][LF-05] phase resonance", () => {
  const toVL3 = async (p: Page) => {
    await p.click('[data-term="action.control"]');
    await p.click('input[name="organism-level"][value="VL3"]');
    await p.click('[data-term="action.control"]');
    await p.waitForTimeout(300);
  };
  const phases = (p: Page) => p.evaluate(() => {
    const P = 14000, out: Record<string, number[]> = {};
    for (const a of document.getAnimations()) {
      if ((a as CSSAnimation).animationName !== "vital-scale") continue;
      const item = ((a.effect as KeyframeEffect).target as Element).closest<HTMLElement>("[data-focus-id]");
      if (item) (out[item.dataset.focusId!] ??= []).push(((Number(a.currentTime) % P) + P) % P);
    }
    return out;
  });
  const dist = (a: number, b: number) => { const d = Math.abs(a - b) % 14000; return Math.min(d, 14000 - d); };

  it("[AC-05][L13] VL3 rest in view 02: equal phase only inside a coupling component or on the ground; bodies ≥ 30° apart", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await toVL3(p);
    const items = await p.evaluate(() => [...document.querySelectorAll<HTMLElement>("[data-focus-id][data-vit-psi]")]
      .map((e) => ({ id: e.dataset.focusId!, psi: Number(e.dataset.vitPsi), ground: e.dataset.vitGround !== undefined })));
    const ph = await phases(p);
    await p.context().close();
    expect(items.length).toBeGreaterThan(5);
    const bodies = [...new Set(items.filter((i) => !i.ground).map((i) => i.psi.toFixed(6)))].map(Number);
    for (let i = 0; i < bodies.length; i++) for (let j = i + 1; j < bodies.length; j++)
      expect((Math.min(Math.abs(bodies[i]! - bodies[j]!), 2 * Math.PI - Math.abs(bodies[i]! - bodies[j]!)) * 180) / Math.PI).toBeGreaterThanOrEqual(30 - 1e-6);
    // every halo inside an item runs at its item's phase (relative to one reference item, sampled in the same instant)
    const ref = items.find((i) => ph[i.id]?.length)!, t0 = ph[ref.id]![0]!;
    for (const it of items) for (const t of ph[it.id] ?? []) expect(dist(t - t0, ((it.psi - ref.psi) / (2 * Math.PI)) * 14000), it.id).toBeLessThan(80);
  }, 90000);

  it("[MOT23][MOT24] VL3 focus: partners relax onto the focus phase within band Φ and return after Escape", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await toVL3(p);
    const rest = await phases(p);
    await p.evaluate(() => document.querySelector('[data-node="node:n08"]')!.dispatchEvent(new MouseEvent("click", { bubbles: true })));
    await p.waitForTimeout(80);
    const early = await phases(p);
    await p.waitForTimeout(1400);
    const locked = await phases(p);
    const partners = await p.evaluate(() => [...document.querySelectorAll<HTMLElement>('[data-focus-state="resonant"]')].map((e) => e.dataset.focusId!));
    await p.keyboard.press("Escape");
    await p.waitForTimeout(1400);
    const back = await phases(p);
    await p.context().close();
    const f = locked["node:n08"]![0]!;
    const living = partners.filter((x) => locked[x]?.length);
    expect(living.length).toBeGreaterThan(0);
    let moving = 0;
    for (const x of living) {
      for (const t of locked[x]!) expect(dist(t, f), `${x} locked`).toBeLessThan(80);
      if (dist(rest[x]![0]!, rest["node:n08"]![0]!) > 500 && dist(early[x]![0]!, early["node:n08"]![0]!) > 200) moving++;
      for (let k = 0; k < back[x]!.length; k++)
        expect(dist(back[x]![k]! - back["node:n08"]![0]!, rest[x]![k]! - rest["node:n08"]![0]!), `${x} back`).toBeLessThan(80);
    }
    expect(moving, "the lock is a motion, not a jump").toBeGreaterThan(0);
  }, 90000);
});

// L7 (ADR-0009): topology shells in view 02 (LF-09, MOT27, L21, L25, LNP-35).
describe("[L7][LF-09] topology shells", () => {
  const choose = async (p: Page, name: string, v: string) => {
    await p.click('[data-term="action.control"]');
    await p.click(`input[name="${name}"][value="${v}"]`);
    await p.click('[data-term="action.control"]');
  };
  const nodes = (p: Page) => p.evaluate(() => [...document.querySelectorAll<SVGGElement>(".topology [data-node]")].map((g) => {
    const r = g.querySelector(".node-box")!.getBoundingClientRect(); return { id: g.dataset.node!, x: r.x, y: r.y, w: r.width, h: r.height }; }));
  it("[MOT27][L25] ALIGN → ORBIT → ALIGN: staged waves of ≤ k_mov, separated boxes, upright text, same identity, exact return", async () => {
    const p = await open(env, url("TOPOLOGY_GRAPH"), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
    await choose(p, "organism-level", "VL3");
    await p.waitForTimeout(300);
    const before = await nodes(p);
    const psi0 = await p.evaluate(() => [...document.querySelectorAll<HTMLElement>("[data-focus-id]")].map((e) => `${e.dataset.focusId}=${e.dataset.vitPsi}`).sort());
    await p.click('[data-term="action.control"]');
    await p.click('input[name="organism-shell"][value="ORBIT"]');
    // instantaneous count (not per frame interval): hold every node animation at t and t + 1 ms and compare positions
    const peak = await p.evaluate(() => {
      const anims = [...document.querySelectorAll<SVGGElement>(".topology [data-node]")].flatMap((g) => g.getAnimations());
      anims.forEach((a) => a.pause());
      const pos = () => [...document.querySelectorAll<SVGGElement>(".topology [data-node]")].map((g) => getComputedStyle(g).transform);
      let peak = 0;
      for (let t = 0; t < 700; t += 5) {
        anims.forEach((a) => { a.currentTime = t; }); const x = pos();
        anims.forEach((a) => { a.currentTime = t + 1; }); const y = pos();
        peak = Math.max(peak, x.filter((v, i) => v !== y[i]).length);
      }
      anims.forEach((a) => a.play());
      return anims.length ? peak : -1;
    });
    await p.click('[data-term="action.control"]');
    await p.waitForTimeout(400);
    const orbit = await nodes(p);
    const shell = await p.evaluate(() => document.querySelector<SVGSVGElement>(".topology svg")!.dataset.shell);
    const upright = await p.evaluate(() => [...document.querySelectorAll(".topology text")].every((t) => getComputedStyle(t).transform === "none"));
    const psi1 = await p.evaluate(() => [...document.querySelectorAll<HTMLElement>("[data-focus-id]")].map((e) => `${e.dataset.focusId}=${e.dataset.vitPsi}`).sort());
    await choose(p, "organism-shell", "ALIGN");
    await p.waitForTimeout(1100);
    const back = await nodes(p);
    await p.context().close();
    expect(shell).toBe("ORBIT");
    expect(peak, "stage 2 moves in waves of at most k_mov carriers").toBeGreaterThan(0);
    expect(peak).toBeLessThanOrEqual(HOMOTOPY_K);
    expect(upright).toBe(true);
    expect(psi1).toEqual(psi0);
    expect(orbit.map((n) => n.id).sort()).toEqual(before.map((n) => n.id).sort());
    for (let i = 0; i < orbit.length; i++) for (let j = i + 1; j < orbit.length; j++) {
      const a = orbit[i]!, b = orbit[j]!, dx = Math.max(0, Math.max(a.x, b.x) - Math.min(a.x + a.w, b.x + b.w)), dy = Math.max(0, Math.max(a.y, b.y) - Math.min(a.y + a.h, b.y + b.h));
      expect(Math.hypot(dx, dy), `${a.id} / ${b.id}`).toBeGreaterThan(0);
    }
    expect(back).toEqual(before);
  }, 90000);
});
const HOMOTOPY_K = 4;

// L8 (ADR-0009): View 00 test bench in the browser (LF-18, L14, L28, AC-18 parts).
describe("[L8][LF-18] View 00 test bench", () => {
  const bench = `/bench/living/${EXP.baseline}?tick=3`;
  it("[AC-18] own route, only existing endpoints, no rail; three lobes, the wall, the bridge as three separate bands (L28)", async () => {
    const p = await open(env, bench);
    const r = await p.evaluate(() => ({
      rail: document.querySelectorAll(".zone-b").length, lobes: document.querySelectorAll(".bench-lobe").length,
      wall: document.querySelectorAll('.bench-wall[data-sem="SEM-019"]').length, bands: [...document.querySelectorAll<HTMLElement>(".bench-band")].map((e) => e.dataset.metric),
      bridgeShapes: document.querySelectorAll("[data-bridge] polygon, [data-bridge] circle, [data-bridge] path:not(.bench-bracket), [data-bridge] [data-sum], [data-bridge] [data-delta]").length,
      membranes: document.querySelectorAll(".bench-membrane, .bench-frame").length, cells: document.querySelectorAll(".bench-cell").length }));
    const errors = consoleErrors(p);
    await p.context().close();
    expect(errors).toEqual([]);
    expect(env.misses).toEqual([]);
    expect(r).toMatchObject({ rail: 0, lobes: 3, wall: 1, bands: ["M01", "M11", "M05"], bridgeShapes: 0, membranes: 3 });
    expect(r.cells).toBeGreaterThan(10);
  }, 60000);
  it("[L14] VL3 under FROZEN_TEST: two independent runs give bit-identical pictures", async () => {
    const shot = async () => {
      const p = await open(env, bench, { width: 1440, height: 900 }, "no-preference", { initScript: "organism-frozen" });
      await p.click('input[name="organism-level"][value="VL3"]');
      await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
      const png = await p.screenshot({ animations: "disabled", caret: "hide" });
      const halos = await p.evaluate(() => document.querySelectorAll(".bench-cell .vit-halo").length);
      await p.context().close();
      return { png, halos };
    };
    const a = await shot(), b = await shot();
    expect(a.halos).toBeGreaterThan(0);
    expect(a.png.equals(b.png)).toBe(true);
  }, 90000);
});

// L9 (ADR-0009): VL3 is experimental and opt-in; metabolism and budgets (LF-16, AC-16, 14.10).
describe("[L9][LF-16] metabolism", () => {
  const toVL3 = async (p: Page) => {
    await p.click('[data-term="action.control"]');
    await p.click('input[name="organism-level"][value="VL3"]');
    await p.click('[data-term="action.control"]');
  };
  it("[SK-01] the app opens at VL1 in every view; VL3 is only reached by choice", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"));
    const r = await p.evaluate(() => document.querySelector<HTMLElement>(".shell")!.dataset.organismLevel);
    await p.context().close();
    expect(r).toBe("VL1");
  }, 60000);
  it("[AC-16] software renderer: an exceeded frame budget lowers VL3 to VL1 within the window, without losing information", async () => {
    const p = await open(env, url("TEMPORAL_STATE_EXPLORER"), { width: 1440, height: 900 }, "no-preference", { initScript: "slow-frames" });
    const text0 = await p.evaluate(() => document.querySelector(".zone-c-content")!.textContent);
    await toVL3(p);
    await p.waitForFunction(() => document.querySelector<HTMLElement>(".shell")!.dataset.organismLevel === "VL1", undefined, { timeout: 30000 });
    const r = await p.evaluate(() => ({ text: document.querySelector(".zone-c-content")!.textContent,
      vital: document.getAnimations().filter((a) => /^vital-/.test((a as CSSAnimation).animationName ?? "")).length }));
    await p.context().close();
    expect(r.text).toBe(text0);
    expect(r.vital).toBe(0);
  }, 90000);
  it("[14.10] VL3: at most N_anim = 96 continuously animated layers, only compositor properties", async () => {
    for (const v of ["TEMPORAL_STATE_EXPLORER", "TOPOLOGY_GRAPH", "STRUCTURAL_METRICS"]) {
      const p = await open(env, url(v), { width: 1440, height: 900 }, "no-preference", { initScript: "steady-frames" });
      await toVL3(p);
      await p.waitForTimeout(300);
      const r = await p.evaluate(() => {
        const inf = document.getAnimations().filter((a) => a.effect?.getComputedTiming().iterations === Infinity && /^vital-/.test((a as CSSAnimation).animationName ?? ""));
        const layers = new Set(inf.map((a) => { const e = a.effect as KeyframeEffect; return `${(e.target as Element).tagName}#${[...document.querySelectorAll("*")].indexOf(e.target as Element)}${e.pseudoElement ?? ""}`; }));
        const props = new Set(inf.flatMap((a) => (a.effect as KeyframeEffect).getKeyframes().flatMap((k) => Object.keys(k).filter((x) => !["offset", "easing", "composite", "computedOffset"].includes(x)))));
        return { layers: layers.size, props: [...props].sort() };
      });
      await p.context().close();
      expect(r.layers, v).toBeLessThanOrEqual(96);
      expect(r.props, v).toEqual(["opacity", "transform"]);
    }
  }, 120000);
});

// P3 (addendum v1.2.1): the living M1 organism — breath, lobe phases, resonance, pause, budget.
describe("[P3][M1] living organism in View 00", () => {
  const bench = `/bench/living/${EXP.baseline}?tick=3`;
  const read = (p: Page) => p.evaluate(() => {
    const P = 14000, ph = (a: Animation) => ((Number(a.currentTime) % P) + P) % P;
    const all = document.getAnimations().filter((a) => a.effect?.getComputedTiming().iterations === Infinity);
    const vital = all.filter((a) => /^vital-/.test((a as CSSAnimation).animationName ?? ""));
    const mem = Object.fromEntries(vital.filter((a) => (a as CSSAnimation).animationName === "vital-membrane" && ((a.effect as KeyframeEffect).target as Element).classList.contains("bench-membrane"))
      .map((a) => [((a.effect as KeyframeEffect).target as SVGElement).dataset.membrane, ph(a)]));
    const halo = (q: string) => vital.filter((a) => (a as CSSAnimation).animationName === "vital-scale" && ((a.effect as KeyframeEffect).target as Element).closest(q)).map(ph)[0] ?? null;
    const layers = new Set(vital.map((a) => (a.effect as KeyframeEffect).target)).size;
    const props = [...new Set(vital.flatMap((a) => (a.effect as KeyframeEffect).getKeyframes().flatMap((k) => Object.keys(k).filter((x) => !["offset", "easing", "composite", "computedOffset"].includes(x)))))].sort();
    return { level: document.querySelector<HTMLElement>(".shell")!.dataset.organismLevel, mem, layers, props, running: all.filter((a) => a.playState === "running").length, n: all.length,
      dur: [...new Set(vital.map((a) => Number(a.effect?.getTiming().duration)))], hA: halo('.lobe-a [data-attribute="attr:n08/state"]'), hR: halo('.lobe-r [data-attribute="attr:n08/state"]') };
  });
  const dist = (a: number, b: number) => { const d = Math.abs(a - b) % 14000; return Math.min(d, 14000 - d); };
  it("[D3][15.6][15.8][v1.3] opens at VL3; harmonic band plan; three lobes, three phases ≥ 30° apart; ≤ 160 layers; opacity/transform/dash only", async () => {
    const p = await open(env, bench, { width: 1920, height: 1080 }, "no-preference", { initScript: "steady-frames" });
    await p.waitForTimeout(400);
    const r = await read(p);
    await p.context().close();
    expect(r.level).toBe("VL3");
    // addendum v1.3 (ADR-0010): every period a harmonic of the 14 s master
    for (const d of r.dur) expect([1750, 3500, 7000, 14000, 28000, 56000, 112000]).toContain(d);
    expect(r.dur).toContain(14000);
    expect(Object.keys(r.mem).sort()).toEqual(["A", "O", "R"]);
    for (const [x, y] of [["A", "O"], ["A", "R"], ["O", "R"]] as const) expect(dist(r.mem[x]!, r.mem[y]!) / 14000 * 360, `${x}/${y}`).toBeGreaterThanOrEqual(30 - 1);
    expect(r.layers).toBeGreaterThan(10);
    // v1.3: grammar carriers raise the budget (G1–G13); still compositor-friendly properties plus the impulse dash
    expect(r.layers).toBeLessThanOrEqual(160);
    for (const q of r.props) expect(["opacity", "strokeDashoffset", "transform"]).toContain(q);
  }, 60000);
  it("[MOT23][15.7] focus on a cell: its declared partner in Ω_A locks onto the focus breath; pause freezes the organism", async () => {
    const p = await open(env, bench, { width: 1920, height: 1080 }, "no-preference", { initScript: "steady-frames" });
    await p.waitForTimeout(400);
    const before = await read(p);
    await p.evaluate(() => document.querySelector('.lobe-r [data-attribute="attr:n08/state"]')!.dispatchEvent(new MouseEvent("click", { bubbles: true })));
    await p.waitForTimeout(1500);
    const locked = await read(p);
    await p.click('[data-term="organism.pause"]');
    await p.evaluate(() => new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res))));
    const paused = await read(p);
    await p.context().close();
    expect(dist(before.hA!, before.hR!)).toBeGreaterThan(500);
    expect(dist(locked.hA!, locked.hR!)).toBeLessThan(80);
    expect(paused.running).toBe(0);
    expect(paused.n).toBeGreaterThan(0);
  }, 60000);
});
