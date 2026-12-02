// S₁.2 03.2 — data studio: generic data selection. Way A: customer source → mapping (+ preview) → intake. Way B: the
// definition library (7 kinds) → validate, freeze, retire → Θ preview → dataset snapshot. All previews are previews.
import { useState } from "react";
import { awaitJob, fileToBase64, useS1, useS1Command, useS1Invalidate, useS1Job, type DefinitionKindInfo, type JobAnswer, type DefinitionRow, type IntakeView,
  type Listed, type MappingPreview, type SnapshotView, type SourceAnswer, type ThetaPreview, type VersionedId } from "../../access";
import { useT } from "../../language";
import { IdText, MaturityRing, OriginSeal, OwnerSeal, PreviewFrame, RunRhythm } from "../../semiontics";
import { studioUrl, useSession, type StudioKey } from "../../session";
import { Btn, ErrorNote, HashRef, KV, Pending, RationalText, Section } from "./parts";
import { Word } from "./words";
import { SchemaForm, type Draft, type RefOption } from "./SchemaForm";

type Selection = Readonly<Record<string, VersionedId>>;

// ---- way A ---------------------------------------------------------------------------------------------------------
interface ParserInfo { format_id: string; label: string }
function useFormats(): RefOption[] {
  const p = useS1<ParserInfo[]>("/s1/data/parsers");
  return (p.data ?? []).map((x) => ({ value: x.format_id, label: `${x.label} (${x.format_id})` }));
}

function SourceUpload({ onSource }: { onSource: (s: SourceAnswer) => void }) {
  const t = useT();
  const formats = useFormats();
  const [draft, setDraft] = useState<Draft>({ format: "json", origin: "CUSTOMER" });
  const [file, setFile] = useState<File | null>(null);
  const cmd = useS1Command<SourceAnswer>();
  return (
    <div className="stack" data-part="source">
      <label className="s1-field"><span className="s1-field-label" data-term="s1.data.file">{t("s1.data.file")}</span>
        <input type="file" accept="application/json,.json" onChange={(e) => setFile(e.target.files?.[0] ?? null)} /></label>
      <SchemaForm schemaRef="contract/source" value={draft} onChange={setDraft} omit={["body_b64"]} options={{ format: formats }} />
      <div className="row"><Btn term="s1.data.upload" primary disabled={!file || cmd.pending} onClick={async () => {
        if (!file) return;
        const r = await cmd.run("/s1/data/sources", { ...draft, body_b64: await fileToBase64(file) });
        if (r) onSource(r);
      }} /></div>
      <ErrorNote error={cmd.error} />
    </div>
  );
}

