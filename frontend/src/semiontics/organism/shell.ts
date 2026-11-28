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

export type TopoShell = "ALIGN" | "ORBIT" | "CELL" | "HYPER";
export const TOPO_SHELLS: readonly TopoShell[] = ["ALIGN", "ORBIT", "CELL", "HYPER"];
export interface TopoBox { id: string; x: number; y: number; w: number; h: number; layer: number }
export interface ShellLayout { shell: TopoShell; width: number; height: number; at: Map<string, P2>; cells: Map<string, P2[]>; feasible: boolean;
  /** top-left corner per node box and straight edge paths, so the view does no geometry of its own (INV-STR-08) */
  tl: Map<string, P2>; edgeD: Map<string, string> }

const centreOf = (b: TopoBox): P2 => ({ x: b.x + b.w / 2, y: b.y + b.h / 2 });
const sortIds = (xs: readonly TopoBox[]) => [...xs].sort((a, b) => a.layer - b.layer || a.x - b.x || (a.id < b.id ? -1 : 1));

/** Edge gap of two boxes centred at p and q. */
function boxGapAt(p: P2, q: P2, a: TopoBox, b: TopoBox): number {
  const dx = Math.max(0, Math.abs(p.x - q.x) - (a.w + b.w) / 2), dy = Math.max(0, Math.abs(p.y - q.y) - (a.h + b.h) / 2);
  return Math.hypot(dx, dy);
}
export function minBoxGap(boxes: readonly TopoBox[], at: ReadonlyMap<string, P2>): number {
  let m = Infinity;
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) m = Math.min(m, boxGapAt(at.get(boxes[i]!.id)!, at.get(boxes[j]!.id)!, boxes[i]!, boxes[j]!));
  return m;
}

/** Node centres for a topology shell (LF-09; view 02). Text is never scaled (L21), so separation comes from position: the
 *  canvas grows as needed and every pair keeps an edge gap ≥ d_min. Structural inputs only: ids, layers, declared edges. */
export function shellLayout(boxes: readonly TopoBox[], edgeList: readonly { id: string; source: string; target: string }[], shell: TopoShell,
  focus: string | null, size: { width: number; height: number }, gap: number = POTENTIAL.d_min): ShellLayout {
  const edges = edgeList.map((e) => [e.source, e.target] as const);
  const align = new Map(boxes.map((b) => [b.id, centreOf(b)] as const));
  const W = Math.max(...boxes.map((b) => b.w), 1), Hh = Math.max(...boxes.map((b) => b.h), 1), n = boxes.length;
  // ALIGN and CELL keep today's positions; feasibility is a property of moved positions only
  const moved = shell === "ORBIT" || shell === "HYPER";
  const pad = gap, out = (at: Map<string, P2>, width: number, height: number, cells = new Map<string, P2[]>()): ShellLayout => ({
    shell, width, height, at, cells, feasible: !moved || n < 2 || minBoxGap(boxes, at) >= gap - 1e-9,
    tl: new Map(boxes.map((b) => [b.id, { x: at.get(b.id)!.x - b.w / 2, y: at.get(b.id)!.y - b.h / 2 }] as const)),
    edgeD: new Map(edgeList.filter((e) => at.has(e.source) && at.has(e.target)).map((e) =>
      [e.id, `M ${at.get(e.source)!.x} ${at.get(e.source)!.y} L ${at.get(e.target)!.x} ${at.get(e.target)!.y}`] as const)),
  });
  if (shell === "ALIGN" || n === 0) return out(align, size.width, size.height);
  if (shell === "CELL") {
    const cells = powerCells(boxes.map((b) => ({ id: b.id, at: align.get(b.id)!, w: 0 })), { x: 0, y: 0, w: size.width, h: size.height });
    return out(align, size.width, size.height, cells);
  }
  if (shell === "ORBIT") {
    // neighbours on the ring keep the box gap: chord 2R·sin(π/n) ≥ diagonal + gap
    const diag = Math.hypot(W, Hh), R = n < 2 ? 0 : (diag + gap) / (2 * Math.sin(Math.PI / n));
    const width = Math.max(size.width, 2 * R + W + 2 * pad), height = Math.max(size.height, 2 * R + Hh + 2 * pad);
    const ring = orbitEmbed(sortIds(boxes).map((b) => b.id), (2 * Math.PI * R) / Math.max(n, 1), { x: width / 2, y: height / 2 }, 1);
    return out(ring, width, height);
  }
  // HYPER: focus (or the first node) at the centre; structural distance s → ring radius via ρ_κ, κ < 0
  const root = focus !== null && align.has(focus) ? focus : sortIds(boxes)[0]!.id;
  const hop = new Map<string, number>([[root, 0]]), adj = new Map<string, string[]>();
  for (const [a, b] of edges) { adj.set(a, [...(adj.get(a) ?? []), b]); adj.set(b, [...(adj.get(b) ?? []), a]); }
  for (const v of adj.values()) v.sort();
  const q = [root];
  for (let i = 0; i < q.length; i++) for (const m of adj.get(q[i]!) ?? []) if (!hop.has(m)) { hop.set(m, hop.get(q[i]!)! + 1); q.push(m); }
  const far = Math.max(0, ...hop.values()) + 1;
  for (const b of sortIds(boxes)) if (!hop.has(b.id)) hop.set(b.id, far);
  const rings = new Map<number, string[]>();
  for (const b of sortIds(boxes)) rings.set(hop.get(b.id)!, [...(rings.get(hop.get(b.id)!) ?? []), b.id]);
  const levels = [...rings.keys()].sort((a, b) => a - b), diag = Math.hypot(W, Hh);
  // disc radius so that consecutive rings and neighbours on a ring keep the gap
  let D = 0;
  levels.forEach((s, k) => {
    const r = hyperRadius(s * 0.6), m = rings.get(s)!.length;
    if (k > 0) D = Math.max(D, (diag + gap) / Math.max(1e-9, r - hyperRadius(levels[k - 1]! * 0.6)));
    if (m > 1 && r > 0) D = Math.max(D, (diag + gap) / (2 * r * Math.sin(Math.PI / m)));
  });
  const Rmax = D * hyperRadius(levels.at(-1)! * 0.6), width = Math.max(size.width, 2 * Rmax + W + 2 * pad), height = Math.max(size.height, 2 * Rmax + Hh + 2 * pad);
  const at = new Map<string, P2>();
  for (const s of levels) {
    const ids = rings.get(s)!, r = D * hyperRadius(s * 0.6);
    ids.forEach((id, i) => { const a = (2 * Math.PI * i) / ids.length - Math.PI / 2; at.set(id, { x: width / 2 + r * Math.cos(a), y: height / 2 + r * Math.sin(a) }); });
  }
  return out(at, width, height);
}

