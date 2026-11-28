// View 00 — Living field, test-bench page (Living NSFE v1.2.0, ch. 15; LF-18; ADR-0009, DQ-04). Outside VIEW_IDS and the
// ViewRail: the composition root mounts it on its own route. Only existing endpoints (15.15). Geometry from semiontics.
import { ep, useProjection } from "../../access";
import type { FieldsResponse, MetricsProjection, ObservationProjection, ResultsProjection, StateProjection } from "../../access";
import { useT } from "../../language";
import { FocusScope, gridSites, membranePx, orbitRing, polyCentre, polyD, polyRadius, powerCells, SEM, semAttrs, useFocusItem, useOrganism } from "../../semiontics";
import { sessionUrl, type SessionKey } from "../../session";
import { GuardedAll, MetricValue } from "../_common";
import { bridge, fieldRing, lobes, resolveResonance, resonanceVM, type LobeCell } from "./model";

const W = 960, H = 620, CX = 480, HEART_Y = 110;
const LOBE = { A: { x: 24, y: 180, w: 280, h: 300 }, O: { x: 340, y: 360, w: 280, h: 240 }, R: { x: 656, y: 180, w: 280, h: 300 } } as const;

function Cell({ c, poly }: { c: LobeCell; poly: readonly { x: number; y: number }[] }) {
  const f = useFocusItem(c.id), halo = useOrganism().level === "VL3", a = semAttrs(c.sem, undefined, c.epi ?? undefined), p = polyCentre(poly);
  return (
    <g {...a} {...f.attrs} className={`bench-cell sem-${c.sem.toLowerCase()}`} data-attribute={c.attribute}>
      {halo && "data-vit" in a ? <path className="vit-halo" d={polyD(poly)} /> : null}
      <path className="bench-cell-face" d={polyD(poly)} />
      {SEM[c.sem].glyph ? <text className="slot-text" x={p.x} y={p.y} textAnchor="middle" dominantBaseline="central">{SEM[c.sem].glyph}</text> : null}
    </g>
  );
}

function Lobe({ space, cells, others }: { space: "A" | "O" | "R"; cells: LobeCell[]; others: { at: { x: number; y: number }; r: number }[] }) {
  const t = useT(), r = LOBE[space], sites = gridSites(cells.map((c) => c.id), r);
  const polys = powerCells(cells.map((c) => ({ id: c.id, at: sites.get(c.id)!, w: 0 })), r);
  // the whole sign area counts (LNP-37): without a proof the lobe gets a frame, never an unprovable membrane (9.6.3)
  const m = membranePx(cells.map((c) => ({ id: c.id, at: sites.get(c.id)!, r: polyRadius(polys.get(c.id)!, sites.get(c.id)!), open: c.open })),
    others.map((o, i) => ({ id: `x:${i}`, at: o.at, r: o.r, open: false })), 100);
  return (
    <g className={`bench-lobe lobe-${space.toLowerCase()}`} data-space={space} aria-label={t(space === "A" ? "space.a" : space === "O" ? "space.o" : "space.r")} role="group">
      {m.plan.draw ? <path className="bench-membrane" d={m.d} data-membrane={space} /> : <rect className="bench-frame" x={r.x} y={r.y} width={r.w} height={r.h} data-membrane-frame={space} />}
      {cells.map((c) => <Cell key={c.id} c={c} poly={polys.get(c.id)!} />)}
    </g>
  );
}

export function LivingBench({ s }: { s: SessionKey }) {
  const t = useT();
  const fd = useProjection<FieldsResponse>(ep.fields(s));
  const st = useProjection<StateProjection>(ep.states(s));
  const ob = useProjection<ObservationProjection>(ep.observations(s));
  const rs = useProjection<ResultsProjection>(ep.results(s, "merged"));
  const mt = useProjection<MetricsProjection>(ep.metrics(s));
  return (
    <section className="living-bench" data-bench="living">
      <h1 className="view-title" data-term="bench.living">{t("bench.living")}</h1>
      <GuardedAll vs={[fd, st, ob, rs, mt] as const}>{([f, a, o, r, m]) => {
        const l = lobes(a, o, r.reconstruction), ring = orbitRing(fieldRing(f), { x: CX, y: HEART_Y }, 70);
        const site = (k: "A" | "O" | "R") => { const g = gridSites(l[k].map((c) => c.id), LOBE[k]), cells = powerCells([...g].map(([id, at]) => ({ id, at, w: 0 })), LOBE[k]);
          return [...g].map(([id, at]) => ({ at, r: polyRadius(cells.get(id)!, at) })); };
        const vm = resonanceVM(l);
        return (<>
          <FocusScope focus={null} vm={vm} ids={[...l.A, ...l.O, ...l.R].map((c) => c.id)} resolveResonance={resolveResonance} onFocus={() => undefined}>
            <svg className="bench-canvas" viewBox={`0 0 ${W} ${H}`} width={W} height={H} role="img" aria-label={t("bench.living")}>
              <circle className="bench-heart" cx={CX} cy={HEART_Y} r={34} aria-hidden="true" />
              {[...ring].map(([id, p]) => <g key={id} className="bench-field" data-field={id}><circle cx={p.x} cy={p.y} r={14} />
                <text className="slot-text" x={p.x} y={p.y} textAnchor="middle" dominantBaseline="central">{id.slice(6).toUpperCase()}</text></g>)}
              <line className="bench-wall" {...semAttrs("SEM-019", "barrier")} x1={CX} y1={180} x2={CX} y2={340} />
              <Lobe space="A" cells={l.A} others={[...site("O"), ...site("R")]} />
              <Lobe space="O" cells={l.O} others={[...site("A"), ...site("R")]} />
              <Lobe space="R" cells={l.R} others={[...site("A"), ...site("O")]} />
            </svg>
          </FocusScope>
          <div className="bench-bridge" data-bridge="">
            {bridge(m).map((x) => <div key={x.key} className="bench-band" data-metric={x.id}><MetricValue m={x} /></div>)}
          </div>
          <p className="row">
            <a href={sessionUrl({ ...s, view: "STRUCTURAL_METRICS" })} data-term="view.09">{t("view.09")}</a>
            <a href={sessionUrl({ ...s, view: "TEMPORAL_STATE_EXPLORER" })} data-term="view.03">{t("view.03")}</a>
          </p>
        </>);
      }}</GuardedAll>
    </section>
  );
}
