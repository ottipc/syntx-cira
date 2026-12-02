// Shared parts of the three studios. Values, counts and states come from the server as they are (INV-24).
import { useState, type ReactNode } from "react";
import type { Rational, Recovery, S1Error } from "../../access";
import { useT, type TermKey } from "../../language";
import { IdText } from "../../semiontics";
import { benchUrl, sessionUrl, DEFAULT_SESSION } from "../../session";

const RECOVERY_TERM: Readonly<Record<Recovery, TermKey>> = {
  AUTHENTICATE: "s1.rec.authenticate", APPROVE_RUN: "s1.rec.approve", RELOAD: "s1.rec.reload", REDUCE_PREVIEW: "s1.rec.reduce",
  FIX_FIELD: "s1.rec.fix", PROVIDE_CREDENTIAL: "s1.rec.credential", WAIT_AND_RETRY: "s1.rec.wait", NOT_FOUND: "s1.rec.not_found",
  NONE: "s1.rec.none",
};

/** Server error with its code, message and the recovery the studio offers (S₁.2 01.1). */
export function ErrorNote({ error }: { error: S1Error | null }) {
  const t = useT();
  if (!error) return null;
  return (
    <div className="s1-error" role="alert" data-code={error.code} data-recovery={error.recovery}>
      <span className="mono-value">{error.code}</span>
      <span>{error.message}</span>
      <span className="secondary" data-term={RECOVERY_TERM[error.recovery]}>{t(RECOVERY_TERM[error.recovery])}</span>
    </div>
  );
}

/** Explicit pending state (S₁.2 I-4: the Θ preview may take seconds). */
export function Pending({ label }: { label: TermKey }) {
  const t = useT();
  return <p className="s1-pending" role="status" aria-live="polite" data-term={label}><span className="s1-pending-dot" aria-hidden="true" />{t(label)}</p>;
}

export function Section({ title, children, aside }: { title: TermKey; children: ReactNode; aside?: ReactNode }) {
  const t = useT();
  return (
    <section className="panel s1-section" data-section={title}>
      <header className="s1-section-head"><h2 className="section-title" data-term={title}>{t(title)}</h2>{aside}</header>
      {children}
    </section>
  );
}

export function Btn({ term, onClick, disabled, primary }: { term: TermKey; onClick: () => void; disabled?: boolean; primary?: boolean }) {
  const t = useT();
  return <button type="button" className={primary ? "btn s1-primary" : "btn"} disabled={disabled} onClick={onClick} data-term={term}>{t(term)}</button>;
}

/** Exact rational as delivered (no decimal rounding in the studios). */
export function RationalText({ r }: { r: Rational | null | undefined }) {
  if (!r) return null;
  return <span className="mono-value">{`${r.n}/${r.d}`}</span>;
}

const SIGN: Readonly<Record<string, string>> = { "-1": "−", "0": "±", "1": "+" };
/** Signed difference as delivered by the comparison (sign and exact magnitude). */
export function SignedRational({ sign, magnitude }: { sign: number; magnitude: Rational }) {
  return <span className="mono-value" data-sign={String(sign)}>{`${SIGN[String(sign)] ?? ""}${magnitude.n}/${magnitude.d}`}</span>;
}

/** One-click jump into the unchanged S₀ views and the living organism (S₁.2 I-4). */
export function S0Links({ experimentId, lang }: { experimentId: string; lang: "en" | "de" }) {
  const t = useT();
  const s = { ...DEFAULT_SESSION, experimentId, lang };
  return (
    <span className="s1-links">
      <IdText>{experimentId}</IdText>
      <a href={benchUrl(s) ?? "/"} data-action="open-bench" data-term="s1.open_bench">{t("s1.open_bench")}</a>
      <a href={sessionUrl(s)} data-action="open-analysis" data-term="s1.open_analysis">{t("s1.open_analysis")}</a>
    </span>
  );
}

export function KV({ k, children }: { k: TermKey; children: ReactNode }) {
  const t = useT();
  return <div className="s1-kv"><span className="secondary" data-term={k}>{t(k)}</span><span>{children}</span></div>;
}

/** A state dot without a word: the server's own state word stands next to it (readiness, probe, plan check). */
export function StateDot({ rhythm }: { rhythm: "calm" | "active" | "beacon" | "halt" | "still" }) {
  return <span className="s1-run" data-rhythm={rhythm}><span className="s1-run-dot" aria-hidden="true" /></span>;
}

const HASH = /^sha256:([0-9a-f]{64})$/;
/** Short form of a content hash for option labels and coordinates (the full value stays in the URL and the DOM). */
export function shortRef(v: string): string {
  const m = HASH.exec(v);
  return m ? `${m[1]!.slice(0, 6)}…${m[1]!.slice(-4)}` : v;
}

/** A content reference, reduced to its fingerprint; one click shows (and selects) the full reference. */
export function HashRef({ value, kind }: { value: string; kind?: TermKey }) {
  const t = useT();
  const [open, setOpen] = useState(false);
  if (!HASH.test(value)) return <IdText>{value}</IdText>;
  return (
    <span className="s1-ref" data-ref={value} data-open={open ? "" : undefined}>
      {kind ? <span className="s1-ref-kind" data-term={kind}>{t(kind)}</span> : null}
      <button type="button" className="s1-ref-hash" aria-expanded={open} title={open ? t("s1.ref.hide") : value}
        aria-label={`${t(open ? "s1.ref.hide" : "s1.ref.show")} ${value}`} onClick={() => setOpen(!open)}>
        <span className="s1-ref-algo" aria-hidden="true">#</span>{open ? value : shortRef(value)}
      </button>
    </span>
  );
}
