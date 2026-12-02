// L6 (ADR-0009) — pure space functions: potential with hard projection (LF-07, LNP-38), membranes with area bound (LF-08,
// LNP-37), semantic zoom (LF-10), shells and staged homotopy (LF-09), identity and rounds (LF-19, LF-20).
import { describe, expect, it } from "vitest";
import { HOMOTOPY, MEMBRANE, POTENTIAL, SILENCE } from "../../src/semiontics/generated/tokens";
import { insideContour, membranePlan } from "../../src/semiontics/organism/membrane";
import { admissible, equilibrium, focusOffset, RIGID_SHELLS, type PotentialInput, type ShellKind } from "../../src/semiontics/organism/potential";
import { homotopy, hypDist, hyperRadius, minDistance, mobius, orbitEmbed, powerCells } from "../../src/semiontics/organism/shell";
import { distances, zoomPlan } from "../../src/semiontics/organism/zoom";
import { identitySignature, roundTrace, sealSalience, type IdentityInput } from "../../src/semiontics/organism/identity";

const R = { A: { x: 0, y: 0, w: 300, h: 600 }, O: { x: 340, y: 0, w: 300, h: 600 }, R: { x: 680, y: 0, w: 300, h: 600 } };
const INPUT: PotentialInput = {
  nodes: ["A", "O", "R"].flatMap((s, k) => Array.from({ length: 4 }, (_, i) => ({ id: `n:${s.toLowerCase()}${i}`, space: s as "A", at: { x: 40 + 340 * k + 50 * i, y: 100 + 90 * i } }))),
  edges: [["n:a0", "n:o0"], ["n:o0", "n:r0"], ["n:a1", "n:a2"], ["n:r2", "n:r3"], ["n:o1", "n:r1"]],
  regions: R, silences: [{ x: 400, y: 250, w: 120, h: 80 }], iterations: 120,
};

describe("[L6][LF-07] potential field", () => {
  it("[9.5.1] deterministic: two runs are bit-identical", () => {
    expect([...equilibrium(INPUT).at]).toEqual([...equilibrium(INPUT).at]);
  });
  it("[9.5.2][LNP-38] every iterate is admissible: inside its space region and outside every silence margin", () => {
    const e = equilibrium(INPUT), space = new Map(INPUT.nodes.map((n) => [n.id, n.space] as const));
    for (let k = 0; k <= 120; k++) for (const [id, p] of e.trace(k)) expect(admissible(p, R[space.get(id)!], INPUT.silences!), `${id} @ ${k}`).toBe(true);
    // a node that started inside the island was projected out before the first step
    expect(INPUT.nodes.some((n) => n.at.x > 400 - SILENCE.margin && n.at.x < 520 + SILENCE.margin && n.at.y > 250 - SILENCE.margin && n.at.y < 330 + SILENCE.margin)).toBe(true);
  });
  it("[L15][MOT25] no attraction in rigid shells; elsewhere ≤ δ_foc, critically damped, settles in band E", () => {
    for (const s of ["ALIGN", "CASCADE", "SPIRAL"] as ShellKind[]) expect(focusOffset(s, { x: 0, y: 0 }, { x: 100, y: 0 })).toEqual([]);
    expect([...RIGID_SHELLS].sort()).toEqual(["ALIGN", "CASCADE", "SPIRAL"]);
    const k = focusOffset("HYPER", { x: 0, y: 0 }, { x: 30, y: 40 });
    let last = -1;
    for (const f of k) { const d = Math.hypot(f.dx, f.dy); expect(d).toBeLessThanOrEqual(POTENTIAL.focus_max + 1e-12); expect(d).toBeGreaterThanOrEqual(last); last = d; }
    expect(last).toBeCloseTo(POTENTIAL.focus_max, 12);
    expect(k.at(-1)!.t).toBe(200);
  });
});

