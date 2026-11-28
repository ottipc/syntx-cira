// L2 (ADR-0009) — golden oracles before the core (CLAUDE.md, E-04): reference values computed independently with
// numpy/scipy for the frozen architecture (docs/architecture/living-nsfe, ch. 24: K1–K7, C1–C3). The organism's pure
// functions must reproduce them.
import { describe, expect, it } from "vitest";
import {
  bend, criticalSettleU, criticalStep, dS1, lockDelta, lockTime, membraneField, membraneProof, minSpreadGap, rho,
  spreadCapacity, spreadPhase, TAU,
} from "../../src/semiontics/organism/math";

const deg = (r: number) => (r * 180) / Math.PI;
const GOLDEN_MIN_GAP_DEG: Record<number, number> = { 2: 137.51, 3: 84.98, 4: 52.52, 5: 52.52, 6: 32.46, 7: 32.46, 8: 32.46, 9: 20.06,
  10: 20.06, 11: 20.06, 12: 20.06, 13: 20.06, 14: 12.4, 15: 12.4, 16: 12.4, 17: 12.4, 18: 12.4, 19: 12.4, 20: 12.4 };

describe("[L2][LF-05] phase oracles", () => {
  it("[K1] closed-form lock agrees with an independent RK4 integration of dΔ/dt = −2K sin Δ", () => {
    const K = 3, d0 = 2.5, h = 1e-4;
    let d = d0;
    for (let i = 1; i <= 12000; i++) {
      const f = (x: number) => -2 * K * Math.sin(x);
      const k1 = f(d), k2 = f(d + (h / 2) * k1), k3 = f(d + (h / 2) * k2), k4 = f(d + h * k3);
      d += (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4);
      if (i % 1000 === 0) expect(Math.abs(d - lockDelta(d0, K, i * h))).toBeLessThan(1e-9);
    }
  });
  it("[K1] lock time to 0.05 rad for K = 3, Δ₀ = 2.5 rad is 0.798 s (band Φ)", () => {
    expect(lockTime(2.5, 3, 0.05)).toBeCloseTo(0.7984113655730455, 6);
  });
  it("[K4] golden spread: minimum gaps for n = 2…20 and at most three distinct gaps", () => {
    for (const [n, g] of Object.entries(GOLDEN_MIN_GAP_DEG)) expect(deg(minSpreadGap(Number(n)))).toBeCloseTo(g, 1);
    for (let n = 2; n <= 20; n++) {
      const ph = Array.from({ length: n }, (_, c) => spreadPhase(c)).sort((a, b) => a - b);
      const gaps = ph.map((p, i) => (i + 1 < n ? ph[i + 1]! - p : TAU - p + ph[0]!)).map((x) => Math.round(x * 1e9));
      expect(new Set(gaps).size).toBeLessThanOrEqual(3);
    }
  });
  it("[9.4.4] spread capacity at 30° is 8 components", () => {
    expect(spreadCapacity((30 * Math.PI) / 180)).toBe(8);
  });
  it("[C2] circle metric and time offsets at f_R = 1/14 Hz", () => {
    expect(deg(dS1((350 * Math.PI) / 180, (20 * Math.PI) / 180))).toBeCloseTo(30, 9);
    expect(((30 * Math.PI) / 180) / (TAU / 14)).toBeCloseTo(1.1666666666666665, 9);
    expect((0.05 / (TAU / 14)) * 1000).toBeCloseTo(111.40846016432674, 6);
  });
});

describe("[L2][LF-07] damping oracle", () => {
  it("[K2] critical settle constants u(2 %) = 5.834, u(1 %) = 6.638; ω for 200 ms and 120 ms", () => {
    expect(criticalSettleU(0.02)).toBeCloseTo(5.83392170191749, 6);
    expect(criticalSettleU(0.01)).toBeCloseTo(6.638352067993815, 6);
    expect(criticalSettleU(0.02) / 0.2).toBeCloseTo(29.169608509587448, 5);
    expect(criticalSettleU(0.02) / 0.12).toBeCloseTo(48.61601418264575, 5);
  });
  it("[K2] critical damping never overshoots", () => {
    for (let t = 0; t <= 1; t += 0.001) expect(criticalStep(29.17, t)).toBeLessThanOrEqual(1);
  });
});

describe("[L2][LF-09] geometry oracles", () => {
  it("[K3] ρ_κ series s + κs³/12 near κ = 0; Poincaré bound and monotonicity", () => {
    for (const k of [1e-2, 1e-3, -1e-3, -1e-2]) expect(Math.abs(rho(k, 0.8) - (0.8 + (k * 0.8 ** 3) / 12))).toBeLessThan(3e-7);
    let prev = -1;
    for (let s = 0; s < 5; s += 0.1) { const r = rho(-4, s); expect(r).toBeGreaterThan(prev); expect(r).toBeLessThan(1); prev = r; }
  });
  it("[C3] bending strip → ring: nearest-neighbour distance falls monotonically from 60 to the chord 59.317", () => {
    const n = 12, du = 60, L = n * du, c1 = TAU / L;
    const us = Array.from({ length: n }, (_, i) => i * du - L / 2 + du / 2);
    let last = Infinity;
    for (let s = 0; s <= 200; s++) {
      const c = (s / 200) * c1, P = us.map((u) => bend(u, 0, c));
      let m = Infinity;
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) m = Math.min(m, Math.hypot(P[i]!.x - P[j]!.x, P[i]!.y - P[j]!.y));
      expect(m).toBeLessThanOrEqual(last + 1e-9);
      last = m;
    }
    expect(last).toBeCloseTo(59.31695576792211, 6);
  });
});

describe("[L2][LF-08] membrane oracles", () => {
  const members = [{ x: 0, y: 0 }, { x: 1.2, y: 0.3 }, { x: 0.6, y: 1.0 }];
  const others = [{ x: 2.4, y: 0.2 }, { x: -1.3, y: 1.4 }, { x: 0.7, y: -1.4 }];
  it("[K5] invariant values m_H, o_H, θ₀, a_max", () => {
    const p = membraneProof(members, others, 0.75, 1.1, 0.3);
    expect(p.mH).toBeCloseTo(1.3543369833642334, 9);
    expect(p.oH).toBeCloseTo(-0.7955357621093861, 9);
    expect(p.theta0).toBeCloseTo(0.2794006106274236, 9);
    expect(p.aMax).toBeCloseTo(3.8472942858747747, 9);
    expect(p.valid).toBe(true);
  });
  it("[C1] area condition: Lipschitz bound L = 5.095, r_max = 0.1945, confirmed by sampling every sign area", () => {
    const p = membraneProof(members, others, 0.75, 1.1, 0.3);
    expect(p.lipschitz).toBeCloseTo(5.094857541586121, 9);
    expect(p.rMax).toBeCloseTo(0.1945326599338105, 9);
    const h = p.rMax / Math.SQRT2, f = (q: { x: number; y: number }) => membraneField(q, members, others, 0.75, 1.1);
    for (const [set, inside] of [[members, true], [others, false]] as const) {
      for (const c of set) for (let i = 0; i <= 40; i++) for (let j = 0; j <= 40; j++) {
        const v = f({ x: c.x - h + (2 * h * i) / 40, y: c.y - h + (2 * h * j) / 40 });
        if (inside) expect(v).toBeGreaterThan(p.theta0 * 1.3); else expect(v).toBeLessThan(p.theta0 * 0.7);
      }
    }
  });
});
