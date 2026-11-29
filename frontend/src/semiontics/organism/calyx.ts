// M1 Kelch-Strom geometry (Living NSFE v1.2.0 ch. 15, 11.11; addendum v1.2.1). Pure layout arithmetic in design coordinates
// (1920 × 1080; the stage shows x 360…1560): heart, field ring with the F04 gate, process arc, wall, three lobes with cell
// tissue, spiral, decor particles kept off every text and sign (occupancy, R10). No domain value enters.
import type { P2 } from "./potential";

export const STAGE = { x: 360, y: 66, w: 1200, h: 1000 } as const;
export const HEART: P2 = { x: 960, y: 505 };
export const RING_R = 180, ARC_R = 330, CELL = 26, PITCH = { x: 48, y: 48 } as const;
/** Field bodies (VX spheres), organ orbit and organ radius: one heart, one orbit, three bodies (15.3). */
export const FIELD_BODY = 44, ORGAN_ORBIT = 420, ORGAN_R = 125, ORGAN_ANGLES = { A: 165, O: 90, R: 15 } as const;
/** Fixed places (15.3): Ω_A left, Ω_O bottom, Ω_R right — the same for every experiment. */
export const LOBE: Readonly<Record<"A" | "O" | "R", P2>> = { A: { x: 960 + 420 * Math.cos((165 * Math.PI) / 180), y: 505 + 420 * Math.sin((165 * Math.PI) / 180) },
  O: { x: 960, y: 925 }, R: { x: 960 + 420 * Math.cos((15 * Math.PI) / 180), y: 505 + 420 * Math.sin((15 * Math.PI) / 180) } };
/** F01…F07 around the heart; F04 (observation) sits in the wall as the only window. */
export const FIELD_ANGLES = [150, 188, 226, 268, 312, 352, 30] as const;
export const WALLS = [{ a: 269.5, r1: 230, r2: 365, lit: 1 }, { a: 127, r1: 150, r2: 392, lit: -1 }] as const;
const ARC_A0 = 232, ARC_STEP = 15;

export const polar = (a: number, r: number, c: P2 = HEART): P2 => ({ x: c.x + r * Math.cos((a * Math.PI) / 180), y: c.y + r * Math.sin((a * Math.PI) / 180) });

