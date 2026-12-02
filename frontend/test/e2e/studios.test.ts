// @vitest-environment node
// S₁.2 / S₁.3 — the 180-second path through the three studios in headless Chrome against a real backend (owner token,
// vault, background jobs). Fixture definitions and the AI building blocks are seeded through the public API; everything
// the demo shows happens in the UI: choose data → preview → freeze dataset → seal binding → readiness → configuration →
// series → check plan → approve → run → comparison → jump into the organism.
import { type ChildProcess, execFileSync, spawn } from "node:child_process";
import { createReadStream, existsSync, mkdtempSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createServer as createHttp, type Server } from "node:http";
import { createServer as createNet } from "node:net";
import { tmpdir } from "node:os";
import { extname, join, resolve } from "node:path";
import { chromium, type Browser, type Page } from "playwright-core";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

const app = resolve(__dirname, "..", "..");
const repo = resolve(app, "..");
const backend = join(repo, "backend");
const dist = join(app, "test-results", "studio-dist");
const TYPES: Record<string, string> = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2",
  ".woff": "font/woff", ".svg": "image/svg+xml", ".png": "image/png" };
const freePort = () => new Promise<number>((r) => { const s = createNet(); s.listen(0, "127.0.0.1", () => { const p = (s.address() as { port: number }).port; s.close(() => r(p)); }); });

let proc: ChildProcess, server: Server, browser: Browser, api = "", base = "", token = "";
const log: string[] = [];
const posts: string[] = [];

async function waitFor(url: string, ms: number): Promise<void> {
  const until = Date.now() + ms;
  for (;;) {
    try { if ((await fetch(url)).ok) return; } catch { /* not up yet */ }
    if (Date.now() > until) throw new Error(`backend did not answer ${url}\n${log.join("")}`);
    await new Promise((r) => setTimeout(r, 200));
  }
}

const SEED = `
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("acc", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c = m.HttpClient(sys.argv[2], sys.argv[3])
lib = m.fixture_library(c)
p = c.ok("/s1/ai/providers", {"label": "Test provider", "family_id": "fake", "endpoint": "http://fake.local", "endpoint_class": "SELF_HOSTED",
                              "auth_scheme": "NONE", "settings": {}})
c.ok("/s1/ai/models", {"label": "echo model", "provider": p["id"], "model_id": "fake-model-1", "pinning": "PINNED",
                       "context_window_tokens": 200000, "max_output_tokens": 4000, "context_bound": "LOCAL_TOKENIZER",
                       "settings": {"behaviour": "echo_valid"}})
c.ok("/s1/ai/parameter-sets", {"label": "seed 1", "family_id": "fake", "values": {"seed": 1}})
c.ok("/s1/ai/profiles", m.PROFILE)
print(json.dumps({k: v for k, v in lib.items()}))
`;

beforeAll(async () => {
  const data = mkdtempSync(join(tmpdir(), "cira-studio-"));
  const key = join(data, "vault.key");
  execFileSync("python3", ["-c", `import sys; sys.path.insert(0, "${backend}"); from app.execution.vault import Vault; open(sys.argv[1], "w").write(Vault.new_key_b64())`, key]);
  token = execFileSync("python3", ["-c", `import sys; sys.path.insert(0, "${backend}"); from app.identity import owner_token; print(owner_token.create_or_rotate(sys.argv[1]))`, join(data, "store")]).toString().trim();
  const port = await freePort(), web = await freePort();
  api = `http://127.0.0.1:${port}`; base = `http://127.0.0.1:${web}`;
  proc = spawn("python3", ["-m", "uvicorn", "--factory", "app.api.main:create_app", "--host", "127.0.0.1", "--port", String(port), "--log-level", "warning"],
    { cwd: backend, env: { ...process.env, CIRA_DATA: join(data, "store"), CIRA_VAULT_KEY_FILE: key, CIRA_EGRESS_ALLOWLIST: "", CIRA_CORS_ORIGINS: base } });
  proc.stdout?.on("data", (d) => log.push(String(d)));
  proc.stderr?.on("data", (d) => log.push(String(d)));
  await waitFor(`${api}/health`, 30000);
  writeFileSync(join(data, "seed.py"), SEED);
  execFileSync("python3", [join(data, "seed.py"), join(repo, "tools", "cira_acceptance.py"), api, token], { stdio: "pipe" });
  execFileSync("npx", ["vite", "build", "--outDir", dist, "--emptyOutDir", "--logLevel", "error"], { cwd: app, stdio: "pipe" });
  const index = readFileSync(join(dist, "index.html"), "utf-8").replace('<meta name="cira-api" content="" />', `<meta name="cira-api" content="${api}" />`);
  server = createHttp((req, res) => {
    const f = join(dist, decodeURIComponent((req.url ?? "/").split("?")[0]!));
    if (f.startsWith(dist) && existsSync(f) && !statSync(f).isDirectory() && !f.endsWith("index.html")) {
      res.writeHead(200, { "Content-Type": TYPES[extname(f)] ?? "application/octet-stream" }); createReadStream(f).pipe(res); return;
    }
    res.writeHead(200, { "Content-Type": "text/html" }); res.end(index);
  });
  await new Promise<void>((r) => server.listen(web, "127.0.0.1", r));
  browser = await chromium.launch({ executablePath: process.env.CIRA_CHROME ?? "/usr/bin/google-chrome", args: ["--no-sandbox"] });
}, 300000);

