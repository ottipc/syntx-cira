// L3 (ADR-0009) — LF-03 clock, LF-16 levels, 9.2 homeostasis: pure automata, before the shell wiring.
import { describe, expect, it } from "vitest";
import {
  bandOfMs, budgetCeiling, clockRuns, clockState, DEFAULT_LEVEL, effectiveLevel, EXPERIMENTAL_LEVELS, hasContinuousMotion,
  homeostasis, homeostasisTarget, LEVEL_CAPS, LEVELS, MASTER_PERIOD_MS, p95, phaseDelayMs, type ClockEnv,
} from "../../src/semiontics/organism/clock";
import { MOTION, VITAL } from "../../src/semiontics/generated/tokens";

const env = (o: Partial<ClockEnv> = {}): ClockEnv => ({ test: false, reduced: false, paused: false, hidden: false, modal: false, quarantine: false, ...o });

describe("[L3][LF-03] clock automaton", () => {
  it("[LF-03 #4] precedence FROZEN_TEST > STATIC_REDUCED > PAUSED_USER > SUSPENDED_ENV > RUNNING", () => {
    expect(clockState(env())).toBe("RUNNING");
    for (const k of ["hidden", "modal", "quarantine"] as const) expect(clockState(env({ [k]: true }))).toBe("SUSPENDED_ENV");
    expect(clockState(env({ paused: true, hidden: true }))).toBe("PAUSED_USER");
    expect(clockState(env({ reduced: true, paused: true }))).toBe("STATIC_REDUCED");
    expect(clockState(env({ test: true, reduced: true, paused: true, hidden: true }))).toBe("FROZEN_TEST");
  });
  it("[LF-03 #9] τ advances only while RUNNING", () => {
    expect(["RUNNING", "PAUSED_USER", "SUSPENDED_ENV", "FROZEN_TEST", "STATIC_REDUCED"].filter((s) => clockRuns(s as never))).toEqual(["RUNNING"]);
  });
  it("[DQ-03] master period is the 14 s brand breath, inside band R", () => {
    expect(MASTER_PERIOD_MS).toBe(14000);
    expect(bandOfMs(MASTER_PERIOD_MS)).toBe("R");
  });
  it("[10.2] band classification", () => {
    expect(bandOfMs(0)).toBe("ZERO");
    expect([80, 120, 200].map(bandOfMs)).toEqual(["E", "E", "E"]);
    expect([500, 700, 1200].map(bandOfMs)).toEqual(["PHI", "PHI", "PHI"]);
    expect([10000, 25000].map(bandOfMs)).toEqual(["R", "R"]);
    expect([60, 300, 2000, 9000, 30000].map(bandOfMs)).toEqual([null, null, null, null, null]);
  });
  it("[LF-03 #3] shared timeline: carriers mounted at different times share the master phase", () => {
    const P = MASTER_PERIOD_MS;
    for (const psi of [0, 1, 2.5, 5]) {
      const ph = (mount: number, t: number) => ((((t - mount - phaseDelayMs(psi, mount)) % P) + P) % P) / P;
      expect(ph(1234, 150000)).toBeCloseTo(ph(98765, 150000), 9);
      expect(ph(0, 150000)).toBeCloseTo((((150000 % P) / P) + psi / (2 * Math.PI)) % 1, 9);
      expect(phaseDelayMs(psi, 777)).toBeLessThanOrEqual(0);
      expect(phaseDelayMs(psi, 777)).toBeGreaterThan(-P);
    }
    expect(phaseDelayMs(0, 0)).toBeCloseTo(0, 12);
    expect(phaseDelayMs(Math.PI, 0)).toBeCloseTo(-P / 2, 9);
  });
});

