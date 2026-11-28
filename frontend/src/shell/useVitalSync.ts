// LF-12 in the shell (14.8, 14.9, 10.6; SK-04; ADR-0009). Runs only while signs breathe (VL3, clock not frozen or static):
//  · plans each carrier's halo once per change (extent from its box and its nearest neighbour, homeostasis h);
//  · aligns every halo animation to the master phase Ψ(τ) = ω_R·τ on the document timeline (startTime, LF-03 #3);
//  · event priority (LNP-28): while an event-band animation (mot-*) runs on a carrier, its halo is folded in (80 ms ramp);
//  · MOT26: a carrier whose class changes breathes in again from silence (480 ms); never on exempt carriers.
// Reads only layout and data attributes; no projection, tick or value.
import { useEffect } from "react";
import { MASTER_PERIOD_MS, haloPlan, homeostasisTarget, lockSchedule, nearestGap, type Box, type ClockState, type Level } from "../semiontics";
import type { SemId, VClass } from "../semiontics";

const HOST = "[data-vit]";
const SIGNS = "[data-sem]";
// halos, membranes (MOT20–22) and the heart light (decor, phase 0): all on the one master timeline (LF-03 #3)
const VITAL_ANIMS = { has: (n: string) => n.startsWith("vital-") || n === "decor-heart" };

const boxOf = (e: Element): Box => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };

function plan(zone: HTMLElement, h: number): void {
  const hosts = [...zone.querySelectorAll<HTMLElement | SVGElement>(HOST)];
  if (!hosts.length) return;
  const signs = [...zone.querySelectorAll(SIGNS)].filter((e) => e.getClientRects().length > 0).map(boxOf);
  for (const el of hosts) {
    // the manifest profile (View 00, addendum D3) sizes its halos by token, not by the analytic plan
    if (el.closest("[data-profile=\"manifest\"]")) continue;
    const b = boxOf(el);
    // the ground breathes with amplitude v₁ (9.4.4)
    const cls = el.closest("[data-vit-ground]") && el.dataset.vit !== "V1" ? "V1" : el.dataset.vit as VClass;
    const p = haloPlan(el.dataset.sem as SemId, cls, b, nearestGap(b, signs.filter((s) => s.x !== b.x || s.y !== b.y || s.w !== b.w || s.h !== b.h)), h);
    // the halo sits on the border box (inset is measured from the padding box)
    if (!(el instanceof SVGElement)) {
      const cs = getComputedStyle(el);
      el.style.setProperty("--vit-bt", cs.borderTopWidth); el.style.setProperty("--vit-br", cs.borderRightWidth);
      el.style.setProperty("--vit-bb", cs.borderBottomWidth); el.style.setProperty("--vit-bl", cs.borderLeftWidth);
    }
    el.style.setProperty("--vit-sx", String(p.sx));
    el.style.setProperty("--vit-sy", String(p.sy));
    el.dataset.vitRoom = p.on ? "1" : "0";
  }
}

/** Phase of a carrier: its item's breath phase, or the current point of a running lock (MOT23/24). */
const lockNow = new WeakMap<Element, number>();
const phaseOf = (t: Element | null): number => {
  const item = t?.closest("[data-vit-psi]") ?? null;
  return item ? (lockNow.get(item) ?? (Number((item as HTMLElement).dataset.vitPsi) || 0)) : 0;
};

/** Align halo animations: progress(τ) = τ/P + ψ/2π for every carrier, whenever it mounted. */
function align(): void {
  const P = MASTER_PERIOD_MS;
  if (typeof document.getAnimations !== "function") return;
  for (const a of document.getAnimations()) {
    if (!VITAL_ANIMS.has((a as CSSAnimation).animationName ?? "") || a.playState === "paused") continue;
    const psi = phaseOf((a.effect as KeyframeEffect | null)?.target ?? null);
    const want = -((psi / (2 * Math.PI)) * P);
    if (a.startTime === null || Math.abs(Number(a.startTime) - want) > 0.5) a.startTime = want;
  }
}

