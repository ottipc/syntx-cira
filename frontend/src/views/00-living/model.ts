// View 00 ViewModel (Living NSFE v1.2.0, ch. 15; ADR-0009, DQ-04): test-bench page outside VIEW_IDS. Selection only (TX26):
// ids, enum status → SEM, never a value; the organism receives no domain number (LF-01 #5).
import type { BlockReconstructionResult, FieldsResponse, MetricsProjection, ObservationProjection, StateProjection } from "../../access";
import type { SemId } from "../../semiontics";
import { metricVMs, type MetricVM } from "../_common";

export interface LobeCell { id: string; attribute: string; sem: SemId; epi: string | null; open: boolean }
export interface Lobes { A: LobeCell[]; O: LobeCell[]; R: LobeCell[] }

export function lobes(st: StateProjection, ob: ObservationProjection | null, rec: BlockReconstructionResult | null): Lobes {
  const obs = ob?.observation.content ?? null;
  const projected = new Map((obs?.projected ?? []).map((p) => [p.attribute_ref, p] as const));
  const visible = new Set(obs?.visible_nodes ?? []);
  const values = new Map((rec?.availability === "AVAILABLE" ? rec.content?.output.values ?? [] : []).map((v) => [v.attribute_ref, v] as const));
  const attrs = [...st.values].sort((a, b) => (a.attribute_ref < b.attribute_ref ? -1 : 1));
  const id = (s: string, a: string) => `cell:${s}/${a}`;
  const nodeOf = (a: string) => `node:${a.slice(5).split("/")[0] ?? ""}`;
  return {
    A: attrs.map((v) => ({ id: id("a", v.attribute_ref), attribute: v.attribute_ref, sem: v.applicability === "NOT_APPLICABLE" ? "SEM-008" : "SEM-001", epi: null, open: false })),
    O: attrs.map((v) => {
      const p = projected.get(v.attribute_ref);
      const sem: SemId = !visible.has(nodeOf(v.attribute_ref)) ? "SEM-031" : !p || p.status === "UNKNOWN" ? "SEM-006" : p.status === "NOT_APPLICABLE" ? "SEM-008" : p.stale ? "SEM-005" : "SEM-004";
      return { id: id("o", v.attribute_ref), attribute: v.attribute_ref, sem, epi: null, open: sem === "SEM-006" || sem === "SEM-031" };
    }),
    R: rec?.availability === "AVAILABLE" ? attrs.map((v) => {
      const r = values.get(v.attribute_ref);
      const sem: SemId = !r || r.status === "UNDETERMINED" ? "SEM-007" : r.status === "NOT_APPLICABLE" ? "SEM-008" : "SEM-003";
      const epi = r?.epistemic_class ?? null;
      return { id: id("r", v.attribute_ref), attribute: v.attribute_ref, sem, epi, open: sem === "SEM-007" || epi === "HYPOTHESIS" || epi === "OPEN_REFERENCE" };
    }) : [],
  };
}

/** Inner ring: field manifests F01–F07 in their id order. */
export const fieldRing = (f: FieldsResponse): string[] => f.manifests.map((m) => `field:${m.field_id.toLowerCase()}`).sort();

/** Evaluation bridge (15.20): M01 · M11 under one bracket (same denominator W(D_det)), M05 apart — three separate bands as
 *  delivered, nothing combined (LNP-40, L28). */
export function bridge(m: MetricsProjection): MetricVM[] {
  const all = metricVMs(m.report.results, m.definitions);
  return ["M01", "M11", "M05"].map((id) => all.find((x) => x.id === id && x.subset === null) ?? all.find((x) => x.id === id)).filter((x): x is MetricVM => x !== undefined);
}

/** Focus graph of View 00: the same attribute in Ω_A, Ω_O and Ω_R (attribute_ref identity, a documented field). */
export interface ResonanceVM00 { byAttr: ReadonlyMap<string, readonly string[]>; attrOf: ReadonlyMap<string, string> }
export function resonanceVM(l: Lobes): ResonanceVM00 {
  const cells = [...l.A, ...l.O, ...l.R], byAttr = new Map<string, string[]>();
  for (const c of cells) byAttr.set(c.attribute, [...(byAttr.get(c.attribute) ?? []), c.id]);
  return { byAttr, attrOf: new Map(cells.map((c) => [c.id, c.attribute] as const)) };
}
export function resolveResonance(focus: string, vm: ResonanceVM00): readonly string[] {
  const a = vm.attrOf.get(focus);
  return a ? (vm.byAttr.get(a) ?? []).filter((x) => x !== focus) : [];
}

/** Violated rules (D4 tension field): FALSE in the Ω_A governance projection, with the attributes they read. Selection only. */
export function violations(gov: { evaluations?: readonly { rule_ref: string; result: string; input_attribute_refs: readonly string[] }[] } | null): { rule: string; attrs: readonly string[] }[] {
  return (gov?.evaluations ?? []).filter((e) => e.result === "FALSE").map((e) => ({ rule: e.rule_ref, attrs: e.input_attribute_refs }));
}
/** Rest couplings of View 00 (15.8): each lobe is one declared group — its cells breathe as one body. */
export const lobeCouplings = (l: Lobes): [string, string][] =>
  (["A", "O", "R"] as const).flatMap((k) => l[k].slice(1).map((c, i) => [l[k][i]!.id, c.id] as [string, string]));
/** Z1 slots of the focused attribute (exact values from P, shown only next to the focus — never in the organism plan). */
export function slots(st: StateProjection, ob: ObservationProjection | null, rec: BlockReconstructionResult | null, attr: string):
  { a: string | null; o: { status: string; value: string | null } | null; r: { status: string; value: string | null; epi: string | null } | null } {
  const a = st.values.find((v) => v.attribute_ref === attr), p = (ob?.observation.content?.projected ?? []).find((x) => x.attribute_ref === attr);
  const r = (rec?.availability === "AVAILABLE" ? rec.content?.output.values ?? [] : []).find((x) => x.attribute_ref === attr);
  return { a: a?.value ?? null, o: p ? { status: p.status, value: p.value ?? null } : null, r: r ? { status: r.status, value: r.value ?? null, epi: r.epistemic_class ?? null } : null };
}

