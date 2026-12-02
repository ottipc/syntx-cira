// S₁.2 / S₁.3 — studios render against a recorded /s1 API (shapes taken from the backend acceptance run), forms send
// only what the owner set, errors carry their recovery, the comparison keeps the server's order and shows the gaps.
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, cleanup, fireEvent, render } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../../src/App";
import { setToken } from "../../src/access";
import { SessionProvider, studioKey, studioUrl } from "../../src/session";
import { TERMS } from "../../src/language";
import { CASES } from "../helpers/register";

type J = any; // eslint-disable-line @typescript-eslint/no-explicit-any
const H = (c: string) => `sha256:${c.repeat(64)}`;
const BIND = H("a"), SNAP = H("b"), CFG = H("c");

const R: Record<string, J> = {
  "/health": { status: "ok", service_version: "1.1.0" },
  "/readiness": { status: "ready", checks: { store: true, owner_token_configured: true, vault_available: true, job_workers: 2, jobs_interrupted_on_start: 0 } },
  "/s1/ai/plugins": [{ family_id: "openai_compatible", version: "1.1.0", label: "OpenAI-compatible chat interface", capabilities: {},
    schemas: { config: "provider/openai_compatible/config", model: "provider/openai_compatible/model", parameters: "provider/openai_compatible/parameters" },
    presets: [{ preset_id: "openai", label: "OpenAI API", provider: { label: "OpenAI", family_id: "openai_compatible", endpoint: "https://api.openai.com/v1",
      endpoint_class: "PUBLIC_API", auth_scheme: "BEARER", settings: {} }, model: null, parameters: {}, egress_host: "api.openai.com" }] }],
  "/s1/ai/providers": [{ id: "prov:a1", revisions: [0], latest: { id: { id: "prov:a1", revision: 0 }, label: "OpenAI", family_id: "openai_compatible",
    plugin_version: "1.1.0", endpoint: "https://api.openai.com/v1", endpoint_class: "PUBLIC_API", auth_scheme: "BEARER", auth_header_name: null,
    settings: {}, customer_data_allowed: false, rate_limit_rpm: null, rate_limit_tpm: null } }],
  "/s1/ai/models": [], "/s1/ai/parameter-sets": [], "/s1/ai/profiles": [], "/s1/ai/credentials": [],
  [`/s1/ai/bindings/${BIND}/readiness`]: { kind: "PREVIEW", binding_hash: BIND, send_permitted: false, levels: [
    { level: "R0", state: "READY", reasons: [] }, { level: "R1", state: "READY", reasons: [] }, { level: "R2", state: "READY", reasons: [] },
    { level: "R3", state: "NOT_EVALUATED", reasons: ["run approval is subject-specific"] },
    { level: "R4", state: "NOT_READY", reasons: ["endpoint host not in CIRA_EGRESS_ALLOWLIST"] }] },
  "/s1/schemas/contract/provider_config": { schema_ref: "contract/provider_config", version: "1.0.0", ui_order: ["label", "endpoint_class", "customer_data_allowed"],
    json_schema: { properties: { label: { type: "string", title: "Label", "x-cira-ui": { widget: "text" } },
      endpoint_class: { $ref: "#/$defs/EC", "x-cira-ui": { widget: "select" } },
      customer_data_allowed: { type: "boolean", "x-cira-ui": { widget: "checkbox" } } }, $defs: { EC: { enum: ["PUBLIC_API", "SELF_HOSTED"] } } } },
  "/s1/schemas/contract/binding": { schema_ref: "contract/binding", version: "1.0.0", ui_order: [], json_schema: { properties: {} } },
  "/s1/data/definitions": [], "/s1/experiments/axes": [{ axis: "MODEL", varied_path: "binding.model", identity_claim: "EACH_SIDE_PLANNED_IDENTITY" },
    { axis: "REPLICATE", varied_path: "replicate", identity_claim: "SAME_ACTUAL_IDENTITY" }],
  [`/s1/data/snapshots/${SNAP}`]: { snapshot: { snapshot_hash: SNAP }, use_view: { origin: "SYNTHETIC", definition_status_ok: true } },
  "/s1/experiments/series/series:s1": { series: { id: { id: "series:s1", revision: 0 }, label: "S" }, revisions: [0], status: "COMPLETED",
    counts: { COMPLETED: 2 }, cells: [
      { cell_key: "cell:1", coordinates: [["REPLICATE", "r0"]], config_hash: CFG, state: "COMPLETED", experiment_id: "exp:x-0" },
      { cell_key: "cell:2", coordinates: [["REPLICATE", "r1"]], config_hash: CFG, state: "COMPLETED", experiment_id: "exp:x-1" }] },
  "/s1/experiments/series/series:s1/comparison": { cell_counts: { COMPLETED: 2 }, groups: [{ group_id: "grp:r", axis: "REPLICATE", cells: ["cell:1", "cell:2"], evidence: [
    { group_id: "grp:r", left: "cell:1", right: "cell:2", controlled: "MATCH", identity: "SUFFICIENT", state_comparison: "COMPARABLE", numeric_comparison: "NOT_EVALUABLE",
      left_point: { metric_key: { metric_id: "M02", aggregation: "POOLED" }, state: "ZERO_DENOMINATOR", value: null, eligibility: "NOT_ELIGIBLE" },
      right_point: { metric_key: { metric_id: "M02", aggregation: "POOLED" }, state: "EVALUATED", value: { n: 3, d: 7 }, eligibility: "ELIGIBLE" },
      difference: null, reasons: ["left ZERO_DENOMINATOR"] },
    { group_id: "grp:r", left: "cell:1", right: "cell:2", controlled: "MATCH", identity: "SUFFICIENT", state_comparison: "COMPARABLE", numeric_comparison: "EVALUABLE",
      left_point: { metric_key: { metric_id: "M01", aggregation: "POOLED" }, state: "EVALUATED", value: { n: 1, d: 2 }, eligibility: "ELIGIBLE" },
      right_point: { metric_key: { metric_id: "M01", aggregation: "POOLED" }, state: "EVALUATED", value: { n: 1, d: 3 }, eligibility: "ELIGIBLE" },
      difference: { sign: -1, magnitude: { n: 1, d: 6 } }, reasons: [] }] }] },
};
let posts: { path: string; body: J; headers: Record<string, string> }[] = [];
let failNext: { status: number; body: J } | null = null;

