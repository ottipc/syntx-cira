// LF-07 Potentialfeld and LF-13 Stillsaum (Living NSFE v1.2.0, 9.5, 21.3.2; ADR-0009). Pure and deterministic: fixed
// iteration count and cooling, summation in StableId order, only + − × ÷ √ in the layout (bit-identical across engines);
// the barrier and the silence margin are projections after every step — an invariant of every iterate, not only the
// result. No domain value enters: ids, spaces, declared edges, start positions, regions.
import { HOMOTOPY, POTENTIAL, SILENCE } from "../generated/tokens";
import { criticalSettleU, criticalStep } from "./math";

export type Space = "A" | "O" | "R";
export type ShellKind = "ALIGN" | "CASCADE" | "ORBIT" | "CELL" | "SPHERE" | "HYPER" | "CALYX" | "SPIRAL";
export interface P2 { x: number; y: number }
export interface Rect { x: number; y: number; w: number; h: number }

/** Shells whose geometry carries order or scale: no potential acts there (L15). */
export const RIGID_SHELLS: ReadonlySet<ShellKind> = new Set<ShellKind>(["ALIGN", "CASCADE", "SPIRAL"]);

export interface PotentialInput {
  nodes: readonly { id: string; space: Space; at: P2 }[];
  edges: readonly (readonly [string, string])[];
  /** admissible region per space class (the barrier is the boundary between regions) */
  regions: Readonly<Record<Space, Rect>>;
  /** silence islands: no living carrier closer than the margin s_q (LNP-38) */
  silences?: readonly Rect[];
  anchor?: P2;
  iterations?: number;
}

const clampTo = (v: number, lo: number, hi: number) => (v < lo ? lo : v > hi ? hi : v);

/** Projection into the admissible set: region of the space, then outside every silence island grown by s_q. */
export function project(p: P2, region: Rect, silences: readonly Rect[], margin: number = SILENCE.margin): P2 {
  let x = clampTo(p.x, region.x, region.x + region.w), y = clampTo(p.y, region.y, region.y + region.h);
  for (const s of silences) {
    const l = s.x - margin, r = s.x + s.w + margin, t = s.y - margin, b = s.y + s.h + margin;
    if (x > l && x < r && y > t && y < b) {
      // leave by the nearest side that stays inside the region
      const exits = [[x - l, l, y], [r - x, r, y], [y - t, x, t], [b - y, x, b]] as const;
      const ok = exits.filter(([, ex, ey]) => ex >= region.x && ex <= region.x + region.w && ey >= region.y && ey <= region.y + region.h);
      const [, ex, ey] = [...(ok.length ? ok : exits)].sort((p, q) => p[0] - q[0])[0]!;
      x = ex; y = ey;
    }
  }
  return { x, y };
}

export const admissible = (p: P2, region: Rect, silences: readonly Rect[], margin: number = SILENCE.margin): boolean =>
  p.x >= region.x && p.x <= region.x + region.w && p.y >= region.y && p.y <= region.y + region.h
  && silences.every((s) => !(p.x > s.x - margin && p.x < s.x + s.w + margin && p.y > s.y - margin && p.y < s.y + s.h + margin));

export interface Equilibrium { at: ReadonlyMap<string, P2>; trace: (k: number) => ReadonlyMap<string, P2> }

/** Fruchterman–Reingold style equilibrium (9.5.1) with hard projection (9.5.2). Returns the final layout and every iterate. */
export function equilibrium(inp: PotentialInput): Equilibrium {
  const nodes = [...inp.nodes].sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  const N = nodes.length, it = inp.iterations ?? POTENTIAL.iterations, sil = inp.silences ?? [];
  const idx = new Map(nodes.map((n, i) => [n.id, i] as const));
  const edges = inp.edges.map(([a, b]) => [idx.get(a), idx.get(b)] as const).filter((e): e is readonly [number, number] => e[0] !== undefined && e[1] !== undefined && e[0] !== e[1]);
  const all = Object.values(inp.regions), W = Math.max(...all.map((r) => r.x + r.w)) - Math.min(...all.map((r) => r.x));
  const H = Math.max(...all.map((r) => r.y + r.h)) - Math.min(...all.map((r) => r.y));
  const k0 = Math.sqrt((W * H) / Math.max(1, N)), T0 = 0.1 * W;
  const anchor = inp.anchor ?? { x: Math.min(...all.map((r) => r.x)) + W / 2, y: Math.min(...all.map((r) => r.y)) + H / 2 };
  let x = nodes.map((n) => project(n.at, inp.regions[n.space], sil));
  const iterates: P2[][] = [x];
  for (let k = 0; k < it; k++) {
    const T = T0 * (1 - k / it), f = x.map(() => ({ x: 0, y: 0 }));
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      if (i === j) continue;
      const dx = x[i]!.x - x[j]!.x, dy = x[i]!.y - x[j]!.y, d = Math.sqrt(dx * dx + dy * dy) || 1e-9;
      const rep = (k0 * k0) / d; f[i]!.x += (dx / d) * rep; f[i]!.y += (dy / d) * rep;
    }
    for (const [a, b] of edges) {
      const dx = x[a]!.x - x[b]!.x, dy = x[a]!.y - x[b]!.y, d = Math.sqrt(dx * dx + dy * dy) || 1e-9, att = (d * d) / k0;
      f[a]!.x -= (dx / d) * att; f[a]!.y -= (dy / d) * att; f[b]!.x += (dx / d) * att; f[b]!.y += (dy / d) * att;
    }
    x = x.map((p, i) => {
      const g = { x: f[i]!.x + 0.01 * (anchor.x - p.x) * k0 / W, y: f[i]!.y + 0.01 * (anchor.y - p.y) * k0 / W };
      const m = Math.sqrt(g.x * g.x + g.y * g.y) || 1e-9, s = Math.min(m, T) / m;
      return project({ x: p.x + g.x * s, y: p.y + g.y * s }, inp.regions[nodes[i]!.space], sil);
    });
    iterates.push(x);
  }
  const asMap = (xs: P2[]) => new Map(nodes.map((n, i) => [n.id, xs[i]!] as const));
  return { at: asMap(x), trace: (k) => asMap(iterates[Math.max(0, Math.min(k, iterates.length - 1))]!) };
}

/** Focus attraction (9.5.3, MOT25): a partner moves at most δ_foc toward the focus, critically damped (ζ = 1), settling to 2 %
 *  in `ms`; never in rigid shells (L15). Returns keyframe offsets for `steps` support points. */
export function focusOffset(shell: ShellKind, partner: P2, focus: P2, ms = 200, steps = 12): { t: number; dx: number; dy: number }[] {
  if (RIGID_SHELLS.has(shell)) return [];
  const dx = focus.x - partner.x, dy = focus.y - partner.y, d = Math.sqrt(dx * dx + dy * dy);
  if (d < 1e-9) return [];
  const s = Math.min(POTENTIAL.focus_max, d) / d, omega = criticalSettleU(0.02) / (ms / 1000);
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = (i / steps) * (ms / 1000), q = i === steps ? 1 : criticalStep(omega, t);
    return { t: t * 1000, dx: dx * s * q, dy: dy * s * q };
  });
}

/** Number of meaning carriers that may move at once in stage 2 of a homotopy (9.7.1). */
export const MAX_MOVERS = HOMOTOPY.k_mov;