afterAll(async () => {
  await browser?.close();
  await new Promise<void>((r) => (server ? server.close(() => r()) : r()));
  proc?.kill("SIGTERM");
});

async function open(path: string): Promise<{ p: Page; errors: string[]; blocked: string[] }> {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: "en-US", timezoneId: "UTC" });
  const p = await ctx.newPage();
  const errors: string[] = [], blocked: string[] = [];
  await p.route("**/*", (route) => {
    const o = new URL(route.request().url()).origin;
    if (o === base || o === api) return route.continue();
    blocked.push(route.request().url()); return route.abort();
  });
  p.on("pageerror", (e) => errors.push(String(e)));
  p.on("requestfinished", async (r) => {
    if (r.method() !== "POST") return;
    const res = await r.response();
    posts.push(`${r.url().replace(api, "")} ${r.postData() ?? ""} → ${res?.status()} ${(await res?.text().catch(() => "")) ?? ""}`.slice(0, 900));
  });
  p.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await p.goto(base + path, { waitUntil: "networkidle" });
  return { p, errors, blocked };
}
const q = (p: Page) => new URL(p.url()).searchParams;

describe("[S1.2-180s] the three studios against the real backend", () => {
  it("data → AI → run → comparison, owner decisions in the UI, no foreign traffic", async () => {
    const t0 = Date.now();
    const { p, errors, blocked } = await open("/studio/data");
    // owner token
    await p.locator('[data-token="missing"] input[type="password"]').fill(token);
    await p.locator('[data-term="s1.token.use"]').click();
    await p.waitForSelector('[data-studio="data"]');
    // choose the seven frozen fixture definitions (latest revision each)
    await p.waitForSelector('[data-kind="WEIGHT_SET"] [data-definition]');
    for (const kind of ["TOPOLOGY", "GOVERNANCE", "SCENARIO", "ANNOTATIONS", "OBSERVATION_CONFIG", "TARGET", "WEIGHT_SET"]) {
      const row = p.locator(`[data-kind="${kind}"] tr[data-definition]`).filter({ has: p.locator('[data-sem="SEM-042"][data-status="FROZEN"]') }).first();
      await row.locator('[data-term="s1.data.choose"]').click();
    }
    expect(await p.locator("[data-selected-kind]").count()).toBe(7);
    await p.locator(".s1-content").evaluate((e) => { e.scrollTop = 0; });
    await p.screenshot({ path: join(app, "test-results", "studio-data-top.png") });
    // Θ preview: a preview frame with the server's limits
    await p.locator('[data-term="s1.data.theta"]').click();
    await p.waitForSelector('[data-part="theta"] [data-sem="SEM-044"] [data-tick]');
    expect(await p.locator('[data-part="theta"] .s1-preview-limits').textContent()).toContain("1000");
    // freeze the dataset → snapshot hash in the URL
    await p.locator('[data-part="snapshot"] input[type="text"]').fill("demo dataset");
    await p.locator('[data-term="s1.data.snapshot"]').click();
    await p.waitForFunction(() => new URL(location.href).searchParams.get("snapshot") !== null, null, { timeout: 60000 });
    const snapshot = q(p).get("snapshot");
    expect(snapshot).toMatch(/^sha256:/);
    await p.locator('[data-part="snapshot"] [data-sem="SEM-043"][data-origin="SYNTHETIC"]').waitFor();
    await p.screenshot({ path: join(app, "test-results", "studio-data.png"), fullPage: false });
    // AI studio: seal a binding from the seeded parts
    await p.locator('[data-studio-link="ai"]').click();
    await p.waitForSelector('[data-part="binding-sealer"] [data-field="profile"] option:nth-child(2)', { state: "attached" });
    for (const f of ["provider", "model", "parameters", "profile"]) {
      const sel = p.locator(`[data-part="binding-sealer"] [data-field="${f}"] select`);
      await p.waitForFunction((s) => (document.querySelector(s)?.querySelectorAll("option").length ?? 0) > 1,
        `[data-part="binding-sealer"] [data-field="${f}"] select`);
      await sel.selectOption({ index: 1 });
    }
    await p.locator('[data-term="s1.ai.seal"]').click();
    await p.waitForFunction(() => (new URL(location.href).searchParams.get("bindings") ?? "").startsWith("sha256:"));
    await p.waitForSelector('[data-level="R4"]');
    expect(await p.locator("[data-level]").count()).toBe(5);
    await p.screenshot({ path: join(app, "test-results", "studio-ai.png"), fullPage: false });
    expect(q(p).get("snapshot"), "the selection survives the studio change").toBe(snapshot);
    // run studio: configuration → series (2 repeats) → check plan → approve → start
    await p.locator('[data-action="to-run"]').first().click();
    await p.waitForSelector('[data-studio="run"]');
    await p.locator('[data-part="config"] input[type="text"]').first().fill("demo run");
    await p.locator('[data-part="config"] input[inputmode="numeric"]').first().fill("2 3");
    await p.locator('[data-part="config"] input[inputmode="numeric"]').nth(1).fill("3");
    await p.locator('[data-term="s1.run.save_config"]').click();
    await p.waitForFunction(() => new URL(location.href).searchParams.get("config") !== null);
    await p.locator('[data-part="series"] input[type="text"]').first().fill("demo series");
    await p.locator('[data-replicates="2"]').click();
    await p.locator('[data-term="s1.run.plan_series"]').click();
    await p.waitForFunction(() => new URL(location.href).searchParams.get("series") !== null);
    await p.waitForSelector('[data-part="series-monitor"]');
    await p.locator('[data-term="s1.run.preflight"]').click();
    await p.waitForSelector('[data-subject="series"]');
    await p.waitForSelector('[data-part="approve"] [data-estimate]');
    expect(Number(await p.locator('[data-part="approve"] .s1-approval input').first().inputValue())).toBeGreaterThan(0);
    await p.locator('[data-part="approve"] textarea').fill("demo approval");
    await p.locator('[data-term="s1.run.approve"]').click();
    await p.waitForSelector("[data-approval]");
    await p.locator('[data-term="s1.run.start"]').click();
    await p.waitForSelector(["COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED"].map((x) => `[data-series-status="${x}"]`).join(", "), { timeout: 120000 }).catch(async (e) => {
      const dump = await p.evaluate(() => [...document.querySelectorAll('[data-part="approve"], [data-part="series-monitor"]')].map((x) => (x as HTMLElement).innerText).join("\n----\n"));
      throw new Error(`${String(e)}\n${dump}\n${posts.join("\n")}\n${log.join("").slice(-3000)}`);
    });
    await p.waitForSelector('[data-part="comparison"] [data-group] tbody tr');
    expect(await p.locator('[data-part="comparison"] [data-axis="REPLICATE"]').count()).toBeGreaterThan(0);
    // one cell → status, slots and the jump into the unchanged organism
    await p.locator('[data-cell] [data-term="s1.run.open_cell"]').first().click();
    const bench = await p.locator('[data-action="open-bench"]').first().getAttribute("href");
    expect(bench).toMatch(/^\/bench\/living\/exp:/);
    await p.screenshot({ path: join(app, "test-results", "studio-run.png") });
    await p.locator('[data-part="comparison"]').evaluate((e) => e.closest("section")?.scrollIntoView({ block: "start" }));
    await p.screenshot({ path: join(app, "test-results", "studio-compare.png") });
    await p.locator('[data-part="comparison"] tr[data-metric="M07"]').first().evaluate((e) => e.scrollIntoView({ block: "start" }));
    await p.locator('[data-part="comparison"] tr[data-metric="M08"] .s1-chain summary').first().click();
    await p.screenshot({ path: join(app, "test-results", "studio-compare-gaps.png") });
    const seconds = (Date.now() - t0) / 1000;
    expect(errors).toEqual([]);
    expect(blocked).toEqual([]);
    expect(seconds, "the path fits the 180-second explanation").toBeLessThan(180);
    await p.goto(base + bench!, { waitUntil: "networkidle" });
    await p.waitForSelector(".living-bench", { timeout: 30000 });
    await p.context().close();
  }, 400000);
});
