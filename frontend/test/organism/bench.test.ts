// L8 (ADR-0009) — View 00 as a test-bench page outside VIEW_IDS (DQ-04, LF-18): route, selection, membranes, bridge.
import { describe, expect, it } from "vitest";
import { benchKey } from "../../src/App";
import { gridSites } from "../../src/semiontics/organism/shell";
import { insideContour, membranePx } from "../../src/semiontics/organism/membrane";
import { VIEW_IDS } from "../../src/session";
import { bridge, fieldRing, lobes, resolveResonance, resonanceVM } from "../../src/views/00-living/model";
import { EXP, snapshot } from "../helpers/snapshots";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type J = any;
const X = (p: string) => `/experiments/${EXP.baseline}${p}`;
const st = snapshot<J>(X("/states?tick=3")), ob = snapshot<J>(X("/observations?tick=3"));
const rec = snapshot<J>(X("/results?tick=3&attempt=0&direction=merged")).reconstruction;
const L = lobes(st, ob, rec);

describe("[L8][DQ-04] View 00 test bench", () => {
  it("own route outside the session contract; the eleven views are unchanged", () => {
    expect(benchKey(`/bench/living/${EXP.baseline}`, "?tick=3&lang=de")).toMatchObject({ experimentId: EXP.baseline, tick: 3, lang: "de", view: "SYSTEM_FIELD_OVERVIEW" });
    expect(benchKey(`/bench/living/${EXP.baseline}/`, "?tick=x")!.tick).toBe(0);
    for (const p of ["/", `/exp/${EXP.baseline}/TOPOLOGY_GRAPH`, "/bench/living/", "/bench/other/x", "/bench/living/UPPER"]) expect(benchKey(p, ""), p).toBeNull();
    expect(VIEW_IDS).toHaveLength(11);
  });
  it("[LF-01 #5] lobes carry ids and enum status only — no value; one cell per attribute and space", () => {
    for (const k of ["A", "O", "R"] as const) {
      expect(L[k].length).toBe(st.values.length);
      for (const c of L[k]) expect(Object.keys(c).sort()).toEqual(["attribute", "epi", "id", "open", "sem"]);
    }
    const ids = [...L.A, ...L.O, ...L.R].map((c) => c.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(L.O.filter((c) => c.open).every((c) => c.sem === "SEM-006" || c.sem === "SEM-031")).toBe(true);
  });
  it("focus graph: the same attribute across Ω_A, Ω_O, Ω_R", () => {
    const vm = resonanceVM(L), a = L.A[0]!;
    expect([...resolveResonance(a.id, vm)].sort()).toEqual([L.O[0]!.id, L.R[0]!.id].sort());
  });
  it("[L23][LNP-37] each lobe draws a membrane only with its proof; members inside, every other cell outside", () => {
    const sites = { A: gridSites(L.A.map((c) => c.id), { x: 24, y: 180, w: 280, h: 300 }), O: gridSites(L.O.map((c) => c.id), { x: 340, y: 360, w: 280, h: 240 }),
      R: gridSites(L.R.map((c) => c.id), { x: 656, y: 180, w: 280, h: 300 }) };
    for (const k of ["A", "O", "R"] as const) {
      const mem = L[k].map((c) => ({ id: c.id, at: sites[k].get(c.id)!, r: 40, open: c.open }));
      const oth = (["A", "O", "R"] as const).filter((x) => x !== k).flatMap((x) => [...sites[x].values()].map((at, i) => ({ id: `${x}:${i}`, at, r: 40, open: false })));
      const m = membranePx(mem, oth, 100);
      // with real sign areas the area bound decides; a lobe without proof is framed (9.6.3 rule 3)
      if (!m.plan.draw) { expect(m.d).toBe(""); continue; }
      for (const c of mem) expect(insideContour(m.plan, { x: c.at.x / 100, y: c.at.y / 100 }), c.id).toBe(true);
      for (const o of oth) expect(insideContour(m.plan, { x: o.at.x / 100, y: o.at.y / 100 }), o.id).toBe(false);
    }
  });
  it("[15.20][LNP-40] bridge: M01 · M11 (same denominator) and M05 apart, as delivered", () => {
    const b = bridge(snapshot<J>(X("/metrics?aggregation=POOLED")));
    expect(b.map((x) => x.id)).toEqual(["M01", "M11", "M05"]);
    expect(fieldRing(snapshot<J>(`/fields?experiment_id=${EXP.baseline}&tick=3`))).toHaveLength(7);
  });
});