export function fieldRing(ids: readonly string[]): { id: string; at: P2; label: P2; anchor: "start" | "middle" | "end" }[] {
  return ids.slice(0, 7).map((id, i) => {
    const a = FIELD_ANGLES[i]!, c = Math.cos((a * Math.PI) / 180);
    return { id, at: polar(a, RING_R), label: polar(a, RING_R + FIELD_BODY + 18), anchor: Math.abs(c) < 0.35 ? "middle" : c > 0 ? "start" : "end" };
  });
}
/** Ring chain segments (cascade order F01 → F07) as arcs between neighbours. */
export function ringChain(): string[] {
  return FIELD_ANGLES.slice(0, 6).map((a, i) => {
    let b: number = FIELD_ANGLES[i + 1]!; if (b < a) b += 360;
    const p = polar(a + 14, RING_R), q = polar(b - 14, RING_R);
    return `M ${p.x.toFixed(1)} ${p.y.toFixed(1)} A ${RING_R} ${RING_R} 0 0 1 ${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
  });
}
export function stageArc(n: number): { path: string; points: { at: P2; label: P2; rot: number }[] } {
  const p = polar(ARC_A0, ARC_R), q = polar(ARC_A0 + ARC_STEP * (n - 1), ARC_R);
  return { path: `M ${p.x.toFixed(1)} ${p.y.toFixed(1)} A ${ARC_R} ${ARC_R} 0 0 1 ${q.x.toFixed(1)} ${q.y.toFixed(1)}`,
    points: Array.from({ length: n }, (_, i) => { const a = ARC_A0 + ARC_STEP * i; return { at: polar(a, ARC_R), label: polar(a, ARC_R + 20), rot: a + 90 }; }) };
}
export function wallLines(): { x1: number; y1: number; x2: number; y2: number }[] {
  return WALLS.map(({ a, r1, r2 }) => { const p = polar(a, r1), q = polar(a, r2); return { x1: p.x, y1: p.y, x2: q.x, y2: q.y }; });
}
export const wallEnd = (): P2 => polar(WALLS[1].a, WALLS[1].r2 + 6);

/** Concentric order of an organ's interior: an inner and an outer ring, both read clockwise from the top in node-id
 *  order. The same geometry in Ω_A, Ω_O and Ω_R, so one attribute sits at the same place in all three organs (object
 *  constancy, slot order A → O → R). */
export const ORGAN_RINGS = { r1: 28, r2: 72 } as const;
export function cellSites(space: "A" | "O" | "R", n: number): P2[] {
  const c = LOBE[space], ni = n > 6 ? Math.round(n * 0.3) : 0, no = n - ni;
  const ring = (k: number, m: number, r: number) => { const a = ((-90 + (360 * k) / m) * Math.PI) / 180; return { x: c.x + r * Math.cos(a), y: c.y + r * Math.sin(a) }; };
  if (n === 1) return [{ ...c }];
  return [...Array.from({ length: ni }, (_, k) => ring(k, ni, ORGAN_RINGS.r1)), ...Array.from({ length: no }, (_, k) => ring(k, no, ni ? ORGAN_RINGS.r2 : (ORGAN_RINGS.r1 + ORGAN_RINGS.r2) / 2))];
}
/** Register silhouettes (11.11): Ω_A sharp square, Ω_O chamfered, Ω_R octagon. */
export function cellPath(space: "A" | "O" | "R", p: P2, s: number = CELL): string {
  const h = s / 2, { x, y } = p;
  if (space === "A") return `M ${x - h} ${y - h} H ${x + h} V ${y + h} H ${x - h} Z`;
  if (space === "O") { const c = s * 0.22; return `M ${x - h + c} ${y - h} H ${x + h} V ${y + h - c} L ${x + h - c} ${y + h} H ${x - h} V ${y - h + c} Z`; }
  const c = s * 0.29;
  return `M ${x - h + c} ${y - h} H ${x + h - c} L ${x + h} ${y - h + c} V ${y + h - c} L ${x + h - c} ${y + h} H ${x - h + c} L ${x - h} ${y + h - c} V ${y - h + c} Z`;
}
/** Archimedean spiral of ticks (M5 element of M1): path and one point per tick. */
export function spiral(ticks: number, c: P2 = { x: 505, y: 250 }): { path: string; points: P2[] } {
  const pts = Array.from({ length: 200 }, (_, k) => { const a = k * 0.09, r = 6 + a * 6.2; return { x: c.x + r * Math.cos(a - 1.6), y: c.y + r * Math.sin(a - 1.6) }; });
  return { path: "M " + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" L "), points: Array.from({ length: ticks }, (_, i) => pts[Math.min(199, 25 + i * Math.floor(165 / Math.max(1, ticks - 1)))]!) };
}

export interface Rect { x: number; y: number; w: number; h: number }
/** Decor particles on the decor orbits (DEC-10), deterministic (fixed seed), never inside an occupied rectangle + margin. */
export function particles(occupied: readonly Rect[], seed = 7, n = 46, margin = 14): { at: P2; r: number; o: number }[] {
  let s = seed >>> 0;
  const rnd = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const out: { at: P2; r: number; o: number }[] = [];
  for (let k = 0; k < n; k++) {
    const r = [240, 430, 520][Math.floor(rnd() * 3)]!, a = rnd() * 360, at = polar(a, r), size = [1.6, 2.2, 3][Math.floor(rnd() * 3)]!, o = 0.35 + rnd() * 0.5;
    const inStage = at.x > STAGE.x + 20 && at.x < STAGE.x + STAGE.w - 20 && at.y > STAGE.y + 70 && at.y < STAGE.y + STAGE.h - 30;
    if (inStage && occupied.every((q) => at.x < q.x - margin || at.x > q.x + q.w + margin || at.y < q.y - margin || at.y > q.y + q.h + margin)) out.push({ at, r: size, o });
  }
  return out;
}
/** Occupied rectangles of M1 (texts, cells, bodies, panels of the stage) — decor stays out (R10). */
export function occupancy(): Rect[] {
  const box = (p: P2, w: number, h: number): Rect => ({ x: p.x - w / 2, y: p.y - h / 2, w, h });
  const r: Rect[] = [box(HEART, 260, 280)];
  for (const k of ["A", "O", "R"] as const) r.push(box(LOBE[k], 2 * ORGAN_R + 30, 2 * ORGAN_R + 30), box({ x: LOBE[k].x, y: LOBE[k].y + (k === "O" ? -ORGAN_R - 14 : ORGAN_R + 41) }, 360, 44));
  FIELD_ANGLES.forEach((a) => { r.push(box(polar(a, RING_R), 2 * FIELD_BODY + 20, 2 * FIELD_BODY + 20), box(polar(a, RING_R + FIELD_BODY + 18), 200, 30)); });
  for (let i = 0; i < 9; i++) r.push(box(polar(ARC_A0 + ARC_STEP * i, ARC_R + 10), 130, 50));
  r.push({ x: 380, y: 130, w: 240, h: 200 }, { x: 380, y: 880, w: 420, h: 190 }, { x: 1180, y: 920, w: 380, h: 150 }, box(wallEnd(), 260, 50));
  return r;
}

// ---- View-ready geometry (the view only maps; TX26: no arithmetic in views) ----------------------------------------
export const degLabel = (rad: number): string => `${Math.round((rad * 180) / Math.PI)}°`;
export const ratText = (r: { n: number; d: number } | null | undefined): string => (r ? (r.d === 1 ? String(r.n) : `(${r.n}/${r.d})`) : "—");
export interface CellGeom { face: string; halo: string; hatch: string; mark: string; glyph: P2; id: P2 }
export function cellGeom(space: "A" | "O" | "R", at: P2): CellGeom {
  return { face: cellPath(space, at), halo: cellPath(space, at, CELL + 10), hatch: cellPath(space, at, CELL - 4), mark: cellPath(space, at, CELL + 18),
    glyph: { x: at.x, y: at.y + 4 }, id: { x: at.x, y: at.y + CELL / 2 + 11 } };
}
export interface OrganGeom { sites: P2[]; others: P2[]; r: number; title: P2 & { anchor: "start" | "middle" | "end" }; sub: P2; frame: Rect }
/** One organ: cell sites, the other organs' sites (non-members), sign-area radius (half diagonal + g_min), title, frame. */
export function organGeom(space: "A" | "O" | "R", counts: Readonly<Record<"A" | "O" | "R", number>>): OrganGeom {
  const c = LOBE[space], others = (["A", "O", "R"] as const).filter((k) => k !== space).flatMap((k) => cellSites(k, counts[k]));
  // titles outside the tissue: A/R above the body, Ω_O on its right shoulder (the stream enters O from above)
  const title = space === "O" ? { x: c.x + ORGAN_R - 18, y: c.y - ORGAN_R + 12, anchor: "start" as const } : { x: c.x, y: c.y - ORGAN_R - 18, anchor: "middle" as const };
  const sub = space === "O" ? { x: title.x, y: title.y + 17 } : { x: c.x, y: c.y + ORGAN_R + 41 };
  return { sites: cellSites(space, counts[space]), others, r: (CELL / 2) * Math.SQRT2 + 3, title, sub, frame: { x: c.x - ORGAN_R, y: c.y - ORGAN_R, w: 2 * ORGAN_R, h: 2 * ORGAN_R } };
}
export const HEART_GEOM = { glow: 230, core: 74, ring: 88, emblem: { x: HEART.x - 62, y: HEART.y - 64, w: 124, h: 124 }, caption: { x: HEART.x, y: HEART.y + 105 } } as const;
/** Kicker of the process arc: left of its start, outside the stream lanes and clear of the field labels. */
export const ARC_KICKER: P2 = { x: 535, y: polar(212, 300).y };
export const TIME_KICKER: P2 = { x: 435, y: 155 };
export function ticks(first: number, last: number, now: number): { tick: number; label: string; at: P2; text: P2; r: number; now: boolean }[] {
  const s = spiral(last - first + 1);
  return s.points.map((p, i) => ({ tick: first + i, label: `t${first + i}`, at: p, text: { x: p.x + 9, y: p.y + 4 }, r: first + i === now ? 6 : 4, now: first + i === now }));
}
export const spiralPath = (first: number, last: number): string => spiral(last - first + 1).path;
/** Label path of a field body: an arc around the body's outer side, always read left to right (upper half clockwise on
 *  the baseline radius, lower half counter-clockwise one glyph height further out), staying inside the inner stream lane. */
export function fieldArc(at: P2, deg: number): string {
  const up = Math.sin((deg * Math.PI) / 180) < 0, r = up ? FIELD_BODY + 6 : FIELD_BODY + 13;
  const pt = (a: number) => { const t = (a * Math.PI) / 180; return `${(at.x + r * Math.cos(t)).toFixed(1)} ${(at.y + r * Math.sin(t)).toFixed(1)}`; };
  return up ? `M ${pt(deg - 88)} A ${r} ${r} 0 0 1 ${pt(deg + 88)}` : `M ${pt(deg + 88)} A ${r} ${r} 0 0 0 ${pt(deg - 88)}`;
}
export function ringGeom(ids: readonly string[]): { id: string; label: string; at: P2; name: P2; anchor: "start" | "middle" | "end"; gate: boolean; idAt: P2; arc: string }[] {
  return fieldRing(ids).map((q, i) => ({ id: q.id, label: q.id.slice(6).toUpperCase(), at: q.at, gate: i === 3, idAt: { x: q.at.x, y: q.at.y + 4 }, arc: fieldArc(q.at, FIELD_ANGLES[i]!),
    name: i === 3 ? { x: q.label.x - 14, y: q.label.y + 3 } : { x: q.label.x, y: q.label.y + 3 }, anchor: i === 3 ? "end" : q.anchor }));
}
export const WALL_LABEL = { title: { x: wallEnd().x - 6, y: wallEnd().y + 16 }, sub: { x: wallEnd().x - 6, y: wallEnd().y + 30 } } as const;
/** One label for the violated rules, under the Ω_A title (outside the tissue). */
export const TENSION_LABEL: P2 = { x: LOBE.A.x, y: LOBE.A.y + ORGAN_R + 59 };
export const tensionGeom = (p: P2) => ({ c: p, field: 56, ring: 30, label: { x: p.x, y: p.y - 40 } });
/** Z1 slot of the focused sign: outside its organ, on the ray from the organ centre through the sign (no sign is covered). */
export function slotGeom(p: P2, space: "A" | "O" | "R") {
  // Ω_O sits between bridge and periphery: its slot has one fixed place on the right shoulder, under the title
  const c = LOBE[space], dx = p.x - c.x, dy = p.y - c.y, d = Math.hypot(dx, dy) || 1;
  const ray = space === "O" ? { x: c.x + ORGAN_R + 66, y: c.y - ORGAN_R + 76 } : { x: c.x + (dx / d) * (ORGAN_R + 66), y: c.y + Math.abs(dy / d) * (ORGAN_R + 24) };
  // the title sits above: slots of Ω_A/Ω_R stay in the lower half; at the stage edge the slot slides to the lower shoulder
  const x = Math.min(Math.max(ray.x, STAGE.x + 62), STAGE.x + STAGE.w - 62), q = { x, y: Math.abs(x - ray.x) > 0.5 ? c.y + ORGAN_R - 9 : ray.y };
  return { box: { x: q.x - 58, y: q.y - 15, w: 116, h: 30 }, value: { x: q.x, y: q.y - 1 }, note: { x: q.x, y: q.y + 11 } };
}
export function bandGeom(i: number, value: number | null) {
  const x = 392 + i * 124 + (i === 2 ? 18 : 0), v = Math.max(0, Math.min(1, value ?? 0));
  return { box: { x, y: 918, w: 112, h: 74 }, id: { x: x + 8, y: 932 }, name: { x: x + 8, y: 945 }, frac: { x: x + 8, y: 963 }, dec: { x: x + 66, y: 963 },
    track: { x: x + 8, y: 974, w: 96, h: 3 }, fill: { x: x + 8, y: 974, w: 96 * v, h: 3 } };
}
export const BRIDGE = { kicker: { x: 392, y: 906 }, bracket: "M 392 1002 V 1008 H 628 V 1002", note: { x: 510, y: 1020 } } as const;
export const PERIPHERY = { kicker: { x: 1196, y: 948 }, seal: { x: 1196, y: 960, w: 40, h: 40 }, t1: { x: 1248, y: 975 }, t2: { x: 1248, y: 991 },
  boundary: { x: 1196, y: 1010, w: 40, h: 40 }, t3: { x: 1248, y: 1026 } } as const;
export const VIEWBOX = `${STAGE.x} ${STAGE.y} ${STAGE.w} ${STAGE.h}`;
/** Decor particles with a twinkle-phase class (six fixed phases; no inline style). */
export const decor = () => particles(occupancy()).map((p, i) => ({ ...p, cls: `tw-${i % 6}` }));
export const ORBITS = [118, 330, 420, 540] as const;
export const OMEGA = "Ω";
export const decText = (v: number | null): string => (v === null ? "" : `= ${v.toFixed(3)}`);

// ---- light and stream (one source, declared relations only) ------------------------------------------------------
/** Light from the heart (the only source): focal point of a body's radial gradient, shifted toward the heart. */
export function litFocus(c: P2): { fx: number; fy: number } {
  const dx = HEART.x - c.x, dy = HEART.y - c.y, d = Math.hypot(dx, dy) || 1;
  return { fx: 0.5 + (0.32 * dx) / d, fy: 0.5 + (0.32 * dy) / d };
}
export const FIELD_GEOM = { r: FIELD_BODY, inner: FIELD_BODY - 8, aura: FIELD_BODY + 9 } as const;
export interface Conduit { id: string; from: string; to: string; space: "A" | "O" | "R"; lane: number; a1: number; a2: number; d: string; crossesWall: boolean }
export const LANES = { inner: 244, mid: 263, outer: 282 } as const;
/** The Kelch-Strom (15.4): only the declared pipeline relations — F03 emulates Ω_A, Ω_A reaches Ω_O only through the F04
 *  window, Ω_O feeds F05, F05 reconstructs Ω_R. Concentric lanes between the field ring and the organ orbit; the wall is
 *  crossed only at the F04 gate. Angles in degrees, clockwise sweep when a2 > a1. */
export const STREAM: readonly Omit<Conduit, "d" | "crossesWall">[] = [
  { id: "F03>A", from: "F03", to: "A", space: "A", lane: LANES.inner, a1: 226, a2: 165 },
  { id: "A>F04", from: "A", to: "F04", space: "A", lane: LANES.mid, a1: 165, a2: 268 },
  { id: "F04>O", from: "F04", to: "O", space: "O", lane: LANES.mid, a1: 268, a2: 450 },
  { id: "O>F05", from: "O", to: "F05", space: "O", lane: LANES.outer, a1: 450, a2: 312 },
  { id: "F05>R", from: "F05", to: "R", space: "R", lane: LANES.inner, a1: 312, a2: 375 },
];
const edgeR = (end: string) => (end.length === 1 ? ORGAN_ORBIT - ORGAN_R : RING_R + FIELD_BODY);
export function conduits(): Conduit[] {
  return STREAM.map((c) => {
    const p0 = polar(c.a1, edgeR(c.from)), p1 = polar(c.a1, c.lane), p2 = polar(c.a2, c.lane), p3 = polar(c.a2, edgeR(c.to));
    const sweep = c.a2 > c.a1 ? 1 : 0, large = Math.abs(c.a2 - c.a1) > 180 ? 1 : 0, f = (q: P2) => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
    const lo = Math.min(c.a1, c.a2), hi = Math.max(c.a1, c.a2), inArc = (w: number) => [w, w + 360, w - 360].some((x) => x > lo && x < hi);
    return { ...c, d: `M ${f(p0)} L ${f(p1)} A ${c.lane} ${c.lane} 0 ${large} ${sweep} ${f(p2)} L ${f(p3)}`, crossesWall: WALLS.some((w) => inArc(w.a)) };
  });
}

// ---- barrier as a projection in the potential field (11.4 SEM-019), static (VX) ------------------------------------
/** The reference side of the barrier (F01–F03, Ω_A) lies in the heart's shadow: an annular sector between the two walls,
 *  through 180°. Light never crosses the wall; it passes only the window F04. */
export function barrierShadow(): string {
  const [w0, w1] = [WALLS[1], WALLS[0]], r0 = 128, r1 = 404, f = (q: P2) => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
  return `M ${f(polar(w0.a, r0))} L ${f(polar(w0.a, r1))} A ${r1} ${r1} 0 0 1 ${f(polar(w1.a, r1))} L ${f(polar(w1.a, r0))} A ${r0} ${r0} 0 0 0 ${f(polar(w0.a, r0))} Z`;
}
/** Lit edge of each wall: a light seam parallel to the wall on the side the heart's light reaches. */
export function litEdges(): { x1: number; y1: number; x2: number; y2: number }[] {
  return WALLS.map(({ a, r1, r2, lit }) => { const t = (a * Math.PI) / 180, n = { x: -Math.sin(t) * 5 * lit, y: Math.cos(t) * 5 * lit }, p = polar(a, r1), q = polar(a, r2);
    return { x1: p.x + n.x, y1: p.y + n.y, x2: q.x + n.x, y2: q.y + n.y }; });
}
/** Lock glyph (SEM-019) on each wall, at two thirds of its length. */
export const barrierGlyphs = (): P2[] => WALLS.map(({ a, r1, r2 }) => polar(a, r1 + ((r2 - r1) * 2) / 3));
/** The window: the one narrow beam of the heart's light that passes the barrier, through F04 to the outer arc. */
export function windowBeam(): string {
  const a = WALLS[0].a, f = (q: P2) => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
  return `M ${f(polar(a - 4, 128))} L ${f(polar(a - 2.2, ARC_R))} L ${f(polar(a + 2.2, ARC_R))} L ${f(polar(a + 4, 128))} Z`;
}
/** Aura shells of an organ (MOT20/22): uniform scale about the body, master period; each outer shell lags by AURA_LAG, so
 *  the superposition undulates outward while every single carrier stays within A_max (D3). Phases in rad. */
export const AURA_LAG = 2 * Math.PI * 0.07;
export function auraPsi(psi: number): number[] {
  const w = (x: number) => ((x % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  return [0, 1, 2].map((k) => w(psi - k * AURA_LAG));
}
export const HEART_CORONA = [HEART_GEOM.ring + 12, HEART_GEOM.ring + 28] as const;
/** Label band of a field body: baseline radius and outer reach of its arc label (glyph height 9, descent 3). */
export function fieldLabelReach(deg: number): number {
  return Math.sin((deg * Math.PI) / 180) < 0 ? FIELD_BODY + 6 + 9 : FIELD_BODY + 13 + 3;
}
/** Usable arc length of a field label (±88° minus a 6° margin each side). */
export function fieldArcLength(deg: number): number {
  const r = Math.sin((deg * Math.PI) / 180) < 0 ? FIELD_BODY + 6 : FIELD_BODY + 13;
  return (r * (2 * 82) * Math.PI) / 180;
}

/** D3 lens (addendum v1.2.1): ranges of the manifest profile — A_max 6–8 %, ring opacity 0.35–0.45, luminance ±8 %,
 *  ring 1–2 px. [css var, term, min, max, step, decimals]. */
export const LENS_D3 = [["--manifest-amp", "bench.lens.amp", 0.06, 0.08, 0.0025, 4], ["--manifest-ring-alpha", "bench.lens.alpha", 0.35, 0.45, 0.01, 2],
  ["--manifest-lum-delta", "bench.lens.lum", 0, 0.08, 0.005, 3], ["--manifest-ring-px", "bench.lens.ring", 1, 2, 0.25, 2]] as const;
/** Demo emphasis per step (static attenuation of all other zones; no animated text opacity). */
export const DEMO_ZONES: Readonly<Record<number, string | undefined>> = { 3: "organ-o", 5: "barrier", 6: "bridge", 7: "periphery", 8: "periphery field" };
