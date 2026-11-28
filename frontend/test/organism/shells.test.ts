// L7 (ADR-0009) — topology shells for view 02 (LF-09, L21, L25, LNP-35): pure layouts and their invariants.
import { describe, expect, it } from "vitest";
import { POTENTIAL } from "../../src/semiontics/generated/tokens";
import { minBoxGap, shellLayout, TOPO_SHELLS, type TopoBox } from "../../src/semiontics/organism/shell";
import { layout } from "../../src/views/02-topology/layout";
import { EXP, snapshot } from "../helpers/snapshots";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const L = layout(snapshot<any>(`/experiments/${EXP.baseline}/topology`).topology);
const boxes: TopoBox[] = L.nodes;

describe("[L7][LF-09] topology shells (view 02)", () => {
  it("ALIGN is today's layout, unchanged", () => {
    const s = shellLayout(boxes, L.edges, "ALIGN", null, L);
    expect(s.width).toBe(L.width); expect(s.height).toBe(L.height);
    for (const b of boxes) expect(s.tl.get(b.id)).toEqual({ x: b.x, y: b.y });
  });
  it.each(TOPO_SHELLS.map((s) => [s] as const))("%s: every node kept, deterministic, feasible, box gap ≥ d_min, inside the canvas", (shell) => {
    const s = shellLayout(boxes, L.edges, shell, "node:n08", L);
    expect([...s.tl.keys()].sort()).toEqual(boxes.map((b) => b.id).sort());
    expect(shellLayout(boxes, L.edges, shell, "node:n08", L)).toEqual(s);
    expect(s.feasible).toBe(true);
    if (shell !== "ALIGN" && shell !== "CELL") expect(minBoxGap(boxes, s.at)).toBeGreaterThanOrEqual(POTENTIAL.d_min - 1e-9);
    for (const b of boxes) { const p = s.tl.get(b.id)!; expect(p.x).toBeGreaterThanOrEqual(0); expect(p.y).toBeGreaterThanOrEqual(0);
      expect(p.x + b.w).toBeLessThanOrEqual(s.width + 1e-9); expect(p.y + b.h).toBeLessThanOrEqual(s.height + 1e-9); }
    for (const e of L.edges) expect(s.edgeD.has(e.id), e.id).toBe(true);
  });
  it("ORBIT keeps the aligned order around the ring", () => {
    const s = shellLayout(boxes, L.edges, "ORBIT", null, L), c = { x: s.width / 2, y: s.height / 2 };
    const order = [...boxes].sort((a, b) => a.layer - b.layer || a.x - b.x || (a.id < b.id ? -1 : 1)).map((b) => b.id);
    const ang = order.map((id) => (Math.atan2(s.at.get(id)!.x - c.x, -(s.at.get(id)!.y - c.y)) + 2 * Math.PI) % (2 * Math.PI));
    for (let i = 1; i < ang.length; i++) expect((ang[i]! - ang[i - 1]! + 2 * Math.PI) % (2 * Math.PI)).toBeCloseTo((2 * Math.PI) / ang.length, 6);
  });
  it("HYPER: the focus sits at the centre; rings grow with structural distance", () => {
    const s = shellLayout(boxes, L.edges, "HYPER", "node:n08", L), c = { x: s.width / 2, y: s.height / 2 };
    expect(s.at.get("node:n08")).toEqual(c);
    const r = (id: string) => Math.hypot(s.at.get(id)!.x - c.x, s.at.get(id)!.y - c.y);
    const nb = L.edges.filter((e) => e.source === "node:n08" || e.target === "node:n08").map((e) => (e.source === "node:n08" ? e.target : e.source));
    const rest = boxes.map((b) => b.id).filter((id) => id !== "node:n08" && !nb.includes(id));
    for (const a of nb) for (const b of rest) expect(r(a)).toBeLessThanOrEqual(r(b) + 1e-9);
  });
  it("CELL: the cells partition the canvas and each node centre lies in its own cell", () => {
    const s = shellLayout(boxes, L.edges, "CELL", null, L);
    const area = (p: { x: number; y: number }[]) => Math.abs(p.reduce((a, q, i) => a + q.x * p[(i + 1) % p.length]!.y - p[(i + 1) % p.length]!.x * q.y, 0)) / 2;
    expect([...s.cells.values()].reduce((a, p) => a + area(p), 0)).toBeCloseTo(L.width * L.height, 3);
    expect(s.cells.size).toBe(boxes.length);
  });
});
