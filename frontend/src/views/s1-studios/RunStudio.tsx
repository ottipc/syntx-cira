// S₁.2 03.3 — run & series studio: configuration → series (axes MODEL / PROFILE / THETA / REPLICATE) → preflight and
// estimate (calls and tokens only) → owner approval → start → monitor (slots, calls, reconcile, cancel, resume) →
// comparison matrix (controlled / identity / state / numeric apart, no ranking). Every value comes from the server.
import { useEffect, useState } from "react";
import { useS1, useS1Command, type ApprovalAnswer, type CallRow, type ComparisonGroup, type DefinitionRow, type Preflight,
  type RunEstimate, type SeriesAnswer, type SeriesComparison, type SeriesView, type StartAnswer, type SubjectStatus,
  type VersionedId } from "../../access";
import { useT, type TermKey } from "../../language";
import { DispatchMark, EligibilityMark, IdText, NotEvaluable, OriginSeal, OwnerSeal, PreviewFrame, RunRhythm } from "../../semiontics";
import { studioUrl, useSession, type StudioKey } from "../../session";
import { Btn, ErrorNote, KV, Pending, RationalText, S0Links, Section, SignedRational, StateDot } from "./parts";

const TERMINAL = new Set(["COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED", "INTERRUPTED"]);
const live = (s: string | undefined | null) => s !== undefined && s !== null && !TERMINAL.has(s);
const REPLICATES: readonly (readonly number[])[] = [[0, 1], [0, 1, 2], [0, 1, 2, 3, 4]];

interface AxisInfo { axis: string; varied_path: string; identity_claim: string }
interface SnapshotUse { use_view: { origin: string; definition_status_ok: boolean } }

// ---- 1 configuration -----------------------------------------------------------------------------------------------
function ConfigStep({ k }: { k: StudioKey }) {
  const t = useT();
  const { goUrl } = useSession();
  const [label, setLabel] = useState("");
  const [binding, setBinding] = useState(k.bindings[0] ?? "");
  const [ticks, setTicks] = useState("");
  const [stability, setStability] = useState("");
  const cmd = useS1Command<{ config: { config_hash: string } }>();
  const snap = useS1<SnapshotUse>(k.snapshot ? `/s1/data/snapshots/${k.snapshot}` : null);
  const parsedTicks = ticks.trim() ? ticks.split(/[\s,]+/).filter(Boolean).map(Number) : "ALL";
  const body = { label, snapshot: k.snapshot, adapter: binding ? "LIVE" : "FIXTURE", binding: binding || null,
    sweep_ticks: parsedTicks, stability_tick: stability.trim() ? Number(stability) : "DISABLED" };
  return (
    <div className="stack" data-part="config">
      <KV k="s1.run.snapshot">{k.snapshot ? <span className="row"><IdText>{k.snapshot}</IdText>
        {snap.data ? <OriginSeal origin={snap.data.use_view.origin} /> : null}</span>
        : <a href={studioUrl({ ...k, studio: "data" })} data-term="s1.run.need_snapshot">{t("s1.run.need_snapshot")}</a>}</KV>
      <label className="s1-field"><span className="s1-field-label" data-term="s1.f.label">{t("s1.f.label")}</span>
        <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} /></label>
      <label className="s1-field"><span className="s1-field-label" data-term="s1.f.binding">{t("s1.f.binding")}</span>
        <select value={binding} onChange={(e) => setBinding(e.target.value)}>
          <option value="">{t("s1.run.no_binding")}</option>
          {k.bindings.map((b) => <option key={b} value={b}>{b}</option>)}
        </select></label>
      {!k.bindings.length ? <a href={studioUrl({ ...k, studio: "ai" })} data-term="s1.run.need_binding">{t("s1.run.need_binding")}</a> : null}
      <label className="s1-field"><span className="s1-field-label" data-term="s1.f.sweep_ticks">{t("s1.f.sweep_ticks")}</span>
        <input type="text" inputMode="numeric" value={ticks} placeholder={t("s1.run.all_ticks")} onChange={(e) => setTicks(e.target.value)} /></label>
      <label className="s1-field"><span className="s1-field-label" data-term="s1.f.stability_tick">{t("s1.f.stability_tick")}</span>
        <input type="text" inputMode="numeric" value={stability} placeholder={t("s1.run.stability_off")} onChange={(e) => setStability(e.target.value)} /></label>
      <div className="row"><Btn term="s1.run.save_config" primary disabled={!k.snapshot || !label || cmd.pending} onClick={async () => {
        const r = await cmd.run("/s1/experiments/configs", body);
        if (r) goUrl(studioUrl({ ...k, config: r.config.config_hash }));
      }} />{k.config ? <IdText>{k.config}</IdText> : null}</div>
      <ErrorNote error={cmd.error} />
    </div>
  );
}

