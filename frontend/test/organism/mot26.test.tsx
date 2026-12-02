// L4 (ADR-0009) — MOT26 and event priority wiring in the shell (10.3, 10.6): only while signs breathe (VL3).
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { useVitalSync } from "../../src/shell/useVitalSync";

afterEach(cleanup);
const frames = (n: number) => new Promise<void>((r) => { const step = (k: number) => (k ? requestAnimationFrame(() => step(k - 1)) : r()); step(n); });

function Probe({ level, vit, exempt }: { level: "VL1" | "VL3"; vit: string; exempt?: boolean }) {
  useVitalSync(level, "RUNNING");
  return <main data-zone="C"><span data-testid="c" data-sem="SEM-018" data-vit={vit} {...(exempt ? { "data-attn": "exempt" } : {})} /></main>;
}

describe("[L4][MOT26] status transition breathes in again from silence", () => {
  it("VL3: a class change sets data-vit-shift for two frames, then releases it", async () => {
    const r = render(<Probe level="VL3" vit="V1" />);
    await frames(2);
    r.rerender(<Probe level="VL3" vit="V3" />);
    await Promise.resolve();
    expect(r.getByTestId("c").dataset.vitShift).toBe("");
    await frames(3);
    expect(r.getByTestId("c").dataset.vitShift).toBeUndefined();
  });
  it("never on exempt carriers; nothing at VL1", async () => {
    const r = render(<Probe level="VL3" vit="V1" exempt />);
    r.rerender(<Probe level="VL3" vit="V3" exempt />);
    await Promise.resolve();
    expect(r.getByTestId("c").dataset.vitShift).toBeUndefined();
    const q = render(<Probe level="VL1" vit="V1" />);
    q.rerender(<Probe level="VL1" vit="V3" />);
    await Promise.resolve();
    expect(q.getAllByTestId("c").every((e) => e.dataset.vitShift === undefined)).toBe(true);
  });
});
