// L3 (ADR-0009) — LF-03/LF-14/LF-16 wiring in the shell: the root carries clock and level; the pause switch and the
// level choice change U_org only; reduced motion and test mode win over the choice.
import { act, cleanup, fireEvent, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { LanguageProvider } from "../../src/language";
import { OrganismContext } from "../../src/semiontics";
import { OrganismControls, useOrganismRoot } from "../../src/shell";

const w = window as { __ciraOrganismTest?: string };
afterEach(() => { cleanup(); delete w.__ciraOrganismTest; });

function Root() {
  const { value, attrs } = useOrganismRoot();
  return (
    <LanguageProvider lang="en">
      <OrganismContext.Provider value={value}><div data-testid="root" {...attrs}><OrganismControls /></div></OrganismContext.Provider>
    </LanguageProvider>
  );
}
const attrs = (r: ReturnType<typeof render>) => { const e = r.getByTestId("root"); return [e.dataset.organismClock, e.dataset.organismLevel]; };

describe("[L3][LF-03][LF-16] organism root", () => {
  it("[SK-01] starts RUNNING at VL1; VL1 is checked, VL3 is marked experimental", () => {
    const r = render(<Root />);
    expect(attrs(r)).toEqual(["RUNNING", "VL1"]);
    expect((r.container.querySelector('input[value="VL1"]') as HTMLInputElement).checked).toBe(true);
    expect([...r.container.querySelectorAll("[data-experimental]")].map((e) => e.getAttribute("data-term"))).toEqual(["organism.level.vl3"]);
  });
  it("[LNP-21] the pause switch toggles PAUSED_USER and back; aria-pressed follows", () => {
    const r = render(<Root />);
    const b = r.container.querySelector<HTMLButtonElement>('[data-term="organism.pause"]')!;
    act(() => { fireEvent.click(b); });
    expect(attrs(r)).toEqual(["PAUSED_USER", "VL1"]);
    expect(b.getAttribute("aria-pressed")).toBe("true");
    act(() => { fireEvent.click(b); });
    expect(attrs(r)[0]).toBe("RUNNING");
  });
  it("[LF-16] choosing a level changes the effective level", () => {
    const r = render(<Root />);
    for (const l of ["VL3", "VL0", "VL2", "VL1"]) {
      act(() => { fireEvent.click(r.container.querySelector(`input[value="${l}"]`)!); });
      expect(attrs(r)).toEqual(["RUNNING", l]);
    }
  });
  it("[LF-15] test mode freezes the clock (τ = 0) before the app starts", () => {
    w.__ciraOrganismTest = "frozen";
    const r = render(<Root />);
    expect(attrs(r)).toEqual(["FROZEN_TEST", "VL1"]);
  });
  it("[TX24] every visible text of the controls comes from the term catalogue", () => {
    const r = render(<Root />);
    const keyed = [...r.container.querySelectorAll("[data-term]")].map((e) => e.getAttribute("data-term"));
    expect(keyed).toEqual(["organism.motion", "organism.pause", "organism.level.vl0", "organism.level.vl1", "organism.level.vl2", "organism.level.vl3",
      // L7: topology form (π_shell)
      "organism.shell", "organism.shell.align", "organism.shell.orbit", "organism.shell.cell", "organism.shell.hyper"]);
    expect(r.container.textContent).toBe("MotionPause motionStaticEvents onlyBreathing groundFull organism (experimental)Topology formAlignedOrbitTissueFocus disc");
  });
});
