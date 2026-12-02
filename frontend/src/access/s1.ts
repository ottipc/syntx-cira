// S₁.2 F-P0 — client for the /s1 operations (v1.1 14.2 + #50a job result, ADR-S1-08; axes, ADR-S1-06). Bearer token,
// Idempotency-Key per write intent (14.1), the server's error record mapped to a recovery (15). The client computes
// nothing of the domain (INV-24): every value, count, limit and status comes from the server.
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { apiBase } from "./client";
import { authHeader, getToken, setToken, subscribeToken } from "./token";

export interface S1ErrorBody { code: string; message: string; field: string | null; details: unknown[]; experiment_id: string | null }

/** Recovery the UI offers for a server error (S₁.2 01.1, v1.1 15). */
export type Recovery = "AUTHENTICATE" | "APPROVE_RUN" | "RELOAD" | "REDUCE_PREVIEW" | "FIX_FIELD" | "PROVIDE_CREDENTIAL"
  | "WAIT_AND_RETRY" | "NOT_FOUND" | "NONE";

const RECOVERY: Readonly<Record<number, Recovery>> = {
  401: "AUTHENTICATE", 403: "APPROVE_RUN", 404: "NOT_FOUND", 409: "RELOAD", 413: "REDUCE_PREVIEW", 422: "FIX_FIELD",
  424: "PROVIDE_CREDENTIAL", 503: "WAIT_AND_RETRY",
};

export class S1Error extends Error {
  readonly recovery: Recovery;
  constructor(public status: number, public body: S1ErrorBody | null) {
    super(body?.message ?? `HTTP ${status}`);
    this.recovery = RECOVERY[status] ?? "NONE";
  }
  get code(): string { return this.body?.code ?? `HTTP_${this.status}`; }
  get field(): string | null { return this.body?.field ?? null; }
}

