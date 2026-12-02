// L6 (ADR-0009) — linter rules L11–L28 (19.2). Each rule is checked where it lives; static rules carry their counter-
// example fixture (Gegenprobe), so a checker that never fires is caught. Runtime and browser rules point to their tests.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { SEM, VITAL_CHANNELS, type SemId } from "../../src/semiontics/generated/sem";
import { ABSENCE } from "../../src/semiontics/primitives/_util";
import { restPhases, couplingSpec } from "../../src/semiontics/organism/phase";
import { haloPlan } from "../../src/semiontics/organism/vital";
import { VITAL } from "../../src/semiontics/generated/tokens";

const CSS = readFileSync(join(__dirname, "..", "..", "src", "app.css"), "utf-8");
const FIXED: SemId[] = ["SEM-013", "SEM-014", "SEM-015", "SEM-016", "SEM-017", "SEM-019", "SEM-020", "SEM-028", "SEM-029", "SEM-032", "SEM-035"];

/** Rules of a stylesheet as [selector, body] (flat; @keyframes bodies skipped, @media bodies flattened). */
function rules(css: string): [string, string][] {
  const out: [string, string][] = [], src = css.replace(/\/\*[\s\S]*?\*\//g, "");
  let i = 0;
  while (i < src.length) {
    const open = src.indexOf("{", i); if (open < 0) break;
    const sel = src.slice(i, open).trim();
    let depth = 1, j = open + 1;
    while (j < src.length && depth) { if (src[j] === "{") depth++; else if (src[j] === "}") depth--; j++; }
    const body = src.slice(open + 1, j - 1);
    if (sel.startsWith("@media") || sel.startsWith("@supports")) out.push(...rules(body));
    else if (!sel.startsWith("@keyframes")) out.push([sel, body]);
    i = j;
  }
  return out;
}
const vitalRules = (css: string) => rules(css).filter(([, b]) => /animation[^;]*\bvital-/.test(b));
const TEXTY = /(\.value|\.mono-value|\.cell-term|\.cell-glyph|\.slot-text|\btext\b|tspan|\[data-datum\]|label|legend|h1|h2|p\b)/;

/** L11: vital animation only on the halo layer (::before of a [data-vit] carrier, or .vit-halo), never on content. */
const l11 = (css: string) => vitalRules(css).flatMap(([s]) => s.split(",").map((x) => x.trim()))
  // halo layer (MOT20/21), membrane carrier (MOT22, channel membrane_threshold; IC-27) or the light-wave stroke of a declared
  // Kelch-Strom lane (15.4, opacity only; IC-28) — nothing else on the conduit, no sign, no text
  // Addendum v1.3 (ADR-0010): additionally every carrier of the motion grammar G1–G13 (`.og-*` in its last compound,
  // e.g. `.og-rot.fwd.r-calm`, `.og-ellipse.e0`, `.lobe-a .og-wobble`) — never text, never a value
  .filter((x) => !(/\[data-vit\][^,]*::before$/.test(x) || /> \.vit-halo$/.test(x) || /\.bench-(membrane|skin-glow)$/.test(x) || /\.bench-conduit \.wave$/.test(x)
    || /(^|[\s>])[^\s>]*\.og-[a-z0-9-]+[^\s>]*$/.test(x)) || TEXTY.test(x.replace(/::before$|> \.vit-halo$/, "").replace(/\.zone-c|\.shell\[[^\]]*\]/g, "")));
/** L12: no animation rule addresses an absence carrier or a fixed sign. */
const l12 = (css: string) => rules(css).filter(([s, b]) => /animation(-name)?\s*:(?!\s*none)/.test(b) && [...ABSENCE, ...FIXED].some((id) => s.includes(`"${id}"`))).map(([s]) => s);
/** L21: no scale or rotate transform on text carriers in vital, homotopy or zoom paths. */
const l21 = (css: string) => rules(css).filter(([s, b]) => /(transform|scale|rotate)\s*:/.test(b) && /vit|homotopy|zoom/.test(s) && TEXTY.test(s)).map(([s]) => s);
/** L24: halo achromatic — the halo paints only with the ink role, never a space, brand or evaluation colour. */
const l24 = (css: string) => rules(css).filter(([s]) => /::before|vit-halo/.test(s) && /data-vit/.test(s)).filter(([, b]) => /--col-(space|brand|eval|attn)/.test(b)).map(([s]) => s);

