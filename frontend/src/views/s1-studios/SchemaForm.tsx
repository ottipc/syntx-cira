// S₁.2 02 — generic form engine: every /s1 form comes from GET /s1/schemas/{ref} (json_schema + ui_order + x-cira-ui).
// A field the owner did not touch stays UNSET and is not sent — never filled with 0 or a schema default (14.3).
import { useState } from "react";
import { useS1, type JsonSchema, type SchemaDoc } from "../../access";
import { isTermKey, useT } from "../../language";

export type Draft = Record<string, unknown>;
export interface RefOption { value: unknown; label: string }
export type RefResolver = (kind: string) => RefOption[];

type Defs = Readonly<Record<string, JsonSchema>>;
function deref(s: JsonSchema, defs: Defs): JsonSchema {
  const r = s.$ref;
  if (!r) return s;
  const { $ref: _drop, ...rest } = s;
  return { ...(defs[r.split("/").pop() ?? ""] ?? {}), ...rest };
}
/** The non-null alternative of an optional field (pydantic `X | None` ⇒ anyOf [X, null]); `$ref` resolved. */
function core(s0: JsonSchema, defs: Defs): { s: JsonSchema; nullable: boolean } {
  const s = deref(s0, defs);
  const alts = s.anyOf ?? [];
  const nn = alts.filter((a) => a.type !== "null");
  if (alts.length && nn.length === 1) return { s: { ...deref(nn[0]!, defs), ...omitAnyOf(s) }, nullable: true };
  return { s, nullable: false };
}
function omitAnyOf(s: JsonSchema): JsonSchema {
  const { anyOf: _drop, ...rest } = s;
  return rest;
}

function widgetOf(s: JsonSchema): string {
  const w = s["x-cira-ui"]?.widget;
  if (w) return w;
  if (s.enum) return "select";
  if (s.type === "boolean") return "checkbox";
  if (s.type === "integer" || s.type === "number") return "number";
  if (s.type === "string") return "text";
  return "json";
}

export function FieldLabel({ name, s }: { name: string; s: JsonSchema }) {
  const t = useT();
  const key = `s1.f.${name}`;
  return <span className="s1-field-label">{isTermKey(key) ? t(key) : (s.title ?? name)}</span>;
}

function JsonField({ value, onChange, readOnly }: { value: unknown; onChange: (v: unknown) => void; readOnly: boolean }) {
  const t = useT();
  const [text, setText] = useState(value === undefined ? "" : JSON.stringify(value, null, 2));
  const [bad, setBad] = useState(false);
  return (
    <span className="s1-json">
      <textarea className="mono-value" rows={4} value={text} readOnly={readOnly} spellCheck={false}
        onChange={(e) => setText(e.target.value)}
        onBlur={() => {
          if (!text.trim()) { setBad(false); onChange(undefined); return; }
          try { onChange(JSON.parse(text)); setBad(false); } catch { setBad(true); }
        }} />
      {bad ? <span className="s1-field-error" data-term="s1.form.json_invalid">{t("s1.form.json_invalid")}</span> : null}
    </span>
  );
}

export function Field({ name, schema, value, onChange, refs, options, readOnly, defs = {} }: {
  name: string; schema: JsonSchema; value: unknown; onChange: (v: unknown) => void; refs?: RefResolver;
  options?: RefOption[]; readOnly: boolean; defs?: Defs }) {
  const t = useT();
  const { s } = core(schema, defs);
  const w = widgetOf(s);
  const unset = t("s1.form.unset");
  const set = (v: unknown) => onChange(v === "" ? undefined : v);
  let input: React.JSX.Element;
  if (w === "checkbox") {
    input = <input type="checkbox" checked={value === true} disabled={readOnly} onChange={(e) => onChange(e.target.checked)} />;
  } else if (w === "select" || w === "ref-picker") {
    const opts: RefOption[] = options ?? (w === "ref-picker" && refs ? refs(s["x-cira-ui"]?.ref_kind ?? name)
      : (s.enum ?? []).map((v) => ({ value: v, label: String(v) })));
    const cur = value === undefined ? "" : JSON.stringify(value);
    input = (
      <select value={cur} disabled={readOnly} onChange={(e) => set(e.target.value ? JSON.parse(e.target.value) : "")}>
        <option value="">{unset}</option>
        {opts.map((o) => <option key={JSON.stringify(o.value)} value={JSON.stringify(o.value)}>{o.label}</option>)}
      </select>
    );
  } else if (w === "number") {
    // a number field may also admit a declared word (e.g. UNKNOWN): digits are sent as a number, anything else as typed
    input = <input type="text" inputMode="decimal" value={value === undefined || value === null ? "" : String(value)} readOnly={readOnly}
      placeholder={unset} spellCheck={false}
      onChange={(e) => { const v = e.target.value.trim(); set(v === "" ? "" : /^-?\d+(\.\d+)?$/.test(v) ? Number(v) : v); }} />;
  } else if (w === "secret") {
    input = <input type="password" autoComplete="off" value={typeof value === "string" ? value : ""} readOnly={readOnly}
      onChange={(e) => set(e.target.value)} />;
  } else if (w === "textarea") {
    input = <textarea rows={3} value={typeof value === "string" ? value : ""} readOnly={readOnly} placeholder={unset}
      onChange={(e) => set(e.target.value)} />;
  } else if (w === "text" || w === "path-picker") {
    input = <input type="text" value={typeof value === "string" ? value : ""} readOnly={readOnly} placeholder={unset}
      spellCheck={false} onChange={(e) => set(e.target.value)} />;
  } else {
    input = <JsonField value={value} onChange={onChange} readOnly={readOnly} />;
  }
  const help = s["x-cira-ui"]?.help;
  return (
    <label className="s1-field" data-field={name} data-widget={w}>
      <FieldLabel name={name} s={s} />
      {input}
      {help ? <span className="s1-field-help secondary">{help}</span> : null}
    </label>
  );
}

/** Renders the fields of a schema in the server's ui_order. `omit` hides fields the studio sets itself. */
export function SchemaForm({ schemaRef, value, onChange, refs, options, omit, readOnly = false }: {
  schemaRef: string; value: Draft; onChange: (v: Draft) => void; refs?: RefResolver;
  options?: Readonly<Record<string, RefOption[]>>; omit?: readonly string[]; readOnly?: boolean }) {
  const t = useT();
  const doc = useS1<SchemaDoc>(`/s1/schemas/${schemaRef}`);
  if (doc.pending) return <p className="secondary" data-term="s1.loading">{t("s1.loading")}</p>;
  if (!doc.data) return <p className="s1-error" data-term="s1.schema_unavailable">{t("s1.schema_unavailable")}</p>;
  const props = doc.data.json_schema.properties ?? {};
  const defs = doc.data.json_schema.$defs ?? {};
  const update = (k: string, v: unknown) => {
    const next: Draft = { ...value };
    if (v === undefined) delete next[k];
    else next[k] = v;
    onChange(next);
  };
  return (
    <div className="s1-form" data-schema={schemaRef}>
      {doc.data.ui_order.filter((k) => !(omit ?? []).includes(k) && props[k] !== undefined).map((k) => (
        <Field key={k} name={k} schema={props[k]!} value={value[k]} onChange={(v) => update(k, v)} refs={refs}
          options={options?.[k]} readOnly={readOnly} defs={defs} />
      ))}
    </div>
  );
}
