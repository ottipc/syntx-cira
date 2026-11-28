// Demo director (addendum v1.3.2): one 80 s master clock above both GUIs. It survives the switch between the living
// organism and the analytic GUI (sessionStorage), moves a visible pointer to each target first and then acts on the
// real UI (click, view, focus). Overlay: G14 time stream, short explanatory text, "watch" line, pause and stop.
import { useEffect, useRef, useState } from "react";
import { useT, type TermKey } from "../language";
import { actionsBefore, DEMO00, DEMO_ACTIONS, DEMO_TOTAL_MS, demoClockText, dueActions, grammar, stepAt, stepStartMs, type DemoAction } from "../semiontics";
import { parseSession, sessionUrl, type ViewKey } from "../session";

const KEY = "cira.demo", PKEY = "cira.demo.ptr", LATE_MS = 2500, END_HOLD_MS = 3000;
interface Run { t0: number; paused: number | null; done: number[] }
const load = (): Run | null => { try { const r = sessionStorage.getItem(KEY); return r ? (JSON.parse(r) as Run) : null; } catch { return null; } };
const save = (r: Run | null) => { try { if (r) sessionStorage.setItem(KEY, JSON.stringify(r)); else sessionStorage.removeItem(KEY); } catch { /* storage unavailable */ } };
const elapsedOf = (r: Run) => r.paused ?? Date.now() - r.t0;
const onBench = () => window.location.pathname.startsWith("/bench/living/");
const centre = (el: Element) => { const b = el.getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top + b.height / 2 }; };

