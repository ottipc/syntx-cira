// L1 (ADR-0009) — organismic register: vitality classes, vital channels, bands, neutrality laws.
// LF-02, LF-12, LNP-13/14/24/25/26, L11 (register part), L12 (register part), L17, L19, L20; DQ-07, DQ-10.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import yaml from "yaml";
import { SEM, VITALITY, VITAL_CHANNELS, type SemId } from "../../src/semiontics/generated/sem";
import { BAND, MOTION, VITAL } from "../../src/semiontics/generated/tokens";

const doc = yaml.parse(readFileSync(join(__dirname, "..", "..", "semiontics", "cira.semiontics.yaml"), "utf-8"));
const ids = Object.keys(SEM) as SemId[];
const ALLOWED = new Set(["halo_scale", "halo_luminance", "membrane_threshold", "shadow_length"]);
const ABSENCE: SemId[] = ["SEM-006", "SEM-007", "SEM-008", "SEM-009", "SEM-012", "SEM-022", "SEM-024", "SEM-031"];
const FIXED: SemId[] = ["SEM-013", "SEM-014", "SEM-015", "SEM-016", "SEM-017", "SEM-019", "SEM-020", "SEM-028", "SEM-029", "SEM-032", "SEM-035"];
const classes = (id: SemId): string[] => { const v = VITALITY[id]; return typeof v === "string" ? [v] : Object.values(v); };

describe("[LF-02][L1] vitality register", () => {
  it("[AC-02] every SEM has a vitality class and a vital-channel list", () => {
    for (const id of ids) {
      expect(VITALITY[id], id).toBeDefined();
      expect(Array.isArray(VITAL_CHANNELS[id]), id).toBe(true);
      for (const c of classes(id)) expect(["V0", "V1", "V2", "V3", "VX"], id).toContain(c);
    }
  });
  it("[L12][LNP-02] absence carriers are V0 and have no vital channel", () => {
    for (const id of ABSENCE) { expect(classes(id), id).toEqual(["V0"]); expect(VITAL_CHANNELS[id], id).toEqual([]); }
  });
  it("[L12] fixed signs are VX and have no vital channel", () => {
    for (const id of FIXED) { expect(classes(id), id).toEqual(["VX"]); expect(VITAL_CHANNELS[id], id).toEqual([]); }
  });
  it("[L11][LNP-14] vital channels come only from the vital set; V0/VX carry none; living classes carry at least one", () => {
    for (const id of ids) {
      for (const c of VITAL_CHANNELS[id]) expect(ALLOWED.has(c), `${id} ${c}`).toBe(true);
      const cs = classes(id);
      if (cs.every((c) => c === "V0" || c === "VX")) expect(VITAL_CHANNELS[id], id).toEqual([]);
      if (typeof VITALITY[id] === "string" && ["V1", "V2", "V3"].includes(VITALITY[id] as string)) expect(VITAL_CHANNELS[id].length, id).toBeGreaterThan(0);
    }
  });
  it("[L20][LNP-24] valence neutrality: satisfied and violated signs share one class", () => {
    expect(VITALITY["SEM-010"]).toBe(VITALITY["SEM-011"]);
    expect(VITALITY["SEM-010"]).toBe("V3");
  });
  it("[L19][LNP-25] origin neutrality: no class is keyed by a data origin; origin badges are fixed", () => {
    const origins = new Set(["SYNTHETIC", "FIXTURE", "ENGINE", "IMPORTED", "ILLUSTRATIVE"]);
    for (const id of ids) { const v = VITALITY[id]; if (typeof v !== "string") for (const k of Object.keys(v)) expect(origins.has(k), `${id} ${k}`).toBe(false); }
  });
  it("[LF-02] epistemic classes are graded hypothesis < derivation < source; open reference silent", () => {
    expect(VITALITY["SEM-018"]).toEqual({ SOURCE_OBSERVATION: "V3", SOURCE_STATEMENT: "V3", STRUCTURAL_DERIVATION: "V2", HYPOTHESIS: "V1", OPEN_REFERENCE: "V0" });
  });
  it("[DQ-10] SEM-039 co-respiration and SEM-040 decision seal exist; the seal is fixed", () => {
    expect(SEM["SEM-039"].name).toBe("Co-respiration");
    expect(SEM["SEM-040"].name).toBe("Decision seal");
    expect(classes("SEM-040")).toEqual(["VX"]);
  });
  it("[DEC-09] the morphogenetic ground is decoration (no data)", () => {
    expect(doc.decorative.some((d: { id: string }) => d.id === "DEC-09")).toBe(true);
  });
});

describe("[LF-03][LNP-26] bands", () => {
  const ms = (k: string) => (MOTION as Record<string, number>)[k.replace(/\./g, "_")]!;
  it("[DQ-03][DQ-07] master breath 14 s; network pulse harmonised to the same period", () => {
    expect(ms("brand.breath")).toBe(14000);
    expect(ms("network.pulse")).toBe(14000);
  });
  it("[LNP-01] every motion token is classified into exactly one band and lies inside it", () => {
    const of: Record<string, string> = doc.tokens.band_of;
    for (const k of Object.keys(doc.tokens.motion)) expect(of[k], k).toBeDefined();
    for (const [k, b] of Object.entries(of)) {
      const v = ms(k);
      if (b === "E") expect(v >= BAND.event_min_ms && v <= BAND.event_max_ms, k).toBe(true);
      if (b === "R") expect(1000 / v >= BAND.resp_min_hz && 1000 / v <= BAND.resp_max_hz, k).toBe(true);
      if (b === "DECOR") expect(1000 / v < BAND.resp_min_hz, k).toBe(true);
      if (b === "ZERO") expect(v, k).toBe(0);
      expect(["E", "R", "DECOR", "ZERO", "REGULATOR"]).toContain(b);
    }
  });
  it("[LF-04] vital amplitudes within the frozen band and monotone in class", () => {
    expect(VITAL.amp_max).toBeLessThanOrEqual(0.04);
    expect(0).toBeLessThan(VITAL.class_V1);
    expect(VITAL.class_V1).toBeLessThan(VITAL.class_V2);
    expect(VITAL.class_V2).toBeLessThan(VITAL.class_V3);
    expect(VITAL.class_V3).toBe(1);
  });
  it("[LF-17][AC-17] every perceptual parameter names its origin", () => {
    const o: Record<string, string> = doc.perception_origin;
    for (const g of ["vital", "phase", "potential", "silence", "membrane", "homotopy"]) {
      for (const k of Object.keys(doc.tokens[g])) expect(o[`${g}.${k}`], `${g}.${k}`).toMatch(/\S/);
    }
  });
});
