// S₁.2 03.1 — AI studio: generic AI selection. Building blocks from the registered provider plugins (presets are form
// data, every value editable), secrets straight into the vault, a sealed binding and its readiness R0–R4 (a preview).
import { useState } from "react";
import { useS1, useS1Command, type Binding, type BindingReadiness, type CredentialEntry, type EngineProfile, type Listed,
  type ModelConfig, type ParameterSet, type PluginInfo, type ProviderConfig, type VersionedId } from "../../access";
import { useT, type TermKey } from "../../language";
import { IdText, OwnerSeal, PreviewFrame } from "../../semiontics";
import { studioUrl, useSession, type StudioKey } from "../../session";
import { Btn, ErrorNote, KV, Section, StateDot } from "./parts";
import { SchemaForm, type Draft, type RefOption } from "./SchemaForm";

type Tab = "providers" | "credentials" | "models" | "parameters" | "profiles";
const TABS: readonly { id: Tab; term: TermKey }[] = [
  { id: "providers", term: "s1.ai.providers" }, { id: "credentials", term: "s1.ai.credentials" }, { id: "models", term: "s1.ai.models" },
  { id: "parameters", term: "s1.ai.parameters" }, { id: "profiles", term: "s1.ai.profiles" },
];

const vidLabel = (v: VersionedId, label: string) => `${label} · ${v.id} r${v.revision}`;

/** A stored revision as the start of the next one: only the fields the input form declares (no server fields). */
const PROVIDER_INPUT = ["label", "family_id", "endpoint", "endpoint_class", "auth_scheme", "auth_header_name", "settings",
  "customer_data_allowed", "rate_limit_rpm", "rate_limit_tpm"] as const;
function nextRevision(id: string, latest: Readonly<Record<string, unknown>>): Draft {
  const d: Draft = { id };
  for (const k of PROVIDER_INPUT) if (latest[k] !== null && latest[k] !== undefined) d[k] = latest[k];
  return d;
}

export function useAiCatalog() {
  return {
    plugins: useS1<PluginInfo[]>("/s1/ai/plugins"),
    providers: useS1<Listed<ProviderConfig>[]>("/s1/ai/providers"),
    models: useS1<Listed<ModelConfig>[]>("/s1/ai/models"),
    params: useS1<Listed<ParameterSet>[]>("/s1/ai/parameter-sets"),
    profiles: useS1<Listed<EngineProfile>[]>("/s1/ai/profiles"),
    creds: useS1<CredentialEntry[]>("/s1/ai/credentials"),
  };
}

function ProvidersTab() {
  const t = useT();
  const { plugins, providers, creds } = useAiCatalog();
  const activeCred = (pid: string) => (creds.data ?? []).find((c) => c.versions.some((v) => v.provider === pid && v.status === "ACTIVE"))?.id ?? null;
  const [draft, setDraft] = useState<Draft>({});
  const cmd = useS1Command<{ id: VersionedId }>();
  const probe = useS1Command<{ state: string; reasons: string[]; models?: string[] }>();
  const families: RefOption[] = (plugins.data ?? []).map((p) => ({ value: p.family_id, label: `${p.label} (${p.family_id})` }));
  return (
    <div className="stack">
      <div className="row" data-part="presets">
        <span className="secondary" data-term="s1.ai.presets">{t("s1.ai.presets")}</span>
        {(plugins.data ?? []).flatMap((p) => p.presets.map((x) => (
          <button key={x.preset_id} type="button" className="chip" data-preset={x.preset_id}
            onClick={() => setDraft({ ...x.provider })}>{x.label}</button>
        )))}
      </div>
      <SchemaForm schemaRef="contract/provider_config" value={draft} onChange={setDraft} options={{ family_id: families }} />
      <div className="row">
        <Btn term="s1.save_revision" primary disabled={cmd.pending} onClick={() => void cmd.run("/s1/ai/providers", draft)} />
        {cmd.result ? <IdText>{cmd.result.id.id}</IdText> : null}
      </div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-list">
        <tbody>
          {(providers.data ?? []).map((p) => (
            <tr key={p.id} data-provider={p.id}>
              <td>{p.latest.label}</td><td><IdText>{vidLabel(p.latest.id, p.latest.family_id)}</IdText></td>
              <td className="mono-value">{p.latest.endpoint}</td>
              <td data-term={p.latest.customer_data_allowed ? "s1.ai.customer_on" : "s1.ai.customer_off"}>
                {t(p.latest.customer_data_allowed ? "s1.ai.customer_on" : "s1.ai.customer_off")}</td>
              <td><button type="button" className="chip" data-term="s1.ai.probe"
                onClick={() => void probe.run(`/s1/ai/providers/${p.id}/probe`, activeCred(p.id) ? { credential: activeCred(p.id) } : {})}>{t("s1.ai.probe")}</button></td>
              <td><button type="button" className="chip" data-term="s1.new_revision" onClick={() => setDraft(nextRevision(p.id, p.latest as unknown as Record<string, unknown>))}>{t("s1.new_revision")}</button></td>
            </tr>
          ))}
        </tbody>
      </table>
      {probe.result ? (
        <PreviewFrame>
          <div className="row"><StateDot rhythm={probe.result.state === "READY" ? "calm" : "halt"} /><span className="mono-value">{probe.result.state}</span>
            <span>{probe.result.reasons.join(" · ")}</span><span className="secondary">{(probe.result.models ?? []).length ? t("s1.ai.models_listed", { n: (probe.result.models ?? []).length }) : null}</span></div>
        </PreviewFrame>
      ) : null}
      <ErrorNote error={probe.error} />
    </div>
  );
}

