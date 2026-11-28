// LF-12 Lebendige Zeichen and LF-02 Bestimmtheit (Living NSFE v1.2.0, 8.5, 9.1, 9.2, 21.4.1; SK-04; ADR-0009).
// Pure functions: which carrier lives, how far its halo may reach. The halo is a ring outside the carrier's border box,
// so the content area is pixel-constant over every phase (Φ_org = Φ_vit ⊗ Φ_sem, AC-12).
import { VITAL_CHANNELS, VITALITY, type SemId, type VClass } from "../generated/sem";
import { VITAL } from "../generated/tokens";

/** Ring width of the halo outside the border box (px). */
export const HALO_RING = 1;

/** Vitality class of a carrier; a mapped SEM (SEM-018 by epistemic class) needs its key, otherwise it is silent. */
export function vitClass(id: SemId, key?: string): VClass {
  const v = VITALITY[id];
  return typeof v === "string" ? v : ((key !== undefined ? v[key] : undefined) ?? "V0");
}

/** The class if the carrier lives (V1–V3 with at least one vital channel), else null (V0, VX, no channel). */
export function vitalOf(id: SemId, key?: string): "V1" | "V2" | "V3" | null {
  const k = vitClass(id, key);
  return (k === "V1" || k === "V2" || k === "V3") && VITAL_CHANNELS[id].length > 0 ? k : null;
}

/** Class factor v(K) (9.2): v(V0) = v(VX) = 0 < v₁ < v₂ < v(V3) = 1. */
export const CLASS_FACTOR: Readonly<Record<VClass, number>> = { V0: 0, V1: VITAL.class_V1, V2: VITAL.class_V2, V3: VITAL.class_V3, VX: 0 };

export const scales = (id: SemId): boolean => VITAL_CHANNELS[id].includes("halo_scale");

export interface Box { x: number; y: number; w: number; h: number }

/** Edge distance between two boxes (0 if they touch or overlap). */
export function boxGap(a: Box, b: Box): number {
  const dx = Math.max(0, Math.max(a.x, b.x) - Math.min(a.x + a.w, b.x + b.w));
  const dy = Math.max(0, Math.max(a.y, b.y) - Math.min(a.y + a.h, b.y + b.h));
  return Math.hypot(dx, dy);
}

/** Smallest edge distance from a carrier to any other sign (∞ if alone). Boxes containing the carrier, or contained
 *  in it, are its own structure and are skipped. */
export function nearestGap(self: Box, others: readonly Box[]): number {
  let g = Infinity;
  for (const o of others) {
    const inside = (p: Box, q: Box) => p.x >= q.x && p.y >= q.y && p.x + p.w <= q.x + q.w && p.y + p.h <= q.y + q.h;
    if (inside(self, o) || inside(o, self)) continue;
    g = Math.min(g, boxGap(self, o));
  }
  return g;
}

/** Room for the halo outside the box (SK-04): gap/2 − g_min; no ring at all if the ring itself does not fit. */
export const haloRoom = (gap: number): number => gap / 2 - VITAL.gap_min;

export interface HaloPlan { on: boolean; sx: number; sy: number }

/** Breathing extent e = min(A_max·v(K)·h·min(w, h)/2, room − ring) (9.2, SK-04, R-X1); as a centric scale (sx, sy) so that
 *  the ring moves e outward on every side. Luminance-only carriers keep the ring at the edge (e = 0). */
export function haloPlan(id: SemId, cls: VClass, box: Box, gap: number, h: number): HaloPlan {
  const room = haloRoom(gap);
  if (room < HALO_RING || box.w <= 0 || box.h <= 0) return { on: false, sx: 1, sy: 1 };
  const e = scales(id) ? Math.max(0, Math.min((VITAL.amp_max * CLASS_FACTOR[cls] * h * Math.min(box.w, box.h)) / 2, room - HALO_RING)) : 0;
  return { on: true, sx: 1 + (2 * e) / box.w, sy: 1 + (2 * e) / box.h };
}
