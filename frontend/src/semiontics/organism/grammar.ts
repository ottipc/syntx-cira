// Organismic motion grammar G1–G13 (addendum v1.3): pure geometry, phases and state→rhythm mappings for View 00.
// Every period is a harmonic of the 14 s master period; every form has exactly one meaning. Phases in rad (data-vit-psi).
import { FIELD_ANGLES, FIELD_BODY, HEART, HEART_GEOM, LOBE, ORGAN_R, ORGAN_RINGS, RING_R, WALLS, polar } from "./calyx";
import type { P2 } from "./potential";
import { semAttrs } from "../primitives/_util";
import type { SemId } from "../generated/sem";

const TAU = 2 * Math.PI, f = (q: P2) => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
const wrap = (x: number) => ((x % TAU) + TAU) % TAU;
/** Phase (rad on the 14 s master circle) of a delay in ms. */
export const psiOfMs = (ms: number) => wrap((TAU * ms) / 14000);

// ---- G1/G2 heart and pulse wave --------------------------------------------------------------------------------------
export const PULSE = { r0: 96, r1: 470, travel: 0.6, period: 7000 } as const;
/** The lit part of the field (everything but the reference side behind the barrier): mask for the pulse wave. */
export function shadowSector(r0: number, r1: number): string {
  const [w0, w1] = [WALLS[1], WALLS[0]];
  return `M ${f(polar(w0.a, r0))} L ${f(polar(w0.a, r1))} A ${r1} ${r1} 0 0 1 ${f(polar(w1.a, r1))} L ${f(polar(w1.a, r0))} A ${r0} ${r0} 0 0 0 ${f(polar(w0.a, r0))} Z`;
}
/** v1.3.3 M1: absorption points every 72 units (half the CP10 density — calmer wall, fewer layers). */
export const ABSORB_STEP = 72;
/** G6: absorption points on both walls; each lights when the pulse wave arrives there (phase from its radius). */
export function absorbPoints(): { at: P2; psi: number }[] {
  return WALLS.flatMap(({ a, r1, r2 }) => {
    const out: { at: P2; psi: number }[] = [];
    for (let r = Math.max(r1, PULSE.r0) + 10; r <= Math.min(r2, PULSE.r1); r += ABSORB_STEP) {
      const t = (PULSE.travel * PULSE.period * (r - PULSE.r0)) / (PULSE.r1 - PULSE.r0);
      out.push({ at: polar(a, r), psi: psiOfMs(t) });
    }
    return out;
  });
}

// ---- G3/G4 engine orbits, depth orbits ----------------------------------------------------------------------------------
export const ENGINE_ORBITS = { fwd: 124, inv: 131 } as const;
/** Satellite start angles: on field bodies (F04 · F07 · F01 forward, F02 · F05 · F07 inverse); one revolution =
 *  56 s = 8 beats, so the satellites pass the field ring in the heart's rhythm. */
export const SAT_ANGLES = { fwd: [268, 28, 148], inv: [188, 312, 30] } as const;
export const satellites = (r: number, n: number, a0 = 0): P2[] => Array.from({ length: n }, (_, i) => polar(a0 + (360 * i) / n, r));
export const satellitesAt = (r: number, angles: readonly number[]): P2[] => angles.map((a) => polar(a, r));
export const DEPTH = [{ r: 455, n: 3, cls: "back" }, { r: 508, n: 4, cls: "mid" }, { r: 562, n: 5, cls: "front" }] as const;

// ---- G5 impulses on declared lanes -------------------------------------------------------------------------------------
/** Impulses per lane from the actual state: the number of living (non-silent) signs in the organ the lane belongs to,
 *  one impulse per four signs, at least one when anything lives, none when nothing does. */
export const impulseCount = (living: number): number => (living === 0 ? 0 : Math.min(3, Math.max(1, Math.round(living / 4))));
/** Dash pattern for n impulses on a path with pathLength 100. */
export const impulseDash = (n: number): string => (n === 0 ? "0 100" : `3 ${(100 / n - 3).toFixed(2)}`);
/** Comet (v1.3.1): head and fading tail with the same offset — the head sits at the front end of its tail, so both move
 *  as one body without any phase trick. */