function idempotencyKey(): string {
  const c = globalThis.crypto as Crypto | undefined;
  if (c && typeof c.randomUUID === "function") return c.randomUUID();
  return `k-${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
}

async function parse<T>(r: Response): Promise<T> {
  const data: unknown = await r.json().catch(() => null);
  if (!r.ok) {
    const err = (data as { error?: S1ErrorBody } | null)?.error ?? null;
    throw new S1Error(r.status, err);
  }
  return data as T;
}

export async function s1Get<T>(path: string, signal?: AbortSignal): Promise<T> {
  return parse<T>(await fetch(apiBase() + path, { signal, headers: { Accept: "application/json", ...authHeader() } }));
}

/** A write: one fresh Idempotency-Key per intent (a retry of the same intent passes the same key). */
export async function s1Post<T>(path: string, body: unknown = {}, key: string = idempotencyKey()): Promise<T> {
  return parse<T>(await fetch(apiBase() + path, {
    method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", "Idempotency-Key": key, ...authHeader() },
    body: JSON.stringify(body ?? {}),
  }));
}

// ---- token ------------------------------------------------------------------------------------------------------
export function useOwnerToken(): { token: string | null; set: (t: string | null, remember?: boolean) => void } {
  const token = useSyncExternalStore(subscribeToken, getToken, () => null);
  return { token, set: setToken };
}

// ---- reads ------------------------------------------------------------------------------------------------------
export interface S1Read<T> { data: T | null; error: S1Error | null; pending: boolean; refetch: () => void }

/** GET with cache key = path; `poll` in ms while the subject runs; refetches when the owner token changes. */
export function useS1<T>(path: string | null, poll: number | false = false): S1Read<T> {
  const { token } = useOwnerToken();
  const q = useQuery<T, S1Error>({
    queryKey: ["s1", path ?? "none", token ? "owner" : "public"],
    queryFn: ({ signal }) => s1Get<T>(path ?? "/health", signal),
    enabled: path !== null,
    retry: false,
    refetchInterval: poll,
    staleTime: poll ? 0 : 5_000,
  });
  return { data: q.data ?? null, error: (q.error as S1Error | null) ?? null, pending: path !== null && q.isPending,
           refetch: () => void q.refetch() };
}

/** After a write: every /s1 read is refetched (the server is the only source of state). */
export function useS1Invalidate(): () => void {
  const qc = useQueryClient();
  return useCallback(() => void qc.invalidateQueries({ predicate: (q) => q.queryKey[0] === "s1" }), [qc]);
}

// ---- writes -----------------------------------------------------------------------------------------------------
export interface S1Command<T> { run: (path: string, body?: unknown) => Promise<T | null>; pending: boolean;
  error: S1Error | null; result: T | null; reset: () => void }

export function useS1Command<T>(): S1Command<T> {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<S1Error | null>(null);
  const [result, setResult] = useState<T | null>(null);
  const invalidate = useS1Invalidate();
  const run = useCallback(async (path: string, body?: unknown) => {
    setPending(true); setError(null);
    try {
      const r = await s1Post<T>(path, body);
      setResult(r); invalidate();
      return r;
    } catch (e) {
      setError(e instanceof S1Error ? e : new S1Error(0, { code: "NETWORK", message: String(e), field: null, details: [], experiment_id: null }));
      return null;
    } finally {
      setPending(false);
    }
  }, [invalidate]);
  return { run, pending, error, result, reset: () => { setError(null); setResult(null); } };
}

// ---- jobs (14.1: 202 + job_id; #50 events; #50a result) ------------------------------------------------------------
export interface JobEvent { job_id: string; seq: number; state: string; error?: S1ErrorBody | null }
export interface JobAnswer<R> { job_id: string; state: string; result?: R; error?: S1ErrorBody | null }
const JOB_TERMINAL = new Set(["COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED", "INTERRUPTED"]);

export function isTerminal(state: string | null | undefined): boolean {
  return state !== null && state !== undefined && JOB_TERMINAL.has(state);
}

const sleep = (ms: number) => new Promise((res) => setTimeout(res, ms));

/** The result of a job answer: inline when already finished, else after the job is terminal. `null` result ⇒ the
 *  server no longer keeps it (process restart): the caller reads the artifact instead (consolidation report I-3). */
export async function awaitJob<R>(answer: JobAnswer<R>, every = 400, timeoutMs = 600_000): Promise<{ state: string; result: R | null; error: S1ErrorBody | null }> {
  if (answer.result !== undefined && isTerminal(answer.state)) return { state: answer.state, result: answer.result, error: answer.error ?? null };
  const end = Date.now() + timeoutMs;
  for (;;) {
    const evs = await s1Get<JobEvent[]>(`/s1/exec/jobs/${encodeURIComponent(answer.job_id)}`);
    const last = evs[evs.length - 1];
    if (last && isTerminal(last.state)) {
      try {
        const r = await s1Get<{ state: string; result: R }>(`/s1/exec/jobs/${encodeURIComponent(answer.job_id)}/result`);
        return { state: r.state, result: r.result, error: last.error ?? null };
      } catch (e) {
        if (e instanceof S1Error && e.status === 404) return { state: last.state, result: null, error: last.error ?? null };
        throw e;
      }
    }
    if (Date.now() > end) throw new S1Error(0, { code: "JOB_TIMEOUT", message: answer.job_id, field: null, details: [], experiment_id: null });
    await sleep(every);
  }
}

/** Write that answers with a job (validate, intake, snapshot): runs it to the end. */
export function useS1Job<R>(): { run: (path: string, body?: unknown) => Promise<{ state: string; result: R | null } | null>;
  pending: boolean; error: S1Error | null; state: string | null; reset: () => void } {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<S1Error | null>(null);
  const [state, setState] = useState<string | null>(null);
  const invalidate = useS1Invalidate();
  const run = useCallback(async (path: string, body?: unknown) => {
    setPending(true); setError(null); setState("QUEUED");
    try {
      const a = await s1Post<JobAnswer<R>>(path, body);
      setState(a.state);
      const out = await awaitJob<R>(a);
      setState(out.state); invalidate();
      return out;
    } catch (e) {
      setError(e instanceof S1Error ? e : new S1Error(0, { code: "NETWORK", message: String(e), field: null, details: [], experiment_id: null }));
      return null;
    } finally {
      setPending(false);
    }
  }, [invalidate]);
  return { run, pending, error, state, reset: () => { setError(null); setState(null); } };
}

// ---- operating status (S₁.2 I-2) --------------------------------------------------------------------------------
export interface Readiness { status: "ready" | "not_ready"; checks: { store: boolean; owner_token_configured: boolean;
  vault_available: boolean; job_workers: number; jobs_interrupted_on_start: number } }

export function useReadiness(): S1Read<Readiness> {
  const [r, setR] = useState<S1Read<Readiness>>({ data: null, error: null, pending: true, refetch: () => undefined });
  const [tick, setTick] = useState(0);
  useEffect(() => {
    let live = true;
    // 503 carries the same body: it is a state to show, not an error to throw
    void fetch(apiBase() + "/readiness", { headers: { Accept: "application/json" } })
      .then(async (x) => {
        const body = (await x.json().catch(() => null)) as Readiness | null;
        // 200 and 503 carry the readiness record; anything else (an older backend, a proxy page) is no readiness
        return { ok: (x.status === 200 || x.status === 503) && body !== null && typeof body.checks === "object" && body.checks !== null, body: body as Readiness };
      })
      .catch((e) => ({ ok: false, body: null as unknown as Readiness, e }))
      .then((x) => { if (live) setR({ data: x.ok ? x.body : null, error: x.ok ? null : new S1Error(0, null), pending: false, refetch: () => setTick((n) => n + 1) }); });
    const id = setInterval(() => setTick((n) => n + 1), 15_000);
    return () => { live = false; clearInterval(id); };
  }, [tick]);
  return r;
}

export function useHealth(): S1Read<{ status: string; service_version: string }> {
  return useS1<{ status: string; service_version: string }>("/health", 15_000);
}

/** File content for POST /s1/data/sources (base64 of the raw bytes; the server parses and fingerprints it). */
export async function fileToBase64(file: Blob): Promise<string> {
  const bytes = new Uint8Array(await file.arrayBuffer());
  let s = "";
  for (const b of bytes) s += String.fromCharCode(b);
  return btoa(s);
}