export function DemoDirector() {
  const t = useT();
  const [run, setRun] = useState<Run | null>(() => load());
  const [ms, setMs] = useState(() => { const r = load(); return r ? elapsedOf(r) : 0; });
  const ptr = useRef<HTMLDivElement>(null), fill = useRef<HTMLDivElement>(null), fillAnim = useRef<Animation | null>(null);
  const pos = useRef<{ x: number; y: number }>((() => { try { return JSON.parse(sessionStorage.getItem(PKEY) ?? "null") ?? { x: window.innerWidth / 2, y: window.innerHeight / 2 }; } catch { return { x: 0, y: 0 }; } })());

  const moveTo = (p: { x: number; y: number }) => {
    ptr.current?.animate([{ transform: `translate(${pos.current.x}px, ${pos.current.y}px)` }, { transform: `translate(${p.x}px, ${p.y}px)` }],
      { duration: 850, easing: "cubic-bezier(0.16, 0.84, 0.44, 1)", fill: "forwards" });
    pos.current = p; try { sessionStorage.setItem(PKEY, JSON.stringify(p)); } catch { /* ignore */ }
  };
  const pulse = () => ptr.current?.querySelector(".og-pointer-ripple")?.animate([{ transform: "scale(0.6)", opacity: 0.9 }, { transform: "scale(2.4)", opacity: 0 }],
    { duration: 700, easing: "cubic-bezier(0.16, 0.84, 0.44, 1)" });
  const navigate = (view: string, focus: string | null) => {
    const cur = parseSession(window.location.pathname, window.location.search);
    window.history.pushState(null, "", sessionUrl({ ...cur, view: view as ViewKey, focus }));
    window.dispatchEvent(new PopStateEvent("popstate"));
  };
  /** Runs one action; false = its target is not there yet (retry on the next tick). */
  const act = (a: DemoAction, late: boolean): boolean => {
    if (a.kind === "view") { pulse(); navigate(a.view, a.focus ?? null); return true; }
    const el = document.querySelector(a.sel);
    if (!el) return late;
    if (a.kind === "point") {
      // keep the target clear of the overlay: bring it to the middle of the screen when it sits low or high
      const b = el.getBoundingClientRect();
      if (b.bottom > window.innerHeight * 0.7 || b.top < window.innerHeight * 0.06) el.scrollIntoView({ block: "center", inline: "nearest" });
      moveTo(centre(el)); return true;
    }
    pulse();
    if (a.kind === "focusEl") { navigate(parseSession(window.location.pathname, window.location.search).view, el.getAttribute("data-focus-id")); return true; }
    if (el instanceof HTMLElement) el.click(); else el.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    return true;
  };

  // start: the bench's button, or ?demo=1 on the living organism
  useEffect(() => {
    const start = () => { const r: Run = { t0: Date.now(), paused: null, done: [] }; save(r); setRun(r); setMs(0); };
    const on = (e: Event) => { if ((e as CustomEvent<string>).detail === "start") start(); };
    window.addEventListener("cira:demo", on);
    if (!load() && onBench() && new URLSearchParams(window.location.search).get("demo") === "1") start();
    return () => window.removeEventListener("cira:demo", on);
  }, []);

  // the master clock
  useEffect(() => {
    if (!run) { delete document.documentElement.dataset.demoPhase; return undefined; }
    if (ptr.current) ptr.current.style.transform = `translate(${pos.current.x}px, ${pos.current.y}px)`;
    const id = window.setInterval(() => {
      const r = load(); if (!r) { setRun(null); return; }
      const e = elapsedOf(r); setMs(e);
      document.documentElement.dataset.demoPhase = String(stepAt(e) + 1);
      if (fill.current && !fillAnim.current) { fillAnim.current = fill.current.animate([{ transform: "translateX(-100%)" }, { transform: "translateX(0%)" }], { duration: DEMO_TOTAL_MS, fill: "both" }); fillAnim.current.pause(); }
      if (fillAnim.current) fillAnim.current.currentTime = Math.min(e, DEMO_TOTAL_MS);
      if (e >= DEMO_TOTAL_MS + END_HOLD_MS) { save(null); setRun(null); return; }
      if (r.paused !== null) return;
      for (const i of dueActions(e, r.done)) {
        const a = DEMO_ACTIONS[i]!, ok = act(a, e - a.at > LATE_MS);
        if (!ok) break;
        r.done.push(i); save(r);
        if (a.kind === "click" && (a.sel.includes("approve") || a.sel.includes("organism-return"))) break; // a page switch follows
      }
    }, 100);
    return () => window.clearInterval(id);
  }, [run]); // eslint-disable-line react-hooks/exhaustive-deps

  // keys: Escape stops, ←/→ move between phases
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      const r = load(); if (!r) return;
      if (e.key === "Escape") { save(null); setRun(null); }
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") seek(e.key === "ArrowRight" ? grammar.demoFwd(stepAt(elapsedOf(r))) : grammar.demoPrev(stepAt(elapsedOf(r))));
    };
    window.addEventListener("keydown", key); return () => window.removeEventListener("keydown", key);
  });

  const seek = (i: number) => {
    const r = load(); if (!r) return;
    const to = stepStartMs(i), step = DEMO00.steps[i]!;
    const next: Run = { t0: Date.now() - to, paused: r.paused === null ? null : to, done: actionsBefore(to) };
    save(next); setRun(next); setMs(to);
    // the phase lives in the other GUI: cross over through the declared doors (Approve / Living organism)
    if (step.gui === "shell" && onBench()) (document.querySelector('[data-action="approve"]') as HTMLElement | null)?.click();
    if (step.gui === "bench" && !onBench()) (document.querySelector('[data-action="organism-return"]') as HTMLElement | null)?.click();
  };
  const pause = () => { const r = load(); if (!r) return; const n: Run = r.paused === null ? { ...r, paused: elapsedOf(r) } : { ...r, t0: Date.now() - r.paused, paused: null }; save(n); setRun(n); };
  const stop = () => { save(null); setRun(null); };

  if (!run) return null;
  const i = stepAt(ms), st = DEMO00.steps[i]!, clk = demoClockText(ms);
  return (
    <>
      <div className="og-pointer" ref={ptr} aria-hidden="true"><i className="og-pointer-core" /><i className="og-pointer-ripple" /></div>
      <div className="og-director" role="region" aria-label={t("bench.demo.stream")}>
        <div className="og-stream">
          <div className="og-stream-track"><div className="og-stream-fill" ref={fill} /></div>
          {DEMO00.steps.map((s0, j) => <button key={s0.n} type="button" className={`og-node n${j} ${grammar.nodeState(j, i)}`} data-phase={s0.n} onClick={() => seek(j)}
            aria-current={j === i ? "step" : undefined}><i className="og-nodecore" data-vit-psi="0" /><span>{t(s0.phase as TermKey)}</span></button>)}
          <span className="og-clock mono-value">{clk.elapsed} / {clk.total} · {clk.pres}</span>
        </div>
        <div className="og-dir-body">
          <div><p className="og-dir-text" aria-live="polite">{t(st.key as TermKey)}</p><p className="og-watch">{t(st.watch as TermKey)}</p></div>
          <div className="og-dir-ctl">
            <button type="button" className="btn" onClick={pause}>{t(run.paused === null ? "bench.demo.pause" : "bench.demo.resume")}</button>
            <button type="button" className="btn" onClick={stop}>{t("bench.demo.stop")}</button>
          </div>
        </div>
      </div>
    </>
  );
}
