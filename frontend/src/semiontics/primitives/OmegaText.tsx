// Addendum v1.2.1 D7: Ω with a real subscript in the sans face (O never reads as 0); `Ω_A` stays the internal notation.
import { Fragment } from "react";

const OMEGA = "\u03A9";

const parts = (text: string) => text.split(/(Ω_[AOR])/g);
export function OmegaText({ text }: { text: string }) {
  return <>{parts(text).map((p, i) => (/^Ω_[AOR]$/.test(p) ? <span key={i} className="omega">{OMEGA}<sub>{p.slice(2)}</sub></span> : <Fragment key={i}>{p}</Fragment>))}</>;
}
export function OmegaTspans({ text }: { text: string }) {
  return <>{parts(text).map((p, i) => (/^Ω_[AOR]$/.test(p) ? <Fragment key={i}><tspan className="omega">{OMEGA}</tspan><tspan className="omega" baselineShift="sub" fontSize="72%">{p.slice(2)}</tspan></Fragment> : <tspan key={i}>{p}</tspan>))}</>;
}
