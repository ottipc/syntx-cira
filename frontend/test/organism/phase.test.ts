// L5 (ADR-0009) — LF-01/LF-05: declared coupling from the resolver only, golden rest phases with degradation, resonance lock.
import { describe, expect, it } from "vitest";
import { BAND, PHASE } from "../../src/semiontics/generated/tokens";
import { dS1, lockDelta, spreadPhase, TAU } from "../../src/semiontics/organism/math";
import { components, couplingSpec, focusPhases, GROUND_PHASE, lockSchedule, restPhases } from "../../src/semiontics/organism/phase";
import { resonanceCases } from "../helpers/resonanceCases";

const deg = (r: number) => (r * 180) / Math.PI;
const star = (ids: string[], couplings: [string, string][]) => couplingSpec(ids, () => [], "test", couplings);

describe("[L5][LF-01][AC-01] coupling spec from the resonance resolvers", () => {
  it.each(resonanceCases().map((c) => [c.view, c] as const))("view %s: relations are exactly the resolver pairs, sorted, deterministic", (_v, c) => {
    const s = couplingSpec(c.ids, c.resolve, c.view);
    const want = new Set(c.ids.flatMap((f) => c.resolve(f).filter((x) => x !== f && c.ids.includes(x)).map((x) => (f < x ? `${f}|${x}` : `${x}|${f}`))));
    expect(new Set(s.relations.map((r) => r.id))).toEqual(want);
    expect(s.relations.map((r) => r.id)).toEqual([...s.relations.map((r) => r.id)].sort());
    expect(s.focusables).toEqual([...new Set(c.ids)].sort());
    expect(couplingSpec(c.ids, c.resolve, c.view)).toEqual(s);
    for (const r of s.relations) expect(c.linked(r.a, r.b) || c.linked(r.b, r.a), r.id).toBe(true);
  });
  it("an id outside the focusables never enters; self-relations are dropped", () => {
    const s = couplingSpec(["a:1", "a:2"], (f) => [f, "z:9", f === "a:1" ? "a:2" : "a:1"], "t", [["a:1", "z:9"], ["a:2", "a:1"], ["a:1", "a:1"]]);
    expect(s.relations.map((r) => [r.id, r.kind])).toEqual([["a:1|a:2", "declared"]]);
    expect(s.couplings.map((r) => [r.id, r.kind])).toEqual([["a:1|a:2", "coupling"]]);
  });
});

describe("[L5][LF-05] rest phases", () => {
  it("[LF-05 #6] the rest graph is G_R (couplings) only: resolver relations alone leave every item its own component", () => {
    const c = resonanceCases()[1]!;
    expect(components(couplingSpec(c.ids, c.resolve, c.view)).every((k) => k.length === 1)).toBe(true);
  });
  it("[9.4.2] components by union-find, ordered by smallest id", () => {
    expect(components(star(["n:5", "n:1", "n:3", "n:2", "n:4"], [["n:1", "n:3"], ["n:3", "n:5"], ["n:2", "n:4"]]))).toEqual([["n:1", "n:3", "n:5"], ["n:2", "n:4"]]);
  });
  it("[L13][AC-05] equal rest phase only within a component or on the ground; gaps ≥ Δψ_perc incl. the ground", () => {
    for (const n of [1, 2, 3, 5, 7, 8, 12, 30]) {
      const ids = Array.from({ length: n * 2 }, (_, i) => `x:${String(i).padStart(3, "0")}`);
      const edges = Array.from({ length: n }, (_, i) => [ids[2 * i]!, ids[2 * i + 1]!] as [string, string]);
      const spec = star(ids, edges), rest = restPhases(spec), comps = components(spec);
      const compOf = new Map(comps.flatMap((c, k) => c.map((id) => [id, k] as const)));
      for (const a of ids) for (const b of ids) if (a < b && Math.abs(rest.psi.get(a)! - rest.psi.get(b)!) < 1e-12)
        expect(compOf.get(a) === compOf.get(b) || (rest.ground.has(a) && rest.ground.has(b)), `${n}: ${a} ~ ${b}`).toBe(true);
      const bodies = [...new Set(ids.filter((i) => !rest.ground.has(i)).map((i) => rest.psi.get(i)!))];
      const points = [GROUND_PHASE, ...bodies];
      for (let i = 0; i < points.length; i++) for (let j = i + 1; j < points.length; j++) expect(deg(dS1(points[i]!, points[j]!))).toBeGreaterThanOrEqual(PHASE.min_deg - 1e-9);
      expect(bodies.length).toBe(Math.min(n, 7));
    }
  });
  it("[9.4.4] the largest components keep a body phase; the rest breathe with the ground", () => {
    const ids = ["b:1", "b:2", "b:3", ...Array.from({ length: 9 }, (_, i) => `s:${i}`)];
    const rest = restPhases(star(ids, [["b:1", "b:2"], ["b:2", "b:3"]]));
    expect(rest.ground.has("b:1")).toBe(false);
    expect(rest.psi.get("b:1")).toBeCloseTo(spreadPhase(1), 12);
    expect(rest.ground.size).toBe(9 - 6);
  });
  it("[LF-05 #3] focus: partners take the focus phase, the rest keeps its own", () => {
    const rest = restPhases(star(["a:1", "a:2", "c:1", "c:2"], [["a:1", "a:2"]]));
    const f = focusPhases(rest, "c:1", new Set(["a:1"]));
    expect(f.get("a:1")).toBe(rest.psi.get("c:1"));
    expect(f.get("a:2")).toBe(rest.psi.get("a:2"));
    expect(focusPhases(rest, null, new Set(["a:1"]))).toBe(rest.psi);
  });
});

describe("[L5][MOT23][MOT24] resonance lock schedule", () => {
  it("12 support points on the closed curve, ≈ 0.8 s for Δ₀ = 2.5 rad, monotone, landing exactly on the target", () => {
    const s = lockSchedule(2.5, 0);
    expect(s).toHaveLength(12);
    expect(s.at(-1)!.t).toBeCloseTo(798.4113655730455, 6);
    expect(s.at(-1)!.psi).toBe(0);
    let last = Infinity;
    for (const p of s.slice(0, -1)) {
      expect(p.psi).toBeCloseTo(lockDelta(2.5, PHASE.k_lock, p.t / 1000), 12);
      const d = dS1(p.psi, 0); expect(d).toBeLessThan(last); last = d;
    }
  });
  it("band Φ: every lock ends within 0.5–1.2 s or earlier for small offsets; wraps across 2π; nothing to do at Δ = 0", () => {
    for (const d of [0.4, 1, 2, 3, Math.PI, -3, -1]) {
      const s = lockSchedule(d, 0);
      expect(s.at(-1)!.t).toBeLessThanOrEqual(BAND.phi_max_ms + 1e-9);
      for (const p of s) { expect(p.psi).toBeGreaterThanOrEqual(0); expect(p.psi).toBeLessThan(TAU); }
    }
    expect(lockSchedule(6.2, 0.1).at(-1)!.t).toBeLessThan(BAND.phi_min_ms);
    expect(lockSchedule(1, 1)).toEqual([{ t: 0, psi: 1 }]);
  });
});
