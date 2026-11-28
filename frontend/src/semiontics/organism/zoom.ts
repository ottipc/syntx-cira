// LF-10 Semantischer Zoom (Living NSFE v1.2.0, 9.8; ADR-0009). Pure: degree of interest from the structural level and the
// declared graph distance only — never from values, ratios or counters.
export type Level = "field" | "space" | "node" | "attribute" | "item";
export type Zoom = "Z0" | "Z1" | "Z2";
/** API(i): rank of the structural level (9.8). */
export const API_RANK: Readonly<Record<Level, number>> = { field: 3, space: 2, node: 1, attribute: 0, item: 0 };
/** ζ₁, ζ₂ — perceptual start values (open, PE-09; 20.7): for attribute-level items Z2 at the focus and its partners,
 *  Z1 one step further; higher structural levels keep detail longer (API). */
export const ZETA: { z1: number; z2: number } = { z1: -2, z2: -1 };

/** Shortest path lengths (edge weight 1) from `from` over the declared graph; unreachable ids are absent (∞). */
export function distances(from: string, edges: readonly (readonly [string, string])[]): Map<string, number> {
  const adj = new Map<string, string[]>();
  for (const [a, b] of edges) { adj.set(a, [...(adj.get(a) ?? []), b]); adj.set(b, [...(adj.get(b) ?? []), a]); }
  for (const v of adj.values()) v.sort();
  const d = new Map([[from, 0]]), q = [from];
  for (let i = 0; i < q.length; i++) for (const n of adj.get(q[i]!) ?? []) if (!d.has(n)) { d.set(n, d.get(q[i]!)! + 1); q.push(n); }
  return d;
}

export const doi = (level: Level, dist: number | undefined): number => API_RANK[level] - (dist ?? Infinity);

/** Zoom level per carrier for a focus; without focus everything rests at Z1 (overview). */
export function zoomPlan(items: readonly { id: string; level: Level }[], edges: readonly (readonly [string, string])[], focus: string | null): Map<string, Zoom> {
  if (focus === null) return new Map(items.map((i) => [i.id, "Z1" as Zoom]));
  const d = distances(focus, edges);
  return new Map(items.map((i) => {
    const v = doi(i.level, d.get(i.id));
    return [i.id, (v >= ZETA.z2 ? "Z2" : v >= ZETA.z1 ? "Z1" : "Z0") as Zoom];
  }));
}
