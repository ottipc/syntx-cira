// LF-03 Taktfeld and LF-16 Stoffwechsel (Living NSFE v1.2.0, ch. 6, 9.2, 10.7, 14.10; ADR-0009). Pure automata: the
// organism's single clock, its performance levels and the homeostasis set point. The clock never produces or reads a
// tick (∂Tick/∂τ = 0); the levels only lower motion, never information.
import { BAND, MOTION, VITAL } from "../generated/tokens";

export type ClockState = "RUNNING" | "PAUSED_USER" | "SUSPENDED_ENV" | "FROZEN_TEST" | "STATIC_REDUCED";
export type Level = "VL3" | "VL2" | "VL1" | "VL0";
export type Band = "NULL" | "R" | "PHI" | "E" | "ZERO";

export const LEVELS: readonly Level[] = ["VL0", "VL1", "VL2", "VL3"];
/** DQ-08 / SK-01: VL1 is the default; VL3 is experimental and must be chosen. */
export const DEFAULT_LEVEL: Level = "VL1";
export const EXPERIMENTAL_LEVELS: ReadonlySet<Level> = new Set<Level>(["VL3"]);
/** Master period (DQ-03): one breath = brand.breath = network.pulse. */
export const MASTER_PERIOD_MS = MOTION.brand_breath;
/** Frame budget (v2.0.3 05.13): p95 of the frame interval over the 120-frame window. */
export const BUDGET_WINDOW = 120;
export const BUDGET_P95_MS = 33.3;
/** IC-33: the window measures continuous motion, not loading — the first frames after motion starts (data fetch, first
 *  render, the welcome bloom) are skipped before the 120-frame window opens. */
export const BUDGET_WARMUP_FRAMES = 90;

export interface ClockEnv {
  test: boolean; reduced: boolean; paused: boolean; hidden: boolean; modal: boolean; quarantine: boolean;
}

/** Clock automaton (LF-03 #4): test mode dominates, then reduced motion, then the user's pause, then the environment. */
export function clockState(e: ClockEnv): ClockState {
  if (e.test) return "FROZEN_TEST";
  if (e.reduced) return "STATIC_REDUCED";
  if (e.paused) return "PAUSED_USER";
  if (e.hidden || e.modal || e.quarantine) return "SUSPENDED_ENV";
  return "RUNNING";
}

/** τ advances only while RUNNING (LF-03 #9). */
export const clockRuns = (s: ClockState): boolean => s === "RUNNING";

const rank = (l: Level) => LEVELS.indexOf(l);
export const minLevel = (a: Level, b: Level): Level => (rank(a) <= rank(b) ? a : b);

/** Budget ceiling (LF-16 #5/#11, 14.10): an exceeded window lowers the ceiling to VL1 for the rest of the session;
 *  it never rises again. VL1 and VL0 carry no continuous motion and are never lowered by the budget. */
export function budgetCeiling(prev: Level, p95Ms: number): Level {
  return p95Ms > BUDGET_P95_MS ? minLevel(prev, "VL1") : prev;
}

/** p95 of a frame-interval window (same rank rule as the ambient governor). */
export function p95(frames: readonly number[]): number {
  const s = [...frames].sort((a, b) => a - b);
  return s[Math.floor(s.length * 0.95)] ?? 0;
}

/** Effective level: requested ∧ budget ceiling; reduced motion is static (VL0) regardless of choice (LF-16, 15.18). */
export function effectiveLevel(requested: Level, ceiling: Level, state: ClockState): Level {
  return state === "STATIC_REDUCED" ? "VL0" : minLevel(requested, ceiling);
}

export interface LevelCaps {
  /** continuous breath of signs (MOT20), membranes (MOT21/22), ground (DEC-09) */
  signBreath: boolean; membraneBreath: boolean; groundBreath: boolean;
  /** act-triggered dynamics: resonance (MOT23/24), attraction (MOT25), homotopy (MOT27), zoom (MOT28) */
  resonance: boolean; homotopy: boolean;
  /** event band (MOT26 status transitions, existing MOT03–18) */
  event: boolean;
}

/** LF-16 #3: VL3 full · VL2 breath only on membranes and ground · VL1 event and phase band only · VL0 static. */
export const LEVEL_CAPS: Readonly<Record<Level, LevelCaps>> = {
  VL3: { signBreath: true, membraneBreath: true, groundBreath: true, resonance: true, homotopy: true, event: true },
  VL2: { signBreath: false, membraneBreath: true, groundBreath: true, resonance: true, homotopy: true, event: true },
  VL1: { signBreath: false, membraneBreath: false, groundBreath: false, resonance: true, homotopy: true, event: true },
  VL0: { signBreath: false, membraneBreath: false, groundBreath: false, resonance: false, homotopy: false, event: false },
};

/** Does the level carry continuous (period ≥ 5 s) motion that the pause must be able to stop (LNP-21, WCAG 2.2.2)? */
export const hasContinuousMotion = (l: Level): boolean => LEVEL_CAPS[l].signBreath || LEVEL_CAPS[l].membraneBreath || LEVEL_CAPS[l].groundBreath;

/** Band of a duration in ms (10.2): 0 → ZERO, event 80–200 ms, phase 500–1200 ms, respiration 0.04–0.10 Hz. */
export function bandOfMs(ms: number): Band | null {
  if (ms === 0) return "ZERO";
  if (ms >= BAND.event_min_ms && ms <= BAND.event_max_ms) return "E";
  if (ms >= BAND.phi_min_ms && ms <= BAND.phi_max_ms) return "PHI";
  const hz = 1000 / ms;
  if (hz >= BAND.resp_min_hz - 1e-12 && hz <= BAND.resp_max_hz + 1e-12) return "R";
  return null;
}

export interface LoadStates { focus: boolean; path: boolean; level: Level; clock: ClockState; quarantine: boolean }

/** Homeostasis set point h* (9.2): minimum over active states. Quarantine, pause, reduced motion, test and VL0/VL1
 *  are 0; VL2 has no sign breath (h only reaches membranes and ground there). */
export function homeostasisTarget(s: LoadStates): number {
  if (s.quarantine || s.clock !== "RUNNING" || !hasContinuousMotion(s.level)) return 0;
  let h = 1;
  if (s.focus) h = Math.min(h, VITAL.h_focus);
  if (s.path) h = Math.min(h, VITAL.h_path);
  return h;
}

/** First-order regulator, planned per event (9.2): h(t) = h* + (h₀ − h*)·e^(−t/τ_h), τ_h = decor.yield. */
export function homeostasis(h0: number, hStar: number, tMs: number, quarantine = false): number {
  if (quarantine) return 0;
  return hStar + (h0 - hStar) * Math.exp(-tMs / MOTION.decor_yield);
}

/** Shared timeline (LF-03 #3): negative animation-delay so a carrier joins the master phase Ψ(τ) = ω_R τ at its rest
 *  phase ψ, independent of when it mounted. `now` is document-timeline time in ms; FROZEN_TEST passes now = 0. */
export function phaseDelayMs(psiRad: number, nowMs: number, periodMs: number = MASTER_PERIOD_MS): number {
  const p = ((nowMs % periodMs) + (psiRad / (2 * Math.PI)) * periodMs) % periodMs;
  return -(p < 0 ? p + periodMs : p);
}