export function cometDash(n: number): { head: string; tail: string } {
  if (n === 0) return { head: "0 100", tail: "0 100" };
  const per = 100 / n;
  return { head: `0 8.5 2.5 ${(per - 11).toFixed(2)}`, tail: `11 ${(per - 11).toFixed(2)}` };
}
/** Evaluation lanes (15.20): F06 reads Ω_A and Ω_R from outside the wall — into the bridge, never through the wall. */
export function evalLanes(): { id: string; space: "A" | "R"; d: string }[] {
  const a0 = { x: LOBE.A.x - 20, y: LOBE.A.y + ORGAN_R + 4 }, a1 = { x: 470, y: 888 };
  const r0 = { x: LOBE.R.x - 70, y: LOBE.R.y + ORGAN_R - 18 }, r1 = { x: 714, y: 892 };
  return [
    { id: "A>M", space: "A", d: `M ${f(a0)} C ${f({ x: a0.x - 10, y: a0.y + 70 })} ${f({ x: a1.x + 20, y: a1.y - 60 })} ${f(a1)}` },
    { id: "R>M", space: "R", d: `M ${f(r0)} C ${f({ x: 1150, y: 760 })} ${f({ x: 860, y: 768 })} ${f(r1)}` },
  ];
}
/** G13: curved resonance line between two points, bent away from the heart side. */
export function resonanceCurve(p: P2, q: P2, bend = 0.22): string {
  const m = { x: (p.x + q.x) / 2, y: (p.y + q.y) / 2 }, dx = q.x - p.x, dy = q.y - p.y;
  return `M ${f(p)} Q ${f({ x: m.x - dy * bend, y: m.y + dx * bend })} ${f(q)}`;
}

// ---- G8 auras, organ interior run --------------------------------------------------------------------------------------
/** Aura period per organ: Ω_A deep and calm, Ω_O in the heart's beat, Ω_R faster (the engine works). */
export const AURA_PERIOD = { A: 14000, O: 7000, R: 3500 } as const;
export const organRun = (k: "A" | "O" | "R"): string => {
  const c = LOBE[k], r = ORGAN_RINGS.r2 + 16;
  return `M ${f({ x: c.x, y: c.y - r })} A ${r} ${r} 0 1 1 ${f({ x: c.x - 0.01, y: c.y - r })} Z`;
};

