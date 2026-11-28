// LF-03/LF-16 context (14.3, 14.7): the organism clock and level as read by primitives and views. Provided in shell/
// (OrganismProvider); without a provider every consumer sees the default — running clock at VL1, nothing to steer.
import { createContext, useContext } from "react";
import { DEFAULT_LEVEL, type ClockState, type Level } from "./clock";
import type { TopoShell } from "./shell";

export interface OrganismValue {
  clock: ClockState;
  /** effective level: requested ∧ budget ceiling, VL0 under reduced motion */
  level: Level;
  requested: Level;
  ceiling: Level;
  paused: boolean;
  setPaused(paused: boolean): void;
  setLevel(level: Level): void;
  /** U_org shell of the topology (π_shell, LF-09); ALIGN is today's layout */
  shell: TopoShell;
  setShell(shell: TopoShell): void;
}

export const ORGANISM_DEFAULT: OrganismValue = {
  clock: "RUNNING", level: DEFAULT_LEVEL, requested: DEFAULT_LEVEL, ceiling: "VL3", paused: false,
  setPaused: () => undefined, setLevel: () => undefined, shell: "ALIGN", setShell: () => undefined,
};

export const OrganismContext = createContext<OrganismValue>(ORGANISM_DEFAULT);
export const useOrganism = (): OrganismValue => useContext(OrganismContext);
