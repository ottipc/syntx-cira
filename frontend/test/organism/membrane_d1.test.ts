// P1 (addendum v1.2.1 D1/D2) — membrane threshold with the background as non-member, certified adaptive sampling.
import { describe, expect, it } from "vitest";
import { certifyAreas, membraneField, membraneProof } from "../../src/semiontics/organism/math";
import { membranePx } from "../../src/semiontics/organism/membrane";

const grid = (cx: number, cy: number) => [[-1, -1.5], [0, -1.5], [1, -1.5], [-1.5, -0.5], [-0.5, -0.5], [0.5, -0.5], [1.5, -0.5], [-1, 0.5], [0, 0.5], [1, 0.5]]
  .map(([a, b]) => ({ x: cx + a! * 54, y: cy + b! * 52 }));
const A = grid(598, 642), O = grid(960, 884), R = grid(1322, 642);
const u = (ps: { x: number; y: number }[]) => ps.map((p) => ({ x: p.x / 54, y: p.y / 54 }));

describe("[P1][D1] membrane threshold", () => {
  it("dense neighbour lobes: the frozen midpoint is negative; the extended threshold is positive and admissible", () => {
    const M = u(A), N = u([...O, ...R]);
    const mH = Math.min(...M.map((p) => membraneField(p, M, N, 0.75, 1.1))), oH = Math.max(...N.map((p) => membraneField(p, M, N, 0.75, 1.1)));
    expect((mH + oH) / 2).toBeLessThan(0);
    const pr = membraneProof(M, N, 0.75, 1.1, 0.3);
    expect(pr.valid).toBe(true);
    expect(pr.theta0).toBeGreaterThan(0);
    expect(pr.theta0 * 0.7).toBeGreaterThan(0); // background outside
  });
  it("certified sampling proves the sign areas (19 px half side + g_min) and refuses a violating area", () => {
    const M = u(A), N = u([...O, ...R]), pr = membraneProof(M, N, 0.75, 1.1, 0.3), h = 22 / 54;
    const areas = [...M.map((c) => ({ c, h, inside: true })), ...N.map((c) => ({ c, h, inside: false }))];
    expect(certifyAreas(M, N, 0.75, 1.1, pr.theta0, 0.3, areas)).toBe(true);
    // an area reaching far beyond its cell cannot be certified
    expect(certifyAreas(M, N, 0.75, 1.1, pr.theta0, 0.3, [{ c: M[0]!, h: 2.5, inside: true }])).toBe(false);
  });
  it("[D2] in cell-pitch units the lobe draws a closed, smooth contour hugging its cells", () => {
    const m = membranePx(A.map((at, i) => ({ id: `a:${i}`, at, r: 31, open: false })), [...O, ...R].map((at, i) => ({ id: `x:${i}`, at, r: 31, open: false })), 54);
    expect(m.plan.draw).toBe(true);
    expect(m.d.endsWith("Z")).toBe(true);
    const c = { x: m.plan.centroid.x * 54, y: m.plan.centroid.y * 54 };
    for (const r of m.plan.radii) { expect(r * 54).toBeGreaterThan(95); expect(r * 54).toBeLessThan(135); }
    expect(c.x).toBeCloseTo(598, 0);
  });
  it("a non-member between members still refuses the membrane", () => {
    expect(membranePx(A.slice(0, 3).map((at, i) => ({ id: `a:${i}`, at, r: 10, open: false })), [{ id: "x", at: { x: 598, y: 564 }, r: 10, open: false }], 54).plan.draw).toBe(false);
  });
});
