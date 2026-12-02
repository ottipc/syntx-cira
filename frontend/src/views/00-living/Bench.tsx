// View 00 — M1 Kelch-Strom, the living organism (Living NSFE v1.2.0 ch. 15; addendum v1.2.1; LF-18). Test-bench route outside
// VIEW_IDS (D8). Only existing endpoints (15.15). Every geometry from semiontics (calyx, membrane, phase); values only in Z1
// slots next to the focus and in the bridge (exact, from P). Breath, resonance and pause from the organism clock.
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { ep, useProjection } from "../../access";
import type { ExperimentViewResponse, FieldsResponse, GovernanceProjection, MetricsProjection, ObservationProjection, ResultsProjection, StateProjection } from "../../access";
import { useT, type TermKey } from "../../language";
import { calyx, couplingSpec, ExecPill, grammar, FocusScope, membranePx, membraneSkins, OmegaText, OmegaTspans, OriginBadge, restPhases, SEM, semAttrs, useFocusHandle, useFocusItem, useOrganism, MANIFEST } from "../../semiontics";
import { sessionUrl, type SessionKey, type ViewKey } from "../../session";
import { GuardedAll } from "../_common";
import { bridge, fieldRing, lobeCouplings, lobes, resolveResonance, resonanceVM, slots, violations, type LobeCell, type Lobes } from "./model";

type K = "A" | "O" | "R";
const SPACE_TERM: Record<K, [TermKey, TermKey, string]> = { A: ["space.a.short", "space.a.hint", "Ω_A"], O: ["space.o.short", "space.o.hint", "Ω_O"], R: ["space.r.short", "space.r.hint", "Ω_R"] };
const LEGEND: [string, TermKey][] = [["V3", "bench.v3"], ["V2", "bench.v2"], ["V1", "bench.v1"], ["V0", "bench.v0"], ["VX", "bench.vx"]];
const MANIFESTS: TermKey[] = ["bench.m1", "bench.m2", "bench.m3", "bench.m4", "bench.m5"];

function Panel({ title, children, className = "" }: { title: ReactNode; children: ReactNode; className?: string }) {
  return <section className={`bench-panel ${className}`}><h2 className="bench-h">{title}</h2>{children}</section>;
}

function Cell({ c, k, at, onHover }: { c: LobeCell; k: K; at: { x: number; y: number }; onHover?: (id: string | null) => void }) {
  const f = useFocusItem(c.id), h = useFocusHandle(c.id), vl3 = useOrganism().level === "VL3";
  const a = semAttrs(c.sem, undefined, c.epi ?? undefined), silent = !("data-vit" in a), g = calyx.cellGeom(k, at);
  const glyph = SEM[c.sem].glyph;
  return (
    <g {...a} {...f.attrs} {...h} className={`bench-cell lobe-${k.toLowerCase()}${silent ? " silent" : ""}${c.open ? " open" : ""}`} data-attribute={c.attribute}
      onPointerEnter={() => onHover?.(c.id)} onPointerLeave={() => onHover?.(null)}>
      {vl3 && !silent ? <path className="vit-halo" d={g.halo} /> : null}
      {vl3 && silent ? <path className="og-void" d={g.halo} /> : null}
      <path className="bench-cell-face" d={g.face} />
      {silent ? <path className="bench-cell-hatch" d={g.hatch} /> : null}
      {glyph ? <text className="bench-glyph" x={g.glyph.x} y={g.glyph.y} textAnchor="middle">{glyph}</text> : null}
      <text className="bench-cell-id" x={g.id.x} y={g.id.y} textAnchor="middle">{c.attribute.slice(5, 8)}</text>
      {f.state === "focused" ? <path className="bench-reticle" d={g.mark} /> : null}
      {f.state === "resonant" ? <path className="bench-resonant" d={g.mark} /> : null}
    </g>
  );
}

