// LF-05 Phasenresonanz and LF-01 Organismusvertrag (Living NSFE v1.2.0, 8.2, 9.4; ADR-0009). Pure: the focus graph of a
// view is exactly its resonance resolver set (v2.0.3, 04.4), the rest graph only its declared couplings — nothing is
// inferred; rest phases by golden spread over the rest components, with the degradation rule; the resonance lock as a
// closed-form schedule.
import { BAND, PHASE } from "../generated/tokens";
import { lockDelta, lockTime, spreadCapacity, spreadPhase, TAU, wrapPi } from "./math";

export type StableId = string;
export interface Relation { id: StableId; a: StableId; b: StableId; kind: "declared" | "coupling"; source: string }

/** Contract part of OrganismSpec (8.2) that the focus field can know, sorted by id: focusables, the declared relations of
 *  the focus graph G_F (the resolver set) and the declared couplings of the rest graph G_R (LF-05 #6). */
export interface CouplingSpec { focusables: readonly StableId[]; relations: readonly Relation[]; couplings: readonly Relation[] }

const pair = (f: StableId, x: StableId) => (f < x ? [f, x] as const : [x, f] as const);
const byId = (p: Relation, q: Relation) => (p.id < q.id ? -1 : p.id > q.id ? 1 : 0);

/** G_F = { (f, x) : x ∈ resolve(f), f, x ∈ ids, x ≠ f } — exactly the resolver set (AC-01). G_R = the declared couplings
 *  the view passes (e.g. effective couplings of the reconstruction), restricted to the focusables. Nothing is inferred. */
export function couplingSpec(ids: readonly StableId[], resolve: (f: StableId) => readonly StableId[], source: string,
  couplings: readonly (readonly [StableId, StableId])[] = [], couplingSource = "coupling"): CouplingSpec {
  const known = new Set(ids);
  const collect = (pairs: Iterable<readonly [StableId, StableId]>, kind: Relation["kind"], src: string) => {
    const seen = new Map<string, Relation>();
    for (const [f, x] of pairs) {
      if (x === f || !known.has(x) || !known.has(f)) continue;
      const [a, b] = pair(f, x), id = `${a}|${b}`;
      if (!seen.has(id)) seen.set(id, { id, a, b, kind, source: src });
    }
    return [...seen.values()].sort(byId);
  };
  return {
    focusables: [...known].sort(),
    relations: collect(ids.flatMap((f) => resolve(f).map((x) => [f, x] as const)), "declared", source),
    couplings: collect(couplings, "coupling", couplingSource),
  };
}

/** Components of the rest graph G_R (union-find over sorted ids), each sorted, ordered by their smallest id. */
export function components(spec: CouplingSpec): StableId[][] {
  const parent = new Map(spec.focusables.map((id) => [id, id] as const));
  const find = (x: StableId): StableId => { let r = x; while (parent.get(r) !== r) r = parent.get(r)!; parent.set(x, r); return r; };
  for (const r of spec.couplings) { const a = find(r.a), b = find(r.b); if (a !== b) parent.set(a < b ? b : a, a < b ? a : b); }
  const groups = new Map<StableId, StableId[]>();
  for (const id of spec.focusables) { const k = find(id); groups.set(k, [...(groups.get(k) ?? []), id]); }
  return [...groups.values()].map((g) => g.sort()).sort((p, q) => (p[0]! < q[0]! ? -1 : 1));
}

export interface RestPhases { psi: ReadonlyMap<StableId, number>; ground: ReadonlySet<StableId> }

/** Ground phase (DEC-09): the shared breath of everything that is not a distinguishable body. */
export const GROUND_PHASE = 0;

/** Rest phases (9.4.2–9.4.4). The ground takes slot 0 of the golden sequence; the n_φ largest components (size, then
 *  smallest id) take slots 1…n_φ, ranked by smallest id, with every gap ≥ Δψ_perc; all others breathe with the ground. */
export function restPhases(spec: CouplingSpec, minDeg: number = PHASE.min_deg): RestPhases {
  const comps = components(spec);
  const nPhi = Math.max(0, spreadCapacity((minDeg * Math.PI) / 180) - 1);
  const chosen = new Set([...comps].sort((p, q) => q.length - p.length || (p[0]! < q[0]! ? -1 : 1)).slice(0, nPhi));
  const psi = new Map<StableId, number>(), ground = new Set<StableId>();
  let rank = 0;
  for (const c of comps) {
    if (chosen.has(c)) { rank++; for (const id of c) psi.set(id, spreadPhase(rank)); }
    else for (const id of c) { psi.set(id, GROUND_PHASE); ground.add(id); }
  }
  return { psi, ground };
}

/** Phases while a focus is active (LF-05 #3): every declared partner of the focus takes the focus phase (star coupling,
 *  focus as driver); everything else keeps its rest phase. */
export function focusPhases(rest: RestPhases, focus: StableId | null, partners: ReadonlySet<StableId>): ReadonlyMap<StableId, number> {
  if (focus === null || !rest.psi.has(focus)) return rest.psi;
  const f = rest.psi.get(focus)!, out = new Map(rest.psi);
  for (const p of partners) if (out.has(p)) out.set(p, f);
  return out;
}

export interface LockStep { t: number; psi: number }

/** MOT23/MOT24 schedule (9.4.5): ψ(t) = ψ₁ + Δ(t), tan(Δ/2) = tan(Δ₀/2)·e^(−2Kt), sampled at `steps` points until |Δ| < ε
 *  (at most the end of band Φ); the last step lands exactly on ψ₁. Times in ms. */
export function lockSchedule(psi0: number, psi1: number, steps = 12, k: number = PHASE.k_lock, eps: number = PHASE.lock_eps): LockStep[] {
  const w = wrapPi(psi0 - psi1);
  if (Math.abs(w) < 1e-12) return [{ t: 0, psi: psi1 }];
  // Δ₀ = ±π is the unstable equilibrium; the lock never exceeds band Φ (the last step settles exactly)
  const d0 = Math.sign(w) * Math.min(Math.abs(w), Math.PI - 1e-3);
  const T = Math.min(lockTime(d0, k, eps), BAND.phi_max_ms / 1000);
  const out: LockStep[] = [];
  for (let i = 1; i <= steps; i++) {
    const t = (i / steps) * T;
    out.push({ t: t * 1000, psi: i === steps ? psi1 : (((psi1 + lockDelta(d0, k, t)) % TAU) + TAU) % TAU });
  }
  return out;
}
