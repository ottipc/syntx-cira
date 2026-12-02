import type { ReactNode } from "react";
import { useT, type TermKey } from "../../language";
import { semAttrs } from "./_util";

// S₁.3 04/05 — signs of the S₁ studios (SEM-041…056). Values arrive from the server; the primitives only choose the sign.
// `compact`: the sign alone; its word stays its accessible name and tooltip.

function nameOf(compact: boolean, label: string): Record<string, string> {
  return compact ? { role: "img", "aria-label": label, title: label, "data-compact": "" } : {};
}

const RUN_TERM: Readonly<Record<string, TermKey>> = {
  COMPLETED: "s1.run.completed", PARTIAL: "s1.run.partial", RUNNING: "s1.run.running", QUEUED: "s1.run.queued",
  CREATED: "s1.run.queued", PLANNED: "s1.run.queued", SENT_UNKNOWN: "s1.run.sent_unknown", INTERRUPTED: "s1.run.interrupted",
  CANCELLED: "s1.run.cancelled", FAILED: "s1.run.failed", BLOCKED: "s1.run.blocked", NOT_APPLICABLE: "s1.run.na",
};
/** S₁.3 05: one rhythm per state (injective); FAILED and BLOCKED share the halt rhythm but keep their own word. */
const RHYTHM: Readonly<Record<string, string>> = {
  COMPLETED: "calm", PARTIAL: "split", RUNNING: "active", QUEUED: "active", CREATED: "active", PLANNED: "active",
  SENT_UNKNOWN: "beacon", INTERRUPTED: "paused", CANCELLED: "decayed", FAILED: "halt", BLOCKED: "halt", NOT_APPLICABLE: "still",
};

/** SEM-048 — run state with its rhythm signature. */
export function RunRhythm({ state }: { state: string }) {
  const t = useT();
  const term = RUN_TERM[state] ?? "s1.run.unknown";
  return (
    <span className="s1-run" data-state={state} data-rhythm={RHYTHM[state] ?? "still"} {...semAttrs("SEM-048", term)}>
      <span className="s1-run-dot" aria-hidden="true" /><span>{t(term)}</span>
    </span>
  );
}

/** SEM-041 — a send whose outcome is unknown; the owner reconciles it. */
export function DispatchMark({ compact = false }: { compact?: boolean }) {
  const t = useT();
  const label = t("s1.sem.dispatch");
  return (
    <span className="s1-dispatch" {...semAttrs("SEM-041", "s1.sem.dispatch")} {...nameOf(compact, label)}>
      <span aria-hidden="true">?</span>{compact ? null : label}
    </span>
  );
}

const MATURITY: Readonly<Record<string, TermKey>> = {
  DRAFT: "s1.mat.draft", VALID: "s1.mat.valid", REVIEW: "s1.mat.review", INVALID: "s1.mat.invalid", FROZEN: "s1.mat.frozen",
  STALE_BASE: "s1.mat.stale", RETIRED: "s1.mat.retired",
};
/** SEM-042 — maturity of a definition revision (configuration time). */
export function MaturityRing({ status }: { status: string }) {
  const t = useT();
  const term = MATURITY[status] ?? "s1.mat.draft";
  return <span className="s1-maturity" data-status={status} {...semAttrs("SEM-042", term)}>{t(term)}</span>;
}

/** SEM-043 — dataset origin, visible wherever it is inherited. */
export function OriginSeal({ origin }: { origin: string }) {
  const t = useT();
  const term: TermKey = origin === "CUSTOMER" ? "s1.origin.customer" : "s1.origin.synthetic";
  return <span className="s1-origin" data-origin={origin} {...semAttrs("SEM-043", term)}><span aria-hidden="true">◇</span>{t(term)}</span>;
}

/** SEM-044 — preview frame: never a permit, never stored; names the limits it was computed under. */
export function PreviewFrame({ limits, children }: { limits?: ReactNode; children: ReactNode }) {
  const t = useT();
  return (
    <section className="s1-preview" {...semAttrs("SEM-044", "s1.sem.preview")}>
      <header className="s1-preview-head"><span>{t("s1.sem.preview")}</span>{limits ? <span className="s1-preview-limits">{limits}</span> : null}</header>
      {children}
    </section>
  );
}