function CredentialsTab() {
  const t = useT();
  const { providers, creds } = useAiCatalog();
  const [draft, setDraft] = useState<Draft>({});
  const [rotate, setRotate] = useState<Record<string, string>>({});
  const cmd = useS1Command<{ id: string }>();
  const provs: RefOption[] = (providers.data ?? []).map((p) => ({ value: p.id, label: `${p.latest.label} (${p.id})` }));
  return (
    <div className="stack">
      <SchemaForm schemaRef="contract/credential" value={draft} onChange={setDraft} options={{ provider: provs }} />
      <div className="row">
        <Btn term="s1.ai.store_secret" primary disabled={cmd.pending} onClick={async () => {
          const r = await cmd.run("/s1/ai/credentials", draft);
          if (r) setDraft({}); // the secret leaves the page right after the request (INV-17)
        }} />
        <span className="secondary" data-term="s1.ai.secret_note">{t("s1.ai.secret_note")}</span>
      </div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-list">
        <tbody>
          {(creds.data ?? []).flatMap((c) => c.versions.slice(-1).map((v) => (
            <tr key={c.id} data-credential={c.id}>
              <td>{v.alias}</td><td><IdText>{c.id}</IdText></td><td><IdText>{v.provider}</IdText></td>
              <td className="mono-value">{`v${v.secret_version}`}</td><td data-status={v.status}>{v.status}</td>
              <td><input type="password" autoComplete="off" aria-label={t("s1.ai.new_secret")} value={rotate[c.id] ?? ""}
                onChange={(e) => setRotate({ ...rotate, [c.id]: e.target.value })} /></td>
              <td><button type="button" className="chip" data-term="s1.ai.rotate" onClick={async () => {
                const r = await cmd.run(`/s1/ai/credentials/${c.id}/rotate`, { secret: rotate[c.id] ?? "" });
                if (r) setRotate({ ...rotate, [c.id]: "" });
              }}>{t("s1.ai.rotate")}</button></td>
              <td><button type="button" className="chip" data-term="s1.ai.revoke"
                onClick={() => void cmd.run(`/s1/ai/credentials/${c.id}/revoke`, {})}>{t("s1.ai.revoke")}</button></td>
            </tr>
          )))}
        </tbody>
      </table>
    </div>
  );
}

function ModelsTab() {
  const { providers, models } = useAiCatalog();
  const [draft, setDraft] = useState<Draft>({});
  const cmd = useS1Command<{ id: VersionedId }>();
  const provs: RefOption[] = (providers.data ?? []).map((p) => ({ value: p.latest.id, label: vidLabel(p.latest.id, p.latest.label) }));
  return (
    <div className="stack">
      <SchemaForm schemaRef="contract/model_config" value={draft} onChange={setDraft} options={{ provider: provs }} />
      <div className="row"><Btn term="s1.save_revision" primary disabled={cmd.pending} onClick={() => void cmd.run("/s1/ai/models", draft)} /></div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-list"><tbody>
        {(models.data ?? []).map((m) => (
          <tr key={m.id} data-model={m.id}><td>{m.latest.label}</td><td className="mono-value">{m.latest.model_id}</td>
            <td>{m.latest.pinning}</td><td><IdText>{vidLabel(m.latest.id, m.latest.provider.id)}</IdText></td></tr>
        ))}
      </tbody></table>
    </div>
  );
}