function MappingWork({ sources }: { sources: readonly SourceAnswer[] }) {
  const t = useT();
  const formats = useFormats();
  const maps = useS1<Listed<{ label: string; targets: string[] }>[]>("/s1/data/mappings");
  const [draft, setDraft] = useState<Draft>({ source_format: "json" });
  const [src, setSrc] = useState<string>("");
  const [map, setMap] = useState<string>("");
  const save = useS1Command<{ id: VersionedId }>();
  const preview = useS1Command<MappingPreview>();
  const intake = useS1Command<JobAnswer<{ intake: { status: string } }> & { intake_id: string }>();
  const [running, setRunning] = useState(false);
  const intakeId = intake.result?.intake_id ?? null;
  const events = useS1<IntakeView>(intakeId ? `/s1/data/intakes/${intakeId}` : null, running ? 800 : false);
  const mapping = (maps.data ?? []).find((m) => m.id === map);
  const invalidate = useS1Invalidate();
  return (
    <div className="stack" data-part="mapping">
      <SchemaForm schemaRef="contract/mapping_spec" value={draft} onChange={setDraft} options={{ source_format: formats }} />
      <div className="row"><Btn term="s1.save_revision" primary disabled={save.pending} onClick={() => void save.run("/s1/data/mappings", draft)} /></div>
      <ErrorNote error={save.error} />
      <div className="row">
        <label className="s1-field"><span className="s1-field-label" data-term="s1.data.source">{t("s1.data.source")}</span>
          <select value={src} onChange={(e) => setSrc(e.target.value)}>
            <option value="">{t("s1.form.unset")}</option>
            {sources.map((s) => <option key={s.source} value={s.source}>{`${s.label} · ${s.origin} · ${s.source}`}</option>)}
          </select></label>
        <label className="s1-field"><span className="s1-field-label" data-term="s1.data.mapping">{t("s1.data.mapping")}</span>
          <select value={map} onChange={(e) => setMap(e.target.value)}>
            <option value="">{t("s1.form.unset")}</option>
            {(maps.data ?? []).map((m) => <option key={m.id} value={m.id}>{`${m.latest.label} · ${m.id} r${m.latest.id.revision}`}</option>)}
          </select></label>
      </div>
      <div className="row">
        <Btn term="s1.data.preview_mapping" disabled={!src || !map || preview.pending}
          onClick={() => void preview.run(`/s1/data/mappings/${map}/preview`, { source: src })} />
        <Btn term="s1.data.intake" primary disabled={!src || !mapping || intake.pending || running} onClick={async () => {
          if (!mapping) return;
          // the intake answers with its id at once (202); its events are read until the job is terminal (14.1)
          const a = await intake.run("/s1/data/intakes", { source: src, mapping: mapping.latest.id });
          if (!a) return;
          setRunning(true);
          await awaitJob(a).catch(() => null);
          setRunning(false); invalidate();
        }} />
      </div>
      {preview.pending ? <Pending label="s1.data.previewing" /> : null}
      <ErrorNote error={preview.error ?? intake.error} />
      {preview.result ? (
        <PreviewFrame>
          <table className="data s1-dispositions"><tbody>
            {preview.result.dispositions.map(([path, d]) => <tr key={path} data-disposition={d}><td className="mono-value">{path}</td><td><Word g="disposition" v={d} /></td></tr>)}
          </tbody></table>
          <pre className="mono-value s1-json-view">{JSON.stringify(preview.result.canonical, null, 2)}</pre>
        </PreviewFrame>
      ) : null}
      {intakeId ? (
        <div className="row" data-part="intake-events"><IdText>{intakeId}</IdText>
          {(events.data?.events ?? []).map((e, i) => <span key={`${e.status}-${i}`} className="s1-intake-step" data-intake-status={e.status}><Word g="intake" v={e.status} /></span>)}</div>
      ) : null}
    </div>
  );
}