const ABSENT: Readonly<Record<string, TermKey>> = {
  ZERO_DENOMINATOR: "s1.absent.zero_den", INPUT_MISSING: "s1.absent.missing", ABSENT: "s1.absent.not_planned",
};
/** SEM-045 — a contrast that cannot be evaluated: never shown as 0. */
export function NotEvaluable({ reason, term: given, compact = false }: { reason: string; term?: TermKey; compact?: boolean }) {
  const t = useT();
  const term = given ?? ABSENT[reason] ?? "s1.absent.missing";
  return (
    <span className="s1-absent" data-reason={reason} {...semAttrs("SEM-045", term)} {...nameOf(compact, t(term))}>
      <span aria-hidden="true">∅</span>{compact ? null : t(term)}
    </span>
  );
}

const ELIG: Readonly<Record<string, TermKey>> = {
  ELIGIBLE: "s1.m10.eligible", ELIGIBLE_MEASUREMENT: "s1.m10.eligible", STATIC_REPRODUCTION: "s1.m10.static",
  LEGACY_ARITHMETIC_RESULT: "s1.m10.legacy", NOT_ELIGIBLE: "s1.m10.not",
};
/** SEM-046 — repeat-run (M10) evidence class. */
export function EligibilityMark({ eligibility, compact = false }: { eligibility: string; compact?: boolean }) {
  const t = useT();
  const term = ELIG[eligibility] ?? "s1.m10.not";
  return (
    <span className="s1-elig" data-elig={eligibility} {...semAttrs("SEM-046", term)} {...nameOf(compact, t(term))}>
      <span aria-hidden="true">✓</span>{compact ? null : t(term)}
    </span>
  );
}

/** SEM-047 — a decision taken by the owner (approval, freeze, reconcile). */
export function OwnerSeal({ children }: { children: ReactNode }) {
  return <span className="s1-owner" {...semAttrs("SEM-047", "s1.sem.owner")}><span aria-hidden="true">⚑</span>{children}</span>;
}

/** SEM-049…052, 056 — a server judgement as a node; the shape keeps the kinds of "no answer" apart. */
export type Tone = "ok" | "partial" | "halt" | "unknown" | "na";
const VERDICT: Readonly<Record<Tone, "SEM-049" | "SEM-050" | "SEM-051" | "SEM-052" | "SEM-056">> = {
  ok: "SEM-049", partial: "SEM-050", halt: "SEM-051", unknown: "SEM-052", na: "SEM-056",
};
export function Verdict({ tone, term, compact = false, data }: { tone: Tone; term: TermKey; compact?: boolean;
  data?: { group: string; value: string } }) {
  const t = useT();
  const label = t(term);
  return (
    <span className="s1-verdict" data-tone={tone} data-group={data?.group} data-value={data?.value} {...semAttrs(VERDICT[tone], term)}
      {...nameOf(compact, label)}>
      <span className="s1-vnode" aria-hidden="true" />{compact ? null : <span>{label}</span>}
    </span>
  );
}

/** SEM-053…055 — the subject of a studio in the S₀ space silhouettes (data □ actual, AI ⊡ reconstructed, run ○ ink). */
const STUDIO: Readonly<Record<string, readonly ["SEM-053" | "SEM-054" | "SEM-055", TermKey]>> = {
  data: ["SEM-053", "s1.sem.studio_data"], ai: ["SEM-054", "s1.sem.studio_ai"], run: ["SEM-055", "s1.sem.studio_run"],
};
export function StudioMark({ studio, size = "node" }: { studio: string; size?: "node" | "head" }) {
  const t = useT();
  const [id, term] = STUDIO[studio] ?? STUDIO.run!;
  return <span className="s1-studio-sign" data-studio-sign={studio} data-size={size} {...semAttrs(id, term)} {...nameOf(true, t(term))} />;
}