function ParametersTab() {
  const t = useT();
  const { plugins, params } = useAiCatalog();
  const [draft, setDraft] = useState<Draft>({});
  const [values, setValues] = useState<Draft>({});
  const cmd = useS1Command<{ id: VersionedId }>();
  const families: RefOption[] = (plugins.data ?? []).map((p) => ({ value: p.family_id, label: p.label }));
  const fam = (plugins.data ?? []).find((p) => p.family_id === draft["family_id"]);
  return (
    <div className="stack">
      <SchemaForm schemaRef="contract/parameter_set" value={draft} onChange={setDraft} options={{ family_id: families }} omit={["values"]} />
      {fam ? (<>
        <p className="secondary" data-term="s1.ai.params_unset">{t("s1.ai.params_unset")}</p>
        <SchemaForm schemaRef={fam.schemas.parameters} value={values} onChange={setValues} />
      </>) : null}
      <div className="row"><Btn term="s1.save_revision" primary disabled={cmd.pending || !fam}
        onClick={() => void cmd.run("/s1/ai/parameter-sets", { ...draft, values })} /></div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-list"><tbody>
        {(params.data ?? []).map((p) => (
          <tr key={p.id} data-parameters={p.id}><td>{p.latest.label}</td><td>{p.latest.family_id}</td>
            <td className="mono-value">{JSON.stringify(p.latest.values)}</td></tr>
        ))}
      </tbody></table>
    </div>
  );
}

function ProfilesTab() {
  const { profiles } = useAiCatalog();
  const [draft, setDraft] = useState<Draft>({});
  const cmd = useS1Command<{ id: VersionedId }>();
  return (
    <div className="stack">
      <SchemaForm schemaRef="contract/engine_profile" value={draft} onChange={setDraft} />
      <div className="row"><Btn term="s1.save_revision" primary disabled={cmd.pending} onClick={() => void cmd.run("/s1/ai/profiles", draft)} /></div>
      <ErrorNote error={cmd.error} />
      <table className="data s1-list"><tbody>
        {(profiles.data ?? []).map((p) => (
          <tr key={p.id} data-profile={p.id}><td>{p.latest.purpose}</td><td>{p.latest.text_policy}</td><td><IdText>{p.id}</IdText></td></tr>
        ))}
      </tbody></table>
    </div>
  );
}

const LEVEL_TERM: Readonly<Record<string, TermKey>> = {
  R0: "s1.ai.r0", R1: "s1.ai.r1", R2: "s1.ai.r2", R3: "s1.ai.r3", R4: "s1.ai.r4",
};
const LEVEL_RHYTHM: Readonly<Record<string, "calm" | "halt" | "still" | "beacon">> = {
  READY: "calm", NOT_READY: "halt", NOT_EVALUATED: "still", UNKNOWN: "beacon",
};

/** Readiness ladder R0–R4 of a sealed binding — a preview, never a permit. */
export function ReadinessLadder({ hash }: { hash: string }) {
  const t = useT();
  const r = useS1<BindingReadiness>(`/s1/ai/bindings/${hash}/readiness`);
  return (
    <PreviewFrame>
      <ol className="s1-ladder" data-binding={hash}>
        {(r.data?.levels ?? []).map((l) => (
          <li key={l.level} data-level={l.level} data-state={l.state}>
            <span className="mono-value">{l.level}</span><span data-term={LEVEL_TERM[l.level]}>{t(LEVEL_TERM[l.level] ?? "s1.ai.r0")}</span>
            <span className="row"><StateDot rhythm={LEVEL_RHYTHM[l.state] ?? "still"} /><span className="mono-value">{l.state}</span></span>
            <span className="secondary">{(l.reasons ?? []).join(" · ")}</span>
          </li>
        ))}
      </ol>
      <ErrorNote error={r.error} />
    </PreviewFrame>
  );
}

