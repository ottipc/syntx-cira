// Addendum v1.3 (ADR-0010): organismic motion grammar G1–G13 — harmonic band plan, one meaning per form, state-driven
// process signals, barrier impermeable except through F04, absence never brighter than the ground, text never moves.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import * as C from "../../src/semiontics/organism/calyx";
import * as G from "../../src/semiontics/organism/grammar";
import { actionsBefore, DEMO00, DEMO_ACTIONS, DEMO_TOTAL_MS, demoClockText, dueActions, stepAt, stepStartMs } from "../../src/semiontics/organism/demo00";
import { benchUrl } from "../../src/session/params";
import { TERMS, type TermKey } from "../../src/language/generated/terms";
import { membraneSkins, membranePx } from "../../src/semiontics/organism/membrane";

const CSS = readFileSync(join(__dirname, "..", "..", "src", "app.css"), "utf-8");
const BENCH = readFileSync(join(__dirname, "..", "..", "src", "views", "00-living", "Bench.tsx"), "utf-8");
const HARMONICS = [1.75, 3.5, 7, 14, 28, 56, 112];
const block = CSS.slice(CSS.indexOf("Addendum v1.3 · organismic motion grammar"));

describe("[v1.3] organismic motion grammar", () => {
  it("[band plan] every period of the grammar is a harmonic of the 14 s master; fastest 1.75 s (< 3 Hz flash limit)", () => {
    // cyclic motion only; one-shot events (`event-*`, band E/Φ: "einmalig kurz = Änderung") are not on the band plan
    const secs = [...block.matchAll(/(?:animation(?:-duration)?:(?![^;]*event-)[^;]*?)(?:calc\()?(\d+(?:\.\d+)?)s/g)].map((m) => Number(m[1]));
    expect(secs.length).toBeGreaterThan(15);
    for (const s of secs) expect(HARMONICS, `${s}s`).toContain(s);
    expect(1 / Math.min(...secs)).toBeLessThan(3);
  });
  it("[G1–G13] each grammar keyframe animates only opacity, transform or a dash offset — never colour, never geometry of text", () => {
    for (const m of block.matchAll(/@keyframes (vital-[a-z]+) \{([\s\S]*?\})\s*\}/g)) expect(m[2], m[1]).not.toMatch(/fill:|stroke:|color|font|\bd:|width|height/);
  });
  it("[G10] the breath of absence is dark and never brighter than its start; it contracts", () => {
    const k = /@keyframes vital-void \{([\s\S]*?\})\s*\}/.exec(block)![1]!, ops = [...k.matchAll(/opacity: ([0-9.]+)/g)].map((m) => Number(m[1]));
    expect(Math.max(...ops)).toBeLessThanOrEqual(0.7); expect(k).toMatch(/scale\(0\.8/);
    expect(block).toMatch(/--og-void: color-mix\(in srgb, var\(--col-space-reconstructed\) \d+%, var\(--col-surface-void\)\)/);
  });
  it("[G3/G4/G12] process signals follow the actual state", () => {
    expect(["COMPLETED", "PARTIAL", "RUNNING", "FAILED", "BLOCKED", "CREATED", undefined].map(G.rhythmOf)).toEqual(["calm", "calm", "busy", "stutter", "stutter", "still", "still"]);
    const st = [{ stage: "FORWARD", status: "COMPLETED" }, { stage: "INVERSE", status: "FAILED" }, { stage: "MERGE", status: "RUNNING" }, { stage: "EVALUATION", status: "COMPLETED" }];
    expect(G.fieldStatus(4, st, "COMPLETED")).toBe("FAILED");
    expect(G.fieldStatus(5, st, "COMPLETED")).toBe("COMPLETED");
    expect(G.fieldStatus(6, st, "RUNNING")).toBe("RUNNING");
    expect(G.fieldStatus(0, st, "COMPLETED")).toBe("CREATED");
  });
  it("[G5] impulses only on declared lanes, as many as the state carries; nothing flows where nothing lives", () => {
    expect([0, 1, 4, 6, 10, 20].map(G.impulseCount)).toEqual([0, 1, 1, 2, 3, 3]);
    expect(G.impulseDash(0)).toBe("0 100");
    expect((BENCH.match(/className="og-impulse"/g) ?? []).length).toBe(2);
    expect(BENCH).toMatch(/calyx\.conduits\(\)\.map\(\(c0\)[\s\S]*?og-impulse/); expect(BENCH).toMatch(/grammar\.evalLanes\(\)\.map\(\(e0\)[\s\S]*?og-impulse/);
  });
  it("[G2/G6] the pulse wave never enters the reference side; absorption points lie on the walls", () => {
    for (const p of G.absorbPoints()) {
      const a = (Math.atan2(p.at.y - C.HEART.y, p.at.x - C.HEART.x) * 180) / Math.PI, a360 = (a + 360) % 360;
      expect(C.WALLS.some((w) => Math.abs(((a360 - w.a + 540) % 360) - 180) < 0.5)).toBe(true);
    }
    expect(BENCH).toMatch(/mask="url\(#og-lit\)"><circle className="og-pulse"/);
  });
  it("[15.20] evaluation lanes reach the bridge without crossing a wall", () => {
    const seg = (p: { x: number; y: number }, q: { x: number; y: number }, r: { x: number; y: number }, s: { x: number; y: number }) => {
      const d = (q.x - p.x) * (s.y - r.y) - (q.y - p.y) * (s.x - r.x); if (d === 0) return false;
      const t = ((r.x - p.x) * (s.y - r.y) - (r.y - p.y) * (s.x - r.x)) / d, u = ((r.x - p.x) * (q.y - p.y) - (r.y - p.y) * (q.x - p.x)) / d; return t >= 0 && t <= 1 && u >= 0 && u <= 1; };
    const walls = C.wallLines().map((w) => [{ x: w.x1, y: w.y1 }, { x: w.x2, y: w.y2 }] as const);
    for (const e of G.evalLanes()) {
      const n = e.d.match(/-?\d+(\.\d+)?/g)!.map(Number), pts = [{ x: n[0]!, y: n[1]! }, { x: n[2]!, y: n[3]! }, { x: n[4]!, y: n[5]! }, { x: n[6]!, y: n[7]! }];
      const bez = (t: number) => ({ x: (1 - t) ** 3 * pts[0]!.x + 3 * (1 - t) ** 2 * t * pts[1]!.x + 3 * (1 - t) * t * t * pts[2]!.x + t ** 3 * pts[3]!.x,
        y: (1 - t) ** 3 * pts[0]!.y + 3 * (1 - t) ** 2 * t * pts[1]!.y + 3 * (1 - t) * t * t * pts[2]!.y + t ** 3 * pts[3]!.y });
      for (let i = 0; i < 50; i++) for (const [a, b] of walls) expect(seg(bez(i / 50), bez((i + 1) / 50), a, b), e.id).toBe(false);
    }
  });
  it("[lens v1.3] six organism intensities 0–2.5, default 1; the clock still rules everything", () => {
    expect(G.LENS_OG).toHaveLength(6); for (const [, , lo, hi] of G.LENS_OG) { expect(lo).toBeLessThanOrEqual(0.1); expect(hi).toBe(2.5); }
    expect(block).toMatch(/\.shell:not\(\[data-organism-clock="RUNNING"\]\) \.living-bench \* \{ animation-play-state: paused !important; \}/);
    expect(block).toMatch(/\.shell:is\(\[data-organism-clock="FROZEN_TEST"\], \[data-organism-clock="STATIC_REDUCED"\]\) \.living-bench \* \{ animation: none !important; \}/);
  });
});

describe("[v1.3.1] harmony, plasticity, time stream", () => {
  it("[skins] the luminous skins lie on the organ: +6/+12/+20 px of the certified contour", () => {
    const g = C.organGeom("A", { A: 10, O: 10, R: 10 }), mem = g.sites.map((at, i) => ({ id: `a${i}`, at, r: g.r, open: false })), oth = g.others.map((at, i) => ({ id: `x${i}`, at, r: g.r, open: false }));
    const body = membranePx(mem, oth, C.PITCH.x).body, sk = membraneSkins(mem, oth, C.PITCH.x, G.SKIN_GROW);
    expect(sk).toHaveLength(3);
    const firstPt = (d: string) => d.match(/-?\d+(\.\d+)?/g)!.slice(0, 2).map(Number);
    const [bx, by] = firstPt(body), c = C.LOBE.A;
    sk.forEach((d, i) => { const [x, y] = firstPt(d); expect(Math.hypot(x! - c.x, y! - c.y) - Math.hypot(bx! - c.x, by! - c.y)).toBeCloseTo(G.SKIN_GROW[i]!, 0); });
  });
  it("[comet] the head sits at the front end of its tail (same offset, one body)", () => {
    for (const n of [1, 2, 3]) { const c = G.cometDash(n), h = c.head.split(" ").map(Number), t = c.tail.split(" ").map(Number);
      expect(h[0]! + h[1]! + h[2]!).toBeCloseTo(t[0]!, 6); expect(h[0]! + h[1]! + h[2]! + h[3]!).toBeCloseTo(100 / n, 2); expect(t[0]! + t[1]!).toBeCloseTo(100 / n, 2); }
  });
  it("[phase field] field bodies and lanes take their phase from the pulse wave's arrival", () => {
    expect(G.arrivalMs(G.PULSE.r0)).toBe(0); expect(G.arrivalMs(G.PULSE.r1)).toBeCloseTo(G.PULSE.travel * G.PULSE.period, 6);
    expect(G.FIELD_PSI).toBeCloseTo(G.arrivalPsi(C.RING_R), 9); expect(G.lanePsi(260)).toBeGreaterThan(G.FIELD_PSI);
    for (const a of [...G.SAT_ANGLES.fwd, ...G.SAT_ANGLES.inv]) expect(Math.min(...C.FIELD_ANGLES.map((f) => Math.abs(((a - f + 540) % 360) - 180)))).toBeLessThanOrEqual(10);
  });
  it("[hover] an address never changes a tempo (no phase jump) and dims at most 15 %", () => {
    const hover = [...block.matchAll(/([^{}]*:hover[^{}]*)\{([^}]*)\}/g)];
    expect(hover.length).toBeGreaterThan(2);
    for (const m of hover) { expect(m[2], m[1]).not.toMatch(/animation-duration/); const o = /(?<![-\w])opacity: ([0-9.]+)/.exec(m[2]!); if (o) expect(Number(o[1])).toBeGreaterThanOrEqual(0.85); }
  });
  it("[coherence] Kuramoto order parameter: 1 when locked, < 1 when spread", () => {
    expect(G.orderParameter([1, 1, 1])).toBeCloseTo(1, 9); expect(G.orderParameter([0, Math.PI])).toBeCloseTo(0, 9);
    expect(G.orderParameter([0, 2.09, 4.19])).toBeLessThan(0.01); expect(G.orderParameter([])).toBe(0);
  });
  it("[presets] Studio · Screen · Calm lie inside the lens ranges; Studio = defaults", () => {
    for (const p of Object.values(G.PRESETS)) for (const [v, lo, hi] of G.LENS_OG.map(([v0, , l0, h0]) => [v0, l0, h0] as const)) { expect(p[v]).toBeGreaterThanOrEqual(lo); expect(p[v]).toBeLessThanOrEqual(hi); }
    expect(G.PRESETS.studio).toEqual(G.LENS_DEFAULTS);
  });
  it("[G14] one master clock: steps, seeking and clock texts follow the elapsed time", () => {
    expect(DEMO_TOTAL_MS).toBe(80000); expect([0, 9999, 10000, 45000, 79999, 90000].map(stepAt)).toEqual([0, 0, 1, 4, 7, 7]);
    expect(stepStartMs(3)).toBe(30000); expect(demoClockText(42500)).toEqual({ elapsed: "0:42", total: "1:20", pres: "1:52", sec: 42 });
    expect(["done", "now", "next"]).toEqual([G.nodeState(1, 2), G.nodeState(2, 2), G.nodeState(3, 2)]);
    expect(block).toMatch(/@keyframes vital-nodebeat/); expect(block).toMatch(/\.og-node\.n7 \{ left: calc/);
  });
});

describe("[v1.3.1] presentation legibility", () => {
  it("every demo step says what to watch (EN/DE, short), and the motion legend names each form once", () => {
    for (const st of DEMO00.steps) { const e = TERMS[`bench.demo.watch.${st.n}` as TermKey] as unknown as { en: string; de: string };
      expect(e.en.startsWith("Watch:")).toBe(true); expect(e.de.startsWith("Achte auf:")).toBe(true); expect(e.en.split(/\s+/).length).toBeLessThanOrEqual(22); }
    const read = [1, 2, 3, 4, 5, 6].map((n) => (TERMS[`bench.read.${n}` as TermKey] as unknown as { en: string }).en.split(" — ")[0]);
    expect(new Set(read).size).toBe(6);
  });
});

describe("[v1.3.2] glow rims, bidirectional navigation, joint demo", () => {
  it("[glow] rims swell and contract without rotation; strength follows the organ's vigor and the Auras slider", () => {
    const k = /@keyframes vital-glowrim \{([\s\S]*?\})\s*\}/.exec(block)![1]!;
    expect(k).not.toMatch(/rotate/); expect(k).toMatch(/--og-vigor/); expect(k).toMatch(/--og-aura/);
    expect(block).not.toMatch(/\.og-glowrim[^{]*\{[^}]*vital-rot/);
    const cells = (n: number, live: number) => Array.from({ length: n }, (_, i) => ({ sem: (i < live ? "SEM-004" : "SEM-006") as never, epi: null }));
    expect([G.vigorOf(cells(10, 10)), G.vigorOf(cells(10, 6)), G.vigorOf(cells(10, 0)), G.vigorOf([])]).toEqual([10, 6, 0, 0]);
    for (let v = 0; v <= 10; v++) expect(block).toContain(`.bench-lobe[data-vigor="${v}"]`);
  });
  it("[nav] the way back keeps experiment, moment and language", () => {
    expect(benchUrl({ experimentId: "exp:abc-0", tick: 5, lang: "de" })).toBe("/bench/living/exp:abc-0?tick=5&lang=de");
    expect(benchUrl({ experimentId: "exp:abc-0", tick: 0, lang: "en" })).toBe("/bench/living/exp:abc-0?tick=0");
    expect(benchUrl({ experimentId: null, tick: 0, lang: "en" })).toBeNull();
  });
  it("[demo] exactly 80 s across both GUIs: ordered actions inside their phases; one door out (Approve) and one back", () => {
    expect(DEMO_TOTAL_MS).toBe(80000);
    const at = DEMO_ACTIONS.map((a) => a.at); expect([...at].sort((a, b) => a - b)).toEqual(at);
    for (const a of DEMO_ACTIONS) { expect(a.at).toBeGreaterThan(0); expect(a.at).toBeLessThan(DEMO_TOTAL_MS); }
    expect(DEMO00.steps.map((s0) => s0.gui)).toEqual(["bench", "bench", "bench", "bench", "shell", "shell", "shell", "shell"]);
    const clicks = DEMO_ACTIONS.filter((a) => a.kind === "click").map((a) => ("sel" in a ? a.sel : ""));
    expect(clicks.filter((c) => c.includes("approve"))).toHaveLength(1); expect(clicks.filter((c) => c.includes("organism-return"))).toHaveLength(1);
    // every click and focus is preceded by the pointer travelling to the same target
    DEMO_ACTIONS.forEach((a, i) => { if (a.kind === "click" || a.kind === "focusEl") { const p = DEMO_ACTIONS[i - 1]!; expect(p.kind).toBe("point"); expect("sel" in p && p.sel).toBe(a.sel); } });
    expect(dueActions(12000, [])).toEqual([0, 1, 2]); expect(dueActions(12000, [0, 1])).toEqual([2]); expect(actionsBefore(10500)).toEqual([0]);
    for (const s0 of DEMO00.steps) { const e = TERMS[s0.key as TermKey] as unknown as { en: string }; expect(e.en.split(/\s+/).length).toBeLessThanOrEqual(14); }
  });
});
