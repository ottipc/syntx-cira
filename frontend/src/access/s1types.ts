// Response projections of the /s1 operations the studios read (v1.1 14.2). Hand-written like the S₀ response types in
// Access: these are API projections, not stored contracts (those stay generated, E-10).
export interface VersionedId { id: string; revision: number }
export interface ContentRef { artifact_type: string; schema_version: string; content_hash: string; locator: string }
import type { Rational } from "../contracts/generated/cira";

export interface SchemaDoc { schema_ref: string; version: string; json_schema: JsonSchema; ui_order: string[] }
export interface UiHint { widget?: string; order?: number; group?: string; help?: string; ref_kind?: string }
export interface JsonSchema {
  type?: string | string[]; title?: string; description?: string; enum?: (string | number)[]; default?: unknown;
  properties?: Record<string, JsonSchema>; items?: JsonSchema; anyOf?: JsonSchema[]; $ref?: string; $defs?: Record<string, JsonSchema>;
  required?: string[]; minimum?: number; maximum?: number; pattern?: string; const?: unknown; "x-cira-ui"?: UiHint;
}

export interface Preset { preset_id: string; label: string; provider: Record<string, unknown>; model: Record<string, unknown>;
  parameters: Record<string, unknown>; egress_host: string | null }
export interface PluginInfo { family_id: string; version: string; label: string; capabilities: Record<string, string>;
  schemas: { config: string; model: string; parameters: string }; presets: Preset[] }

export interface Listed<T> { id: string; revisions: number[]; latest: T & { id: VersionedId } }
export interface ProviderConfig { label: string; family_id: string; endpoint: string; endpoint_class: string; auth_scheme: string;
  customer_data_allowed: boolean; plugin_version: string; settings: Record<string, unknown> }
export interface ModelConfig { label: string; provider: VersionedId; model_id: string; pinning: string }
export interface ParameterSet { label: string; family_id: string; values: Record<string, unknown> }
export interface EngineProfile { purpose: string; text_policy: string; merge_capability: boolean }
export interface CredentialVersion { id: string; provider: string; alias: string; secret_version: number; status: string; created_at: string }
export interface CredentialEntry { id: string; versions: CredentialVersion[] }

export interface Binding { binding_hash: string; binding?: Record<string, unknown> }
export interface ReadinessLevel { level: "R0" | "R1" | "R2" | "R3" | "R4"; state: string; reasons?: string[] }
export interface BindingReadiness { kind: string; binding_hash: string; levels: ReadinessLevel[]; send_permitted: boolean }

export interface SourceAnswer { source: string; origin: string; size_bytes: number; format: string; label: string }
export interface MappingPreview { preview: boolean; canonical: Record<string, unknown>; dispositions: [string, string][]; errors: unknown[] }
export interface IntakeEvent { status: string; at?: string; error?: unknown }
export interface IntakeView { intake_id: string; events: IntakeEvent[] }

export interface DefinitionKindInfo { kind: string; native_type: string; writer: string; schema: string;
  depends_on: { kind: string; binding: "REF" | "VAL" }[] }
export interface DefinitionRevisionRow { revision: number; status: string; origin: string; derivation: string }
export interface DefinitionRow { kind: string; id: string; revisions: DefinitionRevisionRow[] }
export interface DefinitionDetail { revisions: { revision: { id: VersionedId; origin: string; derivation: string };
  effective_status: string; report?: { status: string; problems?: unknown[] } | null }[] }

export interface PreviewLimits { max_nodes: number; max_ticks: number }
export interface ThetaTick { tick: number; known: number; unknown: number; not_applicable: number; bundle: string;
  m06_projection_n: number | null; m06_projection_d: number | null }
export interface ThetaPreview { kind: "PREVIEW"; limits: PreviewLimits | null; visible_nodes: string[]; observable_attributes: number;
  ticks: ThetaTick[]; target_validity: string; target_problems: string[] }

export interface SnapshotView { snapshot_hash: string; definitions: { origin: string; closure: string } }
export interface SnapshotDetail { use_view: { origin: string; definition_status_ok: boolean } }

export interface ConfigAnswer { config: { config_hash: string } }
export interface CellPlan { cell_key: string; coordinates: [string, string][]; config_hash: string; replicate_index: number }
export interface SeriesAnswer { series: { id: VersionedId }; plan: { cells: CellPlan[] } }
export interface SeriesCell { cell_key: string; coordinates: [string, string][]; config_hash: string; state: string; experiment_id: string | null }
export interface SeriesView { series: { id: VersionedId; label: string }; revisions: number[]; status: string;
  counts: Record<string, number>; cells: SeriesCell[] }
export interface PreflightGroup { group_id: string; axis: string; cells: string[]; size_ok: boolean; fixed_paths_equal: boolean;
  identity_upper_bound: string; problems: string[] }
export interface Preflight { kind: string; cells: number; groups: PreflightGroup[]; target_validity: [string, string][];
  structural_eligibility: [string, string, string][]; estimate: RunEstimate; realization: string; valid: boolean;
  problems: string[]; send_permitted: boolean }
export interface RunEstimate { kind: string; planned_calls: number; max_calls_with_retries: number; input_tokens_upper: number | null;
  output_tokens_upper: number | null; notes: string[] }
export interface ApprovalAnswer { approval: { id: string; decision?: string } }
export interface Usage { calls_used: number; calls_reserved: number; out_used: number; out_reserved: number; in_used: number;
  in_reserved: number; unknown_usage: number }
export interface StartAnswer { experiment_id?: string; job_id?: string; state?: string; status?: string;
  series?: VersionedId; jobs?: string[]; cells?: { cell_key: string; experiment_id: string }[] }

export interface SlotKey { stage: string; tick: number | null; direction: string; attempt: number | string }
export interface SlotRow { slot: SlotKey; status: string; error: { code: string; message: string } | null }
export interface SubjectStatus { experiment_id: string; status: string; counts: Record<string, number>;
  job: { job_id: string | null; state: string | null }; slots: SlotRow[] }
export interface CallEventRow { state: string; reason?: string | null }
export interface CallRow { call_event_id: string; call_key: { tick: number; direction: string; attempt: number; transport_try: number };
  state: string; events: CallEventRow[] }

export interface MetricKey { metric_id: string; relation: string; subset: string; series_key: string; aggregation: string; planned_ticks: string;
  hypothesis_policy: string; selection_rule: string }
export interface MetricPoint { metric_key: MetricKey; state: string; value: Rational | null; eligibility: string }
export interface PairEvidence { group_id: string; left: string; right: string; controlled: string; identity: string;
  left_point: MetricPoint; right_point: MetricPoint; state_comparison: string; numeric_comparison: string;
  difference: { sign: number; magnitude: Rational } | null; reasons: string[] }
export interface ComparisonGroup { group_id: string; axis: string; cells: string[]; evidence: PairEvidence[] }
export interface SeriesComparison { groups: ComparisonGroup[]; cell_counts: Record<string, number> }
