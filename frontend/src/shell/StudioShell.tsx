// S₁.2 01 — the shell of the three studios: the S₀ wordmark and language switch, one navigation line from the analysis
// to AI, data and run, the operating status (health, readiness, owner token) and the token prompt. Studios are injected
// by the composition root (G03.3: Shell does not import Views).
import { useState, type ComponentType } from "react";
import { useHealth, useOwnerToken, useReadiness } from "../access";
import { LanguageSwitch, useT, type TermKey } from "../language";
import { OwnerSeal } from "../semiontics";
import { STUDIO_IDS, sessionUrl, DEFAULT_SESSION, studioUrl, useSession, type StudioId, type StudioKey } from "../session";
import { AmbientField } from "./AmbientField";
import { Wordmark } from "./Wordmark";

export const STUDIO_TERM: Readonly<Record<StudioId, TermKey>> = { ai: "s1.nav.ai", data: "s1.nav.data", run: "s1.nav.run" };
const STEP: Readonly<Record<StudioId, TermKey>> = { data: "s1.step.data", ai: "s1.step.ai", run: "s1.step.run" };
const ORDER: readonly StudioId[] = ["data", "ai", "run"];

function TokenPrompt() {
  const t = useT();
  const { token, set } = useOwnerToken();
  const [draft, setDraft] = useState("");
  const [remember, setRemember] = useState(true);
  if (token) {
    return (
      <span className="s1-token" data-token="set">
        <OwnerSeal><span data-term="s1.token.set">{t("s1.token.set")}</span></OwnerSeal>
        <button type="button" className="chip" data-term="s1.token.clear" onClick={() => set(null)}>{t("s1.token.clear")}</button>
      </span>
    );
  }
  return (
    <form className="s1-token" data-token="missing" onSubmit={(e) => { e.preventDefault(); if (draft.trim()) { set(draft.trim(), remember); setDraft(""); } }}>
      <label className="s1-field"><span className="s1-field-label" data-term="s1.token.label">{t("s1.token.label")}</span>
        <input type="password" autoComplete="off" value={draft} onChange={(e) => setDraft(e.target.value)} /></label>
      <label className="row"><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
        <span className="secondary" data-term="s1.token.remember">{t("s1.token.remember")}</span></label>
      <button type="submit" className="btn s1-primary" data-term="s1.token.use">{t("s1.token.use")}</button>
    </form>
  );
}

function StatusBar() {
  const t = useT();
  const h = useHealth();
  const r = useReadiness();
  const ready = r.data?.status === "ready";
  return (
    <div className="s1-status" role="status" data-health={h.data?.status ?? "unknown"} data-readiness={r.data?.status ?? "unknown"}>
      <span className="s1-pill" data-tone={h.data?.status === "ok" ? "ok" : "unknown"}><span className="s1-pill-dot" aria-hidden="true" />
        <span data-term="s1.status.service">{t("s1.status.service")}</span>
        <span className="mono-value">{h.data?.service_version ?? "—"}</span></span>
      <span className="s1-pill" data-tone={ready ? "ok" : "halt"}><span className="s1-pill-dot" aria-hidden="true" />
        <span data-term={ready ? "s1.status.ready" : "s1.status.not_ready"}>{t(ready ? "s1.status.ready" : "s1.status.not_ready")}</span></span>
      {r.data && !r.data.checks.vault_available ? <span className="s1-pill" data-tone="halt" data-term="s1.status.no_vault">{t("s1.status.no_vault")}</span> : null}
      {r.data && r.data.checks.jobs_interrupted_on_start > 0 ? (
        <span className="s1-pill" data-tone="paused" data-term="s1.status.interrupted">{t("s1.status.interrupted", { n: r.data.checks.jobs_interrupted_on_start })}</span>) : null}
    </div>
  );
}

export function StudioShell({ k, studios }: { k: StudioKey; studios: Readonly<Record<StudioId, ComponentType<{ k: StudioKey }>>> }) {
  const t = useT();
  const { goUrl } = useSession();
  const Studio = studios[k.studio];
  const { token } = useOwnerToken();
  const steps = ORDER.filter((s) => STUDIO_IDS.includes(s));
  return (
    <div className="s1-shell" data-studio-shell={k.studio}>
      <header className="s1-head" data-zone="A">
        <Wordmark />
        <a className="s1-back" href={sessionUrl({ ...DEFAULT_SESSION, lang: k.lang })} data-action="to-analysis" data-term="s1.nav.analysis">
          <span aria-hidden="true">◀</span>{t("s1.nav.analysis")}</a>
        {/* the three studios as one chain (data → AI → run); the connectors are decoration only */}
        <nav className="s1-nav" aria-label={t("s1.nav.label")}>
          {steps.map((s, i) => (
            <span key={s} className="s1-nav-step">
              {i > 0 ? <span className="s1-nav-link" aria-hidden="true" /> : null}
              <a href={studioUrl({ ...k, studio: s })} aria-current={s === k.studio ? "page" : undefined} data-studio-link={s}
                onClick={(e) => { e.preventDefault(); goUrl(studioUrl({ ...k, studio: s })); }}>
                <span className="s1-nav-node" aria-hidden="true" /><span className="mono-value">{i + 1}</span> <span data-term={STUDIO_TERM[s]}>{t(STUDIO_TERM[s])}</span>
              </a>
            </span>
          ))}
        </nav>
        <span className="spacer" />
        <LanguageSwitch onChange={(lang) => goUrl(studioUrl({ ...k, lang }))} />
      </header>
      <div className="s1-bar">
        <StatusBar />
        <TokenPrompt />
      </div>
      <main className="zone-c s1-main" data-zone="C">
        <AmbientField />
        <div className="zone-c-content s1-content">
          <header className="s1-studio-head">
            <span className="s1-studio-mark" aria-hidden="true" />
            <h1 className="view-title" data-term={STUDIO_TERM[k.studio]}>{t(STUDIO_TERM[k.studio])}</h1>
            <p className="s1-step secondary" data-term={STEP[k.studio]}>{t(STEP[k.studio])}</p>
          </header>
          {token ? <Studio k={k} /> : <p className="s1-error" data-term="s1.token.needed">{t("s1.token.needed")}</p>}
        </div>
      </main>
    </div>
  );
}
