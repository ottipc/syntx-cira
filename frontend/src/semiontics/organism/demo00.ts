// View 00 demo (80 s) — eight steps of 10 s, placed in the 180 s presentation from 1:10 to 2:30. Pure navigation of the
// bench's own state (tick, focus); narration from cira.terms.yaml (bench.demo.1–8). Same story order as demo.1–8.
export interface Demo00Step { n: number; tick: number; focus: string | null; key: string; at: string }
const START = 70, SECONDS = 10;
const clock = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
const RAW: readonly Omit<Demo00Step, "n" | "at">[] = [
  { tick: 0, focus: null, key: "bench.demo.1" },                        // one organism, three spaces, one heart
  { tick: 2, focus: "cell:a/attr:n05/state", key: "bench.demo.2" },     // the reference changes at n05
  { tick: 3, focus: null, key: "bench.demo.3" },                        // what the window cannot see stays still
  { tick: 3, focus: "cell:r/attr:n08/state", key: "bench.demo.4" },     // the engine reconstructs n08
  { tick: 3, focus: null, key: "bench.demo.5" },                        // light never crosses the barrier; only F04
  { tick: 5, focus: null, key: "bench.demo.6" },                        // evaluation outside the wall, exact fractions
  { tick: 5, focus: null, key: "bench.demo.7" },                        // a human decides
  { tick: 5, focus: null, key: "bench.demo.8" },                        // it stops when nothing is reconstructable
];
export const DEMO00 = {
  start: START, end: START + RAW.length * SECONDS, ms: SECONDS * 1000,
  steps: RAW.map((x, i): Demo00Step => ({ ...x, n: i + 1, at: clock(START + i * SECONDS) })),
} as const;
/** Next step index, or null at the end (the demo stops on the last step). */
export const demoNext = (i: number): number | null => (i + 1 < DEMO00.steps.length ? i + 1 : null);

// ---- G14 time stream (v1.3.1): one master clock for the whole demo ----------------------------------------------------
export const DEMO_TOTAL_MS = DEMO00.steps.length * DEMO00.ms;
export const stepAt = (ms: number): number => Math.min(DEMO00.steps.length - 1, Math.max(0, Math.floor(ms / DEMO00.ms)));
export const stepStartMs = (i: number): number => i * DEMO00.ms;
/** Clock texts for the time stream: elapsed / total, presentation time; whole seconds (the numbers step, never tween). */
export function demoClockText(ms: number): { elapsed: string; total: string; pres: string; sec: number } {
  const sec = Math.min(Math.floor(ms / 1000), DEMO_TOTAL_MS / 1000);
  return { elapsed: clock(sec), total: clock(DEMO_TOTAL_MS / 1000), pres: clock(DEMO00.start + sec), sec };
}
/** Phase nodes on the stream: position (% of the track) of each phase start. */
export const phaseLeft = (i: number): string => `${((100 * i) / DEMO00.steps.length).toFixed(3)}%`;