function Organ({ k, l, psi, tick, tense, onHover }: { k: K; l: Lobes; psi: number; tick: number; tense: boolean; onHover: (id: string | null) => void }) {
  const t = useT(), [short, , om] = SPACE_TERM[k], lay = grammar.membranePsi(k), c = calyx.LOBE[k];
  const G = useMemo(() => calyx.organGeom(k, { A: l.A.length, O: l.O.length, R: l.R.length }), [l, k]);
  // D1/D2: membrane in cell-pitch units, whole sign areas (half diagonal + g_min); without proof a frame (9.6.3)
  const m = useMemo(() => membranePx(l[k].map((cell, i) => ({ id: cell.id, at: G.sites[i]!, r: G.r, open: cell.open })),
    G.others.map((at, i) => ({ id: `x:${i}`, at, r: G.r, open: false })), calyx.PITCH.x), [l, k, G]);
  // v1.3.1: luminous skins lie on the organ (+6/+12/+20 px of the certified contour)
  const skins = useMemo(() => membraneSkins(l[k].map((cell, i) => ({ id: cell.id, at: G.sites[i]!, r: G.r, open: cell.open })),
    G.others.map((at, i) => ({ id: `x:${i}`, at, r: G.r, open: false })), calyx.PITCH.x, grammar.SKIN_GROW), [l, k, G]);
  return (
    <g className={`bench-lobe lobe-${k.toLowerCase()}`} data-space={k} data-vigor={grammar.vigorOf(l[k])} role="group" aria-label={t(short)}>
      {/* v1.3.3 M5: three membrane layers without rotation — outer haze, inner luminous skin, seam; peristaltic lag */}
      <g data-vit-psi={lay[2]!.toFixed(6)}><circle className="og-haze" cx={c.x} cy={c.y} r={grammar.HAZE_R} />
        {tense ? <circle className="og-haze tense" cx={c.x} cy={c.y} r={grammar.HAZE_R} /> : null}</g>
      <g data-vit-psi={psi.toFixed(6)}>
        {m.plan.draw ? <><path className="bench-organ-body" d={m.body} />
          <g data-vit-psi={lay[0]!.toFixed(6)}><path className="og-skin" d={m.body} /></g>
          <path className="og-rim" d={m.body} stroke={`url(#og-rim-${k})`} />
          <g data-vit-psi={lay[1]!.toFixed(6)}><path className="og-glowrim" d={skins[0] ?? m.body} /></g>
          <path className="bench-membrane anim" d={m.d} data-membrane={k} />
          <path key={`f${tick}`} className="og-flare" d={skins[1] ?? m.body} /></>
          : <rect className="bench-frame" x={G.frame.x} y={G.frame.y} width={G.frame.w} height={G.frame.h} data-membrane-frame={k} />}
      </g>
      <circle className="bench-organ-ring" cx={calyx.LOBE[k].x} cy={calyx.LOBE[k].y} r={calyx.ORGAN_RINGS.r1} aria-hidden="true" />
      <circle className="bench-organ-ring" cx={calyx.LOBE[k].x} cy={calyx.LOBE[k].y} r={calyx.ORGAN_RINGS.r2} aria-hidden="true" />
      <text className={`bench-lobe-title lobe-${k.toLowerCase()}`} x={G.title.x} y={G.title.y} textAnchor={G.title.anchor}><OmegaTspans text={`${om} · `} /><tspan>{t(short).toUpperCase()}</tspan></text>
      <text className="bench-lobe-sub" x={G.sub.x} y={G.sub.y} textAnchor={G.title.anchor}>{t(`bench.organ.${k.toLowerCase()}.sub` as TermKey)}</text>
      <path className="og-run tail" d={grammar.organRun(k)} pathLength={100} strokeDasharray={grammar.cometDash(1).tail} />
      <path className="og-run" d={grammar.organRun(k)} pathLength={100} strokeDasharray={grammar.cometDash(1).head} />
      {l[k].map((cell, i) => <Cell key={cell.id} c={cell} k={k} at={G.sites[i]!} onHover={onHover} />)}
    </g>
  );
}