// ---- 2 series ------------------------------------------------------------------------------------------------------
function SeriesStep({ k }: { k: StudioKey }) {
  const t = useT();
  const { goUrl } = useSession();
  const axes = useS1<AxisInfo[]>("/s1/experiments/axes");
  const defs = useS1<DefinitionRow[]>("/s1/data/definitions");
  const [label, setLabel] = useState("");
  const [chosen, setChosen] = useState<Record<string, unknown[]>>({});
  const cmd = useS1Command<SeriesAnswer>();
  const thetas: VersionedId[] = (defs.data ?? []).filter((d) => d.kind === "OBSERVATION_CONFIG")
    .flatMap((d) => d.revisions.filter((r) => r.status === "FROZEN").map((r) => ({ id: d.id, revision: r.revision })));
  const toggle = (axis: string, v: unknown) => {
    const cur = chosen[axis] ?? [];
    const has = cur.some((x) => JSON.stringify(x) === JSON.stringify(v));
    const next = has ? cur.filter((x) => JSON.stringify(x) !== JSON.stringify(v)) : [...cur, v];
    const out = { ...chosen };
    if (next.length) out[axis] = next; else delete out[axis];
    setChosen(out);
  };
  const isOn = (axis: string, v: unknown) => (chosen[axis] ?? []).some((x) => JSON.stringify(x) === JSON.stringify(v));
  const valuesOf = (axis: string): { v: unknown; label: string }[] =>
    axis === "MODEL" || axis === "PROFILE" ? k.bindings.map((b) => ({ v: b, label: b }))
    : axis === "THETA" ? thetas.map((x) => ({ v: x, label: `${x.id} r${x.revision}` }))
    : [];
  return (
    <div className="stack" data-part="series">
      <label className="s1-field"><span className="s1-field-label" data-term="s1.f.label">{t("s1.f.label")}</span>
        <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} /></label>
      {(axes.data ?? []).map((a) => (
        <fieldset key={a.axis} className="s1-axis" data-axis={a.axis}>
          <legend><span className="mono-value">{a.axis}</span> <span className="secondary">{a.varied_path}</span></legend>
          {a.axis === "REPLICATE" ? (
            <div className="row">{REPLICATES.map((r) => (
              <button key={r.length} type="button" className="chip" aria-pressed={JSON.stringify(chosen["REPLICATE"]) === JSON.stringify(r)}
                data-replicates={r.length} onClick={() => setChosen((c) => {
                  const o = { ...c };
                  if (JSON.stringify(o["REPLICATE"]) === JSON.stringify(r)) delete o["REPLICATE"]; else o["REPLICATE"] = [...r];
                  return o;
                })}>{t("s1.run.replicates", { n: r.length })}</button>
            ))}</div>
          ) : (
            <div className="row">{valuesOf(a.axis).map((x) => (
              <label key={x.label} className="chip"><input type="checkbox" checked={isOn(a.axis, x.v)} onChange={() => toggle(a.axis, x.v)} />
                <IdText>{x.label}</IdText></label>
            ))}</div>
          )}
        </fieldset>
      ))}
      <div className="row"><Btn term="s1.run.plan_series" primary disabled={!k.config || !label || !Object.keys(chosen).length || cmd.pending}
        onClick={async () => {
          const r = await cmd.run("/s1/experiments/series", { label, base: k.config,
            axes: Object.entries(chosen).map(([axis, values]) => ({ axis, values })) });
          if (r) goUrl(studioUrl({ ...k, series: r.series.id.id }));
        }} />
        {cmd.result ? <span className="secondary">{t("s1.run.cells", { n: cmd.result.plan.cells.length })}</span> : null}</div>
      <ErrorNote error={cmd.error} />
    </div>
  );
}

