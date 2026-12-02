// L4 (ADR-0009) — LF-12 living signs: which carriers live and how far their halo may reach (SK-04, 9.2, K6).
import { describe, expect, it } from "vitest";
import { SEM, VITAL_CHANNELS, type SemId } from "../../src/semiontics/generated/sem";
import { VITAL } from "../../src/semiontics/generated/tokens";
import { ABSENCE, semAttrs } from "../../src/semiontics/primitives/_util";
import { boxGap, CLASS_FACTOR, HALO_RING, haloPlan, haloRoom, nearestGap, vitalOf, vitClass } from "../../src/semiontics/organism/vital";

const IDS = Object.keys(SEM) as SemId[];
const EPI = ["SOURCE_OBSERVATION", "SOURCE_STATEMENT", "STRUCTURAL_DERIVATION", "HYPOTHESIS", "OPEN_REFERENCE"];

describe("[L4][LF-12][LF-02] living carriers", () => {
  it("[11.4] vital carriers are exactly the SEMs with class V1–V3 and a vital channel", () => {
    const vital = IDS.filter((id) => vitalOf(id) !== null);
    expect(vital).toEqual(["SEM-001", "SEM-002", "SEM-003", "SEM-004", "SEM-005", "SEM-010", "SEM-011", "SEM-021", "SEM-025", "SEM-026", "SEM-030"]);
    for (const id of IDS) if (ABSENCE.has(id)) expect(vitalOf(id), id).toBeNull();
    for (const id of IDS) if (vitClass(id) === "VX") expect(VITAL_CHANNELS[id], id).toEqual([]);
  });
  it("[11.4] SEM-018 lives by epistemic class; without a class it is silent", () => {
    expect(EPI.map((k) => vitalOf("SEM-018", k))).toEqual(["V3", "V3", "V2", "V1", null]);
    expect(vitalOf("SEM-018")).toBeNull();
  });
  it("[SK-04] semAttrs addresses the halo: data-vit exactly on living carriers, with the class", () => {
    for (const id of IDS) expect(semAttrs(id)["data-vit"], id).toBe(vitalOf(id) ?? undefined);
    for (const k of EPI) expect(semAttrs("SEM-018", "epi", k)["data-vit"]).toBe(vitalOf("SEM-018", k) ?? undefined);
    expect(semAttrs("SEM-011")).toMatchObject({ "data-attn": "exempt", "data-vit": "V3" });
  });
});

describe("[L4][SK-04][9.2] halo extent", () => {
  const big = 1e6;
  it("[K6] a 240 px V3 carrier at h = 1 breathes ± 4.8 px: scale 1.04", () => {
    const p = haloPlan("SEM-021", "V3", { x: 0, y: 0, w: 240, h: 240 }, big, 1);
    expect(p.on).toBe(true);
    expect(p.sx).toBeCloseTo(1 + (2 * 4.8) / 240, 12);
    expect(p.sy).toBeCloseTo(p.sx, 12);
  });
  it("extent ≤ A_max·v(K)·h·min(w, h)/2 and ≤ room − ring; centric (same px on every side)", () => {
    for (const cls of ["V1", "V2", "V3"] as const) for (const h of [0, 0.25, 0.6, 1]) for (const gap of [8, 12, 20, 60, big])
      for (const [w, hh] of [[40, 20], [120, 32], [300, 90]] as const) {
        const p = haloPlan("SEM-004", cls, { x: 0, y: 0, w, h: hh }, gap, h);
        if (!p.on) { expect(haloRoom(gap)).toBeLessThan(HALO_RING); continue; }
        const ex = ((p.sx - 1) * w) / 2, ey = ((p.sy - 1) * hh) / 2;
        expect(ex).toBeCloseTo(ey, 9);
        expect(ex).toBeLessThanOrEqual((VITAL.amp_max * CLASS_FACTOR[cls] * h * Math.min(w, hh)) / 2 + 1e-12);
        expect(ex + HALO_RING).toBeLessThanOrEqual(gap / 2 - VITAL.gap_min + 1e-12);
      }
  });
  it("no ring where it would not fit; luminance-only carriers keep the ring at the edge; classes are monotone", () => {
    expect(haloPlan("SEM-021", "V3", { x: 0, y: 0, w: 100, h: 40 }, 2 * (VITAL.gap_min + HALO_RING) - 0.01, 1).on).toBe(false);
    expect(haloPlan("SEM-001", "V3", { x: 0, y: 0, w: 100, h: 40 }, big, 1)).toEqual({ on: true, sx: 1, sy: 1 });
    const e = (c: "V1" | "V2" | "V3") => haloPlan("SEM-004", c, { x: 0, y: 0, w: 200, h: 200 }, big, 1).sx;
    expect(e("V1")).toBeLessThan(e("V2"));
    expect(e("V2")).toBeLessThan(e("V3"));
  });
  it("neighbour distance: edge gap, own containers and contents skipped", () => {
    const a = { x: 0, y: 0, w: 10, h: 10 };
    expect(boxGap(a, { x: 13, y: 0, w: 5, h: 5 })).toBe(3);
    expect(boxGap(a, { x: 13, y: 14, w: 5, h: 5 })).toBe(5);
    expect(nearestGap(a, [{ x: -5, y: -5, w: 30, h: 30 }, { x: 2, y: 2, w: 2, h: 2 }, { x: 0, y: 20, w: 10, h: 10 }])).toBe(10);
    expect(nearestGap(a, [])).toBe(Infinity);
  });
});
