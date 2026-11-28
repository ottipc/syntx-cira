// L9 (ADR-0009) — 14.10 planning time per commit ≤ 8 ms at the fixture size (10 nodes, 9 relations), pure functions.
import { describe, expect, it } from "vitest";
import { couplingSpec, restPhases } from "../../src/semiontics/organism/phase";
import { shellLayout, TOPO_SHELLS } from "../../src/semiontics/organism/shell";
import { haloPlan } from "../../src/semiontics/organism/vital";
import { layout } from "../../src/views/02-topology/layout";
import { resolveResonance, resonanceVM } from "../../src/views/02-topology/model";
import { EXP, snapshot } from "../helpers/snapshots";

describe("[L9][14.10] planning budget", () => {
  it("couplings, phases, all four shells and 120 halo plans stay within 8 ms per commit", () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const tp = snapshot<any>(`/experiments/${EXP.baseline}/topology`).topology, L = layout(tp), vm = resonanceVM(tp);
    const ids = [...tp.nodes.map((n: { node_id: string }) => n.node_id), ...tp.relations.map((r: { relation_id: string }) => r.relation_id)];
    const commit = () => {
      restPhases(couplingSpec(ids, (f) => resolveResonance(f, vm), "v02"));
      for (const s of TOPO_SHELLS) shellLayout(L.nodes, L.edges, s, "node:n08", L);
      for (let i = 0; i < 120; i++) haloPlan("SEM-021", "V3", { x: i, y: 0, w: 80, h: 24 }, 16, 1);
    };
    for (let i = 0; i < 5; i++) commit();
    const t: number[] = [];
    for (let i = 0; i < 25; i++) { const a = performance.now(); commit(); t.push(performance.now() - a); }
    t.sort((a, b) => a - b);
    expect(t[Math.floor(t.length / 2)]!, `median ${t[12]} ms`).toBeLessThanOrEqual(8);
  });
});