// ---- 3 preflight, estimate, approval, start --------------------------------------------------------------------------
function EstimateView({ e }: { e: RunEstimate }) {
  return (
    <div className="row s1-estimate" data-estimate={e.kind}>
      <KV k="s1.run.planned_calls"><span className="mono-value">{e.planned_calls}</span></KV>
      <KV k="s1.run.max_calls"><span className="mono-value">{e.max_calls_with_retries}</span></KV>
      <KV k="s1.run.in_tokens"><span className="mono-value">{e.input_tokens_upper ?? "—"}</span></KV>
      <KV k="s1.run.out_tokens"><span className="mono-value">{e.output_tokens_upper ?? "—"}</span></KV>
    </div>
  );
}

function ApproveStart({ k, seriesVid }: { k: StudioKey; seriesVid: VersionedId | null }) {
  const t = useT();
  const pre = useS1Command<Preflight>();
  const est = useS1Command<RunEstimate>();
  const appr = useS1Command<ApprovalAnswer>();
  const start = useS1Command<StartAnswer>();
  const snap = useS1<SnapshotUse>(k.snapshot ? `/s1/data/snapshots/${k.snapshot}` : null);
  const customer = snap.data?.use_view.origin === "CUSTOMER";
  const [maxCalls, setMaxCalls] = useState("");
  const [maxOut, setMaxOut] = useState("");
  const [rationale, setRationale] = useState("");
  const [customerOk, setCustomerOk] = useState(false);
  const estimate = pre.result?.estimate ?? est.result;
  // the subject is fixed when the plan is checked: a series named in the URL is waited for, never swapped for its config
  const waiting = k.series !== null && seriesVid === null;
  const current = seriesVid ? { series: seriesVid } : { config: k.config };
  const [subject, setSubject] = useState<{ series: VersionedId } | { config: string | null } | null>(null);
  const isSeries = subject !== null && "series" in subject;
  const check = async () => {
    setSubject(current); appr.reset(); start.reset();
    const e = seriesVid ? (await pre.run(`/s1/experiments/series/${seriesVid.id}/preflight`, { revision: seriesVid.revision }))?.estimate
      : await est.run("/s1/experiments/estimate", current);
    // the approval form starts at the server's upper bounds; the owner may only narrow or confirm them
    if (e) { setMaxCalls(String(e.planned_calls)); setMaxOut(e.output_tokens_upper !== null ? String(e.output_tokens_upper) : ""); }
  };
  return (
    <div className="stack" data-part="approve">
      <div className="row"><Btn term="s1.run.preflight" disabled={waiting || pre.pending || est.pending || (!seriesVid && !k.config)} onClick={() => void check()} />
        {subject ? <span className="mono-value" data-subject={isSeries ? "series" : "config"}>{"series" in subject ? subject.series.id : subject.config}</span> : null}</div>
      {pre.pending || est.pending ? <Pending label="s1.run.checking" /> : null}
      <ErrorNote error={pre.error ?? est.error} />
      {pre.result ? (
        <PreviewFrame>
          <div className="row"><StateDot rhythm={pre.result.valid ? "calm" : "halt"} />
            <span className="mono-value">{t("s1.run.cells", { n: pre.result.cells })}</span>
            <span className="secondary">{pre.result.realization}</span></div>
          <table className="data s1-groups"><tbody>
            {pre.result.groups.map((g) => (
              <tr key={g.group_id} data-group={g.group_id}><td className="mono-value">{g.axis}</td><td>{g.cells.length}</td>
                <td data-ok={String(g.fixed_paths_equal)}>{g.fixed_paths_equal ? "=" : "≠"}</td><td>{g.identity_upper_bound}</td>
                <td className="secondary">{g.problems.join(" · ")}</td></tr>
            ))}
          </tbody></table>
          {pre.result.problems.length ? <ul className="plain">{pre.result.problems.map((p) => <li key={p} className="s1-field-error">{p}</li>)}</ul> : null}
        </PreviewFrame>
      ) : null}
      {estimate ? <PreviewFrame><EstimateView e={estimate} /></PreviewFrame> : null}
      {estimate ? (
        <div className="stack s1-approval">
          <div className="row">
            <label className="s1-field"><span className="s1-field-label" data-term="s1.f.max_calls">{t("s1.f.max_calls")}</span>
              <input type="text" inputMode="numeric" value={maxCalls} onChange={(e) => setMaxCalls(e.target.value)} /></label>
            <label className="s1-field"><span className="s1-field-label" data-term="s1.f.max_output_tokens_total">{t("s1.f.max_output_tokens_total")}</span>
              <input type="text" inputMode="numeric" value={maxOut} onChange={(e) => setMaxOut(e.target.value)} /></label>
          </div>
          {customer ? (
            <label className="row"><input type="checkbox" checked={customerOk} onChange={(e) => setCustomerOk(e.target.checked)} />
              <span data-term="s1.run.customer_release">{t("s1.run.customer_release")}</span></label>
          ) : null}
          <label className="s1-field"><span className="s1-field-label" data-term="s1.f.rationale">{t("s1.f.rationale")}</span>
            <textarea rows={2} value={rationale} onChange={(e) => setRationale(e.target.value)} /></label>
          <div className="row">
            <Btn term="s1.run.approve" primary disabled={!subject || !rationale.trim() || !maxCalls || !maxOut || appr.pending} onClick={() => void appr.run("/s1/experiments/approvals", {
              subject_kind: isSeries ? "series_definition" : "experiment_config", ...(subject && "series" in subject ? { series: subject.series } : { subject: subject?.config }),
              limits: { max_calls: Number(maxCalls), max_output_tokens_total: Number(maxOut) }, customer_data: customer && customerOk,
              decision: "APPROVED", rationale })} />
            <Btn term="s1.run.reject" disabled={!subject || !rationale.trim() || appr.pending} onClick={() => void appr.run("/s1/experiments/approvals", {
              subject_kind: isSeries ? "series_definition" : "experiment_config", ...(subject && "series" in subject ? { series: subject.series } : { subject: subject?.config }),
              limits: { max_calls: Number(maxCalls) || 1, max_output_tokens_total: Number(maxOut) || 1 },
              decision: "REJECTED", rationale })} />
          </div>
          <ErrorNote error={appr.error} />
        </div>
      ) : null}
      {appr.result ? (
        <div className="row s1-approved" data-approval={appr.result.approval.id}>
          <OwnerSeal><span data-term="s1.run.approved">{t("s1.run.approved")}</span></OwnerSeal><IdText>{appr.result.approval.id}</IdText>
          <Btn term="s1.run.start" primary disabled={start.pending || appr.result.approval.decision === "REJECTED"}
            onClick={() => void start.run("/s1/experiments/start", { ...subject, approval: appr.result?.approval.id })} />
        </div>
      ) : null}
      <ErrorNote error={start.error} />
      {start.result?.experiment_id ? <ExperimentMonitor exp={start.result.experiment_id} lang={k.lang} /> : null}
    </div>
  );
}