export function LivingBench({ s, emblem, controls }: { s: SessionKey; emblem: string; controls?: ReactNode }) {
  const t = useT(), o = useOrganism(), root = useRef<HTMLElement>(null);
  const [tick, setTick] = useState(s.tick), [focus, setFocus] = useState<string | null>(null), [hover, setHover] = useState<string | null>(null);
  // the joint 80 s demo (addendum v1.3.2) is run by the director above both GUIs; it acts on this page through its UI
  const startDemo = () => window.dispatchEvent(new CustomEvent("cira:demo", { detail: "start" }));
  const [lv, setLv] = useState<Record<string, number>>({ "--manifest-amp": MANIFEST.amp, "--manifest-ring-alpha": MANIFEST.ring_alpha, "--manifest-lum-delta": MANIFEST.lum_delta, "--manifest-ring-px": MANIFEST.ring_px, ...grammar.LENS_DEFAULTS });
  const k = { ...s, tick };
  const ex = useProjection<ExperimentViewResponse>(ep.experiment(k));
  const fd = useProjection<FieldsResponse>(ep.fields(k));
  const st = useProjection<StateProjection>(ep.states(k));
  const ob = useProjection<ObservationProjection>(ep.observations(k));
  const rs = useProjection<ResultsProjection>(ep.results(k, "merged"));
  const mt = useProjection<MetricsProjection>(ep.metrics(k));
  const gv = useProjection<GovernanceProjection>(ep.governance(k, "A"));
  const go = (view: ViewKey, f?: string) => sessionUrl({ ...k, view, ...(f ? { focus: f } : {}) });
  const lens = (v: string, x: string) => root.current?.style.setProperty(v, x);
  const exportLens = () => {
    const cs = root.current ? getComputedStyle(root.current) : null, get = (v: string) => cs?.getPropertyValue(v).trim() ?? "";
    const json = JSON.stringify({ profile: "manifest", addendum: "v1.2.1 D3", amp: get("--manifest-amp"), ring_alpha: get("--manifest-ring-alpha"), lum_delta: get("--manifest-lum-delta"), ring_px: get("--manifest-ring-px"),
      organism: Object.fromEntries(grammar.LENS_OG.map(([v]) => [v, get(v)])) }, null, 1);
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([json], { type: "application/json" })); a.download = "cira-calibration-manifest.json"; a.click();
  };
  return (
    <section ref={root} className="living-bench" data-bench="living" data-profile="manifest">
      <GuardedAll vs={[ex, fd, st, ob, rs, mt, gv] as const}>{([e, f, a, obs, r, m, g]) => {
        const x = e.experiment, l = lobes(a, obs, r.reconstruction), vm = resonanceVM(l), ids = [...l.A, ...l.O, ...l.R].map((c) => c.id);
        const couplings = lobeCouplings(l), rest = restPhases(couplingSpec(ids, (q) => resolveResonance(q, vm), "v00", couplings));
        // v1.3.3 M2: organs breathe in the phase cascade (heart → Ω_A → Ω_O → Ω_R); cell phases stay the rest phases (L5)
        const psi = (kk: K) => grammar.CASCADE[kk], surge = `${tick}:${focus ?? "-"}`;
        const ring = calyx.ringGeom(fieldRing(f)), arc = calyx.stageArc(x.stage_status.length);
        const tk = calyx.ticks(x.ticks.first, x.ticks.last, tick), parts = calyx.decor();
        const tension = violations(g.evaluations.content ?? null);
        const sitesOf = (kk: K) => new Map(l[kk].map((c, i) => [c.attribute, calyx.cellSites(kk, l[kk].length)[i]!] as const));
        const aSites = sitesOf("A"), fAttr = focus ? vm.attrOf.get(focus) ?? null : null, z1 = fAttr ? slots(a, obs, r.reconstruction, fAttr) : null;
        const conflicts = r.reconstruction?.content?.merge.conflicts.length ?? 0, P = calyx.PERIPHERY;
        return (<>
          <header className="bench-top">
            <img src={emblem} alt="" className="bench-mark" /><span className="bench-word" data-term="product.name">{t("product.name")}</span>
            <span className="bench-exp">{x.label}</span><span className="mono-id">{x.experiment_id}</span><ExecPill status={x.status} /><OriginBadge origin={x.data_origin} />
            <span className="mono-value" data-term="ui.tick_of">{t("ui.tick_of", { t: tick, n: x.ticks.last })}</span>
            <span className="spacer" />
            <span className="bench-h" data-term="bench.manifest">{t("bench.manifest")}</span>
            {MANIFESTS.map((m0, i) => <span key={m0} className={`bench-chip${i === 0 ? " on" : ""}`} data-term={m0} aria-disabled={i !== 0} title={i !== 0 ? t("bench.deferred") : undefined}>{t(m0)}</span>)}
            <span className={`bench-chip level${o.level === "VL3" ? " on" : ""}`} data-term="bench.level">{o.level} · {t(o.clock === "RUNNING" && o.level !== "VL0" ? "bench.clock.run" : "bench.clock.still")}</span>
          </header>
          <div className="bench-body">
            <aside className="bench-left">
              <Panel title={t("bench.field")}>
                <dl className="bench-dl"><dt>{t("ui.ticks")}</dt><dd className="mono-value">{x.ticks.first} … {x.ticks.last}</dd></dl>
                <h3 className="bench-h3">{t("bench.pipeline")}</h3>
                <ol className="bench-cascade">{x.stage_status.map((q) => <li key={q.stage} data-status={q.status}><i /><span>{t(`stage.${q.stage.toLowerCase()}` as TermKey)}</span><em>{t(`exec.${q.status.toLowerCase()}` as TermKey)}</em></li>)}</ol>
                <h3 className="bench-h3">{t("bench.hitl")}</h3>
                <p className="bench-p">{t("bench.hitl.text")}</p>
                <div className="bench-pair"><a className="btn" data-action="approve" href={go("ARCHITECTURAL_CLOSURE_INSPECTOR")}>{t("bench.approve")}</a><a className="btn" data-action="reject" href={go("ARCHITECTURAL_CLOSURE_INSPECTOR")}>{t("bench.reject")}</a></div>
                <p className="bench-note">{t("bench.hitl.equal")}</p>
                <h3 className="bench-h3">{t("bench.legend")}</h3>
                <ul className="bench-legend">{LEGEND.map(([c, term]) => <li key={c} data-class={c}><i /><b>{c}</b><span>{t(term)}</span></li>)}</ul>
                <h3 className="bench-h3">{t("bench.read")}</h3>
                <ul className="og-read">{(["1", "2", "3", "4", "5", "6"] as const).map((n0) => <li key={n0} data-read={n0}><i /><span>{t(`bench.read.${n0}` as TermKey)}</span></li>)}</ul>
              </Panel>
            </aside>
            <FocusScope focus={focus} vm={vm} ids={ids} resolveResonance={resolveResonance} restCouplings={couplings} onFocus={setFocus}>
              <div className="bench-stagecol">
              <div className="og-atmo" aria-hidden="true"><i className="og-neb h" /><i className="og-neb a" /><i className="og-neb o" /><i className="og-neb r" />
                <i className="og-stars s1" /><i className="og-stars tw" /></div>
              <svg className="bench-canvas" viewBox={calyx.VIEWBOX} role="img" aria-label={t("bench.living")}>
                <defs>
                  <radialGradient id="bh-heart"><stop offset="0" className="g-brand" stopOpacity=".34" /><stop offset=".45" className="g-brand" stopOpacity=".09" /><stop offset="1" className="g-brand" stopOpacity="0" /></radialGradient>
                  <radialGradient id="bh-tension"><stop offset=".45" className="g-viol" stopOpacity="0" /><stop offset=".72" className="g-viol" stopOpacity=".32" /><stop offset="1" className="g-viol" stopOpacity="0" /></radialGradient>
                  <filter id="bh-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
                  <filter id="bh-soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" /></filter>
                  <filter id="bh-tissue" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".011 .016" numOctaves="3" seed="9" /><feColorMatrix values="0 0 0 0 .75  0 0 0 0 .94  0 0 0 0 .96  0 0 0 9 -4.6" /></filter>
                  {(["A", "O", "R"] as K[]).map((kk) => { const f = calyx.litFocus(calyx.LOBE[kk]); return (
                    <radialGradient key={kk} id={`bh-lit-${kk}`} fx={f.fx} fy={f.fy} r=".62"><stop offset="0" className={`g-space-${kk.toLowerCase()}`} stopOpacity=".5" />
                      <stop offset=".55" className={`g-tint-${kk.toLowerCase()}`} stopOpacity=".9" /><stop offset="1" className="g-void" stopOpacity=".95" /></radialGradient>); })}
                  {ring.map((q, i) => { const f = calyx.litFocus(q.at); return (
                    <radialGradient key={q.id} id={`bh-lit-f${i}`} fx={f.fx} fy={f.fy} r=".7"><stop offset="0" className="g-brand" stopOpacity=".55" />
                      <stop offset=".6" className="g-surface" stopOpacity="1" /><stop offset="1" className="g-void" stopOpacity="1" /></radialGradient>); })}
                  {ring.map((q, i) => { const f = calyx.litFocus(q.at); return (
                    <radialGradient key={q.id} id={`bh-spec-f${i}`} cx={f.fx} cy={f.fy} r=".34"><stop offset="0" className="g-ink" stopOpacity=".5" /><stop offset="1" className="g-ink" stopOpacity="0" /></radialGradient>); })}
                  <radialGradient id="bh-vignette" cx=".5" cy=".45" r=".75"><stop offset=".55" className="g-void" stopOpacity="0" /><stop offset="1" className="g-void" stopOpacity=".85" /></radialGradient>
                  <radialGradient id="bh-edge" cx=".5" cy=".45" r=".72"><stop offset=".78" stopColor="black" /><stop offset="1" stopColor="white" /></radialGradient>
                  <mask id="bh-edge-mask"><rect x={calyx.STAGE.x} y={calyx.STAGE.y} width={calyx.STAGE.w} height={calyx.STAGE.h} fill="url(#bh-edge)" /></mask>
                  {(["A", "O", "R"] as K[]).map((kk) => { const c = calyx.LOBE[kk], rl = grammar.rimLine(c, calyx.ORGAN_R); return (<g key={kk}>
                    <radialGradient id={`og-skin-${kk}`} gradientUnits="userSpaceOnUse" cx={c.x} cy={c.y} r={grammar.SKIN_GRAD_R}>
                      <stop offset=".62" className={`g-space-${kk.toLowerCase()}`} stopOpacity="0" /><stop offset=".86" className={`g-space-${kk.toLowerCase()}`} stopOpacity=".42" />
                      <stop offset="1" className={`g-space-${kk.toLowerCase()}`} stopOpacity="0" /></radialGradient>
                    <linearGradient id={`og-rim-${kk}`} gradientUnits="userSpaceOnUse" {...rl}><stop offset=".45" className="g-ink" stopOpacity="0" /><stop offset="1" className="g-ink" stopOpacity=".75" /></linearGradient></g>); })}
                  {ring.map((q) => <linearGradient key={q.id} id={`og-rimf-${q.label}`} gradientUnits="userSpaceOnUse" {...grammar.rimLine(q.at, calyx.FIELD_GEOM.r)}>
                    <stop offset=".5" className="g-ink" stopOpacity="0" /><stop offset="1" className="g-ink" stopOpacity=".8" /></linearGradient>)}
                  {(["A", "O", "R"] as K[]).map((kk) => { const c = calyx.LOBE[kk], sp = `g-space-${kk.toLowerCase()}`; return (<g key={`m${kk}`}>
                    <radialGradient id={`og-skinin-${kk}`} gradientUnits="userSpaceOnUse" cx={c.x} cy={c.y} r={calyx.ORGAN_R}>
                      <stop offset=".42" className={sp} stopOpacity="0" /><stop offset=".8" className={sp} stopOpacity=".3" /><stop offset="1" className={sp} stopOpacity=".55" /></radialGradient>
                    <radialGradient id={`og-haze-${kk}`} gradientUnits="userSpaceOnUse" cx={c.x} cy={c.y} r={grammar.HAZE_R}>
                      <stop offset=".5" className={sp} stopOpacity="0" /><stop offset=".6" className={sp} stopOpacity=".34" /><stop offset=".76" className={sp} stopOpacity=".12" />
                      <stop offset="1" className={sp} stopOpacity="0" /></radialGradient></g>); })}
                  <radialGradient id="og-haze-T" gradientUnits="userSpaceOnUse" cx={calyx.LOBE.A.x} cy={calyx.LOBE.A.y} r={grammar.HAZE_R}>
                    <stop offset=".52" className="g-viol" stopOpacity="0" /><stop offset=".66" className="g-viol" stopOpacity=".26" /><stop offset="1" className="g-viol" stopOpacity="0" /></radialGradient>
                  <radialGradient id="og-heartlight"><stop offset="0" className="g-brand" stopOpacity=".6" /><stop offset=".55" className="g-brand" stopOpacity=".16" /><stop offset="1" className="g-brand" stopOpacity="0" /></radialGradient>
                  <radialGradient id="og-corona" gradientUnits="userSpaceOnUse" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.HEART_L.coronaR}>
                    <stop offset=".6" className="g-brand" stopOpacity=".5" /><stop offset="1" className="g-brand" stopOpacity="0" /></radialGradient>
                  <mask id="og-lit"><rect x={calyx.STAGE.x} y={calyx.STAGE.y} width={calyx.STAGE.w} height={calyx.STAGE.h} fill="white" />
                    <path d={grammar.shadowSector(0, 640)} fill="black" /></mask>
                  <pattern id="bh-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" className="hatch-line" /></pattern>
                </defs>
                <g className="bench-decor" aria-hidden="true">
                  <rect className="bench-ground" x={calyx.STAGE.x} y={calyx.STAGE.y} width={calyx.STAGE.w} height={calyx.STAGE.h} filter="url(#bh-tissue)" mask="url(#bh-edge-mask)" />
                  {calyx.ORBITS.map((rr, i) => <circle key={rr} className={`bench-orbit o${i}`} cx={calyx.HEART.x} cy={calyx.HEART.y} r={rr} />)}
                  {parts.map((p, i) => <circle key={i} className={`bench-particle anim ${p.cls}`} cx={p.at.x} cy={p.at.y} r={p.r} opacity={p.o} />)}
                </g>
                <rect className="bench-vignette" x={calyx.STAGE.x} y={calyx.STAGE.y} width={calyx.STAGE.w} height={calyx.STAGE.h} fill="url(#bh-vignette)" aria-hidden="true" />
                <g className="bench-heart" aria-hidden="true" data-vit-psi="0" data-demo-zone="field">
                  <g mask="url(#og-lit)"><circle className="og-pulse" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.PULSE.r1} vectorEffect="non-scaling-stroke" /></g>
                  <g mask="url(#og-lit)"><circle key={`tick${tick}`} className="og-tickbeat" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.PULSE.r1} vectorEffect="non-scaling-stroke" /></g>
                  <g data-vit-psi="0"><path className="og-corona" d={grammar.HEART_L.coronaA} /></g>
                  {calyx.HEART_CORONA.map((r0, i) => <circle key={r0} className={`bench-heart-corona og-beat c${i}`} cx={calyx.HEART.x} cy={calyx.HEART.y} r={r0} />)}
                  <circle className="og-rescorona" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_CORONA[1]} data-addressed={(hover ?? focus) ? "" : undefined} />
                  <circle key={`flash${tick}`} className="og-tickflash" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_GEOM.ring} />
                  <circle className="bench-heart-glow og-beat" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_GEOM.glow} fill="url(#bh-heart)" />
                  <circle className="bench-heart-core" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_GEOM.core} />
                  <circle className="og-heartlight" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.HEART_L.light} />
                  {grammar.DEEP_PSI.map((p0, i) => <g key={i} data-vit-psi={p0.toFixed(6)}><circle className="og-well" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.HEART_L.deep} /></g>)}
                  <circle className="bench-heart-ring" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_GEOM.ring} />
                  <circle className="og-bloom" cx={calyx.HEART.x} cy={calyx.HEART.y} r={calyx.HEART_GEOM.ring} />
                  <image href={emblem} x={calyx.HEART_GEOM.emblem.x} y={calyx.HEART_GEOM.emblem.y} width={calyx.HEART_GEOM.emblem.w} height={calyx.HEART_GEOM.emblem.h} />
                </g>
                {([["fwd", "FORWARD", grammar.ENGINE_ORBITS.fwd], ["inv", "INVERSE", grammar.ENGINE_ORBITS.inv]] as const).map(([cls, stage, r0]) => (
                  <g key={cls} className={`og-eng ${cls} r-${grammar.rhythmOf(x.stage_status.find((q) => q.stage === stage)?.status)}`} data-vit-psi="0" aria-hidden="true">
                    <circle className="og-orbit" cx={calyx.HEART.x} cy={calyx.HEART.y} r={r0} />
                    {grammar.satellitesAt(r0, grammar.SAT_ANGLES[cls]).map((q, i) => <circle key={i} className="og-sat og-rot og-orbiting" cx={q.x} cy={q.y} r={3.2} />)}</g>))}
                <circle className="og-coherence" cx={calyx.HEART.x} cy={calyx.HEART.y} r={grammar.COHERENCE_R} aria-hidden="true" data-coherent={focus ? "" : undefined} />
                <text className="bench-caption" x={grammar.STATUS.l1.x} y={grammar.STATUS.l1.y} textAnchor="middle">{t("bench.heart", { t: tick, n: x.ticks.last })}</text>
                <text className="bench-status" x={grammar.STATUS.l2.x} y={grammar.STATUS.l2.y} textAnchor="middle">{t("bench.status", { v: tension.length, d: conflicts })}</text>
                <g className="bench-arc">
                  <path d={arc.path} className="bench-arc-line" />
                  {arc.points.map((p, i) => { const q = x.stage_status[i]!; return (<g key={q.stage} data-stage={q.stage} data-status={q.status}>
                    <circle className="bench-stage" cx={p.at.x} cy={p.at.y} r={7.5} />
                    <text className="bench-stage-label" x={p.label.x} y={p.label.y} textAnchor="middle" transform={`rotate(${p.rot.toFixed(1)} ${p.label.x.toFixed(1)} ${p.label.y.toFixed(1)})`}>{t(`bench.stage.${q.stage.toLowerCase()}` as TermKey).toUpperCase()}</text></g>); })}
                  <text className="bench-kicker" x={calyx.ARC_KICKER.x} y={calyx.ARC_KICKER.y}>{t("bench.process").toUpperCase()}<tspan className="bench-ksub">{t("bench.process.sub")}</tspan></text>
                </g>
                <g className="bench-spiral">
                  <path d={calyx.spiralPath(x.ticks.first, x.ticks.last)} className="bench-spiral-line" />
                  {tk.map((q) => (<g key={q.tick} role="button" tabIndex={0} aria-pressed={q.now} className={`bench-tick${q.now ? " now" : ""}`} data-tick={q.tick} onClick={() => setTick(q.tick)}>
                    <circle cx={q.at.x} cy={q.at.y} r={q.r} /><text x={q.text.x} y={q.text.y}>{q.label}</text></g>))}
                  <text className="bench-kicker" x={calyx.TIME_KICKER.x} y={calyx.TIME_KICKER.y}>{t("bench.time").toUpperCase()}<tspan className="bench-ksub">{t("bench.time.sub")}</tspan></text>
                </g>
                {calyx.ringChain().map((d, i) => <path key={i} d={d} className="bench-chain" />)}
                <g className="bench-barrier-light" aria-hidden="true" data-demo-zone="barrier">
                  <path className="bench-shadow" d={calyx.barrierShadow()} /><path className="bench-window-beam" d={calyx.windowBeam()} />
                </g>
                {ring.map((q, i) => { const st = grammar.fieldStatus(i, x.stage_status, x.status), gl = grammar.fieldGlyph(i, q.at); return (<g key={q.id} className={`bench-field${q.gate ? " gate" : ""}`} data-field={q.id} data-demo-zone={q.gate ? "barrier" : "field"}
                  data-stage-status={st} onPointerEnter={() => setHover(q.id)} onPointerLeave={() => setHover(null)}>
                  {q.gate ? null : <circle className="vit-halo" cx={q.at.x} cy={q.at.y} r={calyx.FIELD_GEOM.aura} data-vit-psi={grammar.FIELD_PSI.toFixed(6)} />}
                  <circle className="body" cx={q.at.x} cy={q.at.y} r={calyx.FIELD_GEOM.r} fill={`url(#bh-lit-f${ring.indexOf(q)})`} />
                  <circle className="inner" cx={q.at.x} cy={q.at.y} r={calyx.FIELD_GEOM.inner} />
                  <circle className="spec" cx={q.at.x} cy={q.at.y} r={calyx.FIELD_GEOM.r} fill={`url(#bh-spec-f${ring.indexOf(q)})`} />
                  <circle className="og-rim" cx={q.at.x} cy={q.at.y} r={calyx.FIELD_GEOM.r} stroke={`url(#og-rimf-${q.label})`} />
                  <g className="bench-glyph-wm"><g className={`og-glyph g${i} r-${grammar.rhythmOf(st)}`} data-vit-psi="0" aria-hidden="true"><circle className="og-bound" cx={q.at.x} cy={q.at.y} r={gl.bound} />
                    {gl.d ? <path d={gl.d} /> : null}{gl.dots.map((d0, j) => <circle key={j} className="og-gdot" cx={d0.x} cy={d0.y} r={2.4} />)}</g></g>
                  {(() => { const ft = grammar.fieldTitle(t(`bench.field.title.${q.id.slice(6)}` as TermKey), q.at); return (<>
                    <text className="bench-fid" x={ft.id.x} y={ft.id.y} textAnchor="middle">{q.label}</text>
                    {ft.lines.map((ln, j) => <text key={j} className="bench-ftitle" x={ln.x} y={ln.y} textAnchor="middle" textLength={ln.fit} lengthAdjust={ln.fit ? "spacingAndGlyphs" : undefined}>{ln.text}</text>)}</>); })()}</g>); })}
                <g className="bench-wall-group" data-demo-zone="barrier">
                  {calyx.litEdges().map((w, i) => <line key={`l${i}`} className="bench-lit-edge" {...w} />)}
                  {calyx.wallLines().map((w, i) => <line key={`s${i}`} className="og-shimmer" data-vit-psi="0" {...w} />)}
                  {calyx.wallLines().map((w, i) => <line key={i} className="bench-wall" {...(i === 0 ? semAttrs("SEM-019", "barrier") : {})} {...w} />)}
                  {grammar.absorbPoints().map((q, i) => <g key={`a${i}`} data-vit-psi={q.psi.toFixed(6)}><circle className="og-absorb" cx={q.at.x} cy={q.at.y} r={5} /></g>)}
                  {calyx.barrierGlyphs().map((g0, i) => <text key={`g${i}`} className="bench-wall-glyph" x={g0.x} y={g0.y} textAnchor="middle" dominantBaseline="central">{SEM["SEM-019"].glyph}</text>)}
                  <text className="bench-wall-label" x={calyx.WALL_LABEL.title.x} y={calyx.WALL_LABEL.title.y} textAnchor="middle">{t("bench.barrier").toUpperCase()}</text>
                  <text className="bench-lobe-sub" x={calyx.WALL_LABEL.sub.x} y={calyx.WALL_LABEL.sub.y} textAnchor="middle"><OmegaTspans text={t("bench.barrier.sub")} /></text>
                </g>
                <g className="bench-field-names">
                  {ring.map((q) => (<g key={q.id} data-field-name={q.id}><path id={`bh-farc-${q.label}`} className="bench-field-arc" d={q.arc} />
                    <text className="bench-field-name"><textPath href={`#bh-farc-${q.label}`} startOffset="50%" textAnchor="middle">{t(`bench.field.${q.id.slice(6)}` as TermKey)}</textPath></text></g>))}
                </g>
                {tension.flatMap((v, j) => v.attrs.filter((q) => aSites.has(q)).map((q, i) => { const p = calyx.tensionGeom(aSites.get(q)!); return (
                  <g key={`${v.rule}${q}`} className="bench-tension" {...semAttrs("SEM-011", "rule.false")} data-rule={v.rule} data-demo-zone="organ-a">
                    <circle cx={p.c.x} cy={p.c.y} r={p.field} fill="url(#bh-tension)" /><circle className="ring" cx={p.c.x} cy={p.c.y} r={p.ring} />
                    {grammar.INTERFERENCE.map((w, k0) => <g key={k0} data-vit-psi={w.toFixed(6)}><circle className="og-interfere" cx={p.c.x} cy={p.c.y} r={p.ring} /></g>)}
                    {i === 0 && j === 0 ? <text className="bench-tension-label" x={calyx.TENSION_LABEL.x} y={calyx.TENSION_LABEL.y} textAnchor="middle">{t("bench.rule.broken", { r: v.rule.slice(5) })}</text> : null}
                  </g>); }))}
                <g className="bench-stream" aria-hidden="true">
                  {calyx.conduits().map((c0) => <g key={c0.id} className={`bench-conduit space-${c0.space.toLowerCase()}`} data-conduit={c0.id}>
                    <path className="glow" d={c0.d} /><path className="core" d={c0.d} />
                    <g data-vit-psi={psi(c0.space).toFixed(6)}><path className="wave anim" d={c0.d} /></g>
                    <path className="og-drift" d={c0.d} pathLength={100} />
                    <path key={`s${surge}`} className="og-surge" d={c0.d} pathLength={100} strokeDasharray={grammar.cometDash(1).head} />
                    {(() => { const cd = grammar.cometDash(grammar.impulseCount(grammar.livingCount(l[c0.space]))); return (<g data-vit-psi={grammar.lanePsi(c0.lane).toFixed(6)}>
                      <path className="og-impulse tail" d={c0.d} pathLength={100} strokeDasharray={cd.tail} /><path className="og-impulse" d={c0.d} pathLength={100} strokeDasharray={cd.head} /></g>); })()}</g>)}
                </g>
                <g className="bench-eval-lanes" aria-hidden="true" data-demo-zone="bridge">
                  {grammar.evalLanes().map((e0) => <g key={e0.id} className={`bench-conduit eval space-${e0.space.toLowerCase()}`} data-conduit={e0.id}>
                    <path className="core" d={e0.d} />
                    <path key={`s${surge}`} className="og-surge" d={e0.d} pathLength={100} strokeDasharray={grammar.cometDash(1).head} />{(() => { const cd = grammar.cometDash(grammar.impulseCount(grammar.livingCount(l[e0.space]))); return (<g data-vit-psi={grammar.lanePsi(grammar.PULSE.r1).toFixed(6)}>
                      <path className="og-impulse tail" d={e0.d} pathLength={100} strokeDasharray={cd.tail} /><path className="og-impulse" d={e0.d} pathLength={100} strokeDasharray={cd.head} /></g>); })()}</g>)}
                </g>
                {(["A", "O", "R"] as K[]).map((kk) => <Organ key={kk} k={kk} l={l} psi={psi(kk)} tick={tick} tense={kk === "A" && Boolean(tension.length)} onHover={setHover} />)}
                {(() => { const src = hover ?? focus; if (!src) return null;
                  const fld = ring.find((q) => q.id === src), attr = vm.attrOf.get(src) ?? null, sp = src.slice(5, 6).toUpperCase() as K;
                  const from = fld ? fld.at : attr ? sitesOf(sp).get(attr) ?? null : null; if (!from) return null;
                  const partners = attr ? (["A", "O", "R"] as K[]).filter((kk) => kk !== sp).map((kk) => sitesOf(kk).get(attr)).filter((q) => q !== undefined) : [];
                  return (<g className="og-res" aria-hidden="true">
                    <path className="og-res-line" d={grammar.resonanceCurve(from, calyx.HEART)} />
                    <g data-vit-psi="0"><path className="og-res-pulse tail" d={grammar.resonanceCurve(from, calyx.HEART)} pathLength={100} strokeDasharray={grammar.cometDash(1).tail} />
                      <path className="og-res-pulse" d={grammar.resonanceCurve(from, calyx.HEART)} pathLength={100} strokeDasharray={grammar.cometDash(1).head} /></g>
                    {partners.map((q, i) => <g key={i}><path className="og-res-line" d={grammar.resonanceCurve(calyx.HEART, q)} />
                      <g data-vit-psi={grammar.RES_RETURN.toFixed(6)}><path className="og-res-pulse tail" d={grammar.resonanceCurve(calyx.HEART, q)} pathLength={100} strokeDasharray={grammar.cometDash(1).tail} />
                        <path className="og-res-pulse" d={grammar.resonanceCurve(calyx.HEART, q)} pathLength={100} strokeDasharray={grammar.cometDash(1).head} /></g></g>)}
                  </g>); })()}
                {z1 ? (["A", "O", "R"] as K[]).map((kk) => {
                  const at = sitesOf(kk).get(fAttr!); if (!at) return null; const p = calyx.slotGeom(at, kk);
                  const v = kk === "A" ? z1.a ?? "—" : kk === "O" ? (z1.o?.value ?? t(z1.o?.status === "UNKNOWN" || !z1.o ? "obs.unknown" : "app.na")) : (z1.r?.value ?? "—");
                  return (<g key={kk} className="bench-slot"><rect x={p.box.x} y={p.box.y} width={p.box.w} height={p.box.h} />
                    <text className="v" x={p.value.x} y={p.value.y} textAnchor="middle">{v}</text><text className="n" x={p.note.x} y={p.note.y} textAnchor="middle">{t("bench.slot")}</text></g>);
                }) : null}
                <g className="bench-bridge-svg" data-bridge="" data-demo-zone="bridge">
                  <text className="bench-kicker" x={calyx.BRIDGE.kicker.x} y={calyx.BRIDGE.kicker.y}>{t("bench.bridge").toUpperCase()}<tspan className="bench-ksub">{t("bench.bridge.sub")}</tspan></text>
                  {bridge(m).map((b, i) => { const q = b.result, G = calyx.bandGeom(i, q.value);
                    return (<g key={b.key} className="bench-band" data-metric={b.id} {...semAttrs("SEM-021", "metric.value")}>
                      <rect className="bench-band-box" x={G.box.x} y={G.box.y} width={G.box.w} height={G.box.h} />
                      <text className="n" x={G.id.x} y={G.id.y}>{b.id}</text><text className="name" x={G.name.x} y={G.name.y}>{t(`metric.${b.id.toLowerCase()}` as TermKey)}</text>
                      <text className="frac" x={G.frac.x} y={G.frac.y}>{calyx.ratText(q.numerator)}/{calyx.ratText(q.denominator)}</text>
                      <text className="dec" x={G.dec.x} y={G.dec.y}>{calyx.decText(q.value)}</text>
                      <rect className="track" x={G.track.x} y={G.track.y} width={G.track.w} height={G.track.h} /><rect className="fill" x={G.fill.x} y={G.fill.y} width={G.fill.w} height={G.fill.h} />
                    </g>); })}
                  <path className="bench-bracket" d={calyx.BRIDGE.bracket} />
                  <text className="bench-note-svg" x={calyx.BRIDGE.note.x} y={calyx.BRIDGE.note.y} textAnchor="middle">{t("bench.bridge.bracket")}</text>
                </g>
                <g className="bench-periphery" data-demo-zone="periphery">
                  <text className="bench-kicker" x={P.kicker.x} y={P.kicker.y}>{t("bench.periphery").toUpperCase()}<tspan className="bench-ksub">{t("bench.periphery.sub")}</tspan></text>
                  <rect className="seal-slot" x={P.seal.x} y={P.seal.y} width={P.seal.w} height={P.seal.h} {...semAttrs("SEM-040", "organism.seal")} />
                  <text className="t1" x={P.t1.x} y={P.t1.y}>{t("bench.periphery.pending", { n: conflicts })}</text>
                  <text className="t2" x={P.t2.x} y={P.t2.y}>{t("bench.periphery.r2")}</text>
                  <rect className="seal-slot boundary" x={P.boundary.x} y={P.boundary.y} width={P.boundary.w} height={P.boundary.h} />
                  <text className="t2" x={P.t3.x} y={P.t3.y}>{t("bench.periphery.r4")}</text>
                </g>
              </svg>
              </div>
            </FocusScope>
            <aside className="bench-right">
              <Panel title={<>{t("bench.focus").toUpperCase()} · <span className="mono-id">{fAttr ?? "—"}</span></>}>
                {z1 && fAttr ? (<>
                  <p className="bench-p">{t("bench.focus.sub")}</p>
                  {(["A", "O", "R"] as K[]).map((kk) => { const [short, hint, om] = SPACE_TERM[kk];
                    const v = kk === "A" ? z1.a : kk === "O" ? z1.o?.value ?? null : z1.r?.value ?? null;
                    return (<div key={kk} className={`bench-tri lobe-${kk.toLowerCase()}`}><b><OmegaText text={`${om} · ${t(short)}`} /></b>
                      <strong className="mono-value">{v ?? t(kk === "O" ? "obs.unknown" : "rec.undetermined")}</strong><small><OmegaText text={t(hint)} /></small></div>); })}
                  <h3 className="bench-h3">{t("bench.resonance")}</h3><p className="bench-p">{t("bench.resonance.text")}</p>
                  <h3 className="bench-h3">{t("bench.portals")}</h3>
                  <nav className="bench-portals">
                    <a href={go("TEMPORAL_STATE_EXPLORER", fAttr)}>{t("view.03")}</a><a href={go("STRUCTURAL_GAP_INSPECTOR")}>{t("view.07")}</a>
                    <a href={go("FORWARD_SWEEP_INSPECTOR")}>{t("view.05")}</a><a href={go("STRUCTURAL_METRICS")}>{t("view.09")}</a>
                  </nav>
                </>) : <p className="bench-p">{t("bench.focus.none")}</p>}
                <h3 className="bench-h3">{t("bench.organism")}</h3>
                <dl className="bench-dl"><dt>{t("bench.phases")}</dt><dd><OmegaText text={`Ω_A ${calyx.degLabel(psi("A"))} · Ω_O ${calyx.degLabel(psi("O"))} · Ω_R ${calyx.degLabel(psi("R"))}`} /></dd>
                  <dt>{t("bench.amp")}</dt><dd className="mono-value">{MANIFEST.amp}</dd>
                  {fAttr ? <><dt>{t("bench.coherence")}</dt><dd className="mono-value">{t("bench.coherence.rest")} {grammar.orderParameter((["a", "o", "r"] as const).map((sp) => rest.psi.get(`cell:${sp}/${fAttr}`)).filter((q) => q !== undefined)).toFixed(2)} · {t("bench.coherence.locked")} {grammar.LOCKED_R.toFixed(2)}</dd></> : null}</dl>
                <details className="bench-lens"><summary data-term="bench.lens">{t("bench.lens")}</summary>
                  {calyx.LENS_D3.map(([v, term, lo, hi, st0, dp]) => <label key={v}><span>{t(term as TermKey)}</span>
                    <span className="bench-lens-row"><input type="range" min={lo} max={hi} step={st0} value={lv[v]}
                      onChange={(ev) => { setLv({ ...lv, [v]: Number(ev.target.value) }); lens(v, v === "--manifest-ring-px" ? `${ev.target.value}px` : ev.target.value); }} />
                      <output className="mono-value">{(lv[v] ?? 0).toFixed(dp)}</output></span></label>)}
                  <h3 className="bench-h3">{t("bench.lens.og")}</h3>
                  <div className="bench-pair">{(["studio", "screen", "calm"] as const).map((pk) => <button key={pk} type="button" className="btn" data-preset={pk}
                    onClick={() => { const pv = grammar.PRESETS[pk]; setLv({ ...lv, ...pv }); for (const [v, val] of Object.entries(pv)) lens(v, String(val)); }}>{t(`bench.lens.preset.${pk}` as TermKey)}</button>)}</div>
                  {grammar.LENS_OG.map(([v, term, lo, hi, st0, dp]) => <label key={v}><span>{t(term as TermKey)}</span>
                    <span className="bench-lens-row"><input type="range" min={lo} max={hi} step={st0} value={lv[v]}
                      onChange={(ev) => { setLv({ ...lv, [v]: Number(ev.target.value) }); lens(v, ev.target.value); }} />
                      <output className="mono-value">{(lv[v] ?? 0).toFixed(dp)}</output></span></label>)}
                  <button type="button" className="btn" onClick={exportLens}>{t("bench.lens.export")}</button>
                </details>
                <h3 className="bench-h3">{t("bench.demo")}</h3>
                <div className="bench-pair">
                  <button type="button" className="btn" data-term="bench.demo" onClick={startDemo}>{t("bench.demo")}</button>
                </div>
                {controls}
                <p className="bench-note">{t("bench.escape")}</p>
              </Panel>
            </aside>
          </div>
        </>);
      }}</GuardedAll>
    </section>
  );
}