// ---- way B ---------------------------------------------------------------------------------------------------------
function KindCard({ kind, rows, sel, onSelect }: { kind: DefinitionKindInfo; rows: DefinitionRow[]; sel: Selection;
  onSelect: (kind: string, v: VersionedId) => void }) {
  const t = useT();
  const validate = useS1Job<{ report: { status: string } }>();
  const cmd = useS1Command<unknown>();
  const bases: Record<string, VersionedId> = {};
  for (const d of kind.depends_on) { const b = sel[d.kind]; if (b) bases[d.kind] = b; }
  return (
    <div className="s1-kind" data-kind={kind.kind}>
      <header className="row"><span className="s1-kind-name"><Word g="kind" v={kind.kind} /></span>
        {kind.depends_on.map((d) => (
          <span key={d.kind} className="s1-dep secondary" data-binding={d.binding}><Word g="binding" v={d.binding} /> <Word g="kind" v={d.kind} /></span>
        ))}</header>
      <table className="data s1-list"><tbody>
        {rows.flatMap((d) => d.revisions.map((r) => {
          const v: VersionedId = { id: d.id, revision: r.revision };
          const chosen = sel[kind.kind]?.id === d.id && sel[kind.kind]?.revision === r.revision;
          return (
            <tr key={`${d.id}-${r.revision}`} data-definition={d.id} data-revision={r.revision} aria-selected={chosen}>
              <td><IdText>{`${d.id} r${r.revision}`}</IdText></td><td><MaturityRing status={r.status} /></td>
              <td><OriginSeal origin={r.origin} /></td><td className="secondary"><Word g="derivation" v={r.derivation} /></td>
              <td className="row">
                <button type="button" className="chip" aria-pressed={chosen} data-term="s1.data.choose" onClick={() => onSelect(kind.kind, v)}>{t("s1.data.choose")}</button>
                <button type="button" className="chip" data-term="s1.data.validate" disabled={validate.pending}
                  onClick={() => void validate.run(`/s1/data/definitions/${kind.kind}/${d.id}/validate`, { bases, revision: r.revision })}>{t("s1.data.validate")}</button>
                <button type="button" className="chip" data-term="s1.data.freeze"
                  onClick={() => void cmd.run(`/s1/data/definitions/${kind.kind}/${d.id}/freeze`, { revision: r.revision })}>{t("s1.data.freeze")}</button>
                <button type="button" className="chip" data-term="s1.data.retire"
                  onClick={() => void cmd.run(`/s1/data/definitions/${kind.kind}/${d.id}/retire`, { revision: r.revision })}>{t("s1.data.retire")}</button>
              </td>
            </tr>
          );
        }))}
      </tbody></table>
      {validate.pending ? <Pending label="s1.data.validating" /> : null}
      {validate.state ? <RunRhythm state={validate.state} /> : null}
      <ErrorNote error={validate.error ?? cmd.error} />
    </div>
  );
}

function Library({ sel, onSelect }: { sel: Selection; onSelect: (kind: string, v: VersionedId) => void }) {
  const t = useT();
  const kinds = useS1<DefinitionKindInfo[]>("/s1/data/definitions/kinds");
  const defs = useS1<DefinitionRow[]>("/s1/data/definitions");
  const [draft, setDraft] = useState<Draft>({});
  const cmd = useS1Command<{ id: VersionedId }>();
  const kindOpts: RefOption[] = (kinds.data ?? []).map((k) => ({ value: k.kind, label: k.kind }));
  return (
    <div className="stack" data-part="library">
      <p className="secondary" data-term="s1.data.derive_hint">{t("s1.data.derive_hint")}</p>
      <SchemaForm schemaRef="contract/definition" value={draft} onChange={setDraft} options={{ kind: kindOpts }} />
      <div className="row"><Btn term="s1.data.create" primary disabled={cmd.pending} onClick={() => void cmd.run("/s1/data/definitions", draft)} /></div>
      <ErrorNote error={cmd.error} />
      {(kinds.data ?? []).map((k) => (
        <KindCard key={k.kind} kind={k} rows={(defs.data ?? []).filter((d) => d.kind === k.kind)} sel={sel} onSelect={onSelect} />
      ))}
    </div>
  );
}

function Theta({ sel }: { sel: Selection }) {
  const t = useT();
  const pv = useS1Command<ThetaPreview>();
  const r = pv.result;
  return (
    <div className="stack" data-part="theta">
      <div className="row"><Btn term="s1.data.theta" primary disabled={pv.pending}
        onClick={() => void pv.run("/s1/data/theta-preview", { definitions: sel })} /></div>
      {pv.pending ? <Pending label="s1.data.theta_pending" /> : null}
      <ErrorNote error={pv.error} />
      {r ? (
        <PreviewFrame limits={r.limits ? t("s1.data.limits", { nodes: r.limits.max_nodes, ticks: r.limits.max_ticks }) : null}>
          <div className="row"><KV k="s1.data.visible_nodes"><span className="mono-value">{r.visible_nodes.length}</span></KV>
            <KV k="s1.data.observable_attributes"><span className="mono-value">{r.observable_attributes}</span></KV>
            <KV k="s1.data.target_validity"><span data-validity={r.target_validity}><Word g="validity" v={r.target_validity} /></span></KV></div>
          <table className="data s1-theta"><thead><tr>
            <th data-term="s1.data.tick">{t("s1.data.tick")}</th><th data-term="s1.data.known">{t("s1.data.known")}</th>
            <th data-term="s1.data.unknown">{t("s1.data.unknown")}</th><th data-term="s1.data.na">{t("s1.data.na")}</th>
            <th data-term="s1.data.bundle">{t("s1.data.bundle")}</th><th data-term="s1.data.m06">{t("s1.data.m06")}</th></tr></thead>
            <tbody>{r.ticks.map((x) => (
              <tr key={x.tick} data-tick={x.tick}><td className="mono-value">{x.tick}</td><td className="mono-value">{x.known}</td>
                <td className="mono-value">{x.unknown}</td><td className="mono-value">{x.not_applicable}</td><td><Word g="bundle" v={x.bundle} /></td>
                <td>{x.m06_projection_n !== null && x.m06_projection_d !== null ? <RationalText r={{ n: x.m06_projection_n, d: x.m06_projection_d }} /> : null}</td></tr>
            ))}</tbody></table>
        </PreviewFrame>
      ) : null}
    </div>
  );
}