describe("[L3][LF-16] levels", () => {
  it("[SK-01][DQ-08] VL1 is the default; VL3 is the only experimental level", () => {
    expect(DEFAULT_LEVEL).toBe("VL1");
    expect([...EXPERIMENTAL_LEVELS]).toEqual(["VL3"]);
    expect(LEVELS).toEqual(["VL0", "VL1", "VL2", "VL3"]);
  });
  it("[LF-16 #3] capabilities: VL3 full · VL2 no sign breath · VL1 event and phase only · VL0 static", () => {
    expect(LEVEL_CAPS.VL3).toEqual({ signBreath: true, membraneBreath: true, groundBreath: true, resonance: true, homotopy: true, event: true });
    expect(LEVEL_CAPS.VL2.signBreath).toBe(false);
    expect(LEVEL_CAPS.VL2.membraneBreath && LEVEL_CAPS.VL2.groundBreath).toBe(true);
    expect(hasContinuousMotion("VL1")).toBe(false);
    expect(LEVEL_CAPS.VL1.resonance && LEVEL_CAPS.VL1.event).toBe(true);
    expect(Object.values(LEVEL_CAPS.VL0).some(Boolean)).toBe(false);
    // monotone: a lower level never carries a dynamic the higher one lacks
    for (let i = 0; i + 1 < LEVELS.length; i++) {
      const lo = LEVEL_CAPS[LEVELS[i]!], hi = LEVEL_CAPS[LEVELS[i + 1]!];
      for (const k of Object.keys(lo) as (keyof typeof lo)[]) if (lo[k]) expect(hi[k], `${LEVELS[i]} ${k}`).toBe(true);
    }
  });
  it("[14.10] budget: an exceeded p95 lowers VL3/VL2 to VL1 for the session, never lower, never back up", () => {
    const slow = Array.from({ length: 120 }, (_, i) => (i < 100 ? 16.7 : 66.6)), fast = Array.from({ length: 120 }, () => 16.7);
    expect(p95(slow)).toBeCloseTo(66.6, 6);
    expect(budgetCeiling("VL3", p95(slow))).toBe("VL1");
    expect(budgetCeiling("VL2", p95(slow))).toBe("VL1");
    expect(budgetCeiling("VL1", p95(slow))).toBe("VL1");
    expect(budgetCeiling("VL0", p95(slow))).toBe("VL0");
    expect(budgetCeiling("VL1", p95(fast))).toBe("VL1");
    expect(budgetCeiling("VL3", p95(fast))).toBe("VL3");
  });
  it("[15.18] reduced motion is static whatever was chosen; otherwise requested ∧ ceiling", () => {
    expect(effectiveLevel("VL3", "VL3", "STATIC_REDUCED")).toBe("VL0");
    expect(effectiveLevel("VL3", "VL1", "RUNNING")).toBe("VL1");
    expect(effectiveLevel("VL2", "VL3", "PAUSED_USER")).toBe("VL2");
    expect(effectiveLevel("VL0", "VL3", "RUNNING")).toBe("VL0");
  });
});

describe("[L3][9.2] homeostasis", () => {
  const base = { focus: false, path: false, level: "VL3" as const, clock: "RUNNING" as const, quarantine: false };
  it("h* is the minimum over active states", () => {
    expect(homeostasisTarget(base)).toBe(1);
    expect(homeostasisTarget({ ...base, focus: true })).toBe(VITAL.h_focus);
    expect(homeostasisTarget({ ...base, focus: true, path: true })).toBe(VITAL.h_path);
    for (const o of [{ quarantine: true }, { clock: "PAUSED_USER" as const }, { clock: "FROZEN_TEST" as const }, { clock: "STATIC_REDUCED" as const },
      { clock: "SUSPENDED_ENV" as const }, { level: "VL1" as const }, { level: "VL0" as const }]) expect(homeostasisTarget({ ...base, ...o })).toBe(0);
  });
  it("first-order regulator with τ_h = decor.yield; quarantine sets 0 at once", () => {
    expect(homeostasis(1, 0.6, 0)).toBe(1);
    expect(homeostasis(1, 0.6, MOTION.decor_yield)).toBeCloseTo(0.6 + 0.4 / Math.E, 12);
    expect(homeostasis(1, 0.6, 1e6)).toBeCloseTo(0.6, 12);
    expect(homeostasis(1, 0.6, 0, true)).toBe(0);
  });
});
