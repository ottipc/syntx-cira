// LF-09 Geometrieschalen & Homotopie (Living NSFE v1.2.0, 9.7; ADR-0009). Pure embeddings and staged homotopies. Only the
// position changes; id, class, origin, value and ratio stay constant (∀λ), and no two carriers come closer than d_min.
import { HOMOTOPY, POTENTIAL } from "../generated/tokens";
import { bend, rho, TAU } from "./math";
import type { P2, Rect } from "./potential";

/** ORBIT (9.7.2): carriers on a strip in order bend into a ring of the same length; order along u is preserved. */
export function orbitEmbed(ids: readonly string[], spacing: number, centre: P2, lambda = 1): Map<string, P2> {
  const n = ids.length, L = n * spacing, c = lambda * (TAU / Math.max(L, 1e-9));
  return new Map(ids.map((id, i) => {
    const b = bend(i * spacing - L / 2 + spacing / 2, 0, c);
    // the ring centre moves from the strip line (λ = 0) to `centre` (λ = 1), continuously in λ
    return [id, { x: centre.x + b.x, y: centre.y + b.y - (lambda * L) / TAU }] as const;
  }));
}

/** HYPER (9.7.3/9.7.4): structural distance s to the focus → Poincaré radius ρ_κ(s), κ < 0, inside the unit disc. */
export const hyperRadius = (s: number, kappa = -4): number => rho(kappa, s);

/** Möbius transformation T_a(z) = (z − a)/(1 − ā z): moves a to the centre, an isometry of the disc. */
export function mobius(z: P2, a: P2): P2 {
  const nx = z.x - a.x, ny = z.y - a.y, dx = 1 - (a.x * z.x + a.y * z.y), dy = -(a.x * z.y - a.y * z.x), d = dx * dx + dy * dy;
  return { x: (nx * dx + ny * dy) / d, y: (ny * dx - nx * dy) / d };
}

/** Hyperbolic distance in the disc (for the isometry check). */
export function hypDist(p: P2, q: P2): number {
  const n2 = (p.x - q.x) ** 2 + (p.y - q.y) ** 2, a = 1 - (p.x ** 2 + p.y ** 2), b = 1 - (q.x ** 2 + q.y ** 2);
  return Math.acosh(1 + (2 * n2) / (a * b));
}

/** CELL (9.7.5): power diagram cells of the sites inside the box (half-plane clipping), weights from the structural level. */
export function powerCells(sites: readonly { id: string; at: P2; w: number }[], box: Rect): Map<string, P2[]> {
  const clip = (poly: P2[], a: number, b: number, c: number): P2[] => { // keep a·x + b·y ≤ c
    const out: P2[] = [];
    for (let i = 0; i < poly.length; i++) {
      const p = poly[i]!, q = poly[(i + 1) % poly.length]!, fp = a * p.x + b * p.y - c, fq = a * q.x + b * q.y - c;
      if (fp <= 0) out.push(p);
      if ((fp < 0 && fq > 0) || (fp > 0 && fq < 0)) { const t = fp / (fp - fq); out.push({ x: p.x + t * (q.x - p.x), y: p.y + t * (q.y - p.y) }); }
    }
    return out;
  };
  return new Map(sites.map((s) => {
    let poly: P2[] = [{ x: box.x, y: box.y }, { x: box.x + box.w, y: box.y }, { x: box.x + box.w, y: box.y + box.h }, { x: box.x, y: box.y + box.h }];
    for (const o of sites) if (o !== s) {
      // |x − s|² − w_s ≤ |x − o|² − w_o  ⇔  2(o − s)·x ≤ |o|² − |s|² − w_o + w_s
      poly = clip(poly, 2 * (o.at.x - s.at.x), 2 * (o.at.y - s.at.y), o.at.x ** 2 + o.at.y ** 2 - s.at.x ** 2 - s.at.y ** 2 - o.w + s.w);
    }
    return [s.id, poly] as const;
  }));
}

export interface HomotopyFrame { lambda: number; stage: 1 | 2 | 3; at: Map<string, P2>; moving: readonly string[] }

/** Staged homotopy (9.7.1): stage 1 [0, .25] decouple (no motion), stage 2 [.25, .75] path in waves of ≤ k_mov carriers
 *  (sorted by id), stage 3 [.75, 1] settle. Linear paths with slow-in/slow-out per wave. */
export function homotopy(from: ReadonlyMap<string, P2>, to: ReadonlyMap<string, P2>, lambda: number): HomotopyFrame {
  const ids = [...from.keys()].filter((id) => to.has(id)).sort();
  const waves = Math.max(1, Math.ceil(ids.length / HOMOTOPY.k_mov));
  const stage: 1 | 2 | 3 = lambda < 0.25 ? 1 : lambda < 0.75 ? 2 : 3;
  const ease = (u: number) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
  const at = new Map<string, P2>(), moving: string[] = [];
  ids.forEach((id, i) => {
    const w = Math.floor(i / HOMOTOPY.k_mov), a = 0.25 + (0.5 * w) / waves, b = 0.25 + (0.5 * (w + 1)) / waves;
    const u = ease((lambda - a) / (b - a)), p = from.get(id)!, q = to.get(id)!;
    if (lambda > a && lambda < b) moving.push(id);
    at.set(id, { x: p.x + (q.x - p.x) * u, y: p.y + (q.y - p.y) * u });
  });
  return { lambda, stage, at, moving };
}

/** Smallest pairwise distance of a frame (∀λ ≥ d_min, 9.7.1). */
export function minDistance(at: ReadonlyMap<string, P2>): number {
  const ps = [...at.values()]; let m = Infinity;
  for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) m = Math.min(m, Math.hypot(ps[i]!.x - ps[j]!.x, ps[i]!.y - ps[j]!.y));
  return m;
}
export const D_MIN = POTENTIAL.d_min;