function BindingSealer({ k }: { k: StudioKey }) {
  const t = useT();
  const { goUrl } = useSession();
  const { providers, models, params, profiles, creds } = useAiCatalog();
  const [sel, setSel] = useState<Draft>({});
  const cmd = useS1Command<Binding>();
  const prov = (providers.data ?? []).find((p) => JSON.stringify(p.latest.id) === JSON.stringify(sel["provider"]));
  const pid = prov?.id ?? null;
  const opts = {
    provider: (providers.data ?? []).map((p) => ({ value: p.latest.id, label: vidLabel(p.latest.id, p.latest.label) })),
    model: (models.data ?? []).filter((m) => m.latest.provider.id === pid).map((m) => ({ value: m.latest.id, label: vidLabel(m.latest.id, m.latest.label) })),
    parameters: (params.data ?? []).filter((p) => p.latest.family_id === prov?.latest.family_id).map((p) => ({ value: p.latest.id, label: vidLabel(p.latest.id, p.latest.label) })),
    profile: (profiles.data ?? []).map((p) => ({ value: p.latest.id, label: vidLabel(p.latest.id, p.latest.purpose) })),
    credential: (creds.data ?? []).filter((c) => c.versions.some((v) => v.provider === pid && v.status === "ACTIVE")).map((c) => ({ value: c.id, label: c.id })),
  };
  const seal = async () => {
    const r = await cmd.run("/s1/ai/bindings", sel);
    if (r && !k.bindings.includes(r.binding_hash)) goUrl(studioUrl({ ...k, bindings: [...k.bindings, r.binding_hash] }));
  };
  return (
    <div className="stack" data-part="binding-sealer">
      <SchemaForm schemaRef="contract/binding" value={sel} onChange={setSel} options={opts} />
      {prov ? (
        <KV k="s1.ai.customer_data">
          <span data-term={prov.latest.customer_data_allowed ? "s1.ai.customer_on" : "s1.ai.customer_off"}>
            {t(prov.latest.customer_data_allowed ? "s1.ai.customer_on" : "s1.ai.customer_off")}</span>
        </KV>
      ) : null}
      <div className="row"><Btn term="s1.ai.seal" primary disabled={cmd.pending} onClick={() => void seal()} /></div>
      <ErrorNote error={cmd.error} />
      {k.bindings.map((h) => (
        <div key={h} className="stack s1-binding" data-binding-hash={h}>
          <div className="row"><OwnerSeal><span data-term="s1.ai.sealed">{t("s1.ai.sealed")}</span></OwnerSeal><IdText>{h}</IdText>
            <button type="button" className="chip" data-term="s1.remove"
              onClick={() => goUrl(studioUrl({ ...k, bindings: k.bindings.filter((b) => b !== h) }))}>{t("s1.remove")}</button></div>
          <ReadinessLadder hash={h} />
        </div>
      ))}
      {k.bindings.length ? (
        <div className="row"><a className="btn s1-primary" href={studioUrl({ ...k, studio: "run" })} data-action="to-run" data-term="s1.to_run">{t("s1.to_run")}</a></div>
      ) : null}
    </div>
  );
}

export function AiStudio({ k }: { k: StudioKey }) {
  const t = useT();
  const [tab, setTab] = useState<Tab>("providers");
  return (
    <div className="s1-studio grid-2" data-studio="ai">
      <Section title="s1.ai.catalog">
        <div className="row" role="tablist">
          {TABS.map((x) => (
            <button key={x.id} type="button" role="tab" className="chip" aria-selected={tab === x.id} data-tab={x.id}
              onClick={() => setTab(x.id)} data-term={x.term}>{t(x.term)}</button>
          ))}
        </div>
        {tab === "providers" ? <ProvidersTab /> : null}
        {tab === "credentials" ? <CredentialsTab /> : null}
        {tab === "models" ? <ModelsTab /> : null}
        {tab === "parameters" ? <ParametersTab /> : null}
        {tab === "profiles" ? <ProfilesTab /> : null}
      </Section>
      <Section title="s1.ai.binding"><BindingSealer k={k} /></Section>
    </div>
  );
}