// ---- 4 monitor ----------------------------------------------------------------------------------------------------
function Calls({ exp, poll }: { exp: string; poll: number | false }) {
  const t = useT();
  const calls = useS1<CallRow[]>(`/s1/exec/calls?experiment_id=${encodeURIComponent(exp)}`, poll);
  const [note, setNote] = useState("");
  const rec = useS1Command<unknown>();
  return (
    <div className="stack" data-part="calls">
      <table className="data s1-calls"><tbody>
        {(calls.data ?? []).map((c) => (
          <tr key={c.call_event_id} data-call={c.call_event_id} data-call-state={c.state}>
            <td className="mono-value">{`t${c.call_key.tick} ${c.call_key.direction} a${c.call_key.attempt}·${c.call_key.transport_try}`}</td>
            <td>{c.state === "SENT_UNKNOWN" ? <DispatchMark /> : <span className="mono-value">{c.state}</span>}</td>
            <td className="secondary">{c.events.at(-1)?.reason ?? ""}</td>
            <td>{c.state === "SENT_UNKNOWN" ? (
              <span className="row">
                <input type="text" value={note} placeholder={t("s1.f.note")} aria-label={t("s1.f.note")} onChange={(e) => setNote(e.target.value)} />
                {(["MARK_NOT_SENT", "AUTHORIZE_RESEND", "ABANDON"] as const).map((a) => (
                  <button key={a} type="button" className="chip" disabled={!note.trim() || rec.pending} data-reconcile={a}
                    data-term={RECONCILE[a]} onClick={() => void rec.run(`/s1/exec/calls/${c.call_event_id}/reconcile`, { action: a, note })}>{t(RECONCILE[a])}</button>
                ))}
              </span>) : null}</td>
          </tr>
        ))}
      </tbody></table>
      <ErrorNote error={rec.error ?? calls.error} />
    </div>
  );
}
const RECONCILE: Readonly<Record<"MARK_NOT_SENT" | "AUTHORIZE_RESEND" | "ABANDON", TermKey>> = {
  MARK_NOT_SENT: "s1.rec.not_sent", AUTHORIZE_RESEND: "s1.rec.resend", ABANDON: "s1.rec.abandon",
};

