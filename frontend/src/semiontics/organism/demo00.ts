// Joint 80 s demo across both GUIs (addendum v1.3.2): eight phases of 10 s, presentation 1:10–2:30. Pure data and
// timing; the director (src/demo) executes the actions on the real UI — a visible pointer moves first, then it clicks.
export type DemoGui = "bench" | "shell";
export type DemoAction =
  | { at: number; kind: "point"; sel: string }
  | { at: number; kind: "click"; sel: string }
  | { at: number; kind: "view"; view: string; focus?: string | null }
  | { at: number; kind: "focusEl"; sel: string };
export interface Demo00Step { n: number; gui: DemoGui; key: string; watch: string; phase: string; at: string }
const START = 70, SECONDS = 10;
const clock = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
const GUI: readonly DemoGui[] = ["bench", "bench", "bench", "bench", "shell", "shell", "shell", "shell"];
export const DEMO00 = {
  start: START, end: START + GUI.length * SECONDS, ms: SECONDS * 1000,
  steps: GUI.map((gui, i): Demo00Step => ({ n: i + 1, gui, key: `bench.demo.${i + 1}`, watch: `bench.demo.watch.${i + 1}`, phase: `bench.demo.phase.${i + 1}`, at: clock(START + i * SECONDS) })),
} as const;
const cell = (s: string, n: string) => `.lobe-${s} [data-attribute="attr:${n}/state"]`;
/** The script: every interaction is preceded by the pointer travelling to its target (≈ 1 s). */
export const DEMO_ACTIONS: readonly DemoAction[] = [
  // 1 · the living organism (0–10 s): the pointer rests on the heart
  { at: 2500, kind: "point", sel: ".bench-heart" },
  // 2 · resonance (10–20 s): two information packets
  { at: 10500, kind: "point", sel: cell("a", "n05") }, { at: 11600, kind: "click", sel: cell("a", "n05") },
  { at: 15300, kind: "point", sel: cell("r", "n08") }, { at: 16400, kind: "click", sel: cell("r", "n08") },
  // 3 · time (20–30 s): t0 → t2 → t3 → t5, each a heart event
  { at: 20300, kind: "point", sel: '[data-tick="0"]' }, { at: 21100, kind: "click", sel: '[data-tick="0"]' },
  { at: 22900, kind: "point", sel: '[data-tick="2"]' }, { at: 23700, kind: "click", sel: '[data-tick="2"]' },
  { at: 25300, kind: "point", sel: '[data-tick="3"]' }, { at: 26100, kind: "click", sel: '[data-tick="3"]' },
  { at: 27700, kind: "point", sel: '[data-tick="5"]' }, { at: 28500, kind: "click", sel: '[data-tick="5"]' },
  // 4 · the human decision (30–40 s): Approve opens the analytic GUI
  { at: 31000, kind: "point", sel: '[data-action="approve"]' }, { at: 33600, kind: "click", sel: '[data-action="approve"]' },
  // 5 · metrics (40–50 s)
  { at: 40400, kind: "point", sel: '[data-term="view.09"]' }, { at: 41300, kind: "view", view: "STRUCTURAL_METRICS", focus: null },
  { at: 43600, kind: "point", sel: '[data-metric="M01"]' }, { at: 44500, kind: "focusEl", sel: '[data-metric="M01"]' },
  { at: 46900, kind: "point", sel: '[data-metric="M11"]' }, { at: 47800, kind: "focusEl", sel: '[data-metric="M11"]' },
  // 6 · topology (50–60 s)
  { at: 50400, kind: "point", sel: '[data-term="view.02"]' }, { at: 51300, kind: "view", view: "TOPOLOGY_GRAPH", focus: null },
  { at: 54000, kind: "point", sel: '[data-node="node:n08"]' }, { at: 55000, kind: "click", sel: '[data-node="node:n08"]' },
  // 7 · system relations (60–70 s): one attribute across three spaces
  { at: 60400, kind: "point", sel: '[data-term="view.03"]' }, { at: 61300, kind: "view", view: "TEMPORAL_STATE_EXPLORER", focus: "attr:n08/state" },
  { at: 64200, kind: "point", sel: '[data-focus-id="attr:n08/state"]' },
  // 8 · back to the living organism (70–80 s)
  { at: 71200, kind: "point", sel: '[data-action="organism-return"]' }, { at: 73400, kind: "click", sel: '[data-action="organism-return"]' },
];
export const DEMO_TOTAL_MS = DEMO00.steps.length * DEMO00.ms;
export const stepAt = (ms: number): number => Math.min(DEMO00.steps.length - 1, Math.max(0, Math.floor(ms / DEMO00.ms)));
export const stepStartMs = (i: number): number => i * DEMO00.ms;
/** Actions due at `ms` that have not run yet (indices into DEMO_ACTIONS). */
export const dueActions = (ms: number, done: readonly number[]): number[] =>
  DEMO_ACTIONS.map((a, i) => (a.at <= ms && !done.includes(i) ? i : -1)).filter((i) => i >= 0);
/** Actions that belong to phases before i (skipped when seeking forward). */
export const actionsBefore = (ms: number): number[] => DEMO_ACTIONS.map((a, i) => (a.at < ms ? i : -1)).filter((i) => i >= 0);
/** Clock texts: elapsed / total, presentation time; whole seconds (the numbers step, never tween). */
export function demoClockText(ms: number): { elapsed: string; total: string; pres: string; sec: number } {
  const sec = Math.min(Math.floor(ms / 1000), DEMO_TOTAL_MS / 1000);
  return { elapsed: clock(sec), total: clock(DEMO_TOTAL_MS / 1000), pres: clock(START + sec), sec };
}
export const demoNext = (i: number): number | null => (i + 1 < DEMO00.steps.length ? i + 1 : null);
export const phaseLeft = (i: number): string => `${((100 * i) / DEMO00.steps.length).toFixed(3)}%`;