function fakeFetch(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  const u = new URL(String(input), "http://x");
  const path = u.pathname + (u.search && !u.pathname.startsWith("/s1/exec/calls") ? "" : u.search);
  const json = (status: number, body: J) => Promise.resolve(new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }));
  if (init?.method === "POST") {
    posts.push({ path, body: JSON.parse(String(init.body ?? "{}")), headers: init.headers as Record<string, string> });
    if (failNext) { const f = failNext; failNext = null; return json(f.status, f.body); }
    return json(201, { id: { id: "prov:new", revision: 0 } });
  }
  return path in R ? json(200, R[path]) : json(404, { error: { code: "NOT_FOUND", message: path, field: null, details: [], experiment_id: null } });
}

async function at(url: string) {
  cleanup();
  vi.stubGlobal("fetch", vi.fn(fakeFetch));
  window.history.replaceState(null, "", url);
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, refetchOnWindowFocus: false } } });
  const r = render(<QueryClientProvider client={client}><SessionProvider><App /></SessionProvider></QueryClientProvider>);
  for (let i = 0; i < 30; i += 1) await act(async () => { await new Promise((res) => setTimeout(res, 5)); });
  return r.container;
}

beforeEach(() => { posts = []; failNext = null; setToken(null); });
afterEach(() => { cleanup(); vi.unstubAllGlobals(); setToken(null); });

describe("[S1.2-01] studio routes", () => {
  it("parses and rebuilds the working selection from the URL", () => {
    const k = studioKey("/studio/run", `?lang=de&snapshot=${SNAP}&bindings=${BIND},bad&series=series:s1&config=${CFG}`);
    expect(k).toEqual({ studio: "run", lang: "de", snapshot: SNAP, bindings: [BIND], series: "series:s1", config: CFG });
    expect(studioKey(new URL(studioUrl(k!), "http://x").pathname, new URL(studioUrl(k!), "http://x").search)).toEqual(k);
    expect(studioKey("/exp/x/SYSTEM_FIELD_OVERVIEW", "")).toBeNull();
  });

  it("asks for the owner token before a studio opens, then sends it as bearer", async () => {
    let root = await at("/studio/ai");
    expect(root.querySelector('[data-token="missing"]')).not.toBeNull();
    expect(root.querySelector('[data-studio="ai"]')).toBeNull();
    setToken("owner-secret", false);
    root = await at("/studio/ai");
    expect(root.querySelector('[data-studio="ai"]')).not.toBeNull();
    const calls = (fetch as unknown as { mock: { calls: [string, RequestInit][] } }).mock.calls;
    const s1 = calls.filter(([p]) => String(p).includes("/s1/"));
    expect(s1.length).toBeGreaterThan(0);
    expect(s1.every(([, i]) => (i.headers as Record<string, string>).Authorization === "Bearer owner-secret")).toBe(true);
  });
});

