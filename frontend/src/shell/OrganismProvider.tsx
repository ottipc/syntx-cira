// LF-03 Taktfeld and LF-16 Stoffwechsel in the shell (14.3, 14.7; ADR-0009). Owns U_org (pause, requested level) and the
// environment signals; computes clock state and effective level with the pure automata of semiontics/organism and
// writes them as `data-organism-clock` / `data-organism-level` on the shell root. No projection, tick or value enters.
// The frame-budget window and the modal/quarantine observer run only while the level carries continuous motion
// (VL2/VL3); at the default VL1 the organism adds no observer and no sampler.
import { useEffect, useMemo, useState } from "react";
import { useVitalSync } from "./useVitalSync";
import {
  BUDGET_WARMUP_FRAMES, BUDGET_WINDOW, budgetCeiling, clockState, DEFAULT_LEVEL, effectiveLevel, hasContinuousMotion, minLevel, p95,
  useReducedMotion, type Level, type OrganismValue, type TopoShell,
} from "../semiontics";

/** Test mode (LF-15): the harness sets `window.__ciraOrganismTest = "frozen"` before the app starts. */
const frozenTest = () => typeof window !== "undefined" && (window as { __ciraOrganismTest?: string }).__ciraOrganismTest === "frozen";

export function useOrganismRoot(initial: Level = DEFAULT_LEVEL): { value: OrganismValue; attrs: { "data-organism-clock": string; "data-organism-level": string } } {
  const reduced = useReducedMotion();
  const [test] = useState(frozenTest);
  const [paused, setPaused] = useState(false);
  const [requested, setLevel] = useState<Level>(initial);
  const [shell, setShell] = useState<TopoShell>("ALIGN");
  const [ceiling, setCeiling] = useState<Level>("VL3");
  const [hidden, setHidden] = useState(() => typeof document !== "undefined" && document.visibilityState === "hidden");
  const [env, setEnv] = useState({ modal: false, quarantine: false });
  const continuous = !test && !reduced && hasContinuousMotion(minLevel(requested, ceiling));

  useEffect(() => {
    const on = () => setHidden(document.visibilityState === "hidden");
    document.addEventListener("visibilitychange", on);
    return () => document.removeEventListener("visibilitychange", on);
  }, []);

  useEffect(() => {
    if (!continuous || typeof MutationObserver === "undefined") { setEnv({ modal: false, quarantine: false }); return undefined; }
    const read = () => setEnv((e) => {
      const modal = document.querySelector("[role='dialog']:not([hidden])") !== null;
      const quarantine = document.querySelector('[data-state="VIEW_DATA_UNAVAILABLE"], [data-sem="SEM-028"]') !== null;
      return e.modal === modal && e.quarantine === quarantine ? e : { modal, quarantine };
    });
    read();
    const mo = new MutationObserver(read);
    mo.observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["hidden", "data-state", "data-sem", "role"] });
    return () => mo.disconnect();
  }, [continuous]);

  useEffect(() => {
    if (!continuous || typeof requestAnimationFrame === "undefined") return undefined;
    const frames: number[] = []; let last = 0, raf = 0, warm = 0;
    const sample = (t: number) => {
      if (warm < BUDGET_WARMUP_FRAMES) { warm++; last = t; raf = requestAnimationFrame(sample); return; }
      if (last) frames.push(t - last); last = t;
      if (frames.length < BUDGET_WINDOW) { raf = requestAnimationFrame(sample); return; }
      setCeiling((c) => budgetCeiling(c, p95(frames)));
    };
    raf = requestAnimationFrame(sample);
    return () => cancelAnimationFrame(raf);
  }, [continuous]);

  const clock = clockState({ test, reduced, paused, hidden, modal: env.modal, quarantine: env.quarantine });
  const level = effectiveLevel(requested, ceiling, clock);
  useVitalSync(level, clock);
  const value = useMemo<OrganismValue>(() => ({ clock, level, requested, ceiling, paused, setPaused, setLevel, shell, setShell }),
    [clock, level, requested, ceiling, paused, shell]);
  return { value, attrs: { "data-organism-clock": clock, "data-organism-level": level } };
}
