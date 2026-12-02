// Composition root (G03.3): the only module that knows every view. Shell receives views and actions by injection.
import { ep, useProjection } from "./access";
import type { ComparisonsResponse, ExperimentsResponse } from "./access";
import { ControlDrawer, ExportAction } from "./control";
import { DemoBar, DemoDirector, type DemoConfig } from "./demo";
import { LanguageProvider } from "./language";
import { OrganismContext } from "./semiontics";
import { ProvenanceProvider } from "./provenance";
import { DEFAULT_SESSION, studioKey, useSession, type SessionKey, type StudioKey, type ViewKey } from "./session";
import { AppShell, OrganismControls, StudioShell, useOrganismRoot } from "./shell";
import { LivingBench } from "./views/00-living/Bench";
import { STUDIOS } from "./views/s1-studios";
import emblem from "./shell/assets/emblem-calyx.png";
import OverviewView from "./views/01-overview/View";
import TopologyView from "./views/02-topology/View";
import StateView from "./views/03-state/View";
import ObservationView from "./views/04-observation/View";
import ForwardView from "./views/05-forward/View";
import InverseView from "./views/06-inverse/View";
import GapsView from "./views/07-gaps/View";
import ClosureView from "./views/08-closure/View";
import MetricsView from "./views/09-metrics/View";
import ComparisonView from "./views/10-comparison/View";
import TimelineView from "./views/11-timeline/View";

export const VIEWS: Readonly<Record<ViewKey, () => React.JSX.Element>> = {
  SYSTEM_FIELD_OVERVIEW: OverviewView, TOPOLOGY_GRAPH: TopologyView, TEMPORAL_STATE_EXPLORER: StateView,
  OBSERVATION_INSPECTOR: ObservationView, FORWARD_SWEEP_INSPECTOR: ForwardView, INVERSE_SWEEP_INSPECTOR: InverseView,
  STRUCTURAL_GAP_INSPECTOR: GapsView, ARCHITECTURAL_CLOSURE_INSPECTOR: ClosureView, STRUCTURAL_METRICS: MetricsView,
  SCENARIO_COMPARISON: ComparisonView, EVENT_TIMELINE: TimelineView,
};

/** Demo configuration from server lists only (first compatible comparison); no invented ids. */
export function demoConfig(x: ExperimentsResponse | null, c: ComparisonsResponse | null): DemoConfig | null {
  const cmp = c?.comparisons.find((e) => e.compatible) ?? null;
  if (cmp) return { baseline: cmp.baseline, recovery: cmp.recovery, comparisonId: cmp.comparison_id };
  const first = x?.experiments[0];
  return first ? { baseline: first.experiment_id, recovery: first.experiment_id, comparisonId: null } : null;
}

function Shell() {
  const { session } = useSession();
  const xs = useProjection<ExperimentsResponse>(ep.experiments());
  const cs = useProjection<ComparisonsResponse>(ep.comparisons({ ...session, experimentId: null }));
  return (
    <LanguageProvider lang={session.lang}>
      <ProvenanceProvider>
        <AppShell views={VIEWS} actions={<><ControlDrawer extra={<OrganismControls />} /><ExportAction /></>}
          demo={<DemoBar config={demoConfig(xs.data, cs.data)} />} />
      </ProvenanceProvider>
    </LanguageProvider>
  );
}

/** View 00 test bench (ADR-0009, DQ-04): its own route `/bench/living/<experiment>?tick=&lang=`, outside VIEW_IDS, the
 *  ViewRail and the session contract; the app on every other route is unchanged. */
export function benchKey(pathname: string, search: string): SessionKey | null {
  const m = /^\/bench\/living\/([a-z0-9][a-z0-9_.:\-]{0,190})\/?$/.exec(pathname);
  if (!m) return null;
  const q = new URLSearchParams(search), tick = q.get("tick");
  return { ...DEFAULT_SESSION, experimentId: m[1]!, tick: tick !== null && /^\d{1,6}$/.test(tick) ? Number(tick) : 0, lang: q.get("lang") === "de" ? "de" : "en" };
}

function Bench({ s }: { s: SessionKey }) {
  // the test bench opens in the full organism (VL3, experimental by choice of route); the app itself stays at VL1
  const o = useOrganismRoot("VL3");
  return (
    <LanguageProvider lang={s.lang}>
      <OrganismContext.Provider value={o.value}>
        <div className="shell bench" data-mode="standard" {...o.attrs}>
          <main className="zone-c bench-zone" data-zone="C"><LivingBench s={s} emblem={emblem} controls={<OrganismControls />} /></main>
        </div>
      </OrganismContext.Provider>
    </LanguageProvider>
  );
}

/** S₁.2 studios: their own routes `/studio/{ai|data|run}`, outside VIEW_IDS like the bench (S₀ views unchanged). */
function Studios({ k }: { k: StudioKey }) {
  return <LanguageProvider lang={k.lang}><StudioShell k={k} studios={STUDIOS} /></LanguageProvider>;
}

export function App() {
  useSession(); // re-render on in-app navigation (studio links push the URL)
  const loc = typeof window !== "undefined" ? window.location : null;
  const bench = loc ? benchKey(loc.pathname, loc.search) : null;
  const studio = loc ? studioKey(loc.pathname, loc.search) : null;
  if (studio) return <Studios k={studio} />;
  // the joint 80 s demo runs above both GUIs (addendum v1.3.2)
  const lang = loc !== null && new URLSearchParams(loc.search).get("lang") === "de" ? "de" : "en";
  return (<>{bench ? <Bench s={bench} /> : <Shell />}<LanguageProvider lang={lang}><DemoDirector /></LanguageProvider></>);
}
export default App;