describe("[L6][LF-08] membranes", () => {
  const members = [{ x: 0, y: 0 }, { x: 1.2, y: 0.3 }, { x: 0.6, y: 1.0 }].map((at, i) => ({ id: `m:${i}`, at, r: 0.15, open: i === 2 }));
  const others = [{ x: 2.4, y: 0.2 }, { x: -1.3, y: 1.4 }, { x: 0.7, y: -1.4 }].map((at, i) => ({ id: `o:${i}`, at, r: 0.15, open: false }));
  it("[K5][C1][LNP-37] drawn only with the invariant and the area condition; members inside, others outside", () => {
    const p = membranePlan(members, others, 0.3);
    expect(p.draw).toBe(true);
    for (const m of members) expect(insideContour(p, m.at), m.id).toBe(true);
    for (const o of others) expect(insideContour(p, o.at), o.id).toBe(false);
    expect(p.gaps).toHaveLength(1);
    expect(p.gaps[0]![1] - p.gaps[0]![0]).toBeCloseTo((2 * MEMBRANE.gap_deg * Math.PI) / 180, 12);
  });
  it("[9.6.3 rule 3][addendum D1] the area condition is proven by certified sampling: drawn beyond the global bound (0.25 > r_max 0.195), refused where it truly breaks (C1: from 0.531); no membrane with a non-member between members", () => {
    expect(membranePlan(members.map((m) => ({ ...m, r: 0.25 })), others, 0.3).draw).toBe(true);
    expect(membranePlan(members.map((m) => ({ ...m, r: 0.6 })), others, 0.3).draw).toBe(false);
    expect(membranePlan([members[0]!, members[1]!], [{ id: "o:x", at: { x: 0.6, y: 0.15 }, r: 0.01, open: false }], 0.3).draw).toBe(false);
    expect(membranePlan(members, others, 5).draw).toBe(false);
  });
});

describe("[L6][LF-10] semantic zoom", () => {
  const E: [string, string][] = [["a:1", "a:2"], ["a:2", "a:3"], ["a:3", "a:4"]];
  it("[9.8] DOI from structural level and declared distance only", () => {
    expect([...distances("a:1", E)]).toEqual([["a:1", 0], ["a:2", 1], ["a:3", 2], ["a:4", 3]]);
    const items = ["a:1", "a:2", "a:3", "a:4", "a:9"].map((id) => ({ id, level: "attribute" as const }));
    expect([...zoomPlan(items, E, "a:1").values()]).toEqual(["Z2", "Z2", "Z1", "Z0", "Z0"]);
    expect(zoomPlan([{ id: "f:1", level: "field" }], E, "a:1").get("f:1")).toBe("Z0");
    expect([...zoomPlan(items, E, null).values()].every((z) => z === "Z1")).toBe(true);
  });
});