function ExperimentMonitor({ exp, lang }: { exp: string; lang: "en" | "de" }) {
  const t = useT();
  const [poll, setPoll] = useState<number | false>(1500);
  const st = useS1<SubjectStatus>(`/s1/experiments/${exp}/status`, poll);
  const cmd = useS1Command<unknown>();
  const s = st.data;
  const done = s !== null && !live(s.status);
  useEffect(() => { if (done) setPoll(false); }, [done]);
  return (
    <div className="stack s1-monitor" data-experiment={exp} data-status={s?.status ?? "unknown"}>
      <div className="row">{s ? <RunRhythm state={s.status} /> : <Pending label="s1.loading" />}<S0Links experimentId={exp} lang={lang} /></div>
      {s ? (
        <ul className="plain s1-slots">{s.slots.map((x) => (
          <li key={`${x.slot.stage}-${x.slot.tick ?? "n"}-${x.slot.direction}-${String(x.slot.attempt)}`} data-slot={x.slot.stage} data-slot-status={x.status}>
            <span className="mono-value">{x.slot.stage}{x.slot.tick !== null ? ` t${x.slot.tick}` : ""}{x.slot.direction !== "NOT_APPLICABLE" ? ` ${x.slot.direction}` : ""}</span>
            <RunRhythm state={x.status} />{x.error ? <span className="secondary">{x.error.code}</span> : null}
          </li>
        ))}</ul>
      ) : null}
      <div className="row">
        {s && live(s.status) ? <Btn term="s1.run.cancel" disabled={cmd.pending} onClick={() => void cmd.run(`/s1/experiments/${exp}/cancel`, {})} /> : null}
        {s?.status === "INTERRUPTED" && s.job.job_id ? (
          <Btn term="s1.run.resume" primary disabled={cmd.pending} onClick={async () => { await cmd.run(`/s1/exec/jobs/${s.job.job_id}/resume`, {}); setPoll(1500); }} />
        ) : null}
      </div>
      <ErrorNote error={cmd.error ?? st.error} />
      <details><summary data-term="s1.run.calls">{t("s1.run.calls")}</summary><Calls exp={exp} poll={poll} /></details>
    </div>
  );
}

function SeriesMonitor({ k, view }: { k: StudioKey; view: SeriesView }) {
  const t = useT();
  const [open, setOpen] = useState<string | null>(null);
  const cmd = useS1Command<unknown>();
  return (
    <div className="stack" data-part="series-monitor" data-series-status={view.status}>
      <div className="row"><RunRhythm state={view.status} />
        {Object.entries(view.counts).map(([s, n]) => <span key={s} className="chip" data-count={s}>{`${s} ${n}`}</span>)}
        {live(view.status) ? <Btn term="s1.run.cancel" disabled={cmd.pending} onClick={() => void cmd.run(`/s1/experiments/${view.series.id.id}/cancel`, {})} /> : null}</div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-cells"><tbody>
        {view.cells.map((c) => (
          <tr key={c.cell_key} data-cell={c.cell_key} data-cell-state={c.state}>
            <td>{c.coordinates.map(([a, v]) => <span key={a} className="s1-coord"><span className="mono-value">{a}</span> <IdText>{v}</IdText></span>)}</td>
            <td><RunRhythm state={c.state} /></td>
            <td>{c.experiment_id ? (
              <button type="button" className="chip" aria-expanded={open === c.experiment_id} data-term="s1.run.open_cell"
                onClick={() => setOpen(open === c.experiment_id ? null : c.experiment_id)}>{t("s1.run.open_cell")}</button>) : null}</td>
          </tr>
        ))}
      </tbody></table>
      {open ? <ExperimentMonitor exp={open} lang={k.lang} /> : null}
    </div>
  );
}

