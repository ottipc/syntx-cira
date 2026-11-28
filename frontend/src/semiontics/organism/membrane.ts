// LF-08 Membranfeld (Living NSFE v1.2.0, 9.6, 21.4.5 b, LNP-37; ADR-0009). Pure: a group draws a membrane only if the
// invariant and the area condition prove that membership in the picture equals the declared membership at every phase
// of its breath; otherwise the caller draws a frame (9.6.3 rule 3). Open members (K ≤ V1) cut a gap into the contour.
import { MEMBRANE } from "../generated/tokens";
import { membraneField, membraneProof, type Pt } from "./math";

export interface MemberBox { id: string; at: Pt; r: number; open: boolean }
export interface MembranePlan {
  draw: boolean; theta0: number; aMax: number; rMax: number;
  /** contour as polar samples around the centroid (radius per angle), only if draw */
  centroid: Pt; radii: readonly number[]; gaps: readonly (readonly [number, number])[];
}

const SAMPLES = 72;

/** Plan for group H with breath amplitude a (|a| ≤ a_max) and sign areas of half-diagonal r (incl. halo gap and margin). */
export function membranePlan(members: readonly MemberBox[], others: readonly MemberBox[], a: number,
  sigma: number = MEMBRANE.sigma, lambda: number = MEMBRANE.lambda): MembranePlan {
  const M = members.map((m) => m.at), O = others.map((o) => o.at);
  const c = { x: M.reduce((s, p) => s + p.x, 0) / Math.max(1, M.length), y: M.reduce((s, p) => s + p.y, 0) / Math.max(1, M.length) };
  const none: MembranePlan = { draw: false, theta0: 0, aMax: 0, rMax: 0, centroid: c, radii: [], gaps: [] };
  if (!members.length) return none;
  const pr = membraneProof(M, O, sigma, lambda, a);
  const r = Math.max(0, ...members.map((m) => m.r), ...others.map((o) => o.r));
  if (!pr.valid || r > pr.rMax) return { ...none, theta0: pr.theta0, aMax: pr.aMax, rMax: pr.rMax };
  // radial contour of f = θ₀: from the centroid outward, bisection on each ray between inside and outside
  const f = (p: Pt) => membraneField(p, M, O, sigma, lambda) - pr.theta0;
  const reach = Math.max(...M.map((p) => Math.hypot(p.x - c.x, p.y - c.y))) + 4 * sigma;
  const radii = Array.from({ length: SAMPLES }, (_, k) => {
    const ang = (2 * Math.PI * k) / SAMPLES, ux = Math.cos(ang), uy = Math.sin(ang);
    let lo = 0, hi = reach;
    if (f({ x: c.x + ux * hi, y: c.y + uy * hi }) > 0) return hi;
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (f({ x: c.x + ux * m, y: c.y + uy * m }) > 0) lo = m; else hi = m; }
    return lo;
  });
  const alpha = (MEMBRANE.gap_deg * Math.PI) / 180;
  const gaps = members.filter((m) => m.open).map((m) => { const phi = Math.atan2(m.at.y - c.y, m.at.x - c.x); return [phi - alpha, phi + alpha] as const; });
  return { draw: true, theta0: pr.theta0, aMax: pr.aMax, rMax: pr.rMax, centroid: c, radii, gaps };
}

/** Is the point inside the contour (polar test)? Used by the area check L23. */
export function insideContour(p: MembranePlan, q: Pt): boolean {
  if (!p.draw) return false;
  const ang = Math.atan2(q.y - p.centroid.y, q.x - p.centroid.x), k = Math.round(((ang + 2 * Math.PI) % (2 * Math.PI)) / (2 * Math.PI) * p.radii.length) % p.radii.length;
  return Math.hypot(q.x - p.centroid.x, q.y - p.centroid.y) < p.radii[k]!;
}

/** Membrane in pixel space: the field is evaluated in units of `unit` px (σ, λ are unit-free); returns the plan and the
 *  contour as an SVG path with its gaps left open. */
export function membranePx(members: readonly MemberBox[], others: readonly MemberBox[], unit: number, a = 0.3): { plan: MembranePlan; d: string } {
  const s = (m: MemberBox): MemberBox => ({ ...m, at: { x: m.at.x / unit, y: m.at.y / unit }, r: m.r / unit });
  const plan = membranePlan(members.map(s), others.map(s), a);
  if (!plan.draw) return { plan, d: "" };
  const inGap = (ang: number) => plan.gaps.some(([lo, hi]) => { const w = (x: number) => ((x % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    const t = w(ang - lo); return t <= w(hi - lo); });
  let d = "", pen = false;
  plan.radii.forEach((r, k) => {
    const ang = (2 * Math.PI * k) / plan.radii.length, x = (plan.centroid.x + r * Math.cos(ang)) * unit, y = (plan.centroid.y + r * Math.sin(ang)) * unit;
    if (inGap(ang)) { pen = false; return; }
    d += `${pen ? "L" : "M"} ${x} ${y} `; pen = true;
  });
  return { plan, d: plan.gaps.length ? d.trim() : `${d.trim()} Z` };
}
