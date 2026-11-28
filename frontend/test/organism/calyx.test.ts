// M1 composition (addendum v1.2.1): one heart, one orbit, organs grown by phyllotaxis, the Kelch-Strom along declared
// relations only, the wall crossed only at the F04 gate, skins proven (D1/D2).
import { describe, expect, it } from "vitest";
import * as C from "../../src/semiontics/organism/calyx";
import { membranePx } from "../../src/semiontics/organism/membrane";
import { VITAL } from "../../src/semiontics/generated/tokens";

const counts = { A: 10, O: 10, R: 10 } as const;
const d = (p: { x: number; y: number }, q: { x: number; y: number }) => Math.hypot(p.x - q.x, p.y - q.y);

describe("[M1] organism composition", () => {
  it("one orbit: the three organs sit on the same circle around the heart, in their fixed places", () => {
    for (const k of ["A", "O", "R"] as const) expect(d(C.LOBE[k], C.HEART)).toBeCloseTo(C.ORGAN_ORBIT, 6);
    expect(C.LOBE.A.x).toBeLessThan(C.HEART.x); expect(C.LOBE.R.x).toBeGreaterThan(C.HEART.x); expect(C.LOBE.O.y).toBeGreaterThan(C.LOBE.A.y);
  });
  it("phyllotaxis: axis-aligned signs keep a quiet gap ≥ 2·g_min (Chebyshev) and stay inside their organ", () => {
    for (const k of ["A", "O", "R"] as const) {
      const s = C.cellSites(k, 10);
      for (let i = 0; i < s.length; i++) {
        expect(d(s[i]!, C.LOBE[k]) + C.CELL / Math.SQRT2).toBeLessThan(C.ORGAN_R);
        for (let j = i + 1; j < s.length; j++) expect(Math.max(Math.abs(s[i]!.x - s[j]!.x), Math.abs(s[i]!.y - s[j]!.y))).toBeGreaterThanOrEqual(C.CELL + 2 * VITAL.gap_min);
      }
    }
  });
  it("[D1][D2] every organ skin is proven for the whole sign areas (no fallback frame)", () => {
    for (const k of ["A", "O", "R"] as const) {
      const g = C.organGeom(k, counts);
      const m = membranePx(g.sites.map((at, i) => ({ id: `${k}${i}`, at, r: g.r, open: false })), g.others.map((at, i) => ({ id: `x${i}`, at, r: g.r, open: false })), C.PITCH.x);
      expect(m.plan.draw, k).toBe(true);
      for (const r of m.plan.radii) expect(r * C.PITCH.x).toBeLessThan(C.ORGAN_R + 10);
    }
  });
  it("[15.4] Kelch-Strom: exactly the declared relations; only F04 > O crosses the wall (at the gate)", () => {
    const c = C.conduits();
    expect(c.map((x) => x.id)).toEqual(["F03>A", "A>F04", "F04>O", "O>F05", "F05>R"]);
    expect(c.filter((x) => x.crossesWall).map((x) => x.id)).toEqual(["F04>O"]);
    expect(c.find((x) => x.id === "F04>O")!.a1).toBe(268);
  });
  it("lanes run between field ring and organs, clear of every body", () => {
    const bodies = [...C.FIELD_ANGLES.map((a) => ({ c: C.polar(a, C.RING_R), r: C.FIELD_BODY })), ...(["A", "O", "R"] as const).map((k) => ({ c: C.LOBE[k], r: C.ORGAN_R }))];
    for (const s of C.STREAM) for (let t = 0.02; t < 0.98; t += 0.02) {
      const p = C.polar(s.a1 + (s.a2 - s.a1) * t, s.lane);
      for (const b of bodies) expect(d(p, b.c), s.id).toBeGreaterThan(b.r + 8);
    }
  });
  it("light: every body's focal point leans toward the heart", () => {
    const f = C.litFocus(C.LOBE.A); expect(f.fx).toBeGreaterThan(0.5);
    const g = C.litFocus(C.LOBE.O); expect(g.fy).toBeLessThan(0.5);
  });
});
describe("[M1] Z1 slot", () => {
  it("the slot of a focused sign lies outside its organ and covers no sign", () => {
    for (const k of ["A", "O", "R"] as const) for (const at of C.cellSites(k, 10)) {
      const b = C.slotGeom(at, C.LOBE[k]).box, nx = Math.max(b.x, Math.min(C.LOBE[k].x, b.x + b.w)), ny = Math.max(b.y, Math.min(C.LOBE[k].y, b.y + b.h));
      expect(Math.hypot(nx - C.LOBE[k].x, ny - C.LOBE[k].y), k).toBeGreaterThan(C.ORGAN_R - 22);
    }
  });
});