// ---- 5 comparison -------------------------------------------------------------------------------------------------
function Matrix({ g }: { g: ComparisonGroup }) {
  const t = useT();
  return (
    <div className="s1-matrix" data-group={g.group_id} data-axis={g.axis}>
      <header className="row"><span className="mono-value">{g.axis}</span><span className="secondary">{t("s1.run.cells", { n: g.cells.length })}</span></header>
      <table className="data"><thead><tr>
        <th data-term="s1.cmp.metric">{t("s1.cmp.metric")}</th><th data-term="s1.cmp.pair">{t("s1.cmp.pair")}</th>
        <th data-term="s1.cmp.controlled">{t("s1.cmp.controlled")}</th><th data-term="s1.cmp.identity">{t("s1.cmp.identity")}</th>
        <th data-term="s1.cmp.left">{t("s1.cmp.left")}</th><th data-term="s1.cmp.right">{t("s1.cmp.right")}</th>
        <th data-term="s1.cmp.state">{t("s1.cmp.state")}</th><th data-term="s1.cmp.numeric">{t("s1.cmp.numeric")}</th>
      </tr></thead><tbody>
        {g.evidence.map((e, i) => (
          <tr key={`${e.left}-${e.right}-${e.left_point.metric_key.metric_id}-${e.left_point.metric_key.aggregation}-${i}`}
            data-metric={e.left_point.metric_key.metric_id} data-state-cmp={e.state_comparison} data-numeric-cmp={e.numeric_comparison}>
            <td className="mono-value">{`${e.left_point.metric_key.metric_id} · ${e.left_point.metric_key.aggregation}`}</td>
            <td><IdText>{e.left}</IdText> <IdText>{e.right}</IdText></td>
            <td className="mono-value">{e.controlled}</td><td className="mono-value">{e.identity}</td>
            <td>{e.left_point.value ? <RationalText r={e.left_point.value} /> : <NotEvaluable reason={e.left_point.state} />}<EligibilityMark eligibility={e.left_point.eligibility} /></td>
            <td>{e.right_point.value ? <RationalText r={e.right_point.value} /> : <NotEvaluable reason={e.right_point.state} />}<EligibilityMark eligibility={e.right_point.eligibility} /></td>
            <td className="mono-value">{e.state_comparison}</td>
            <td>{e.difference ? <SignedRational sign={e.difference.sign} magnitude={e.difference.magnitude} />
              : <NotEvaluable reason={e.reasons[0] ?? e.numeric_comparison} />}</td>
          </tr>
        ))}
      </tbody></table>
    </div>
  );
}

function Comparison({ series }: { series: string }) {
  const t = useT();
  const c = useS1<SeriesComparison>(`/s1/experiments/series/${series}/comparison`);
  if (c.pending) return <Pending label="s1.loading" />;
  return (
    <div className="stack" data-part="comparison">
      <p className="secondary" data-term="s1.cmp.no_ranking">{t("s1.cmp.no_ranking")}</p>
      <ErrorNote error={c.error} />
      {(c.data?.groups ?? []).map((g) => <Matrix key={g.group_id} g={g} />)}
    </div>
  );
}

// ---- studio -------------------------------------------------------------------------------------------------------
export function RunStudio({ k }: { k: StudioKey }) {
  const view = useS1<SeriesView>(k.series ? `/s1/experiments/series/${k.series}` : null, 1500);
  const v = view.data;
  const vid = v ? { id: v.series.id.id, revision: v.revisions.at(-1) ?? 0 } : null;
  return (
    <div className="s1-studio" data-studio="run">
      <div className="grid-2">
        <div className="stack">
          <Section title="s1.run.step_config"><ConfigStep k={k} /></Section>
          <Section title="s1.run.step_series"><SeriesStep k={k} /></Section>
        </div>
        <div className="stack">
          <Section title="s1.run.step_approve"><ApproveStart k={k} seriesVid={vid} /></Section>
          {v ? <Section title="s1.run.step_monitor"><SeriesMonitor k={k} view={v} /></Section> : null}
          <ErrorNote error={view.error} />
        </div>
      </div>
      {/* the comparison spans the whole room: pairs side by side need the width */}
      {v && !live(v.status) && v.status !== "NOT_STARTED" ? <Section title="s1.run.step_compare"><Comparison series={v.series.id.id} /></Section> : null}
    </div>
  );
}
