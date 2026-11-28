// Organismic mathematics (Living NSFE v1.2.0, ch. 9 and 21.4; ADR-0009). Pure functions, layout arithmetic only
// (INV-STR-07: allowed in semiontics/). No domain value enters here — only ids, classes, positions, phases, time.

export const TAU = 2 * Math.PI;
/** φ⁻¹ = (√5 − 1)/2 — golden-ratio phase spread (9.4.2). */
export const PHI_INV = (Math.sqrt(5) - 1) / 2;

/** Circle distance on S¹ (21.4.5 a). */
export function dS1(a: number, b: number): number {
  const d = Math.abs(a - b) % TAU;
  return Math.min(d, TAU - d);
}

/** Rest phase of the component with the given rank (9.4.2): ψ_c = 2π · {rank · φ⁻¹}. */
export function spreadPhase(rank: number): number {
  return TAU * ((rank * PHI_INV) % 1);
}

/** Smallest circular gap (rad) among the first n spread phases (9.4.3). */
export function minSpreadGap(n: number): number {
  const ph = Array.from({ length: n }, (_, c) => spreadPhase(c) / TAU).sort((p, q) => p - q);
  let m = 1 - ph[n - 1]! + ph[0]!;
  for (let i = 0; i + 1 < n; i++) m = Math.min(m, ph[i + 1]! - ph[i]!);
  return m * TAU;
}

/** Largest number of components whose golden spread keeps every gap ≥ minRad (9.4.4 degradation rule). */
export function spreadCapacity(minRad: number, limit = 64): number {
  let n = 1;
  while (n < limit && minSpreadGap(n + 1) >= minRad) n++;
  return n;
}

/** Closed-form two-oscillator Kuramoto lock (9.4.5): tan(Δ/2) = tan(Δ₀/2)·e^(−2Kt). Δ₀ ∈ (−π, π). */
export function lockDelta(delta0: number, k: number, t: number): number {
  return 2 * Math.atan(Math.tan(delta0 / 2) * Math.exp(-2 * k * t));
}

/** Time until |Δ| < eps for the closed-form lock. */
export function lockTime(delta0: number, k: number, eps: number): number {
  const a = Math.abs(Math.tan(delta0 / 2)), b = Math.tan(eps / 2);
  return a <= b ? 0 : Math.log(a / b) / (2 * k);
}

/** Wrap an angle to (−π, π]. */
export function wrapPi(a: number): number {
  const w = ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
  return w === -Math.PI ? Math.PI : w;
}

/** Critically damped unit step (9.5.3): fraction of the way travelled at t. Never overshoots. */
export function criticalStep(omega: number, t: number): number {
  return 1 - (1 + omega * t) * Math.exp(-omega * t);
}

/** u = ω·t at which the critically damped residual (1 + u)e^(−u) equals eps (bisection, monotone). */
export function criticalSettleU(eps: number): number {
  let lo = 0, hi = 50;
  for (let i = 0; i < 100; i++) {
    const m = (lo + hi) / 2;
    if ((1 + m) * Math.exp(-m) > eps) lo = m; else hi = m;
  }
  return (lo + hi) / 2;
}

/** Constant-curvature radius map ρ_κ(s) (9.7.3): stereographic (κ > 0), Euclidean (κ = 0), Poincaré (κ < 0). */
export function rho(kappa: number, s: number): number {
  if (kappa > 0) return (2 / Math.sqrt(kappa)) * Math.tan((Math.sqrt(kappa) * s) / 2);
  if (kappa < 0) return (2 / Math.sqrt(-kappa)) * Math.tanh((Math.sqrt(-kappa) * s) / 2);
  return s;
}

/** Bending homotopy strip → ring (9.7.2) with curvature c ≥ 0. */
export function bend(u: number, v: number, c: number): { x: number; y: number } {
  if (c < 1e-12) return { x: u, y: -v };
  const r = 1 / c + v;
  return { x: r * Math.sin(c * u), y: 1 / c - r * Math.cos(c * u) };
}

export interface Pt { x: number; y: number }

/** Implicit membrane function (9.6.2): Σ_members G_σ − λ Σ_others G_σ. */
export function membraneField(p: Pt, members: readonly Pt[], others: readonly Pt[], sigma: number, lambda: number): number {
  const g = (q: Pt) => Math.exp(-((p.x - q.x) ** 2 + (p.y - q.y) ** 2) / (2 * sigma * sigma));
  let f = 0;
  for (const q of members) f += g(q);
  for (const q of others) f -= lambda * g(q);
  return f;
}

export interface MembraneProof { theta0: number; aMax: number; mH: number; oH: number; lipschitz: number; rMax: number; valid: boolean }

/** Membrane invariant (9.6.3) and area condition (21.4.5 b) for centres and sign areas of half-diagonal r. */
export function membraneProof(members: readonly Pt[], others: readonly Pt[], sigma: number, lambda: number, a: number): MembraneProof {
  const mH = Math.min(...members.map((p) => membraneField(p, members, others, sigma, lambda)));
  const oH = others.length ? Math.max(...others.map((p) => membraneField(p, members, others, sigma, lambda))) : -Infinity;
  const theta0 = Number.isFinite(oH) ? (mH + oH) / 2 : mH / 2;
  const aMax = theta0 > 0 ? Math.min((mH - theta0) / theta0, Number.isFinite(oH) ? (theta0 - oH) / theta0 : Infinity) : 0;
  const lipschitz = (members.length + lambda * others.length) / (sigma * Math.sqrt(Math.E));
  const up = mH - theta0 * (1 + Math.abs(a)), down = Number.isFinite(oH) ? theta0 * (1 - Math.abs(a)) - oH : Infinity;
  const rMax = Math.max(0, Math.min(up, down) / lipschitz);
  return { theta0, aMax, mH, oH, lipschitz, rMax, valid: theta0 > 0 && mH > oH && Math.abs(a) <= aMax };
}