// ---- G12 field glyphs ----------------------------------------------------------------------------------------------------
export type StageRhythm = "calm" | "busy" | "stutter" | "still";
export function rhythmOf(status: string | undefined): StageRhythm {
  return status === "COMPLETED" || status === "PARTIAL" ? "calm" : status === "RUNNING" ? "busy" : status === "FAILED" || status === "BLOCKED" ? "stutter" : "still";
}
/** Field → pipeline stages that drive its glyph (F07, the workspace, follows the experiment itself). */
export const FIELD_STAGES: readonly (readonly string[])[] = [["DEFINITIONS"], ["DEFINITIONS"], ["EMULATION"], ["OBSERVATION"], ["FORWARD", "INVERSE", "MERGE"], ["STABILITY", "EVALUATION"], []];
const ORDER = ["FAILED", "BLOCKED", "RUNNING", "CREATED", "PARTIAL", "COMPLETED"];
/** Worst status of the given stages (a failure anywhere stutters the whole field). */
export function fieldStatus(i: number, stages: readonly { stage: string; status: string }[], experiment: string): string {
  const own = FIELD_STAGES[i] ?? [];
  if (!own.length) return experiment;
  const s = stages.filter((q) => own.includes(q.stage)).map((q) => q.status);
  return s.length ? s.sort((a, b) => ORDER.indexOf(a) - ORDER.indexOf(b))[0]! : "CREATED";
}
/** Glyph geometry of field i (centred on the body; an invisible bounding circle keeps rotation about the centre). */
export function fieldGlyph(i: number, c: P2): { bound: number; d: string; dots: P2[] } {
  const R = FIELD_BODY - 13, p = (a: number, r: number) => ({ x: c.x + r * Math.cos((a * Math.PI) / 180), y: c.y + r * Math.sin((a * Math.PI) / 180) });
  const poly = (n: number, r: number, a0: number) => Array.from({ length: n }, (_, k) => p(a0 + (360 * k) / n, r));
  switch (i) {
    case 0: { const q = poly(5, R, -90); return { bound: R, d: `M ${q.map(f).join(" L ")} Z M ${f(q[0]!)} L ${f(q[2]!)} M ${f(q[1]!)} L ${f(q[3]!)}`, dots: q }; }
    case 1: { const dm = (a: number) => { const m = p(a, R - 3); return `M ${f({ x: m.x, y: m.y - 5 })} L ${f({ x: m.x + 5, y: m.y })} L ${f({ x: m.x, y: m.y + 5 })} L ${f({ x: m.x - 5, y: m.y })} Z`; }; return { bound: R, d: `${dm(-90)} ${dm(90)}`, dots: [] }; }
    case 2: return { bound: R, d: `M ${f(p(-90, R))} A ${R} ${R} 0 1 1 ${f(p(-90.1, R))}`, dots: [p(-90, R)] };
    case 3: return { bound: R, d: poly(6, R, 0).map((q, k) => `M ${f(q)} L ${f(p(60 * k + 75, R * 0.45))}`).join(" "), dots: [] };
    case 4: return { bound: R, d: `M ${f(p(-90, R))} A ${R} ${R} 0 1 1 ${f(p(-90.1, R))} M ${f(p(-90, R - 7))} A ${R - 7} ${R - 7} 0 1 1 ${f(p(-90.1, R - 7))}`, dots: [p(0, R), p(180, R - 7)] };
    case 5: return { bound: R, d: `M ${f(p(180, R))} L ${f(p(0, R))} M ${f(p(-90, 6))} L ${f(c)}`, dots: [p(180, R), p(0, R)] };
    default: { const g: P2[] = []; for (const dx of [-1, 0, 1]) for (const dy of [-1, 0, 1]) g.push({ x: c.x + dx * 11, y: c.y + dy * 11 }); return { bound: R, d: "", dots: g }; }
  }
}
export const FIELD_CENTRES = (): P2[] => FIELD_ANGLES.map((a) => polar(a, RING_R));
export const HEART_P: P2 = HEART;

/** G11: two interference rings in antiphase (half of the 3.5 s period = 1.75 s). */
export const INTERFERENCE = [0, psiOfMs(1750)] as const;
/** G13: the heart answers half a resonance period after the impulse arrives. */
export const RES_RETURN = psiOfMs(875);
/** Lens v1.3: organism intensity, generous ranges. [css var, term, min, max, step, decimals] */
export const LENS_OG = [["--og-heart", "bench.lens.og.heart", 0, 2.5, 0.05, 2], ["--og-aura", "bench.lens.og.aura", 0, 2.5, 0.05, 2],
  ["--og-impulse", "bench.lens.og.impulse", 0, 2.5, 0.05, 2], ["--og-rotation", "bench.lens.og.rotation", 0.1, 2.5, 0.05, 2],
  ["--og-cells", "bench.lens.og.cells", 0, 2.5, 0.05, 2], ["--og-depth", "bench.lens.og.depth", 0, 2.5, 0.05, 2]] as const;
export const LENS_DEFAULTS: Readonly<Record<string, number>> = Object.fromEntries(LENS_OG.map(([v]) => [v, 1]));
/** Living signs of an organ: carriers with a vitality class (V0 absence and fixed signs carry none). A vitality
 *  property of the presentation, not a domain count; drives the impulses on the organ's lanes (G5). */
