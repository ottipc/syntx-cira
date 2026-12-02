// View 02 ViewModel: per-node triplet (Ω_A, Ω_O, Ω_R) without mixing; δ and gaps from the server.
// Staleness is shown in views 03/04 (SEM-005 is registered there, not here); a stale value is KNOWN (SEM-004).
import type { BlockReconstructionResult, MetricsProjection, ObservationProjection, StateProjection } from "../../contracts/generated/cira";
import type { SemId } from "../../semiontics";

export interface Slot { sem: SemId; value: string | null }
export interface NodeVM { a: Slot | null; o: Slot | null; r: Slot | null; outside: boolean; differs: boolean; gaps: number }

const nodeOfAttr = (a: string) => `node:${a.slice(5).split("/")[0] ?? ""}`;

export function nodeStates(st: StateProjection | null, ob: ObservationProjection | null, rec: BlockReconstructionResult | null,
                           mt: MetricsProjection | null): Map<string, NodeVM> {
  const m = new Map<string, NodeVM>();
  const get = (n: string) => m.get(n) ?? { a: null, o: null, r: null, outside: false, differs: false, gaps: 0 };
  for (const v of st?.values ?? []) {
    const n = nodeOfAttr(v.attribute_ref);
    m.set(n, { ...get(n), a: v.applicability === "NOT_APPLICABLE" ? { sem: "SEM-008", value: null } : { sem: "SEM-001", value: v.value ?? null } });
  }
  const vis = new Set(ob?.observation.content?.visible_nodes ?? []);
  for (const p of ob?.observation.content?.projected ?? []) {
    const n = nodeOfAttr(p.attribute_ref);
    const outside = ob !== null && !vis.has(n);
    const slot: Slot = outside ? { sem: "SEM-031", value: null } : p.status === "KNOWN" ? { sem: "SEM-004", value: p.value ?? null }
      : p.status === "NOT_APPLICABLE" ? { sem: "SEM-008", value: null } : { sem: "SEM-006", value: null };
    m.set(n, { ...get(n), o: slot, outside });
  }
  if (rec?.availability === "AVAILABLE" && rec.content) {
    const vals = new Map(rec.content.output.values.map((v) => [v.attribute_ref, v] as const));
    for (const [n] of m) {
      const v = [...vals.values()].find((x) => nodeOfAttr(x.attribute_ref) === n);
      m.set(n, { ...get(n), r: v && v.status === "DETERMINED" ? { sem: "SEM-003", value: v.value ?? null } : { sem: "SEM-007", value: null } });
    }
    for (const g of rec.content.output.gaps) {
      for (const s of g.subject_refs) {
        const n = s.startsWith("attr:") ? nodeOfAttr(s) : s;
        if (m.has(n)) m.set(n, { ...get(n), gaps: get(n).gaps === 0 ? g.source_refs.length : get(n).gaps });
      }
    }
  }
  // No Ω_R slot when no reconstruction exists at this tick: SEM-009 is not registered for view 02 (register views).
  for (const a of mt?.report.attribute_membership ?? []) {
    if (a.delta === 1) m.set(nodeOfAttr(a.attribute_ref), { ...get(nodeOfAttr(a.attribute_ref)), differs: true });
  }
  return m;
}

/** Rest couplings of view 02 (ADR-0009, LF-05 #6): a relation whose reconstructed coupling status is EFFECTIVE couples
 *  its endpoints through itself. Selection on ids and enum status only (TX26). */
export function restCouplings(t: { relations: readonly { relation_id: string; source: string; target: string }[] }, c: ReadonlyMap<string, string>): [string, string][] {
  return t.relations.filter((r) => c.get(r.relation_id) === "EFFECTIVE").flatMap((r) => [[r.source, r.relation_id], [r.relation_id, r.target]] as [string, string][]);
}

export function couplings(rec: BlockReconstructionResult | null): Map<string, string> {
  return new Map((rec?.content?.output.relations ?? []).map((r) => [r.relation_key, r.coupling_status] as const));
}

/** View 02 resonance (architecture v2.0.3, 04.4): `topology.relations[].source/target`. A node resonates with its 1-hop
 *  neighbours and the connecting relations; a relation with its two endpoints. Pure selection on ids (TX26). */
export interface ResonanceVM02 { relations: readonly { id: string; source: string; target: string }[] }
export function resonanceVM(t: { relations: readonly { relation_id: string; source: string; target: string }[] }): ResonanceVM02 {
  return { relations: t.relations.map((r) => ({ id: r.relation_id, source: r.source, target: r.target })) };
}
export function resolveResonance(focus: string, vm: ResonanceVM02): readonly string[] {
  const out = vm.relations.flatMap((r) => r.id === focus ? [r.source, r.target]
    : r.source === focus ? [r.id, r.target] : r.target === focus ? [r.id, r.source] : []);
  return [...new Set(out)];
}