describe("[S1.2-02] schema forms", () => {
  it("renders fields in server order, resolves enums, sends only what was set", async () => {
    setToken("t", false);
    const root = await at("/studio/ai");
    const form = root.querySelector('[data-schema="contract/provider_config"]')!;
    expect([...form.querySelectorAll("[data-field]")].map((e) => e.getAttribute("data-field"))).toEqual(["label", "endpoint_class", "customer_data_allowed"]);
    const opts = [...form.querySelectorAll('[data-field="endpoint_class"] option')].map((o) => o.textContent);
    expect(opts).toContain("SELF_HOSTED");
    fireEvent.change(form.querySelector('[data-field="label"] input')!, { target: { value: "Mine" } });
    await act(async () => { fireEvent.click(root.querySelector('[data-term="s1.save_revision"]')!); await new Promise((r) => setTimeout(r, 10)); });
    const p = posts.find((x) => x.path === "/s1/ai/providers")!;
    expect(p.body).toEqual({ label: "Mine" });
    expect(p.headers["Idempotency-Key"]).toBeTruthy();
  });

  it("a preset fills the form and stays editable", async () => {
    setToken("t", false);
    const root = await at("/studio/ai");
    fireEvent.click(root.querySelector('[data-preset="openai"]')!);
    await act(async () => { await new Promise((r) => setTimeout(r, 5)); });
    expect((root.querySelector('[data-field="label"] input') as HTMLInputElement).value).toBe("OpenAI");
  });

  it("a server error shows its code and the recovery", async () => {
    setToken("t", false);
    const root = await at("/studio/ai");
    failNext = { status: 422, body: { error: { code: "SCHEMA_VIOLATION", message: "label missing", field: "F10", details: [], experiment_id: null } } };
    await act(async () => { fireEvent.click(root.querySelector('[data-term="s1.save_revision"]')!); await new Promise((r) => setTimeout(r, 10)); });
    const e = root.querySelector('[data-code="SCHEMA_VIOLATION"]')!;
    expect(e.getAttribute("data-recovery")).toBe("FIX_FIELD");
    expect(e.textContent).toContain(TERMS["s1.rec.fix"].en);
  });
});

describe("[S1.3] readiness, comparison, signs", () => {
  it("shows the readiness ladder R0–R4 inside a preview frame", async () => {
    setToken("t", false);
    const root = await at(`/studio/ai?bindings=${BIND}`);
    const ladder = root.querySelector(`[data-binding="${BIND}"]`)!;
    expect([...ladder.querySelectorAll("[data-level]")].map((x) => `${x.getAttribute("data-level")}:${x.getAttribute("data-state")}`))
      .toEqual(["R0:READY", "R1:READY", "R2:READY", "R3:NOT_EVALUATED", "R4:NOT_READY"]);
    expect(ladder.closest('[data-sem="SEM-044"]')).not.toBeNull();
  });

  it("keeps the server's pair order, shows exact values and the gaps, no ranking", async () => {
    setToken("t", false);
    const root = await at(`/studio/run?series=series:s1&snapshot=${SNAP}`);
    const rows = [...root.querySelectorAll('[data-group="grp:r"] tbody tr[data-metric]')];
    expect(rows.map((r) => r.getAttribute("data-metric"))).toEqual(["M02", "M01"]);
    expect(rows[0]!.querySelector('[data-sem="SEM-045"]')).not.toBeNull();
    expect(rows[0]!.textContent).toContain("3/7");
    expect(rows[1]!.querySelector('[data-sign="-1"]')!.textContent).toBe("−1/6");
    expect(root.querySelector('[data-action="open-bench"]')).toBeNull();
    expect(root.querySelectorAll('[data-sem="SEM-048"]').length).toBeGreaterThan(0);
  });

  it("every S₁ sign is registered for the studio view and every studio term exists in both languages", () => {
    for (const id of ["SEM-041", "SEM-042", "SEM-043", "SEM-044", "SEM-045", "SEM-046", "SEM-047", "SEM-048"]) expect(CASES[id]?.views).toContain(20);
    const s1 = Object.entries(TERMS).filter(([k]) => k.startsWith("s1."));
    expect(s1.length).toBeGreaterThan(100);
    for (const [k, v] of s1) expect(v.en && v.de, k).toBeTruthy();
  });
});

