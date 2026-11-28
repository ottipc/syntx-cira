// LF-14 controls for U_org (LNP-21, 8.4 π_pause; ADR-0009): the pause switch and the level choice, inside the Zone A
// control panel. Pause freezes every continuous motion (organism and MOT01/02) in one frame; event and response
// motion stays (WCAG 2.2.2). VL3 is experimental (SK-01). Visible text only from the term catalogue.
import { useT, type TermKey } from "../language";
import { EXPERIMENTAL_LEVELS, LEVELS, useOrganism, type Level } from "../semiontics";

const LEVEL_TERM: Readonly<Record<Level, TermKey>> = {
  VL0: "organism.level.vl0", VL1: "organism.level.vl1", VL2: "organism.level.vl2", VL3: "organism.level.vl3",
};

export function OrganismControls() {
  const t = useT();
  const o = useOrganism();
  return (
    <fieldset className="organism-controls" data-organism-controls="" data-level-ceiling={o.ceiling}>
      <legend data-term="organism.motion">{t("organism.motion")}</legend>
      <button type="button" className="btn" aria-pressed={o.paused} data-term="organism.pause" onClick={() => o.setPaused(!o.paused)}>
        {t("organism.pause")}
      </button>
      {LEVELS.map((l) => (
        <label key={l} className="organism-level" data-term={LEVEL_TERM[l]} data-experimental={EXPERIMENTAL_LEVELS.has(l) ? "" : undefined}>
          <input type="radio" name="organism-level" value={l} checked={o.requested === l} onChange={() => o.setLevel(l)} />
          {t(LEVEL_TERM[l])}
        </label>
      ))}
    </fieldset>
  );
}