describe("[L6] linter rules L11–L28 (19.2)", () => {
  it("[L11] vital channels disjoint from semantic channels; vital animation only on the halo layer — and the checker fires on its counter-example", () => {
    for (const id of Object.keys(SEM) as SemId[]) for (const c of VITAL_CHANNELS[id]) expect(["shape", "color", "glyph", "pattern", "text"]).not.toContain(c);
    expect(vitalRules(CSS).length).toBeGreaterThan(0);
    expect(l11(CSS)).toEqual([]);
    expect(l11(".zone-c .mono-value { animation: vital-scale 14s infinite; }")).toEqual([".zone-c .mono-value"]);
    // IC-28 stays narrow: the core or glow of a conduit, or a wave on anything else, is still refused
    expect(l11(".bench-conduit .core { animation: vital-stream 14s infinite; }")).toEqual([".bench-conduit .core"]);
    expect(l11(".bench-cell .wave { animation: vital-stream 14s infinite; }")).toEqual([".bench-cell .wave"]);
    // v1.3: grammar carriers pass, text never does — even when it carries a grammar class
    expect(l11(".living-bench .og-rot.fwd { animation: vital-rot 56s infinite; }")).toEqual([]);
    expect(l11(".bench-field text.og-glyph { animation: vital-rot 56s infinite; }")).toEqual([".bench-field text.og-glyph"]);
  });
  it("[L12] no animation on absence carriers or fixed signs — counter-example SEM-006", () => {
    expect(l12(CSS)).toEqual([]);
    expect(l12('[data-sem="SEM-006"] { animation: vital-lum 14s infinite; }')).toEqual(['[data-sem="SEM-006"]']);
    for (const id of [...ABSENCE, ...FIXED]) expect(VITAL_CHANNELS[id], id).toEqual([]);
  });
  it("[L13] equal rest phase ⇒ same component (or the ground) — counter-example: two unconnected bodies forced in phase", () => {
    const spec = couplingSpec(["a:1", "a:2", "b:1"], () => [], "t", [["a:1", "a:2"]]), rest = restPhases(spec);
    const l13 = (psi: ReadonlyMap<string, number>, ground: ReadonlySet<string>) => [["a:1", "b:1"], ["a:2", "b:1"]]
      .filter(([x, y]) => psi.get(x!) === psi.get(y!) && !(ground.has(x!) && ground.has(y!)));
    expect(l13(rest.psi, rest.ground)).toEqual([]);
    expect(l13(new Map([["a:1", 1], ["a:2", 1], ["b:1", 1]]), new Set())).toHaveLength(2);
  });
  it("[L16] salience budget: halo extent never above A_max·min(w,h)/2 — counter-example: oversized amplitude", () => {
    const budget = (w: number, h: number, sx: number) => ((sx - 1) * w) / 2 <= (VITAL.amp_max * Math.min(w, h)) / 2 + 1e-12;
    for (const [w, h] of [[40, 20], [240, 240], [600, 30]] as const) expect(budget(w, h, haloPlan("SEM-021", "V3", { x: 0, y: 0, w, h }, 1e6, 1).sx)).toBe(true);
    expect(budget(240, 240, 1.2)).toBe(false);
  });
  it("[L21] text never scaled or rotated in vital, homotopy or zoom paths — counter-example: transform on a text carrier", () => {
    expect(l21(CSS)).toEqual([]);
    expect(l21(".zone-c [data-vit] .slot-text { transform: scale(1.04); }")).toHaveLength(1);
  });
  it("[L24] halo achromatic — counter-example: halo in a space colour", () => {
    expect(l24(CSS)).toEqual([]);
    expect(l24('.zone-c [data-vit]::before { box-shadow: 0 0 0 1px var(--col-space-observed); }')).toHaveLength(1);
  });
  it("[L26] no travelling wave: no monotone phase run over ≥ 3 neighbours along a view axis — counter-example: a linear phase ramp", () => {
    const wave = (ph: readonly number[]) => {
      const d = ph.slice(1).map((p, i) => ((p - ph[i]! + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI);
      return d.some((x, i) => { const y = d[i + 1]; return y !== undefined && Math.abs(x) > 1e-9 && Math.abs(x) < Math.PI / 2 && Math.sign(x) === Math.sign(y) && Math.abs(y) < Math.PI / 2; });
    };
    const ids = Array.from({ length: 7 }, (_, i) => `r:${i}`), rest = restPhases(couplingSpec(ids, () => [], "t"));
    expect(wave(ids.map((id) => rest.psi.get(id)!))).toBe(false);
    expect(wave([0, 0.3, 0.6, 0.9])).toBe(true);
  });
  it("[L14 L15 L17–L20 L22 L23 L25 L27 L28] are enforced where they live", () => {
    // L15 potential in rigid shells, L23 area condition, L25 identity: test/organism/space.test.ts · L17/L19/L20: generator
    // (tools/gen_semiontics.py organism_check) and test/organism/register.test.ts · L18 pause: browser [L3]/[L4] ·
    // L13 runtime: browser [L5] · L14 FROZEN_TEST bit-identity, L27 frame audit K1–K7 and L28 evaluation bridge: View 00
    // and gate units (L8, L9) · L22 artefact paths: harness writes only below test-results/ of its own checkout.
    const gen = readFileSync(join(__dirname, "..", "..", "..", "tools", "gen_semiontics.py"), "utf-8");
    for (const k of ["L17", "L19", "L20", "L11", "L12"]) expect(gen, k).toContain(k);
    const harness = readFileSync(join(__dirname, "..", "browser", "harness.ts"), "utf-8");
    expect(harness).toContain('join(app, "test-results", "browser-dist")');
  });
});