export function useVitalSync(level: Level, clock: ClockState): void {
  const breathing = level === "VL3" && (clock === "RUNNING" || clock === "PAUSED_USER" || clock === "SUSPENDED_ENV");
  useEffect(() => {
    if (!breathing || typeof MutationObserver === "undefined") return undefined;
    const zone = document.querySelector<HTMLElement>('[data-zone="C"]');
    if (!zone) return undefined;
    let raf = 0;
    const run = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        const focus = zone.querySelector('[data-focus-scope="active"]') !== null;
        plan(zone, homeostasisTarget({ focus, path: false, level, clock: "RUNNING", quarantine: false }));
        requestAnimationFrame(align);
      });
    };
    const shift = (el: HTMLElement | SVGElement) => {
      if (el.dataset.attn === "exempt") return;
      el.dataset.vitShift = "";
      requestAnimationFrame(() => requestAnimationFrame(() => { delete el.dataset.vitShift; }));
    };
    // MOT23/MOT24: an item whose phase changes relaxes on the closed curve (12 planned points, band Φ); no script per frame
    const timers = new Map<Element, number[]>();
    const lock = (item: Element, from: number, to: number) => {
      for (const id of timers.get(item) ?? []) window.clearTimeout(id);
      lockNow.set(item, from);
      timers.set(item, lockSchedule(from, to).map((step, i, all) => window.setTimeout(() => {
        if (i === all.length - 1) { lockNow.delete(item); timers.delete(item); } else lockNow.set(item, step.psi);
        align();
      }, step.t)));
    };
    const mo = new MutationObserver((recs) => {
      for (const r of recs) if (r.type === "attributes" && r.attributeName === "data-vit" && r.oldValue !== null
        && r.oldValue !== (r.target as Element).getAttribute("data-vit")) shift(r.target as HTMLElement);
      for (const r of recs) if (r.type === "attributes" && r.attributeName === "data-vit-psi" && r.oldValue !== null) {
        const now = (r.target as HTMLElement).dataset.vitPsi;
        if (now !== undefined && now !== r.oldValue) lock(r.target as Element, lockNow.get(r.target as Element) ?? Number(r.oldValue), Number(now));
      }
      if (recs.some((r) => r.type === "childList" || r.attributeName !== "data-vit-shift")) run();
    });
    mo.observe(zone, { subtree: true, childList: true, attributes: true, attributeOldValue: true,
      attributeFilter: ["data-vit", "data-vit-psi", "data-vit-ground", "data-focus-scope", "class", "hidden"] });
    const holds = new WeakMap<Element, number>();
    const hostsOf = (t: Element): Element[] => [...(t.matches(HOST) ? [t] : []), ...t.querySelectorAll(HOST), ...(t.parentElement?.closest(HOST) ? [t.parentElement.closest(HOST)!] : [])];
    const onStart = (e: AnimationEvent) => {
      if (!e.animationName.startsWith("mot-") || !(e.target instanceof Element)) return;
      for (const h of hostsOf(e.target)) { holds.set(h, (holds.get(h) ?? 0) + 1); (h as HTMLElement).dataset.vitHold = ""; }
    };
    const onEnd = (e: AnimationEvent) => {
      if (!e.animationName.startsWith("mot-") || !(e.target instanceof Element)) return;
      for (const h of hostsOf(e.target)) { const n = (holds.get(h) ?? 1) - 1; holds.set(h, n); if (n <= 0) delete (h as HTMLElement).dataset.vitHold; }
    };
    document.addEventListener("animationstart", onStart, true);
    document.addEventListener("animationend", onEnd, true);
    document.addEventListener("animationcancel", onEnd, true);
    window.addEventListener("resize", run);
    run();
    return () => {
      mo.disconnect(); cancelAnimationFrame(raf); window.removeEventListener("resize", run); timers.forEach((ids) => ids.forEach((id) => window.clearTimeout(id)));
      document.removeEventListener("animationstart", onStart, true); document.removeEventListener("animationend", onEnd, true);
      document.removeEventListener("animationcancel", onEnd, true);
      zone.querySelectorAll<HTMLElement>("[data-vit-hold], [data-vit-shift]").forEach((e) => { delete e.dataset.vitHold; delete e.dataset.vitShift; });
    };
  }, [breathing, level]);
}
