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

/** Membrane invariant (9.6.3) and area condition (21.4.5 b) for centres and sign areas of half-diagonal r. Addendum v1.2.1 D1:
 *  the background (f → 0) is a non-member too — if the midpoint threshold fails, θ₀ is the middle of the admissible
 *  interval [max(o_H, 0)/(1 − |a|), m_H/(1 + |a|)]; an empty interval means no membrane. */
export function membraneProof(members: readonly Pt[], others: readonly Pt[], sigma: number, lambda: number, a: number): MembraneProof {
  const mH = Math.min(...members.map((p) => membraneField(p, members, others, sigma, lambda)));
  const oH = others.length ? Math.max(...others.map((p) => membraneField(p, members, others, sigma, lambda))) : -Infinity;
  const A = Math.abs(a), bg = Math.max(Number.isFinite(oH) ? oH : 0, 0);
  const admissible = (t: number) => t > 0 && mH > t * (1 + A) && bg < t * (1 - A);
  let theta0 = Number.isFinite(oH) ? (mH + oH) / 2 : mH / 2, ref = oH;
  if (!admissible(theta0) && A < 1 && bg / (1 - A) < mH / (1 + A)) { theta0 = (bg / (1 - A) + mH / (1 + A)) / 2; ref = bg; }
  const aMax = theta0 > 0 ? Math.min((mH - theta0) / theta0, Number.isFinite(ref) ? (theta0 - ref) / theta0 : Infinity) : 0;
  const lipschitz = (members.length + lambda * others.length) / (sigma * Math.sqrt(Math.E));
  const up = mH - theta0 * (1 + A), down = Number.isFinite(ref) ? theta0 * (1 - A) - ref : Infinity;
  const rMax = Math.max(0, Math.min(up, down) / lipschitz);
  return { theta0, aMax, mH, oH, lipschitz, rMax, valid: admissible(theta0) && mH > oH && A <= aMax };
}

/** Local Lipschitz bound of the membrane field on an axis-parallel box: Σ max |∇G| over the box (|∇G| ≤ d/σ²·e^(−d²/2σ²),
 *  maximal at d = σ), so a value at the box centre certifies the whole box up to bound × half-diagonal. */
function localBound(box: { x0: number; y0: number; x1: number; y1: number }, members: readonly Pt[], others: readonly Pt[], sigma: number, lambda: number): number {
  const g = (c: Pt) => {
    const dx = Math.max(box.x0 - c.x, 0, c.x - box.x1), dy = Math.max(box.y0 - c.y, 0, c.y - box.y1), d = Math.max(Math.hypot(dx, dy), sigma);
    return (d / (sigma * sigma)) * Math.exp(-(d * d) / (2 * sigma * sigma));
  };
  let L = 0;
  for (const c of members) L += g(c);
  for (const c of others) L += lambda * g(c);
  return L;
}

/** Addendum v1.2.1 D1: certified adaptive sampling of every sign area (square of half side h around its centre). Starts at
 *  5×5 cells, refines only uncertified cells, finest 41 per side. True ⇒ f > θ₀(1+|a|) on every member area and
 *  f < θ₀(1−|a|) on every non-member area — a proof, not a sample. */
export function certifyAreas(members: readonly Pt[], others: readonly Pt[], sigma: number, lambda: number, theta0: number, a: number,
  areas: readonly { c: Pt; h: number; inside: boolean }[]): boolean {
  const A = Math.abs(a), hi = theta0 * (1 + A), lo = theta0 * (1 - A);
  const ok = (x0: number, y0: number, x1: number, y1: number, inside: boolean, min: number): boolean => {
    const c = { x: (x0 + x1) / 2, y: (y0 + y1) / 2 }, v = membraneField(c, members, others, sigma, lambda);
    const rem = localBound({ x0, y0, x1, y1 }, members, others, sigma, lambda) * Math.hypot(x1 - x0, y1 - y0) / 2;
    if (inside ? v - rem > hi : v + rem < lo) return true;
    if (inside ? v <= hi : v >= lo) return false;
    if (x1 - x0 <= min) return false;
    const mx = c.x, my = c.y;
    return ok(x0, y0, mx, my, inside, min) && ok(mx, y0, x1, my, inside, min) && ok(x0, my, mx, y1, inside, min) && ok(mx, my, x1, y1, inside, min);
  };
  return areas.every(({ c, h, inside }) => {
    const s = (2 * h) / 5, min = (2 * h) / 41;
    for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++)
      if (!ok(c.x - h + i * s, c.y - h + j * s, c.x - h + (i + 1) * s, c.y - h + (j + 1) * s, inside, min)) return false;
    return true;
  });
}
