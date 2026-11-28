// L5 (ADR-0009) — the focus field carries the breath phases (LF-05 #3, #12): only while signs breathe (VL3).
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { LanguageProvider } from "../../src/language";
import { FocusScope, ORGANISM_DEFAULT, OrganismContext, useFocusItem, type Level } from "../../src/semiontics";

afterEach(cleanup);
const COUPLED: [string, string][] = [["n:a", "n:b"], ["n:b", "n:c"], ["n:x", "n:y"]];
const EDGES: [string, string][] = [["n:a", "n:x"], ["n:c", "n:z"]];
const IDS = ["n:a", "n:b", "n:c", "n:x", "n:y", "n:z"];
const resolve = (f: string) => EDGES.flatMap(([a, b]) => (a === f ? [b] : b === f ? [a] : []));
function Item({ id }: { id: string }) { const f = useFocusItem(id); return <div {...f.attrs} />; }
const ui = (level: Level, focus: string | null) => (
  <LanguageProvider lang="en"><OrganismContext.Provider value={{ ...ORGANISM_DEFAULT, level }}>
    <FocusScope focus={focus} vm={null} ids={IDS} resolveResonance={resolve} restCouplings={COUPLED} onFocus={() => undefined}>{IDS.map((id) => <Item key={id} id={id} />)}</FocusScope>
  </OrganismContext.Provider></LanguageProvider>);
const psi = (r: ReturnType<typeof render>) => Object.fromEntries([...r.container.querySelectorAll<HTMLElement>("[data-focus-id]")].map((e) => [e.dataset.focusId, e.dataset.vitPsi]));

describe("[L5][LF-05] breath phases on the focus field", () => {
  it("VL1: no phase attribute at all (today's DOM)", () => {
    const r = render(ui("VL1", null));
    expect(r.container.querySelectorAll("[data-vit-psi], [data-vit-ground]")).toHaveLength(0);
  });
  it("VL3 rest: one phase per component; unconnected components differ", () => {
    const p = psi(render(ui("VL3", null)));
    expect(p["n:a"]).toBe(p["n:b"]); expect(p["n:b"]).toBe(p["n:c"]); expect(p["n:x"]).toBe(p["n:y"]);
    expect(new Set([p["n:a"], p["n:x"], p["n:z"]]).size).toBe(3);
  });
  it("VL3 focus: declared partners take the focus phase, the others keep theirs; release restores", () => {
    const r = render(ui("VL3", null)), rest = psi(r);
    r.rerender(ui("VL3", "n:x"));
    const f = psi(r);
    expect(f["n:a"]).toBe(rest["n:x"]);
    expect(f["n:a"]).not.toBe(rest["n:a"]);
    for (const id of ["n:b", "n:c", "n:x", "n:y", "n:z"]) expect(f[id], id).toBe(rest[id]);
    r.rerender(ui("VL3", null));
    expect(psi(r)).toEqual(rest);
  });
});
