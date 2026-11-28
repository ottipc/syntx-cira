// LF-08 Membranfeld (Living NSFE v1.2.0, 9.6, 21.4.5 b, LNP-37; ADR-0009). Pure: a group draws a membrane only if the
// invariant and the area condition prove that membership in the picture equals the declared membership at every phase
// of its breath; otherwise the caller draws a frame (9.6.3 rule 3). Open members (K ≤ V1) cut a gap into the contour.
import { MEMBRANE } from "../generated/tokens";
import { certifyAreas, membraneField, membraneProof, type Pt } from "./math";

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
  // Addendum v1.2.1 D1: the area condition is proven by certified adaptive sampling (half side = r/√2 of each sign area)
  const areas = [...members.map((m) => ({ c: m.at, h: m.r / Math.SQRT2, inside: true })), ...others.map((o) => ({ c: o.at, h: o.r / Math.SQRT2, inside: false }))];
  if (!pr.valid || !certifyAreas(M, O, sigma, lambda, pr.theta0, a, areas)) return { ...none, theta0: pr.theta0, aMax: pr.aMax, rMax: pr.rMax };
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

/** Membrane in pixel space: the field is evaluated in units of `unit` px (addendum D2: unit = cell pitch; σ, λ unit-free);
 *  returns the plan and the smooth contour as an SVG path with its gaps left open. */
export function membranePx(members: readonly MemberBox[], others: readonly MemberBox[], unit: number, a = 0.3): { plan: MembranePlan; d: string; body: string } {
  const s = (m: MemberBox): MemberBox => ({ ...m, at: { x: m.at.x / unit, y: m.at.y / unit }, r: m.r / unit });
  const plan = membranePlan(members.map(s), others.map(s), a);
  if (!plan.draw) return { plan, d: "", body: "" };
  const inGap = (ang: number) => plan.gaps.some(([lo, hi]) => { const w = (x: number) => ((x % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    const t = w(ang - lo); return t <= w(hi - lo); });
  const n = plan.radii.length, P = plan.radii.map((r, k) => { const ang = (2 * Math.PI * k) / n;
    return { x: (plan.centroid.x + r * Math.cos(ang)) * unit, y: (plan.centroid.y + r * Math.sin(ang)) * unit, gap: inGap(ang) }; });
  const seg = (i: number) => { const p0 = P[(i - 1 + n) % n]!, p1 = P[i]!, p2 = P[(i + 1) % n]!, p3 = P[(i + 2) % n]!;
    return `C ${(p1.x + (p2.x - p0.x) / 6).toFixed(1)} ${(p1.y + (p2.y - p0.y) / 6).toFixed(1)} ${(p2.x - (p3.x - p1.x) / 6).toFixed(1)} ${(p2.y - (p3.y - p1.y) / 6).toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)} `; };
  // body: the closed contour (tissue, filled); d: the skin, open where open signs sit (9.6.3)
  let body = `M ${P[0]!.x.toFixed(1)} ${P[0]!.y.toFixed(1)} `; for (let i = 0; i < n; i++) body += seg(i); body += "Z";
  if (!P.some((p) => p.gap)) return { plan, d: body, body };
  let d = "";
  const start = P.findIndex((p) => p.gap);
  let pen = false;
  for (let k = 1; k <= n; k++) {
    const i = (start + k) % n, j = (i + 1) % n;
    if (P[i]!.gap || P[j]!.gap) { pen = false; continue; }
    if (!pen) { d += `M ${P[i]!.x.toFixed(1)} ${P[i]!.y.toFixed(1)} `; pen = true; }
    d += seg(i);
  }
  return { plan, d: d.trim(), body };
}

/** Luminous skins (addendum v1.3.1): the certified closed contour grown radially by each offset in px — the skins lie
 *  on the organ, they never float away from it. */
export function membraneSkins(members: readonly MemberBox[], others: readonly MemberBox[], unit: number, grows: readonly number[], a = 0.3): string[] {
  const sc = (m: MemberBox): MemberBox => ({ ...m, at: { x: m.at.x / unit, y: m.at.y / unit }, r: m.r / unit });
  const plan = membranePlan(members.map(sc), others.map(sc), a);
  if (!plan.draw) return [];
  const n = plan.radii.length;
  return grows.map((g) => {
    const P = plan.radii.map((r, k) => { const ang = (2 * Math.PI * k) / n, rr = r + g / unit; return { x: (plan.centroid.x + rr * Math.cos(ang)) * unit, y: (plan.centroid.y + rr * Math.sin(ang)) * unit }; });
    const seg = (i: number) => { const p0 = P[(i - 1 + n) % n]!, p1 = P[i]!, p2 = P[(i + 1) % n]!, p3 = P[(i + 2) % n]!;
      return `C ${(p1.x + (p2.x - p0.x) / 6).toFixed(1)} ${(p1.y + (p2.y - p0.y) / 6).toFixed(1)} ${(p2.x - (p3.x - p1.x) / 6).toFixed(1)} ${(p2.y - (p3.y - p1.y) / 6).toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)} `; };
    let d = `M ${P[0]!.x.toFixed(1)} ${P[0]!.y.toFixed(1)} `; for (let i = 0; i < n; i++) d += seg(i); return `${d}Z`;
  });
}
