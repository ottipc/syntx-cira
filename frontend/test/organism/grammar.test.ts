// Addendum v1.3 (ADR-0010): organismic motion grammar G1–G13 — harmonic band plan, one meaning per form, state-driven
// process signals, barrier impermeable except through F04, absence never brighter than the ground, text never moves.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import * as C from "../../src/semiontics/organism/calyx";
import * as G from "../../src/semiontics/organism/grammar";

const CSS = readFileSync(join(__dirname, "..", "..", "src", "app.css"), "utf-8");
const BENCH = readFileSync(join(__dirname, "..", "..", "src", "views", "00-living", "Bench.tsx"), "utf-8");
const HARMONICS = [1.75, 3.5, 7, 14, 28, 56, 112];
const block = CSS.slice(CSS.indexOf("Addendum v1.3 · organismic motion grammar"));

describe("[v1.3] organismic motion grammar", () => {
  it("[band plan] every period of the grammar is a harmonic of the 14 s master; fastest 1.75 s (< 3 Hz flash limit)", () => {
    const secs = [...block.matchAll(/(?:animation(?:-duration)?:[^;]*?)(?:calc\()?(\d+(?:\.\d+)?)s/g)].map((m) => Number(m[1]));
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
