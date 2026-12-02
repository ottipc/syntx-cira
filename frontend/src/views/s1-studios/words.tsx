// S₁.2 — every server value the studios show passes through the term register (s1.e.<group>.<value>) and, where it
// states a judgement, through a sign: holds (SEM-049), holds in part (SEM-050), does not hold / not comparable (SEM-051),
// unknown or unverified (SEM-052), not applicable (SEM-056), not evaluable (SEM-045), send outcome unknown (SEM-041).
// The four kinds of "no answer" never share a sign. Values without a term stay visible as raw codes.
import { isTermKey, TermMaps, useT, type TermKey } from "../../language";
import { DispatchMark, NotEvaluable, Verdict, type Tone } from "../../semiontics";

export type Group = keyof typeof TONE;
type Judged = Tone | "absent" | "dispatch" | "neutral";

/** The sign of each server value (see the header). */
export const TONE = {
  ready: { READY: "ok", NOT_READY: "halt", NOT_EVALUATED: "unknown", UNKNOWN: "unknown" },
  controlled: { MATCH: "ok", MISMATCH: "halt", UNVERIFIED: "unknown" },
  identity: { SUFFICIENT: "ok", REPORTED_ONLY: "partial", MISMATCH: "halt", UNKNOWN: "unknown" },
  scmp: { COMPARABLE: "ok", DESCRIPTIVE_ONLY: "partial", NOT_COMPARABLE: "halt", UNVERIFIED: "unknown" },
  ncmp: { EVALUABLE: "ok", DESCRIPTIVE_ONLY: "partial", NOT_COMPARABLE: "halt", NOT_EVALUABLE: "absent", UNVERIFIED: "unknown" },
  bound: { COMPARABLE: "ok", DESCRIPTIVE_ONLY: "partial" },
  realization: { UNVERIFIED: "unknown" },
  validity: { VALID: "ok", INVALID: "halt", NOT_APPLICABLE: "na" },
  bundle: { AVAILABLE: "ok", CONTEXT_INCOMPLETE: "partial" },
  cred: { ACTIVE: "ok", PENDING: "partial", REVOKED: "halt" },
  call: { PREPARED: "neutral", DISPATCH_INTENT: "neutral", SENT_CONFIRMED: "ok", RESPONSE_CAPTURED: "ok", NOT_SENT_CONFIRMED: "neutral", NOT_SENT_GUARD: "halt", SENT_UNKNOWN: "dispatch", TERMINAL_ERROR: "halt" },
  intake: { CREATED: "neutral", UPLOADED: "neutral", PARSED: "neutral", MAPPED: "neutral", VALIDATED: "ok", DEFINITIONS_CREATED: "ok", CANCELLED: "neutral", FAILED: "halt" },
  disposition: { MAPPED: "ok", LOSSY_DECLARED: "partial", AMBIGUOUS: "partial", CONTEXT_INCOMPLETE: "partial", UNMAPPED: "unknown", INPUT_MISSING: "absent", EXCLUDED: "neutral" },
  axis: { MODEL: "neutral", PROFILE: "neutral", THETA: "neutral", REPLICATE: "neutral" },
  kind: { TOPOLOGY: "neutral", GOVERNANCE: "neutral", SCENARIO: "neutral", ANNOTATIONS: "neutral", OBSERVATION_CONFIG: "neutral", TARGET: "neutral", WEIGHT_SET: "neutral" },
  derivation: { AUTHORED: "neutral", FROM_FIXTURE: "neutral", FROM_MAPPING: "neutral", FROM_REVISION: "neutral", FROM_SNAPSHOT: "neutral" },
  binding: { REF: "neutral", VAL: "neutral" },
  pinning: { PINNED: "neutral", ALIAS: "neutral", UNKNOWN: "neutral" },
  policy: { OMIT_OPTIONAL_DISPLAY_LABELS: "neutral", FULL_PUBLIC_DECLARATION: "neutral" },
} as const satisfies Readonly<Record<string, Readonly<Record<string, Judged>>>>;

export function termOf(g: Group, v: string): TermKey | null {
  const k = `s1.e.${g}.${v.toLowerCase()}`;
  return isTermKey(k) ? k : null;
}
export function toneOf(g: Group, v: string): Judged {
  return (TONE[g] as Readonly<Record<string, Judged>>)[v] ?? "neutral";
}

/** A server value as word, and as verdict sign when it judges. `compact`: the sign alone (the word stays its name). */
export function Word({ g, v, compact = false }: { g: Group; v: string; compact?: boolean }) {
  const t = useT();
  const term = termOf(g, v);
  if (!term) return <span className="mono-value s1-raw" data-group={g} data-value={v}>{v}</span>;
  const tone = toneOf(g, v);
  if (tone === "neutral") return <span className="s1-word" data-group={g} data-value={v} data-term={term}>{t(term)}</span>;
  if (tone === "absent") return <NotEvaluable reason={v} term={term} compact={compact} />;
  if (tone === "dispatch") return <DispatchMark compact={compact} />;
  return <Verdict tone={tone} term={term} compact={compact} data={{ group: g, value: v }} />;
}

/** S₀ term maps reused for the values both layers share (stage, direction, aggregation, metric, relation, case subset). */
const S0 = { stage: TermMaps.TERM_StageName, dir: TermMaps.TERM_SweepDirection, agg: TermMaps.TERM_Aggregation, metric: TermMaps.TERM_MetricId,
  relation: TermMaps.TERM_EvaluatedRelation, subset: TermMaps.TERM_CaseSubset } as const;
export function S0Word({ g, v }: { g: keyof typeof S0; v: string }) {
  const t = useT();
  const term = (S0[g] as Readonly<Record<string, TermKey>>)[v];
  return term ? <span className="s1-word" data-group={g} data-value={v} data-term={term}>{t(term)}</span>
    : <span className="mono-value s1-raw" data-group={g} data-value={v}>{v}</span>;
}
