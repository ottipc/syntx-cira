// LF-19 Identitätsfeld and LF-20 Runden (Living NSFE v1.2.0, 21.4.3, 21.4.4; LNP-35, LNP-39; ADR-0009). Pure: the
// organism's identity signature, invariant under every shell and manifestation change, and the four recursion laws.
import type { VClass } from "../generated/sem";

export interface IdentityInput {
  heart: { cx: number; cy: number; R: number };
  clockState: string;
  classes: ReadonlyMap<string, VClass>;
  /** rest graph G_R as components (id lists) and their phases */
  components: readonly (readonly string[])[];
  phases: ReadonlyMap<string, number>;
  seals: readonly string[];
  barrier: readonly string[];
}

/** ID(O) as a canonical string: heart, clock, classes, G_R up to isomorphism (sorted component sizes) with the exact
 *  partition, component phases, seals and barrier. Positions never enter (LNP-35). */
export function identitySignature(o: IdentityInput): string {
  const sorted = <T,>(xs: Iterable<T>, k: (x: T) => string) => [...xs].sort((a, b) => (k(a) < k(b) ? -1 : k(a) > k(b) ? 1 : 0));
  return JSON.stringify({
    heart: [o.heart.cx, o.heart.cy, o.heart.R], clock: o.clockState,
    classes: sorted(o.classes, ([id]) => id),
    shape: o.components.map((c) => c.length).sort((a, b) => a - b),
    partition: sorted(o.components.map((c) => [...c].sort()), (c) => c[0] ?? ""),
    phases: sorted(o.phases, ([id]) => id).map(([id, p]) => [id, Math.round(p * 1e9) / 1e9]),
    seals: [...o.seals].sort(), barrier: [...o.barrier].sort(),
  });
}

export const sameIdentity = (a: IdentityInput, b: IdentityInput): boolean => identitySignature(a) === identitySignature(b);

export type Decision = "APPROVED" | "REJECTED";
export interface Round { n: number; seals: readonly { id: string; decision: Decision }[]; terminated?: "EXHAUSTED" | "STOPPED" }

/** R2: approval and rejection seals look alike — same salience (shape class, size, motion), only the term differs. */
export const sealSalience = (_d: Decision): { shape: string; size: number; motionMs: number } => ({ shape: "seal-square", size: 1, motionMs: 0 });

/** R3/R4: every round stays a readable step with its seals; an exhausted reconstruction ends with the boundary signature. */
export function roundTrace(rounds: readonly Round[]): { steps: readonly number[]; seals: readonly string[]; boundary: boolean } {
  const rs = [...rounds].sort((a, b) => a.n - b.n);
  return { steps: rs.map((r) => r.n), seals: rs.flatMap((r) => r.seals.map((s) => `${r.n}:${s.id}:${s.decision}`)), boundary: rs.at(-1)?.terminated === "EXHAUSTED" };
}
