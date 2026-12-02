// S₁.2 — the three studios, injected into the StudioShell by the composition root (G03.3).
import type { ComponentType } from "react";
import type { StudioId, StudioKey } from "../../session";
import { AiStudio } from "./AiStudio";
import { DataStudio } from "./DataStudio";
import { RunStudio } from "./RunStudio";

export const STUDIOS: Readonly<Record<StudioId, ComponentType<{ k: StudioKey }>>> = { ai: AiStudio, data: DataStudio, run: RunStudio };