export const livingCount = (cs: readonly { sem: SemId; epi: string | null }[]): number => cs.filter((c) => "data-vit" in semAttrs(c.sem, undefined, c.epi ?? undefined)).length;

// ---- v1.3.1 one phase field: every motion takes its phase from the heart's pulse wave ---------------------------------
/** Arrival of the pulse wave at radius r (ms after the lub), and its phase on the master circle. */
export const arrivalMs = (r: number): number => (PULSE.travel * PULSE.period * Math.max(0, r - PULSE.r0)) / (PULSE.r1 - PULSE.r0);
export const arrivalPsi = (r: number): number => psiOfMs(arrivalMs(r));
/** Field bodies swell when the wave reaches them; lanes launch their impulse when the wave reaches the lane start. */
export const FIELD_PSI = arrivalPsi(RING_R);
export const lanePsi = (startR: number): number => arrivalPsi(startR);
/** Skins of an organ: luminous membranes at +6/+12/+20 px; phase lag outward (a wave across the skin). */
export const SKIN_GROW = [6, 12, 20] as const;

// ---- G13 coherence (Kuramoto order parameter) ----------------------------------------------------------------------------
/** r = |mean(e^{iψ})| over the phases of a resonant set: 1 = fully coherent, near 0 = spread. */
export function orderParameter(psis: readonly number[]): number {
  if (!psis.length) return 0;
  const c = psis.reduce((s0, p) => s0 + Math.cos(p), 0) / psis.length, s1 = psis.reduce((s0, p) => s0 + Math.sin(p), 0) / psis.length;
  return Math.hypot(c, s1);
}
export const COHERENCE_R = 236 as const;

// ---- lens presets -------------------------------------------------------------------------------------------------------
export const PRESETS: Readonly<Record<"studio" | "screen" | "calm", Readonly<Record<string, number>>>> = {
  studio: { "--og-heart": 1, "--og-aura": 1, "--og-impulse": 1, "--og-rotation": 1, "--og-cells": 1, "--og-depth": 1 },
  screen: { "--og-heart": 1.6, "--og-aura": 1.5, "--og-impulse": 1.7, "--og-rotation": 1, "--og-cells": 1.4, "--og-depth": 1.4 },
  calm: { "--og-heart": 0.6, "--og-aura": 0.7, "--og-impulse": 0.5, "--og-rotation": 0.6, "--og-cells": 0.6, "--og-depth": 0.5 },
};

/** Rim light of a body: a linear gradient across it, bright on the side facing the heart (the only light source). */
export function rimLine(c: P2, r: number): { x1: number; y1: number; x2: number; y2: number } {
  const dx = HEART.x - c.x, dy = HEART.y - c.y, d = Math.hypot(dx, dy) || 1;
  return { x1: c.x - (dx / d) * r, y1: c.y - (dy / d) * r, x2: c.x + (dx / d) * r, y2: c.y + (dy / d) * r };
}
export const SKIN_GRAD_R = ORGAN_R + 34;
export const LOCKED_R = 1;
/** Phase node state on the time stream (G14). */
export const nodeState = (j: number, i: number): "done" | "now" | "next" => (j < i ? "done" : j === i ? "now" : "next");
export const demoPrev = (i: number): number => Math.max(0, i - 1);
export const demoFwd = (i: number): number => Math.min(7, i + 1);

/** v1.3.2 glow rim: the organ's vigor 0–10 = share of living signs (state-driven pulse strength; the Auras slider multiplies). */
export const vigorOf = (cs: readonly { sem: SemId; epi: string | null }[]): number => (cs.length ? Math.round((10 * livingCount(cs)) / cs.length) : 0);

