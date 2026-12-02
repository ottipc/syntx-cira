// S₁.2 01 — studio routes `/studio/{ai|data|run}` outside VIEW_IDS (the S₀ session contract stays unchanged, like the
// bench route of View 00). The URL carries the working selection, so a reload or a shared link restores it.
export const STUDIO_IDS = ["ai", "data", "run"] as const;
export type StudioId = (typeof STUDIO_IDS)[number];

export interface StudioKey {
  studio: StudioId;
  lang: "en" | "de";
  /** content hash of the dataset snapshot chosen in the data studio */
  snapshot: string | null;
  /** sealed bindings handed from the AI studio to the run studio */
  bindings: readonly string[];
  /** series id under work in the run studio */
  series: string | null;
  /** single experiment configuration under work */
  config: string | null;
}

const HASH = /^sha256:[0-9a-f]{64}$/;
const STABLE_ID = /^[a-z]+:[a-z0-9][a-z0-9_.:/\-]{0,190}$/;

export function studioKey(pathname: string, search: string): StudioKey | null {
  const m = /^\/studio\/(ai|data|run)\/?$/.exec(pathname);
  if (!m) return null;
  const q = new URLSearchParams(search);
  const hash = (k: string) => { const v = q.get(k); return v !== null && HASH.test(v) ? v : null; };
  const series = q.get("series");
  return {
    studio: m[1] as StudioId,
    lang: q.get("lang") === "de" ? "de" : "en",
    snapshot: hash("snapshot"),
    bindings: (q.get("bindings") ?? "").split(",").filter((b) => HASH.test(b)),
    series: series !== null && STABLE_ID.test(series) ? series : null,
    config: hash("config"),
  };
}

export function studioUrl(k: Partial<StudioKey> & { studio: StudioId }): string {
  const q = new URLSearchParams();
  if (k.lang === "de") q.set("lang", "de");
  if (k.snapshot) q.set("snapshot", k.snapshot);
  if (k.bindings && k.bindings.length) q.set("bindings", k.bindings.join(","));
  if (k.series) q.set("series", k.series);
  if (k.config) q.set("config", k.config);
  const s = q.toString();
  return s ? `/studio/${k.studio}?${s}` : `/studio/${k.studio}`;
}