describe("[L6][LF-09] shells and homotopy", () => {
  it("[9.7.2] ORBIT: strip at λ = 0, ring of the same length at λ = 1, order preserved, continuous in λ", () => {
    const ids = Array.from({ length: 12 }, (_, i) => `n:${String(i).padStart(2, "0")}`), c = { x: 0, y: 0 };
    const s = orbitEmbed(ids, 60, c, 0), r = orbitEmbed(ids, 60, c, 1), Rr = (12 * 60) / (2 * Math.PI);
    ids.forEach((id, i) => { expect(s.get(id)!.y).toBeCloseTo(0, 9); expect(s.get(id)!.x).toBeCloseTo(i * 60 - 330, 9); expect(Math.hypot(r.get(id)!.x, r.get(id)!.y)).toBeCloseTo(Rr, 9); });
    const ang = ids.map((id) => Math.atan2(r.get(id)!.x, -r.get(id)!.y)), d = ang.slice(1).map((a, i) => ((a - ang[i]! + 2 * Math.PI) % (2 * Math.PI)));
    for (const x of d) expect(x).toBeCloseTo((2 * Math.PI) / 12, 9);
    for (let k = 0; k < 100; k++) { const a = orbitEmbed(ids, 60, c, k / 100), b = orbitEmbed(ids, 60, c, (k + 1) / 100);
      for (const id of ids) expect(Math.hypot(a.get(id)!.x - b.get(id)!.x, a.get(id)!.y - b.get(id)!.y)).toBeLessThan(20); }
  });
  it("[9.7.3][9.7.4] HYPER: radii inside the disc and monotone; Möbius moves a to the centre and keeps hyperbolic distances", () => {
    let prev = -1; for (let s = 0; s < 6; s += 0.25) { const r = hyperRadius(s); expect(r).toBeLessThan(1); expect(r).toBeGreaterThan(prev); prev = r; }
    const a = { x: 0.3, y: -0.2 }, pts = [{ x: 0.1, y: 0.5 }, { x: -0.6, y: 0.1 }, { x: 0.2, y: -0.7 }];
    const m0 = mobius(a, a); expect(Math.hypot(m0.x, m0.y)).toBeLessThan(1e-12);
    for (const p of pts) for (const q of pts) if (p !== q) expect(hypDist(mobius(p, a), mobius(q, a))).toBeCloseTo(hypDist(p, q), 9);
  });
  it("[9.7.5] CELL: power cells partition the box and each site lies in its own cell", () => {
    const sites = [{ x: 50, y: 50 }, { x: 150, y: 60 }, { x: 90, y: 150 }, { x: 170, y: 170 }].map((at, i) => ({ id: `c:${i}`, at, w: i * 100 }));
    const cells = powerCells(sites, { x: 0, y: 0, w: 200, h: 200 });
    const area = (p: { x: number; y: number }[]) => Math.abs(p.reduce((s, q, i) => s + q.x * p[(i + 1) % p.length]!.y - p[(i + 1) % p.length]!.x * q.y, 0)) / 2;
    expect([...cells.values()].reduce((s, p) => s + area(p), 0)).toBeCloseTo(40000, 6);
    const inside = (p: { x: number; y: number }[], q: { x: number; y: number }) => p.every((a, i) => { const b = p[(i + 1) % p.length]!; return (b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x) >= -1e-9; });
    for (const s of sites) expect(inside(cells.get(s.id)!, s.at), s.id).toBe(true);
  });
  it("[9.7.1] staged homotopy: stage 1 still, stage 2 in waves of ≤ k_mov, stage 3 settled; ids constant; ≥ d_min where both ends allow", () => {
    const ids = Array.from({ length: 10 }, (_, i) => `n:${i}`);
    const from = new Map(ids.map((id, i) => [id, { x: i * 100, y: 0 }] as const)), to = new Map(ids.map((id, i) => [id, { x: i * 100, y: 300 }] as const));
    for (let k = 0; k <= 400; k++) {
      const f = homotopy(from, to, k / 400);
      expect([...f.at.keys()].sort()).toEqual([...ids].sort());
      expect(f.moving.length).toBeLessThanOrEqual(HOMOTOPY.k_mov);
      expect(minDistance(f.at)).toBeGreaterThanOrEqual(POTENTIAL.d_min);
      if (k / 400 <= 0.25) expect([...f.at]).toEqual([...from]);
      if (k / 400 >= 0.75) for (const id of ids) expect(f.at.get(id)).toEqual(to.get(id));
    }
  });
});

describe("[L6][LF-19][LF-20] identity and rounds", () => {
  const base: IdentityInput = { heart: { cx: 800, cy: 400, R: 120 }, clockState: "RUNNING", classes: new Map([["a:1", "V3"], ["a:2", "V1"]]),
    components: [["a:1", "a:2"], ["a:3"]], phases: new Map([["a:1", 1], ["a:2", 1], ["a:3", 2]]), seals: ["s:1"], barrier: ["b:1"] };
  it("[LNP-35][L25] ID(O) ignores positions and order of listing; changes with partition, phase, seal, class", () => {
    expect(identitySignature({ ...base, components: [["a:3"], ["a:2", "a:1"]] })).toBe(identitySignature(base));
    for (const o of [{ components: [["a:1"], ["a:2", "a:3"]] }, { phases: new Map([["a:1", 1], ["a:2", 1], ["a:3", 2.1]]) }, { seals: [] },
      { classes: new Map([["a:1", "V3"], ["a:2", "V2"]]) }] as Partial<IdentityInput>[]) expect(identitySignature({ ...base, ...o })).not.toBe(identitySignature(base));
  });
  it("[LNP-39] R2 symmetric seals; R3 every round readable with its seals; R4 visible end", () => {
    expect(sealSalience("APPROVED")).toEqual(sealSalience("REJECTED"));
    const t = roundTrace([{ n: 2, seals: [{ id: "h:2", decision: "REJECTED" }], terminated: "EXHAUSTED" }, { n: 1, seals: [{ id: "h:1", decision: "APPROVED" }] }]);
    expect(t).toEqual({ steps: [1, 2], seals: ["1:h:1:APPROVED", "2:h:2:REJECTED"], boundary: true });
    expect(roundTrace([{ n: 1, seals: [], terminated: "STOPPED" }]).boundary).toBe(false);
  });
});