// ---- v1.3.3 calm hierarchy, cascade, membranes, heart, labels (addendum v1.3.3 M1–M8) ----------------------------------
/** M1 motion tiers: periods (ms) per tier — primary and secondary in the beat, tertiary slow. */
export const TIERS = { primary: [7000, 14000], secondary: [7000, 14000], tertiary: [28000, 56000, 112000] } as const;
/** M2 phase cascade: the heart first, Ω_A 120° behind, Ω_O 240°, Ω_R closes the circle (360° = the next heartbeat). */
export const CASCADE: Readonly<Record<"A" | "O" | "R", number>> = { A: wrap(-TAU / 3), O: wrap((-2 * TAU) / 3), R: wrap(-TAU) };
/** M5 peristalsis: inner skin first, seam 0.4 s later, outer haze 0.8 s later (phases of the three membrane layers). */
export const MEMBRANE_LAG_MS = [0, 400, 800] as const;
export const membranePsi = (k: "A" | "O" | "R"): number[] => MEMBRANE_LAG_MS.map((ms) => wrap(CASCADE[k] - psiOfMs(ms)));
/** M5 outer haze: a soft halo circle around the organ (gradient, no filter); its radius in design units. */
export const HAZE_R = ORGAN_R + 72;
/** M2 overtone: the innermost run keeps the organ's own rhythm (Ω_A calm, Ω_R working), slower than before. */
export const RUN_PERIOD = { A: 28000, O: 14000, R: 7000 } as const;
/** M4 depth wave: three rings inside the heart core, a third of the period apart. */
export const DEEP_PSI = [0, 1, 2].map((k) => wrap((-k * TAU) / 3));
/** M4 corona: n soft rays between r0 and r1 around the heart (tapered wedges), rotated slowly as one body. */
export function coronaRays(n: number, r0: number, r1: number, a0 = 0): string {
  const out: string[] = [];
  for (let k = 0; k < n; k++) {
    const a = a0 + (360 * k) / n, w = 360 / n / 7;
    out.push(`M ${f(polar(a - w, r0))} L ${f(polar(a, r1))} L ${f(polar(a + w, r0))} Z`);
  }
  return out.join(" ");
}
/** M7 field title inside its body: split at a hyphen (kept on the first line), lines centred; long lines are fitted to
 *  the body (≤ FIT units at the given size, estimated 0.68 em per capital). */
export const FIELD_TITLE = { size: 12, fit: 78, em: 0.68, lead: 13 } as const;
export function fieldTitle(text: string, at: P2): { lines: { text: string; x: number; y: number; fit: number | undefined }[]; id: P2 } {
  const parts = text.includes("-") ? [text.slice(0, text.indexOf("-") + 1), text.slice(text.indexOf("-") + 1)] : [text];
  const y0 = at.y + 5 - ((parts.length - 1) * FIELD_TITLE.lead) / 2;
  return {
    lines: parts.map((t, i) => ({ text: t, x: at.x, y: y0 + i * FIELD_TITLE.lead, fit: t.length * FIELD_TITLE.size * FIELD_TITLE.em > FIELD_TITLE.fit ? FIELD_TITLE.fit : undefined })),
    id: { x: at.x, y: y0 - 15 },
  };
}
/** M8 status line under the heart: two lines between the lower field bodies. */
export const STATUS = { l1: { x: HEART.x, y: HEART.y + 102 }, l2: { x: HEART.x, y: HEART.y + 118 } } as const;
/** M7 label sizes (design units) of the new hierarchy; the arc line of a field body is checked against its arc. */
export const LABEL = { organTitle: 16, organSub: 12.5, kicker: 11.5, kickerSub: 11, arc: 11, stage: 10.5, tick: 11, caption: 11, minimum: 11 } as const;
/** M4 heart layers (design units): light disc and depth rings inside the core, two corona bodies of soft rays. */
export const HEART_L = { light: HEART_GEOM.core - 3, deep: HEART_GEOM.core - 8, coronaA: coronaRays(24, HEART_GEOM.ring + 8, HEART_GEOM.ring + 66),
  coronaB: coronaRays(16, HEART_GEOM.ring + 12, HEART_GEOM.ring + 46, 11.25), coronaR: HEART_GEOM.ring + 72 } as const;
