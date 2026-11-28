import { useLayoutEffect, useMemo, useRef } from "react";
import { useT } from "../../language";
import { homotopyKeyframes, moves, shellLayout, useOrganism, useReducedMotion, HOMOTOPY } from "../../semiontics";
import type { Layout } from "./layout";
import type { NodeVM } from "./model";
import { NodeTriplet } from "./NodeTriplet";
import { RelationEdgePath } from "./RelationEdgePath";

export function TopologyCanvas({ l, nodes, coupling, show, focus }: { l: Layout; nodes: Map<string, NodeVM>; coupling: Map<string, string>;
  show: { a: boolean; o: boolean; r: boolean }; focus: string | null }) {
  const t = useT();
  const { shell } = useOrganism();
  const reduced = useReducedMotion();
  // LF-09 (ADR-0009): node positions of the chosen shell, computed in semiontics; ALIGN (default) is today's layout
  const sl = useMemo(() => shellLayout(l.nodes, l.edges, shell, focus, l), [l, shell, focus]);
  const on = sl.shell !== "ALIGN" && sl.feasible;
  const boxes = on ? l.nodes.map((b) => ({ ...b, ...sl.tl.get(b.id)! })) : l.nodes;
  const edges = on ? l.edges.map((e) => ({ ...e, d: sl.edgeD.get(e.id) ?? e.d })) : l.edges;
  const W = on ? sl.width : l.width, H = on ? sl.height : l.height;
  // MOT27: staged homotopy between the previous and the new shell (precomputed keyframes, one WAAPI call per node)
  const svg = useRef<SVGSVGElement>(null), prev = useRef<Map<string, { x: number; y: number }> | null>(null);
  const base = useMemo(() => shellLayout(l.nodes, l.edges, "ALIGN", null, l), [l]);
  const centres = on ? sl.at : base.at;
  useLayoutEffect(() => {
    const from = prev.current; prev.current = centres;
    if (!from || reduced || !svg.current?.animate) return;
    if (!moves(from, centres)) return;
    const frames = homotopyKeyframes(from, centres, l.nodes);
    svg.current.dataset.shellMoving = "";
    const anims = [...frames].map(([id, k]) => svg.current!.querySelector<SVGGElement>(`[data-node="${id}"]`)?.animate(k, { duration: HOMOTOPY.duration, easing: "linear" }));
    Promise.all(anims.map((a) => a?.finished.catch(() => undefined))).then(() => { if (svg.current) delete svg.current.dataset.shellMoving; });
  }, [centres, reduced, l.nodes]);
  return (
    <div className="topology">
      <svg ref={svg} viewBox={`0 0 ${W} ${H}`} width={W} height={H} role="group" aria-label={t("view.02")} data-layout-width={W} data-shell={on ? sl.shell : "ALIGN"}>
        <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" className="edge" /></marker></defs>
        {on && sl.shell === "CELL" ? <g className="topo-cells" aria-hidden="true">{[...sl.cells].map(([id, p]) =>
          <path key={id} d={`M ${p.map((q) => `${q.x} ${q.y}`).join(" L ")} Z`} />)}</g> : null}
        {edges.map((e) => <RelationEdgePath key={e.id} e={e} coupling={coupling.get(e.id) ?? null} />)}
        {boxes.map((b) => <NodeTriplet key={b.id} box={b} vm={nodes.get(b.id)} show={show} focused={focus === b.id} />)}
      </svg>
    </div>
  );
}