/** MOT27 keyframes: per carrier, the absolute top-left translation along the staged homotopy (9.7.1), sampled at `steps` + 1
 *  points of λ. A CSS transform on an SVG group replaces its `transform` attribute, so the keyframes carry the whole
 *  position; the last keyframe equals the target position. */
export function homotopyKeyframes(from: ReadonlyMap<string, P2>, to: ReadonlyMap<string, P2>, boxes: readonly { id: string; w: number; h: number }[],
  steps = 24): Map<string, { offset: number; transform: string }[]> {
  const frames = Array.from({ length: steps + 1 }, (_, k) => homotopy(from, to, k / steps));
  const half = new Map(boxes.map((b) => [b.id, b] as const));
  return new Map([...to.keys()].filter((id) => from.has(id) && half.has(id)).map((id) => [id, frames.map((f, k) => {
    const p = f.at.get(id)!, b = half.get(id)!;
    return { offset: k / steps, transform: `translate(${p.x - b.w / 2}px, ${p.y - b.h / 2}px)` };
  })] as const));
}

/** True if the homotopy actually moves something (no animation for an unchanged layout). */
export const moves = (from: ReadonlyMap<string, P2>, to: ReadonlyMap<string, P2>): boolean =>
  [...to].some(([id, q]) => { const p = from.get(id); return p !== undefined && (p.x !== q.x || p.y !== q.y); });

/** View 00 (LF-18): sites of n cells on a row-major grid inside a lobe rectangle, in the order given. */
export function gridSites(ids: readonly string[], r: Rect): Map<string, P2> {
  const n = Math.max(1, ids.length), cols = Math.max(1, Math.ceil(Math.sqrt((n * r.w) / r.h))), rows = Math.ceil(n / cols);
  return new Map(ids.map((id, i) => [id, { x: r.x + ((i % cols) + 0.5) * (r.w / cols), y: r.y + (Math.floor(i / cols) + 0.5) * (r.h / rows) }] as const));
}
/** Closed SVG path through polygon points. */
export const polyD = (p: readonly P2[]): string => (p.length ? `M ${p.map((q) => `${q.x} ${q.y}`).join(" L ")} Z` : "");
/** Polygon centroid (vertex mean; enough to place a glyph inside a convex cell). */
export const polyCentre = (p: readonly P2[]): P2 => ({ x: p.reduce((s, q) => s + q.x, 0) / Math.max(1, p.length), y: p.reduce((s, q) => s + q.y, 0) / Math.max(1, p.length) });
/** Ids evenly on a ring of radius r around c, starting at the top, clockwise in the given order (View 00 inner ring). */
export const orbitRing = (ids: readonly string[], c: P2, r: number): Map<string, P2> =>
  new Map(ids.map((id, i) => { const a = (2 * Math.PI * i) / Math.max(1, ids.length) - Math.PI / 2; return [id, { x: c.x + r * Math.cos(a), y: c.y + r * Math.sin(a) }] as const; }));
/** Half-diagonal of a sign area: largest distance from its site to a polygon vertex (area condition, LNP-37). */
export const polyRadius = (p: readonly P2[], c: P2): number => Math.max(0, ...p.map((q) => Math.hypot(q.x - c.x, q.y - c.y)));