function Snapshot({ k, sel }: { k: StudioKey; sel: Selection }) {
  const t = useT();
  const { goUrl } = useSession();
  const [label, setLabel] = useState("");
  const job = useS1Job<{ snapshot: SnapshotView }>();
  const snap = useS1<{ use_view: { origin: string; definition_status_ok: boolean } }>(k.snapshot ? `/s1/data/snapshots/${k.snapshot}` : null);
  return (
    <div className="stack" data-part="snapshot">
      <div className="row">
        <label className="s1-field"><span className="s1-field-label" data-term="s1.f.label">{t("s1.f.label")}</span>
          <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} /></label>
        <Btn term="s1.data.snapshot" primary disabled={job.pending || !label} onClick={async () => {
          // content-addressed: the same definitions give the same snapshot hash (also the recovery path, I-3)
          const out = await job.run("/s1/data/snapshots", { label, definitions: sel });
          const h = out?.result?.snapshot.snapshot_hash;
          if (h) goUrl(studioUrl({ ...k, snapshot: h }));
        }} />
      </div>
      {job.pending ? <Pending label="s1.data.snapshotting" /> : null}
      <ErrorNote error={job.error} />
      {k.snapshot ? (
        <div className="stack s1-snapshot" data-snapshot={k.snapshot}>
          <div className="row"><OwnerSeal><span data-term="s1.data.snapshot_frozen">{t("s1.data.snapshot_frozen")}</span></OwnerSeal>
            <HashRef value={k.snapshot} />{snap.data ? <OriginSeal origin={snap.data.use_view.origin} /> : null}</div>
          <a className="btn s1-primary" href={studioUrl({ ...k, studio: "run" })} data-action="to-run" data-term="s1.to_run">{t("s1.to_run")}</a>
        </div>
      ) : null}
    </div>
  );
}

export function DataStudio({ k }: { k: StudioKey }) {
  const [sources, setSources] = useState<SourceAnswer[]>([]);
  const [sel, setSel] = useState<Record<string, VersionedId>>({});
  return (
    <div className="s1-studio grid-2" data-studio="data">
      <div className="stack">
        <Section title="s1.data.way_a"><SourceUpload onSource={(s) => setSources([...sources, s])} /><MappingWork sources={sources} /></Section>
        <Section title="s1.data.selection">
          <ul className="plain s1-selection">{Object.entries(sel).map(([kind, v]) => <li key={kind} data-selected-kind={kind}><Word g="kind" v={kind} /> <IdText>{`${v.id} r${v.revision}`}</IdText></li>)}</ul>
          <Theta sel={sel} />
          <Snapshot k={k} sel={sel} />
        </Section>
      </div>
      <Section title="s1.data.way_b"><Library sel={sel} onSelect={(kind, v) => setSel({ ...sel, [kind]: v })} /></Section>
    </div>
  );
}