describe("[S1.2-01] entry from the analysis", () => {
  it("the view rail leads into the studios and keeps the language", async () => {
    const { renderAt } = await import("../helpers/render");
    const { EXP } = await import("../helpers/snapshots");
    const r = await renderAt(`/exp/${EXP.baseline}/SYSTEM_FIELD_OVERVIEW?tick=2&lang=de`);
    const a = r.root.querySelector<HTMLAnchorElement>('[data-zone="B"] [data-action="to-studios"]')!;
    expect(a.getAttribute("href")).toBe("/studio/data?lang=de");
    expect(a.textContent).toContain(TERMS["s1.nav.studios"].de);
    await act(async () => { fireEvent.click(a); await new Promise((res) => setTimeout(res, 5)); });
    expect(window.location.pathname).toBe("/studio/data");
    expect(r.root.querySelector("[data-studio-shell]")).not.toBeNull();
  });
});

describe("[S1.3] register sync", () => {
  it("every server value the studios name has a term, and the kinds of 'no answer' never share a sign", async () => {
    const { readFileSync } = await import("node:fs");
    const { join } = await import("node:path");
    const { TONE, termOf } = await import("../../src/views/s1-studios/words");
    for (const [g, vals] of Object.entries(TONE)) for (const v of Object.keys(vals)) expect(termOf(g as never, v), `${g}.${v}`).not.toBeNull();
    // the S₁ contract enums behind the comparison and the readiness ladder are covered completely
    const dir = join(__dirname, "..", "..", "..", "contracts", "schemas_s1");
    const enumOf = (file: string, prop: string): string[] => {
      const found: string[][] = [];
      const walk = (x: unknown): void => {
        if (x && typeof x === "object") for (const [k, v] of Object.entries(x)) { if (k === prop && v && typeof v === "object" && "enum" in v) found.push((v as { enum: string[] }).enum); walk(v); }
      };
      walk(JSON.parse(readFileSync(join(dir, file), "utf-8")));
      return found[0] ?? [];
    };
    for (const [g, prop] of [["controlled", "controlled"], ["identity", "identity"], ["scmp", "state_comparison"], ["ncmp", "numeric_comparison"]] as const) {
      const values = enumOf("series_comparison_report.schema.json", prop);
      expect(values.length, prop).toBeGreaterThan(0);
      for (const v of values) expect(Object.keys(TONE[g]), `${g}.${v}`).toContain(v);
    }
    // unknown ≠ not evaluable ≠ not comparable ≠ not applicable
    expect(TONE.ncmp.UNVERIFIED).toBe("unknown");
    expect(TONE.ncmp.NOT_EVALUABLE).toBe("absent");
    expect(TONE.ncmp.NOT_COMPARABLE).toBe("halt");
    expect(TONE.validity.NOT_APPLICABLE).toBe("na");
    const sems = new Set(["SEM-052", "SEM-045", "SEM-051", "SEM-056"]);
    for (const id of sems) expect(CASES[id]?.views).toContain(20);
  });

  it("the comparison chain discloses every word and reason in plain text", async () => {
    setToken("t", false);
    const root = await at(`/studio/run?series=series:s1&snapshot=${SNAP}`);
    const row = root.querySelector('[data-group="grp:r"] tr[data-metric="M02"]')!;
    const chain = row.querySelectorAll(".s1-chain summary [data-compact]");
    expect([...chain].map((x) => x.getAttribute("aria-label"))).toEqual([
      TERMS["s1.e.controlled.match"].en, TERMS["s1.e.identity.sufficient"].en, TERMS["s1.e.scmp.comparable"].en, TERMS["s1.e.ncmp.not_evaluable"].en]);
    expect(row.querySelector(".s1-chain-detail")!.textContent).toContain("left ZERO_DENOMINATOR");
    expect(row.querySelector(".s1-pair")!.textContent).toContain("r0");
    expect(root.querySelector('[data-part="comparison"] .s1-legend')).not.toBeNull();
  });
});
