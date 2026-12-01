# SYNTX_CIRA_S1_1_IMPLEMENTATION_ARCHITECTURE_v1.1

**Gegenstand:** Funktionale Erweiterung von SYNTX::CIRA um (1) Dynamic AI Configuration, (2) Dynamic Data Configuration, (3) Dynamic Experiment Configuration – vollständig über eine spätere Oberfläche erstell-, änder- und kombinierbar.
**Baseline:** SYNTX_CIRA_SYSTEM_FIELD_MASTER_ARCHITECTURE_v2.0.0 (S₀, eingefroren) · Repository `ottipc/syntx-cira`, Basis `main` @ 42f352f (Pin M; Pin O = `review/lnsfe-organism` c1affe4, Pin V = `feature/semiontic-gui-v2` 3f20dd0 – Backend und Verträge auf allen drei identisch, Anhang C)
**Ersetzt:** v1.0, K3 v0.3 und Decision Consolidation v1.0 als normative Grundlage (beide bleiben als Herkunft im Projekt)
**Stand:** v1.1 · 2026-12-01 · Claude (Opus 5.5) · v1.0 + I0-Abgleich am Code (Anhang C)
**Status:** IMPLEMENTIERBARE ARCHITEKTUR · normativ, ohne Alternativen · keine Implementierung in diesem Dokument · S₀ unverändert

---

## 00 · Umfang und Lesart

### 00.1 Im Umfang

| Erweiterung | Was über die Oberfläche geht |
|---|---|
| **Dynamic AI Configuration** | Provider-Familien (erweiterbar), Endpoints, Zugangsdaten, Modelle, Modellparameter, Engine-Profile, Bindungen (Kombination aus allem) |
| **Dynamic Data Configuration** | Quellen hochladen, Mappings definieren, Kundendaten in kanonisches JSON überführen; Topologie, Governance, Szenario, Θ, Ziel, Gewichte als versionierte Definitionen anlegen, ändern, kombinieren, einfrieren |
| **Dynamic Experiment Configuration** | Einzelexperimente und Versuchsreihen aus Definitionen und Bindungen zusammensetzen, prüfen, freigeben, starten, vergleichen |

### 00.2 Nicht im Umfang

Geschäftsmodelle, Abrechnung, Preise und Geldbudgets, kommerzielle Kundenrollen, Mandanten und Workspaces, Datenklassen-Taxonomie, Aufbewahrungsfristen, aufgezeichnete Referenzdaten (D2) und reine Beobachtungsimporte (D3), Export neuer S₁-Typen, Header-/Versionierungsvarianten der Altschnittstellen.

### 00.3 Leitregeln

1. **S₀ bleibt eingefroren.** Messkern M01–M11, Barriere ΩA ↛ F05, Feldmodell F01–F07, 27 Artefakttypen, 24 Routen, Legacy-Bytes und -Hashes bleiben unverändert. Einzige Eingriffe in S₀-Verträge sind **additive Enum-Werte** (`FieldId` F08–F10, `ErrorCode`/`ErrorCodeC`, `RecoveryAction`, `AdapterKind.LIVE`); sie ändern generierte Schemas, aber kein gespeichertes Byte (C-05).
2. **Generisch statt fest verdrahtet.** Provider-Familien, Parameter, Quellformate, Mapping-Transformationen und Definitionsarten sind Registrierungen mit eigenem JSON-Schema. Die Oberfläche baut Formulare aus diesen Schemas (14.3).
3. **Alles ist versioniert.** Jede Konfiguration ist eine unveränderliche Revision; Ändern erzeugt eine neue Revision. Experimente referenzieren nur eingefrorene Revisionen.
4. **Ein Besitzer.** Schreibende Operationen verlangen das Owner-Token; S₀-Lesezugriffe bleiben für synthetische Inhalte offen, Kundeninhalte und alle `/s1`-Routen nur mit Token (05.3).

### 00.4 Marken

[S0] im Stamm belegt · [CODE] am Code `main` @ 42f352f geprüft (Fundstelle in Anhang C). Alles Übrige ist normativ. Offene [RECON]-Stellen gibt es nach I0 nicht mehr.

---

## 01 · Überblick

### 01.1 Kette

```text
 DATA CONFIGURATION (F10)                 AI CONFIGURATION (F08)              EXPERIMENT CONFIGURATION (F09)
 Quelle ─► Mapping ─► kanonisches JSON    Provider-Familie (Plugin)            Experiment = Definitionssatz
            │                              ├─ ProviderConfig (Endpoint)                   + Bindung(en)
            ▼                              ├─ CredentialRef (Tresor)                      + Plan (Ticks, Stabilität)
 Definitionen (Revisionen)                 ├─ ModelConfig                                 + Messkonfiguration
 TOPOLOGY · GOVERNANCE · SCENARIO          ├─ ParameterSet                     Versuchsreihe = Achsen × Werte
 OBSERVATION_CONFIG (Θ) · TARGET           └─ EngineProfile (F05)                    (Modell, Profil, Θ, Replikat)
 WEIGHT_SET                                        │                                      │
            │ freeze                               ▼ seal                                 ▼ approve ─► start
            ▼                              ExecutionBinding                        Jobs ─► S₀-Pipeline je Experiment
 DatasetSnapshot (eingefrorener Satz) ─────────────┴──────────────────────────► F03 ΩA ─► F04 Bundle ─► F05 (LIVE) ─► F06 M01–M11
```

### 01.2 Feldzuordnung

| Feld | Rolle in S₁ |
|---|---|
| F01 TOPOLOGY, F02 GOVERNANCE, F03 EMULATOR, F04 OBSERVATION, F06 METRICS | schreiben ihre S₀-Typen auch als Bibliotheksrevisionen (09.6); Messkern unverändert |
| F05 ENGINE | Engine-Profil, Engine-Eingabe (EIP), Modellanfrage, Evidenzprüfung, LIVE-Adapter |
| F07 PRESENTATION | Projektionen; die elf S₀-Sichten unverändert |
| **F08 EXECUTION** | AI Configuration, Tresor, Laufgenehmigung, Versand, Jobs |
| **F09 EXPERIMENT** | Experiment- und Reihenkonfiguration, Bedingungsnachweis, Vergleich |
| **F10 DATA** | Quellen, Mappings, Definitionsregister, Datensatz-Snapshots |

### 01.3 Erhaltene Messinvarianten

| ID | Invariante | Sicherung in v1.0 |
|---|---|---|
| MI-01 | ΩA ↛ F05 in allen Schichten; ein Modell sieht nur das öffentliche Bundle (und bei INVERSE das Ziel) | 02.3, 07.1–07.3 |
| MI-02 | M01–M11 unverändert, exakte Brüche, kein Gesamtindex, keine Rangfolge | 10.8, 16 |
| MI-03 | Determinismus und Inhaltsadressierung; Legacy-Bytes unverändert | 12 |
| MI-04 | Unbekanntes bleibt unbekannt; Ausführungsfehler sind keine epistemische Offenheit | 08.5, 11 |
| MI-05 | Status ehrlich über den geplanten Slot-Raum | 11.1 |
| MI-06 | Messung nur über ausgewählte Eingaben (keine Vermischung von Wiederholungen) | 10.7 |
| MI-07 | Vergleichbarkeit nur mit Beleg; Zustandsvergleich und Zahlenkontrast getrennt | 10.5 |
| MI-08 | Zeitdomänen getrennt: Tick (T_exp), Wanduhr (T_exec), Gültigkeit (T_cfg), Darstellung (T_visual) | 05.1, 16 |
| MI-09 | Informationsverlust der Beobachtung nur in F04; Textreduktion im Engine-Eingang nur als deklarierte Profilbedingung | 07.1 |

---

## 02 · Felder und Kopplungen

### 02.1 Träger (zusätzlich zu den 18 S₀-Trägern)

| # | Von → Nach | Inhalt | Grenze |
|---|---|---|---|
| T19 | F05 → F08 | `provider_request` (ModelRequest), `engine_profile` | nur EIP-Projektion |
| T20 | F08 → F05 | `raw_response`, `InvocationEvidenceView`, `CompilerBindingView` | kein Call-Protokoll mit Wanduhr, keine Genehmigung, keine Credentials |
| T21–T24 | F01–F04 → F09 | Inhalts-Hashes für Bedingungsnachweis | geschützt |
| T25 | F05 → F09 | SweepRun, Ergebnis-Refs | — |
| T26 | F06 → F09 | EvaluationReport, Eligibility | — |
| T27 | F08 → F09 | Ausführungsatteste (Modellbeleg, Ausgang, Versuch) | zeitfrei |
| T28–T30 | F09, F08, F10 → F07 | Projektionen | Whitelist |
| T31–T35 | F10 → F01, F02, F03, F04, F06 | geprüfte Definitionskandidaten an den nativen Schreiber | Schreiber bleibt das Zielfeld |
| T36 | F10 → F08 | `DatasetUseView` (Herkunft SYNTHETIC/CUSTOMER, Snapshot-Hash) | kein Snapshot-Inhalt |
| T37 | F10 → F09 | DatasetSnapshot-Identität, Definitionssatz | geschützt |
| T38 | F09 → F06 | ConditionManifest für Eligibility | geschützt |

**Summe:** 18 + 20 = **38 Träger**.

### 02.2 Verbote (11)

S₀: F03 → F05, F06 → F05, F07 → F05. Neu: F03 → F08, F06 → F08, F09 → F08 (inhaltlich), F09 → F05, F10 → F05, F07 → F08 (inhaltlich), F08 → F02, F08 → F03. Transitiv geschützt: ConditionManifest, ΩA-Hashes und Quellrohdaten erreichen nie F05, F08 oder einen Provider.

### 02.3 Barriere ΩA ↛ F05

| Schicht | Durchsetzung | Test |
|---|---|---|
| L1 Typ | `contracts/f05_live.py` importiert nur `common`, `f04_public`, `f05`; `contracts/execution.py` importiert `f05_live`, nie umgekehrt; keiner importiert `f03`, `f04_record`, `f06`, `study`, `data` | S1T-ARCH-02 |
| L2 Import | `.importlinter` aus der Matrix generiert; `app.syntx_adapter` bleibt von `app.store`, `app.experiments`, `app.execution` getrennt – der LIVE-Adapter spricht F08 nur über den Port 07.7 [CODE: coupling_matrix.json import_rules] | S1T-ARCH-03 |
| L3 Store | Capabilities nach 02.1; F05/F08 lesen nie `condition_manifest`, `actual_state`, `evaluation_report`; F05 nie `call_record` | S1T-ARCH-04 |
| L4 Daten | EIP/1 als typisierte Whitelist (07.1) | S1T-EIP-01/02 |
| L5 Verhalten | L5′ Nichtinterferenz (07.2) | S1T-L5-01 |
| L6/L7 | zustandsloser Port, getrennte Aufrufe je Richtung | S1T-L6-01/02 |
| L8 | Vorwissen des Modells: nur Herkunftsmarke, kein Ausschluss behauptet | — |

### 02.4 Feldform

F08, F09, F10 sind eigene Felder mit Manifest (`contracts/fields/F08.field.json` usw.). Die Prüfwerkzeuge werden parametrisiert: `test_boundaries.py` TX01 ist fest auf `F01…F07` parametrisiert, TX04 iteriert `FieldId` [CODE]; `api/projections.py` iteriert Feldmatrix und StageName [CODE]. Paketzuordnung neu: F08 `app.execution`, F09 `app.study`, F10 `app.data`. Beide werden aus `contracts/coupling_matrix.json` und `FieldId` generiert.

---

## 03 · Paket- und Dateistruktur

### 03.1 Zielbaum (◇ neu, △ geändert)

```text
backend/app/
├── config.py                      ◇ Umgebung (19.1)
├── core/
│   ├── hashing.py                 △ + domain_hash(tag, version, obj)
│   ├── canon_s1.py                ◇ Eingangsprüfung: doppelte Schlüssel, NFC-Kollisionen, Mengen sortiert
│   └── status.py                  ◇ aggregate_terminal, project_subject_status
├── contracts/
│   ├── common.py                  △ ErrorCode erweitert; VersionedId, ContentRef(locator), SignedRational, Tri, ExecTime
│   ├── events.py                  ◇ StageEventEnvelopeV2, SlotKey, SubjectLifecycleState
│   ├── ai.py                      ◇ ProviderConfig, ModelConfig, ParameterSet, CredentialRef, ExecutionBinding
│   ├── registry_s1.py             ◇ S1_ARTIFACT_TYPES (27), Schemaversion je Typ, ALL_TYPES = S₀ ∪ S₁
│   ├── f05_live.py                ◇ ModelRequest, ProviderRequestRecord, DirectionResultDocument, LiveSweepRecord,
│   │                                 InvocationEvidenceView, ModelEvidence, CompilerBindingView, EngineProfile
│   ├── execution.py               ◇ RunApproval, ExecutionLimits, CallRecord, RawResponse, JobEvent
│   ├── data.py                    ◇ SourceSnapshot, MappingSpec, IntakeEvent, DefinitionRevision, DatasetSnapshot, ValidationReport
│   ├── experiment.py              ◇ ExperimentConfig, SeriesDefinition, AxisClaim, ConditionManifest, ComparisonEvidence, Reports
│   ├── eligibility.py             ◇ MeasurementEligibility, MetricInputSelection, StabilityEvidence, MetricCoverageRecord
│   ├── preview.py                 ◇ PreviewEnvelope, ThetaPreview, PlannedComparability, RunEstimate, ReadinessReport
│   ├── registry.py                △ unverändert in Inhalt; `assert len == 27` bleibt; Store nutzt ALL_TYPES
│   ├── fields/F08.field.json  F09.field.json  F10.field.json   ◇
│   └── coupling_matrix.json       △ 38 Träger, 11 Verbote, Capabilities 54 Typen
├── store/
│   ├── cas.py                     △ transaction(), Konfigurationsindex für experimentfreie Typen
│   ├── config_index.py            ◇ append-only Index je logical_key mit Revisionen (experiment_id = null)
│   └── capabilities.py            △
├── plugins/                       ◇ Registrierungen (erweiterbar)
│   ├── __init__.py                   PluginRegistry (providers, parsers, transforms, definition_kinds)
│   ├── providers/openai_compatible.py  providers/fake.py
│   ├── parsers/json_source.py
│   └── transforms/{identity,rename,enum_map,id_compose,pseudonymize,constant,tick_map,unit_scale}.py
├── identity/                      ◇ owner_token.py, deps.py
├── execution/                     ◇ F08
│   ├── __init__.py (Fassade)  clock.py  vault.py  registry.py  readiness.py
│   ├── approval.py  limits.py  dispatch.py  service.py  jobs.py  ratelimit.py
├── syntx_adapter/                 △ F05
│   ├── adapters/live.py  live_port.py (Protocol)  projection.py (EIP/1)  compiler.py  transducer.py
│   ├── direction_validate.py  evidence.py  merge.py (Capability-Guard)  sweep.py (Guard, FAILED-Zweig)
├── study/                         ◇ F09 (eigener Name: `app.experiments` ist der S₀-Orchestrator)
│   ├── __init__.py  config.py  series.py  axes.py  manifest.py  comparison.py  statistics.py  preflight.py  service.py
├── data/                          ◇ F10
│   ├── __init__.py  sources.py  mapping.py  canonical.py  definitions.py  validators.py  snapshot.py  origin.py
├── observation/preview.py         ◇ theta_preview (rein)
├── metrics/                       △ F06 additiv: eligibility.py, selection.py, coverage.py, weights.py
├── experiments/                   △ orchestrator.py, control.py, bundle.py (nur S₀-Typen)
└── api/                           △ routers.py (Auth an POST); routers_s1_{ai,data,experiment,exec,schemas}.py; projections_s1.py
tools/cira_admin.py                ◇ Owner-Token erzeugen/rotieren (nur im Container)
tools/export_schemas.py            △ x-cira-time-domain in JSON-Schema und TS
backend/tests/s1/                  ◇
```

### 03.2 Bestehende Dateien

| Datei | Zustand | Änderung |
|---|---|---|
| `metrics/m01.py`…`m11.py`, `spaces.py`, `matching.py`, `aggregation.py`, `views.py`, `definitions.py` | **unverändert** | Blob-Gleichheit |
| `syntx_adapter/protocol.py`, `adapters/{fixture,import_export,local,api,_stub}.py` | unverändert | — |
| `syntx_adapter/sweep.py` | geändert | `_run`: AdapterResult mit `error` **und** `termination.reason = ERROR` ⇒ FAILED (bisher immer BLOCKED [CODE sweep.py:_run]); nur LIVE erzeugt diese Kombination. `merge(…, ires.merged)` nur bei `capabilities.merge` (07.6). Sonst S₀-Verhalten |
| `syntx_adapter/merge.py` | geändert | Capability-Guard (07.6) |
| `experiments/orchestrator.py` | geändert | Status über Slot-Plan (FB-19); Tickprüfung (FB-26); Messselektion inkl. Refs/Herkunft (COR-09); Experiment als Job; Lock-Bereinigung (FB-10); PRESERVED_ENGINE über FieldReader (FB-22); `stage()` schreibt Envelope v2 für S₁-Läufe |
| `experiments/control.py` | geändert | S₁-Starts über JobQueue statt Daemon-Thread [CODE control.py:_start]; Export eines Experiments mit S₁-Typen ⇒ 422 |
| `experiments/bundle.py` | geändert | `build_bundle` nimmt nur S₀-Typen auf [CODE bundle.py: iteriert alle Index-Einträge] |
| `contracts/common.py` | additiv | Enum-Werte nach 00.3 Regel 1; `Rational`, `ErrorRecord`, `Provenance` sonst unverändert |
| `core/errors.py` | additiv | `ErrorCode` synchron zu `ErrorCodeC` |
| `api/main.py` | geändert | CORS-Origins aus `CIRA_CORS_ORIGINS` (heute fest im Code [CODE main.py:39]); Router `/s1` |
| `api/routers.py` | geändert | Owner-Token an allen POST; Tickprüfung 422; `POST /experiments` mit `adapter = LIVE` ⇒ 422 (LIVE nur über `/s1`); `/health` bleibt unverändert (feste Liste FIXTURE, IMPORT, LOCAL, API) [CODE routers.py:health]; Adapterprüfung [CODE routers.py:create]; Leserechte 05.3; Recovery ohne Default-Entscheidung |
| `store/cas.py` | geändert | `transaction()` (12, SR-09); Typauflösung über ALL_TYPES; Index für `experiment_id = None` über `config_index.py` [CODE cas.py:put – ohne experiment_id kein Indexeintrag] |
| `core/canonical_json.py` | unverändert | Kollisionsprüfung vorgeschaltet in `canon_s1.py` |
| `contracts/coupling_matrix.json`, `.importlinter`, `tests/architecture/test_boundaries.py` | regeneriert/parametrisiert | 02.4 |

---

## 04 · Artefaktregister

### 04.1 ID-Grammatik

S₀-`StableId` = `^[a-z]+:[a-z0-9][a-z0-9_.:/\-]{0,190}$` [CODE core/ids.py, contracts/common.py] – kein `@`; S₀-logical_keys nutzen dagegen `<id>@<version>` (nicht StableId-gebunden). Identität und Version sind getrennte Felder (`VersionedId`); logische Schlüssel mit Version nutzen `:r<rev>`. Provider-/Modell-Bezeichner außerhalb `[a-z0-9_.\-]` werden mit `~`+Hex kodiert; das Original steht unverändert im Payload. Neue Präfixe: `plug`, `prov`, `mdl`, `pset`, `cred`, `eprof`, `bind`, `runappr`, `call`, `raw`, `job`, `req`, `lsr`, `srcsnap`, `map`, `intake`, `defrev`, `lib`, `vrep`, `snap`, `xcfg`, `series`, `cell`, `cman`, `ratt`, `scmp`, `elig`, `stab`, `mcov`. Geprüft gegen S₀-Code und Fixtures: `appr` (ApprovalRecord) und `src` (Beobachtungsquellen) sind belegt und wurden ersetzt (C-19).

### 04.2 Neue Typen (27)

Envelope wie S₀ (`schema_version`, `experiment_id | null`, `artifact_id`, `artifact_type`, `revision`, `logical_key`, `tick | null`, `provenance`, `payload`, `content_hash`). Experimentfreie Typen werden über `config_index` gefunden.

| Feld | Typ | logical_key | Exp. | Leser |
|---|---|---|---|---|
| F08 | `provider_config` | `prov:<id>:r<rev>` | nein | F07, F09 |
| F08 | `model_config` | `mdl:<id>:r<rev>` | nein | F07, F09; F05 über CompilerBindingView |
| F08 | `parameter_set` | `pset:<id>:r<rev>` | nein | F07, F09; F05 über CompilerBindingView |
| F08 | `credential_ref` | `cred:<id>:v<n>` | nein | F07 (nur Metadaten) |
| F08 | `execution_binding` | `bind:<binding_hash>` | nein | F07, F09; F05 über CompilerBindingView |
| F08 | `run_approval` | `runappr:<id>` | ja/nein | F07, F09 |
| F08 | `call_record` | `call:<call_key>` (Ereignisfolge, 08.4) | ja | F07, F09 (zeitfreie Atteste) |
| F08 | `raw_response` | `raw:<call_key>` | ja | F05 (über T20) |
| F08 | `job_event` | `job:<job_id>:<seq>` | ja/nein | F07 |
| F05 | `engine_profile` | `eprof:<id>:r<rev>` | nein | F07, F08, F09 |
| F05 | `provider_request` | `req:<dir>:t<tick>:a<attempt>:<binding>` | ja | F08 |
| F05 | `live_sweep_record` | `lsr:<dir>:t<tick>:a<attempt>` | ja | F06, F07, F09 |
| F10 | `source_snapshot` | `srcsnap:<hash>` | nein | F10 |
| F10 | `mapping_spec` | `map:<id>:r<rev>` | nein | F07, F10 |
| F10 | `intake_event` | `intake:<id>:<seq>` | nein | F07 |
| F10 | `definition_revision` | `defrev:<kind>:<id>:r<rev>` | nein | F07, F09 |
| F10 | `validation_report` | `vrep:<subject_hash>` | nein | F07 |
| F10 | `dataset_snapshot` | `snap:<snapshot_hash>` | nein | F01–F04, F06, F09 |
| F09 | `experiment_config` | `xcfg:<config_hash>` | nein | F07 |
| F09 | `series_definition` | `series:<id>:r<rev>` | nein | F07 |
| F09 | `series_cell_event` | `cell:<series>:<cell>:<seq>` | nein | F07 |
| F09 | `condition_manifest` | `cman:<experiment>` | ja | **nur F09, F06** |
| F09 | `realization_attestation` | `ratt:<experiment>` | ja | F07, F09 |
| F09 | `series_comparison_report` | `scmp:<series>:r<rev>` | nein | F07 |
| F06 | `measurement_eligibility` | `elig:<evaluation_rev>` | ja | F07, F09 |
| F06 | `stability_evidence` | `stab:<tick>` | ja | F07, F09 |
| F06 | `metric_coverage_record` | `mcov:<evaluation_rev>` | ja | F07, F09 |

**Zählung:** F08 9 · F05 3 · F10 6 · F09 6 · F06 3 = **27**; mit S₀ **54**.
**Bibliotheksrevisionen nativer Typen** (keine neuen Typen): `topology_definition` (F01; `immutable_topology` entsteht beim Experimentstart über `seal`), `governance_definition` (F02), `scenario_definition` und `consistency_annotation_set` (F03), `observation_config` und `target_definition` (F04), `weight_set` (F06) mit `experiment_id = null` und Schlüssel `lib:<kind>:<id>:r<rev>` [CODE registry.py, orchestrator.py:create_from]. Schemaversion der S₁-Typen je Typ (`cira.<typ>/1.0.0`) über `registry_s1.py`; S₀-Typen behalten `cira.<typ>/1.0.2` (globale `CONTRACT_VERSION` [CODE registry.py]).

### 04.3 Bestehende Typen mit neuer Version

| Typ | Änderung | Legacy |
|---|---|---|
| `sweep_run` | **unverändert.** Ein v2 mit Zusatzfeldern ist nicht möglich: `Frozen.model_dump` schreibt Defaults mit (neue Bytes), und SweepRun ist in `forward_result`/`inverse_result` eingebettet [CODE f05.py]. LIVE-Belege stehen in `live_sweep_record` (07.4) | — |
| `stage_event` | unverändert; S₁-Ereignisse als eigener Indexeintrag `kind = "stage_v2"` (11.3), den S₀-Leser und Bundle-Export nicht sehen [CODE cas.py:stage_events filtert `kind == "stage"`] | — |
| ProjectionHeader | v2 für S₁-Projektionen: `origin`, `time_domains` | v1 für S₀ |

### 04.4 Nicht im CAS

| Zustand | Ort |
|---|---|
| Credential-Geheimnisse | `CIRA_VAULT_DIR` (AES-256-GCM), Zustand PENDING → COMMITTED mit der Transaktion |
| Tresorschlüssel | `/run/secrets/cira_vault_key` |
| Owner-Token-Hash | `CIRA_DATA/_identity/owner_token.json` |
| Pseudonymtabellen (Transform `pseudonymize`) | `CIRA_VAULT_DIR/pseudonyms/<mapping_rev>.bin` |
| Idempotenz-Digest | Commit-Record der Store-Transaktion |
| Ratenzustand, Locks | Prozessspeicher (Wahrheit in `job_event`/`call_record`) |

---

## 05 · Gemeinsame Verträge

Pydantic ist Single Source of Truth; `make sync` erzeugt JSON-Schemas und TS-Typen [S0]. Basis `Frozen` (forbid, strict, frozen). Neue Schemaversionen `cira.<typ>/1.0.0`. `None` heißt nur „nicht gesetzt“; UNKNOWN, NOT_APPLICABLE, UNSUPPORTED sind eigene Werte.

### 05.1 `contracts/common.py` (additiv)

```python
class VersionedId(Frozen): id: StableId; revision: int
class ContentRef(Frozen):
    artifact_type: str; schema_version: SchemaVersion; content_hash: ContentHash
    locator: StableId                       # CAS-Auflösung; nie Teil wissenschaftlicher Hashes
def scientific(ref: ContentRef) -> tuple[str, str, str]   # (artifact_type, schema_version, content_hash)
class Tri(str, Enum): YES="YES"; NO="NO"; UNKNOWN="UNKNOWN"
class SignedRational(Frozen): sign: Literal[-1, 0, 1]; magnitude: Rational   # sign=0 ⇔ magnitude=0
ExecTime = Annotated[datetime, Field(json_schema_extra={"x-cira-time-domain": "T_exec"})]
ConfigTime = Annotated[datetime, Field(json_schema_extra={"x-cira-time-domain": "T_cfg"})]
# ErrorCode – Erweiterung (core/errors.py ErrorCode und contracts/common.py ErrorCodeC synchron, additiv)
#   UNAUTHENTICATED, CREDENTIAL_INVALID, RATE_LIMITED, PROVIDER_QUOTA_EXHAUSTED, PROVIDER_TIMEOUT,
#   PROVIDER_ERROR, CONTEXT_EXCEEDS_ENGINE, CONTEXT_UNVERIFIED, MODEL_REFUSED, OUTPUT_INVALID,
#   EVIDENCE_INVALID, CAPABILITY_VIOLATION, LIMIT_REACHED, NOT_APPROVED, CUSTOMER_DATA_NOT_ALLOWED,
#   MAPPING_INVALID, DEFINITION_INVALID, DEFINITION_NOT_FROZEN, DEFINITION_INCOMPATIBLE,
#   CONDITIONS_UNVERIFIED, AXIS_VIOLATION, PLAN_INVALID, DISPATCH_UNCERTAIN, IDEMPOTENCY_CONFLICT,
#   INTERRUPTED, PREVIEW_LIMIT_EXCEEDED, PLUGIN_UNKNOWN
# RecoveryAction – Erweiterung
#   AUTHENTICATE, PROVIDE_CREDENTIAL, APPROVE_RUN, WAIT_AND_RETRY, REVISE_MAPPING, REVISE_DEFINITION,
#   RESUME_DECISION, RECONCILE_DISPATCH
```
Jedes Zeitfeld trägt `x-cira-time-domain`; `tools/export_schemas.py` überträgt die Annotation nach JSON-Schema und TS. Mengen werden sortiert serialisiert; geordnete Sequenzen nie. Doppelte JSON-Schlüssel und NFC-Kollisionen werden vor der Dict-Bildung abgewiesen (`core/canon_s1.py`).

### 05.2 Hashfunktion

```
H_v(tag, obj) = "sha256:" ‖ hex( SHA256( UTF8("cira:s1:" ‖ tag ‖ ":" ‖ v) ‖ 0x00 ‖ Canon_v(obj) ) )
Canon_v       = S₀ canonical_json ∘ pre_v      (pre_v: Kollisionsprüfung, Mengen sortiert, ContentRef → scientific)
```
S₀-`content_hash` und `artifact_id` bleiben unverändert; `domain_hash` erzeugt nur neue semantische Identitäten.

### 05.3 Owner-Authentisierung

```python
class Principal(Frozen): kind: Literal["OWNER","PUBLIC"]
def current_principal(request: Request) -> Principal       # Bearer-Token gegen Hash, zeitkonstant
def require_owner(request: Request) -> Principal            # 401 mit recovery=AUTHENTICATE
```
Token: 32 Byte Zufall, gespeichert als SHA-256, erzeugt und rotiert nur über `tools/cira_admin.py` im Container. Alle POST/PUT/DELETE (S₀ und S₁) verlangen OWNER. Lesen:

| Bereich | PUBLIC | OWNER |
|---|---|---|
| S₀-GET-Routen, Experimente mit Herkunft SYNTHETIC | lesbar, wenn `CIRA_PUBLIC_READ=true` (Default, Demo) | lesbar |
| S₀-GET-Routen, Experimente mit Herkunft CUSTOMER | 404 | lesbar |
| alle `/s1`-GET-Routen | 401 | lesbar |
| Rohantworten, Credential-Metadaten | 401 | lesbar (Geheimnis nie) |

CORS erlaubt `Authorization`, `Idempotency-Key`; Token nie in URL, Logs, Projektionen.

---

## 06 · Dynamic AI Configuration

### 06.1 Konfigurationsobjekte

```text
ProviderPlugin (Code, registriert) ─► ProviderConfig (Endpoint + Auth-Schema + Familie)
                                        ├─ CredentialRef (Geheimnis im Tresor)
                                        ├─ ModelConfig (Modell-ID, Grenzen, Pinning)
                                        └─ ParameterSet (gegen das Parameterschema der Familie validiert)
EngineProfile (F05: Instruktionen, Textpolitik, Merge-Fähigkeit)
ExecutionBinding = seal(ProviderConfig@r, ModelConfig@r, ParameterSet@r, EngineProfile@r, CredentialRef@v)
```
Jedes Objekt ist eine Revision; eine Bindung referenziert feste Revisionen und ist nach dem Versiegeln unveränderlich. Kombinationen entstehen, indem man Bindungen aus beliebigen Revisionen versiegelt.

### 06.2 Plugin-Architektur (erweiterbar)

```python
class ProviderPlugin(Protocol):
    family_id: str                              # z. B. "openai_compatible"
    version: SemVer
    def config_schema(self) -> dict: ...        # JSON-Schema für ProviderConfig.settings
    def model_schema(self) -> dict: ...         # JSON-Schema für ModelConfig.settings
    def parameter_schema(self) -> dict: ...     # JSON-Schema für ParameterSet.values (Typen, Grenzen, Defaults=keine)
    def capabilities(self) -> "ProviderCapabilities": ...
    def validate(self, provider: "ProviderConfig", model: "ModelConfig", params: "ParameterSet") -> tuple[ErrorRecord, ...]: ...
    def to_wire(self, request: "ModelRequest", provider: "ProviderConfig", model: "ModelConfig") -> "WireRequest": ...
    def from_wire(self, response: "WireResponse") -> "ProviderResponse | ProviderError": ...
    def count_tokens_locally(self, request: "ModelRequest", model: "ModelConfig") -> int | None: ...   # None ⇔ kein lokaler Tokenizer
    def probe(self, provider: "ProviderConfig", secret: SecretStr) -> LevelState: ...   # nur Metadaten-Endpunkt, kein Inhalt
class ProviderCapabilities(Frozen):
    supports_seed: Tri; reports_resolved_model: Tri; stateless_by_contract: Tri
    json_mode: Tri; declares_context_window: Tri
class PluginRegistry:
    def register_provider(self, plugin: ProviderPlugin) -> None
    def provider(self, family_id: str) -> ProviderPlugin            # PLUGIN_UNKNOWN
    def providers(self) -> tuple[ProviderPlugin, ...]
    # analog: parsers (09.2), transforms (09.3), definition_kinds (09.6)
```
Registrierung über Entry-Point `cira.plugins` bzw. Modulliste in `plugins/__init__.py`. **Mitgeliefert:** `openai_compatible` (OpenAI-kompatible Chat-Schnittstelle; deckt viele Anbieter und selbst betriebene Server ab) und `fake` (Aufzeichnen/Abspielen nach `request_hash`; einziger Plugin in CI). Neue Familien = neues Modul, keine Vertragsänderung.

### 06.3 Verträge `contracts/ai.py`

```python
class ProviderConfig(Frozen):
    id: VersionedId; label: Text; family_id: str; plugin_version: SemVer
    endpoint: AnyHttpUrl
    endpoint_class: Literal["PUBLIC_API","SELF_HOSTED"]
    auth_scheme: Literal["BEARER","HEADER_KEY","NONE"]; auth_header_name: str | None
    settings: Mapping[str, Any]                 # gegen plugin.config_schema() validiert
    customer_data_allowed: bool = False         # nur wenn True dürfen CUSTOMER-Datensätze an diesen Endpoint (08.3)
    rate_limit_rpm: int | None; rate_limit_tpm: int | None
class ModelConfig(Frozen):
    id: VersionedId; label: Text; provider: VersionedId
    model_id: str                               # Original, unkodiert
    pinning: Literal["PINNED","ALIAS","UNKNOWN"]
    context_window_tokens: int | Literal["UNKNOWN"]; max_output_tokens: int | Literal["UNKNOWN"]
    context_bound: Literal["DECLARED_BY_PROVIDER","LOCAL_TOKENIZER","NONE"]
    settings: Mapping[str, Any]                 # gegen plugin.model_schema()
class ParameterSet(Frozen):
    id: VersionedId; label: Text; family_id: str
    values: Mapping[str, Any]                   # gegen plugin.parameter_schema(); nicht gesetzte Werte fehlen, keine Defaults
class CredentialRef(Frozen):
    id: StableId; provider: StableId; alias: str; secret_version: int
    status: Literal["PENDING","ACTIVE","REVOKED"]; created_at: ConfigTime
class TextPolicy(str, Enum):
    FULL_PUBLIC_DECLARATION="FULL_PUBLIC_DECLARATION"
    OMIT_OPTIONAL_DISPLAY_LABELS="OMIT_OPTIONAL_DISPLAY_LABELS"   # entfernt nur optionale Anzeigetexte; keine Anonymisierung
class EngineProfile(Frozen):                    # Schreiber F05; Vertrag in contracts/f05_live.py
    id: VersionedId; purpose: Text
    forward_instructions: Text; inverse_instructions: Text      # SFE-Stil: Mandat, Gesetze, Falsifier
    input_projection_version: Literal["eip/1"]
    text_policy: TextPolicy
    output_document_version: Literal["cira.direction_result/1.0.0"]
    reference_policy: Literal["STRICT_OBSERVED_AND_OWN_TRACE"]
    merge_capability: bool = False
class ExecutionBinding(Frozen):
    binding_hash: ContentHash                   # H₁('binding', alles außer credential)
    provider: ContentRef; model: ContentRef; parameters: ContentRef; profile: ContentRef
    credential: StableId; credential_version: int
    plugin_family: str; plugin_version: SemVer
    transport_max_sends: int = 3
class CompilerBindingView(Frozen):              # einziger F05-Zugang zur Bindung (T20); Vertrag in contracts/f05_live.py
    binding_hash: ContentHash; family_id: str; model_id: str
    parameters: Mapping[str, Any]; profile: ContentRef
```
Die Credential-Version steht nicht im `binding_hash`: Rotation ändert keine wissenschaftliche Bedingung, erfordert aber eine neue Laufgenehmigung (08.2).

### 06.4 Tresor

```python
class Vault:
    def __init__(self, directory: Path, key_file: Path) -> None
    def available(self) -> bool
    def put_pending(self, credential_id: StableId, secret: SecretStr) -> int
    def commit(self, credential_id: StableId, version: int) -> None      # mit der Store-Transaktion
    def get(self, credential_id: StableId, version: int) -> SecretStr
    def revoke(self, credential_id: StableId) -> None
```
Geheimnisse erscheinen nie in Artefakten, Logs, Fehlern, Projektionen; Antworten auf Credential-Anlage enthalten nur die Referenz.

### 06.5 Registry-Service

```python
class AIConfigService:
    def create_provider(self, txn: Txn, cfg: ProviderConfig) -> ContentRef        # plugin.validate auf Settings
    def create_model(self, txn: Txn, cfg: ModelConfig) -> ContentRef
    def create_parameter_set(self, txn: Txn, ps: ParameterSet) -> ContentRef        # Schema der Familie
    def create_profile(self, txn: Txn, p: EngineProfile) -> ContentRef              # F05-Schreiber über Fassade
    def create_credential(self, txn: Txn, provider: StableId, alias: str, secret: SecretStr) -> CredentialRef
    def rotate_credential(self, txn: Txn, credential: StableId, secret: SecretStr) -> CredentialRef
    def revoke_credential(self, txn: Txn, credential: StableId) -> CredentialRef
    def seal_binding(self, txn: Txn, provider: VersionedId, model: VersionedId, params: VersionedId,
                     profile: VersionedId, credential: StableId) -> ExecutionBinding   # plugin.validate auf Kombination
    def compiler_view(self, b: ExecutionBinding) -> CompilerBindingView
    def readiness(self, b: ExecutionBinding) -> "ReadinessReport"
```
„Ändern“ heißt: neue Revision anlegen. Ältere Revisionen bleiben gültig für bestehende Bindungen.

### 06.6 Bereitschaft

```
R0 READY ⇔ Plugin registriert ∧ Profil-Fähigkeiten passen zur Richtung
R1 READY ⇔ Bindung versiegelt ∧ plugin.validate leer
R2 READY ⇔ Credential ACTIVE ∧ Tresor verfügbar            (UNKNOWN ohne Schlüssel)
R3 READY ⇔ für das Subjekt existiert eine aktive RunApproval mit Restlimit
R4 READY ⇔ Kontextprüfung belegt (08.6) ∧ Endpoint in Egress-Allowlist ∧ Rate frei
Rᵢ ≠ READY ⇒ Rⱼ = UNKNOWN für j > i ; Ergebnis ist nie eine Sendeerlaubnis
```

---

## 07 · Engine-Grenze und LIVE-Adapter (F05)

### 07.1 EIP/1 – typisierte Whitelist

| S₀-Träger | EIP/1 | Regel |
|---|---|---|
| `ObservationBundle.up_to_tick`, `contexts` | `up_to_tick`, geordnete Kontexte | interne Schlüssel entfallen |
| Knoten | `node_id, node_type, version, label?, attributes[]` | `label` nur bei `FULL_PUBLIC_DECLARATION` |
| Attribute | `attribute_id, name, domain_ref, applicability` | `attribute_id = attr:<node>/<name>` trägt den Namen [CODE core/ids.py:attr_id] |
| Relationen | `relation_id, relation_type, source, target, version` | öffentlich auflösbar |
| Wertebereiche | `domain_id, version, symbols` | — |
| Regeln | `rule_id, version, kind, scope, applies_to, requires, permits, valid_from_tick, valid_until_tick, expression`; `description` nur bei FULL | Prädikat-Union `eq · in · not · and · or · implies(if, then) · transition_in(attr, allowed[from,to])` [CODE f02.py]; unbekannte Variante ⇒ Abweisung |
| Kontext | `sequence, tick, observations` | — |
| Beobachtung | `observation_id, source_id, tick, observed_at_tick, attribute_ref, status, value, references` | Referenzen rekursiv geschlossen |
| Quellregister | `entries[source_id, first_tick, last_tick, continuity, gaps]` | [CODE f04_public.py] |
| Ziel (nur INVERSE) | `goal_id, subject_ref, property, rule_ref, value` | `authored_by` ausgeschlossen |

**Ausgeschlossen:** Artefakt-IDs, Hashes, Envelope, Experiment-/Lauf-/Job-IDs, F06-Werte, Manifest, Kosten, Credentials – weder als Nachricht noch als Header, Metadatum oder Sitzungs-ID. Strings aus Daten gehen nur im Datenkanal (`DATA_JSON`), nie in Instruktionstext interpoliert. Kontexte gehen so in das EIP, wie F04 sie serialisiert hat (Profil aus `ObservationConfig.serialization_profiles`: `full` unverändert, sonst nur KNOWN-Beobachtungen [CODE observation/bundle.py:serialize]); F05 reduziert nichts zusätzlich (MI-09). Die Textpolitik ist eine deklarierte Profilbedingung, keine Anonymisierung.

### 07.2 L5′ (Nichtinterferenz)

```
A ~obs A' ⇔ PublicBundle(A,θ,t) = PublicBundle(A',θ,t) ∧ Ziel, Richtung, Profil, Modell, Versionen gleich
A ~obs A' ⇒ Canon(EIP(A)) = Canon(EIP(A')) ⇒ request_hash(A) = request_hash(A')
```
Test: ΩA an einem unbeobachteten Attribut ändern ⇒ gleicher `request_hash` beider Richtungen (S1T-L5-01).

### 07.3 Modellanfrage

```python
class MessagePart(Frozen): role: Literal["system","user"]; kind: Literal["INSTRUCTION","DATA_JSON"]; content: str
class ModelRequest(Frozen):                     # nur modellwirksam
    family_id: str; model_id: str; messages: tuple[MessagePart, ...]
    parameters: Mapping[str, Any]; output_schema_semantics: Literal["cira.direction_result/1.0.0"]
class CallCorrelation(Frozen):
    experiment_id: StableId; cell_id: StableId | None; direction: SweepDirection; tick: Tick; attempt: int
class ProviderRequestRecord(Frozen):            # Typ provider_request, Schreiber F05
    correlation: CallCorrelation; binding_hash: ContentHash; profile: ContentRef
    engine_input_hash: ContentHash; model_request: ModelRequest
    request_hash: ContentHash                   # H₁('model_request', ModelRequest) – ohne Korrelation
```

### 07.4 Antwortdokument und Prüfung

```python
class DirectionResultDocument(Frozen):          # eine Richtung, strikt
    document_version: Literal["cira.direction_result/1.0.0"]
    direction: SweepDirection; output: SweepOutput; trace: tuple[TraceStep, ...]
    termination: TerminationRecord; target_assessment: TargetAssessment | None   # nur INVERSE
    proposals: tuple[ProposalDraft, ...]; merged: SweepOutput | None             # nur bei merge_capability
class LiveSweepRecord(Frozen):                  # Typ live_sweep_record, Schreiber F05; je LIVE-Richtung und Versuch genau einer
    correlation: CallCorrelation; sweep_id: StableId          # verknüpft mit dem unveränderten S₀-SweepRun
    binding_hash: ContentHash; request_hash: ContentHash | None
    response_kind: Literal["RECEIVED","NO_RESPONSE","REJECTED_BEFORE_SEND","SEND_UNCERTAIN"]
    model_evidence: "ModelEvidence | None"
    disposition: Literal["ACCEPTED","REJECTED_OUTPUT","REJECTED_EVIDENCE","REJECTED_CAPABILITY","REFUSED","NOT_SENT","UNCERTAIN"]
    validation: Literal["VALID","EVIDENCE_INVALID","OUTPUT_INVALID","CAPABILITY_VIOLATION","NOT_APPLICABLE"]
    violations: tuple[tuple[str, str], ...]; raw_ref: ContentRef | None
```
Regeln: genau eine Richtung; FORWARD ohne `target_assessment`; keine Zusatzschlüssel, keine Typkoerzierung, keine Default-`step_id`; Tick/Versuch aus der Korrelation. `derived_from ⊆ {observation_id im EIP} ∪ {step_id der eigenen Trace}`; `SOURCE_OBSERVATION` ⇒ Wert = beobachteter Wert. S₀-IMPORT behält `validate_document` mit seinem Default `step:import:0` [CODE import_export.py]; der LIVE-Pfad nutzt ihn nicht. Transducer: rein, keine Reparatur (NO_JSON, MULTIPLE_JSON, SCHEMA, DIRECTION).

### 07.5 Ausführungsbeleg an F05

```python
class ModelEvidence(Frozen):                    # je Richtung und Versuch unveränderlich
    requested_model_id: str
    reported_model_id: str | Literal["UNKNOWN","NOT_APPLICABLE"]
    evidence_kind: Literal["PINNED_ATTESTED","CLAIM_REPORTED","NOT_REPORTED","FIXTURE_STATIC","IMPORTED_METADATA"]
class InvocationEvidenceView(Frozen):           # T20
    response_kind: Literal["RECEIVED","NO_RESPONSE","REJECTED_BEFORE_SEND","SEND_UNCERTAIN"]
    raw_ref: ContentRef | None                  # Pflicht ⇔ RECEIVED
    finish: Literal["STOP","LENGTH","CONTENT_FILTER","UNKNOWN","NOT_APPLICABLE"]
    model_evidence: ModelEvidence | None        # None ⇔ kein Versand
    semantic_error: ErrorRecord | None
```
`PINNED_ATTESTED` nur, wenn `pinning = PINNED` und der Plugin-Vertrag die gemeldete Zeichenfolge an genau diese Revision bindet; sonst `CLAIM_REPORTED`. `engine_version` aus IMPORT (heute aus dem ersten Dokument übernommen [CODE import_export.py:__init__]) ist nie Modellbeleg. ModelEvidence steht je Richtung und Versuch in `live_sweep_record`; der Adapter-Deskriptor (`AdapterDescriptor`, `engine_version = None` für LIVE) wird nie mit „zuletzt gesehenem Modell“ überschrieben.

### 07.6 Merge-Guard (FB-20)

`run_sweeps` reicht heute `ires.merged` ungeprüft an `merge()` weiter, das es dann wörtlich übernimmt [CODE sweep.py:run_sweeps, merge.py]. Neu: liefert eine Richtung `merged` ohne `merge_capability`, wird ihre Ausgabe abgelehnt (Disposition `REJECTED_CAPABILITY`), der SweepRun ist FAILED mit TerminationRecord ERROR (über den neuen `_run`-Zweig, 03.2), ohne Ergebnis; die Rohantwort bleibt. Bis zur Fehlercode-Erweiterung (P0) gilt SCHEMA_VIOLATION mit Feld F05. Die andere Richtung bleibt gültig; kein Merge aus abgelehnter Ausgabe.

### 07.7 Adapter-Signaturen

```python
def engine_input_projection(bundle: ObservationBundle, target: TargetDefinition | None,
                            direction: SweepDirection, profile: EngineProfile) -> Mapping[str, Any]
class PromptCompiler:
    def compile(self, eip: Mapping[str, Any], direction: SweepDirection, profile: EngineProfile,
                view: CompilerBindingView) -> ModelRequest
class OutputTransducer:
    def to_document(self, raw: RawResponse, direction: SweepDirection) -> DirectionResultDocument | TransduceError
class EvidenceValidator:
    def validate(self, doc: DirectionResultDocument, eip: Mapping[str, Any], c: CallCorrelation, raw_ref: ContentRef) -> tuple[str, tuple[tuple[str, str], ...]]
class LivePort(Protocol):                       # syntx_adapter/live_port.py; Implementierung im Orchestrator (Kompositionswurzel)
    def record_request(self, req: ProviderRequestRecord) -> None                 # schreibt provider_request mit F05-Writer
    def invoke(self, req: ProviderRequestRecord) -> InvocationEvidenceView       # F08: 08.3/08.4, liefert nur T20
    def raw(self, ref: ContentRef) -> bytes                                      # Rohantwort über T20
    def record_sweep(self, rec: LiveSweepRecord) -> None                         # schreibt live_sweep_record mit F05-Writer
class LiveAdapter:                              # implementiert den S₀-EngineAdapter unverändert, kind = LIVE
    def __init__(self, view: CompilerBindingView, profile: EngineProfile, correlation_base: CallCorrelation,
                 port: LivePort) -> None
    descriptor: AdapterDescriptor               # kind LIVE, engine_version None, capabilities.merge = profile.merge_capability
    def available(self) -> bool                 # R0–R2 (über port)
    def registry(self) -> OperatorRegistry | None   # None ⇒ LABEL_UNAVAILABLE
    def forward(self, bundle: ObservationBundle, attempt: int) -> AdapterResult
    def inverse(self, bundle: ObservationBundle, target: TargetDefinition, attempt: int) -> AdapterResult
    # _run: EIP → compile → port.record_request → port.invoke → InvocationEvidenceView
    #   → RECEIVED: to_document → validate → AdapterResult(output, steps, termination, …)
    #   → ungültig: AdapterResult(error=…, termination=ERROR) ⇒ FAILED ; kein Versand: AdapterResult(error=…) ⇒ BLOCKED
    #   → immer port.record_sweep(LiveSweepRecord)
def make_adapter(kind: AdapterKind, config_ref: str, **kw: Any) -> EngineAdapter    # + LIVE: kw["live_port"], config_ref = "bind:<hex>"
```
Keine Wanduhr im F05-Pfad. Forward und Inverse sind getrennte Aufrufe ohne gemeinsamen Kontext. `syntx_adapter` importiert weder `store` noch `experiments` noch `execution`; nur `contracts.f05_live` kommt als erlaubter Import hinzu.

---

## 08 · Ausführung (F08)

### 08.1 Ablauf eines LIVE-Experiments

```
Entwurf (ExperimentConfig, DRAFT) ─► RunApproval (Owner, Limits) ─► Start (Job)
   je Tick und Richtung: compile → R0–R4 → Datenfreigabe-Prüfung → Limit-Reservierung → Versand → Antwort
```

### 08.2 Laufgenehmigung

```python
class ExecutionLimits(Frozen):
    max_calls: int; max_output_tokens_total: int
    max_input_tokens_total: int | None
    timeout_s: int = 120; max_response_bytes: int = 2_097_152; max_inflight: int = 4
class RunApproval(Frozen):                      # Typ run_approval, Schreiber F08
    id: StableId; subject: ContentRef           # ExperimentConfig oder SeriesDefinition@r (existiert)
    plan_hash: ContentHash                      # Experiment: config_hash; Reihe: cell_plan_hash (10.4)
    bindings: tuple[ContentHash, ...]; credential_versions: tuple[tuple[StableId, int], ...]
    limits: ExecutionLimits; customer_data: bool
    decided_by: Literal["OWNER"]; decision: Literal["APPROVED","REJECTED"]; rationale: Text
    decided_at: ExecTime; status: Literal["ACTIVE","EXHAUSTED","REVOKED"]
```
Eine Genehmigung deckt genau den Plan-Hash; jede Planänderung (neue Reihenrevision, andere Bindung, andere Credential-Version) braucht eine neue Genehmigung. Limits sind Aufrufe und Tokens; Geld ist nicht im Umfang.

### 08.3 Prüfungen unmittelbar vor jedem Versand

```
(1) request_hash unverändert seit compile
(2) RunApproval ACTIVE für exakt (Subjekt, Plan-Hash, Bindung, Credential-Version)
(3) Datenfreigabe: dataset.origin = SYNTHETIC  ∨  provider.customer_data_allowed = True ∧ approval.customer_data = True
(4) Restlimit: calls_used + calls_reserved + 1 ≤ max_calls ∧ out_used + out_reserved + max_output_tokens(call) ≤ max_output_tokens_total
(5) Credential ACTIVE ∧ Endpoint ∈ Egress-Allowlist
(6) Reservierung + Ereignis DISPATCH_INTENT in einer Store-Transaktion committed
→ erst dann Port.send
```
(2)–(6) laufen vor **jeder** Sendung, auch bei Wiederholungen. Ein Widerruf (Genehmigung, Credential, Definition) wirkt auf alle noch nicht gesendeten Aufrufe; bereits gesendete werden regulär abgeschlossen, nie umgedeutet.

### 08.4 Aufrufprotokoll

```python
class DispatchState(str, Enum):
    PREPARED="PREPARED"; NOT_SENT_GUARD="NOT_SENT_GUARD"; DISPATCH_INTENT="DISPATCH_INTENT"
    NOT_SENT_CONFIRMED="NOT_SENT_CONFIRMED"; SENT_CONFIRMED="SENT_CONFIRMED"; SENT_UNKNOWN="SENT_UNKNOWN"
    RESPONSE_CAPTURED="RESPONSE_CAPTURED"; TERMINAL_ERROR="TERMINAL_ERROR"
class CallKey(Frozen):
    experiment_id: StableId; cell_id: StableId | None; tick: Tick; direction: SweepDirection
    attempt: int; transport_try: int; call_event_id: StableId
class CallRecord(Frozen):                       # Typ call_record; ein Ereignis je Zustandswechsel
    call_key: CallKey; event_id: StableId; event_seq: int; previous_seq: int | None
    request_ref: ContentRef; request_hash: ContentHash; binding_hash: ContentHash
    credential: StableId; credential_version: int; approval: ContentRef
    state: DispatchState; outcome: Literal["RECEIVED","TRANSPORT_ERROR","TIMEOUT","RATE_LIMITED","AUTH_FAILED",
                                           "QUOTA_EXHAUSTED","PROVIDER_ERROR","REFUSED","CANCELLED","UNKNOWN"] | None
    reason: ErrorCode | None; raw_ref: ContentRef | None; model_evidence: ModelEvidence | None
    finish: str | None; usage_input_tokens: int | Literal["UNKNOWN"] | None
    usage_output_tokens: int | Literal["UNKNOWN"] | None
    observed_at: ExecTime
class RawResponse(Frozen):                      # Typ raw_response, Schreiber F08; F05 liest über T20
    call_key: CallKey; status_code: int; headers: tuple[tuple[str, str], ...]   # nur Allowlist-Header, nie Auth
    body_b64: str; size_bytes: int; truncated: bool
# Plugin-intern (nicht persistiert): WireRequest{url, headers, body}, WireResponse{status, headers, body},
# ProviderResponse{text, finish, reported_model_id, usage_in, usage_out}, ProviderError{kind, retryable_unprocessed: bool}
def append_call_event(txn: Txn, key: CallKey, expected_seq: int | None, event_id: StableId, payload: CallRecord) -> CallRecord
#   gleiche event_id + gleiche Payload ⇒ idempotent; gleiche event_id + andere Payload ⇒ CONFLICT;
#   expected_seq ≠ letzte seq ⇒ CONFLICT; Übergang nur nach 13.5
```
Die S₀-Revisionslogik gibt bei gleicher Payload die vorhandene Revision zurück und ist kein Ereignisnachweis [CODE cas.py:put]; deshalb trägt jedes Ereignis `event_id` und `event_seq`. Verbrauch: bestätigte Tokens aus der Antwort; bei unbekannter Nutzung bleibt die Reservierung als verbraucht stehen (konservativ, als UNKNOWN markiert).

### 08.5 Wiederholungen, Abbildung auf SweepRun

- Transport-Wiederholung nur nach `NOT_SENT_CONFIRMED` oder vom Provider als „nicht verarbeitet“ gemeldeten Fehlern (429 vor Verarbeitung, 503 mit Retry-After); höchstens `transport_max_sends`; gleicher `request_hash`, neue `transport_try`, eigene Reservierung.
- `SENT_UNKNOWN` wird **nie** automatisch wiederholt; der Slot ist BLOCKED (DISPATCH_UNCERTAIN) bis zum Abgleich durch den Owner.
- Keine Regeneration (neuer Versuch wegen ungefälliger Antwort).

| Ende | SweepRun | TerminationReason | Ergebnis | ErrorCode |
|---|---|---|---|---|
| gültig, STOP | COMPLETED | aus Dokument | ja | — |
| gültig, LENGTH | PARTIAL | TRUNCATED | ja | — |
| Limit im Lauf erreicht | PARTIAL | BUDGET_EXHAUSTED | falls gültig | LIMIT_REACHED |
| abgebrochen | PARTIAL | CANCELLED | falls gültig | — |
| Ausgabe ungültig / Evidenz ungültig / Merge ohne Fähigkeit | FAILED, ohne Ergebnis | ERROR | nein, Rohantwort ja | OUTPUT_INVALID / EVIDENCE_INVALID / CAPABILITY_VIOLATION |
| Verweigerung | FAILED, ohne Ergebnis | ERROR | nein | MODEL_REFUSED |
| vor Versand verweigert | BLOCKED | — | nein | NOT_APPROVED / CUSTOMER_DATA_NOT_ALLOWED / LIMIT_REACHED / CONTEXT_EXCEEDS_ENGINE / CONTEXT_UNVERIFIED |
| Transport nach erlaubten Sendungen | BLOCKED | — | nein | PROVIDER_TIMEOUT / PROVIDER_ERROR / RATE_LIMITED |
| Versand ungewiss | BLOCKED | — | nein | DISPATCH_UNCERTAIN |
| Authentisierung | BLOCKED | — | nein | CREDENTIAL_INVALID |

Kein Fehler erzeugt UNDETERMINED-Werte (MI-04).

### 08.6 Kontextprüfung und Laufschätzung

Harte Prüfung nur mit `context_bound = DECLARED_BY_PROVIDER` (inkl. Framing laut Provider) oder `LOCAL_TOKENIZER` (`plugin.count_tokens_locally`); sonst R4 = UNKNOWN (CONTEXT_UNVERIFIED) und kein Versand. ⌈Bytes/2⌉ ist keine Schranke. Kein Zählaufruf beim Provider.

```python
class RunEstimate(Frozen):                      # Vorschau, nicht persistiert
    planned_calls: int                          # Σ Zellen × Ticks × Richtungen + Stabilitätswiederholungen
    max_calls_with_retries: int                 # × transport_max_sends
    input_tokens_upper: int | None; output_tokens_upper: int | None
    kind: Literal["BOUNDED","PARTIAL_BOUND","UNKNOWN"]   # BOUNDED ⇔ jeder Request kompiliert und begrenzt
```
Die Schätzung dient zur Wahl der Limits in der Genehmigung; sie ist keine Erlaubnis.

### 08.7 Jobs und Neustart

```python
class JobState(str, Enum):
    QUEUED="QUEUED"; PREFLIGHT="PREFLIGHT"; RUNNING="RUNNING"; COMPLETED="COMPLETED"; PARTIAL="PARTIAL"
    FAILED="FAILED"; BLOCKED="BLOCKED"; CANCELLED="CANCELLED"; INTERRUPTED="INTERRUPTED"
class JobTaskSpec(Frozen): kind: Literal["RUN","RESWEEP","SERIES_CELL","VALIDATE","INTAKE_MAP","SNAPSHOT"]; subject: ContentRef; arguments_ref: ContentRef
class JobEvent(Frozen): job_id: StableId; task: JobTaskSpec; seq: int; state: JobState; error: ErrorRecord | None; counts: Mapping[str, int] | None; at: ExecTime
class JobQueue:                                 # ein Prozess, Worker-Pool
    def __init__(self, store: ArtifactStore, workers: int = 2, max_inflight: int = 4) -> None
    def submit(self, task: JobTaskSpec) -> StableId
    def cancel(self, job_id: StableId) -> bool
    def recover_on_start(self) -> list[StableId]   # offene Jobs ⇒ INTERRUPTED; DISPATCH_INTENT ohne Abschluss ⇒ SENT_UNKNOWN
class ExecutionService:
    def invoke(self, request: ContentRef, binding: ExecutionBinding, key: CallKey,
               approval: ContentRef, dataset_use: "DatasetUseView") -> InvocationEvidenceView
```
Resume nach INTERRUPTED nur auf Owner-Befehl; SENT_UNKNOWN-Slots bleiben bis zum Abgleich blockiert. Ratenbegrenzung: Token-Bucket je (Endpoint, Credential) aus `rate_limit_rpm/tpm`.

---

## 09 · Dynamic Data Configuration (F10)

### 09.1 Kette

```text
Quelle (Upload) ─► SourceSnapshot ─► Parser-Plugin ─► ParsedSource (JSON-Baum)
   ─► MappingSpec@r ─► Mapping-Engine ─► kanonisches JSON (CanonicalDataset)
   ─► je Definitionsart: Kandidat ─► Validierung (S₀-Validatoren + Datenregeln) ─► DefinitionRevision (DRAFT/VALID)
   ─► freeze (Owner) ─► FROZEN ─► DefinitionSet ─► DatasetSnapshot (eingefroren, Hash)
Definitionen können auch direkt (ohne Quelle) angelegt oder aus Fixture/Snapshot/Vorgänger abgeleitet werden.
```

### 09.2 Quellen und Parser

```python
class SourceSnapshot(Frozen):                   # Typ source_snapshot, Schreiber F10
    format: str; size_bytes: int; body_b64: str; label: Text; uploaded_at: ExecTime
class ParserPlugin(Protocol):
    format_id: str                              # mitgeliefert: "json"
    def parse(self, body: bytes, limits: "ParseLimits") -> "ParsedSource": ...   # JSON-Baum; doppelte Schlüssel/NFC abgewiesen
class ParseLimits(Frozen): max_bytes: int = 10_485_760; max_depth: int = 64; max_nodes: int = 1_000_000
```
Weitere Formate (CSV, XLSX, XML) sind neue Parser-Plugins, die ebenfalls einen JSON-Baum liefern; Mapping und Kanonik bleiben unverändert.

### 09.3 Mapping-Architektur

```python
class FieldRule(Frozen):
    target_path: str                            # Pfad im kanonischen JSON, z. B. "topology.nodes[*].attributes[*].name"
    source_path: str | None                     # JSONPath-Teilmenge: $.a.b, $.a[*].b, $.a[?(@.k=='v')].b
    transform: str                              # Transform-Plugin-ID
    args: Mapping[str, Any]                     # gegen transform.args_schema()
    null_policy: Literal["REJECT","EXPLICIT_UNKNOWN","NOT_APPLICABLE_IF_DECLARED"]
class CollectionRule(Frozen):
    target_collection: str                      # z. B. "topology.nodes"
    source_iterator: str                        # z. B. "$.assets[*]"
    key_rule: FieldRule                         # erzeugt die StableId des Elements
    fields: tuple[FieldRule, ...]
class MappingSpec(Frozen):                      # Typ mapping_spec, Schreiber F10
    id: VersionedId; label: Text; source_format: str
    targets: tuple[Literal["TOPOLOGY","GOVERNANCE","SCENARIO","OBSERVATION_CONFIG","TARGET","WEIGHT_SET"], ...]
    collections: tuple[CollectionRule, ...]; scalars: tuple[FieldRule, ...]
    unmapped_policy: Literal["REPORT","REJECT"]
class TransformPlugin(Protocol):
    transform_id: str; version: SemVer
    def args_schema(self) -> dict: ...
    def apply(self, value: Any, args: Mapping[str, Any], ctx: "MappingContext") -> Any: ...   # rein, deterministisch
```
**Mitgelieferte Transformationen:** `identity`, `rename`, `enum_map` (Wertetabelle, nicht gelistete Werte ⇒ Fehler), `id_compose` (StableId aus Feldern, Escape nach 04.1), `pseudonymize` (stabile Pseudonyme, Tabelle im Tresor), `constant`, `tick_map` (Zeitstempel → Tick nach deklarierter Rasterung), `unit_scale` (exakter rationaler Faktor). Neue Transformationen sind Plugins.

```python
class MappingResult(Frozen):
    canonical: "CanonicalDataset"; dispositions: tuple[tuple[str, Literal["MAPPED","EXCLUDED","UNMAPPED","AMBIGUOUS","LOSSY_DECLARED"]], ...]
    errors: tuple[ErrorRecord, ...]
def apply_mapping(parsed: "ParsedSource", spec: MappingSpec, registry: PluginRegistry) -> MappingResult
def preview_mapping(parsed: "ParsedSource", spec: MappingSpec, sample: int = 50) -> MappingResult   # nicht persistiert
```

### 09.4 Kanonisches JSON

```python
class CanonicalDataset(Frozen):                 # DTO; Inhalte sind S₀-Vertragstypen
    topology: TopologyDefinition | None
    governance: GovernanceDefinition | None
    scenario: ScenarioDefinition | None
    observation_config: ObservationConfig | None
    target: TargetDefinition | None
    weight_set: WeightSet | None
    annotations: ConsistencyAnnotationSet | None   # optional; ohne sie bleiben M07/M08 INPUT_MISSING
```
Das kanonische JSON ist genau die Serialisierung der S₀-Definitionsverträge `TopologyDefinition` (f01), `GovernanceDefinition` (f02), `ScenarioDefinition`, `ConsistencyAnnotationSet` (f03), `ObservationConfig` (f04_record), `TargetDefinition` (f04_public), `WeightSet` (f06) [CODE]; es gibt kein zweites Datenmodell. Querverweise sind in S₀ **Inhaltsreferenzen** (`ArtifactRef`): `GovernanceDefinition.topology_ref`, `ScenarioDefinition.topology_ref/governance_ref`, `ConsistencyAnnotationSet.scenario_ref` [CODE]. Im Mapping stehen dafür Platzhalter `{"$def": "<KIND>"}`; die Mapping-Engine erzeugt die Definitionen in Abhängigkeitsreihenfolge und setzt jeweils die `ArtifactRef` (`make_ref`) der zuvor erzeugten Definition ein. `ObservationConfig`, `TargetDefinition` und `WeightSet` tragen keine Referenz; ihre Bindung entsteht nur über Validierung.

### 09.5 Datenregeln (zusätzlich zu den S₀-Validatoren)

| Regel | Prüfung | Ergebnis bei Verstoß |
|---|---|---|
| DR-01 | keine Koordinatenmuster in Labels/Werten | REVIEW (Owner bestätigt) |
| DR-02 | keine Adressmuster | REVIEW |
| DR-03 | IDs sind StableIds | INVALID |
| DR-04 | Relationstypen ⊆ S₀-Menge | INVALID |
| DR-05 | keine UNMAPPED/AMBIGUOUS bei Pflichtfeldern | INVALID |
| DR-06 | Gewichte: explizite Gewichte > 0, gekürzt, eindeutig je Attribut, keine Gewichte auf nicht anwendbaren Attributen; gewichtete Referenzmessung verlangt `W(A_app) > 0` (sparse erlaubt) | INVALID |
| DR-07 | Eingangskanonik (doppelte Schlüssel, NFC) | INVALID |

```python
class RuleResult(Frozen): rule_id: str; result: Literal["PASS","FAIL","REVIEW","NOT_APPLICABLE"]; evidence: Text; path: str
class ValidationReport(Frozen):                 # Typ validation_report
    subject: ContentRef; validator_versions: tuple[tuple[str, str], ...]
    s0_results: tuple[RuleResult, ...]; data_results: tuple[RuleResult, ...]
    compatibility: tuple["CompatibilityResult", ...]; weight_validation: "WeightValidation | None"
    status: Literal["VALID","INVALID","REVIEW"]
```
`WeightValidation` (F06-Port, rein): Struktur VALID/INVALID, Masse POSITIVE/ZERO/NOT_APPLICABLE, Zählungen, Gesamtmasse. Funktion `validate_weights(topology, weight_set, policy) -> WeightValidation` in `metrics/weights.py`; F06 bleibt Schreiber von `weight_set`.

### 09.6 Definitionen

```python
class DefinitionKind(str, Enum):
    TOPOLOGY="TOPOLOGY"; GOVERNANCE="GOVERNANCE"; SCENARIO="SCENARIO"; ANNOTATIONS="ANNOTATIONS"
    OBSERVATION_CONFIG="OBSERVATION_CONFIG"; TARGET="TARGET"; WEIGHT_SET="WEIGHT_SET"
NATIVE = {   # (Artefakttyp, Schreiber) [CODE registry.py, orchestrator.py:create_from]
    TOPOLOGY: ("topology_definition", F01), GOVERNANCE: ("governance_definition", F02),
    SCENARIO: ("scenario_definition", F03), ANNOTATIONS: ("consistency_annotation_set", F03),
    OBSERVATION_CONFIG: ("observation_config", F04), TARGET: ("target_definition", F04),
    WEIGHT_SET: ("weight_set", F06) }
DEPENDS_ON = {   # Art der Bindung: REF = Inhaltsreferenz im Payload, VAL = nur über Validator
    TOPOLOGY: (), GOVERNANCE: ((TOPOLOGY, "REF"),), SCENARIO: ((TOPOLOGY, "REF"), (GOVERNANCE, "REF")),
    ANNOTATIONS: ((SCENARIO, "REF"),), OBSERVATION_CONFIG: ((TOPOLOGY, "VAL"), (GOVERNANCE, "VAL")),
    TARGET: ((TOPOLOGY, "VAL"), (GOVERNANCE, "VAL"), (OBSERVATION_CONFIG, "VAL")), WEIGHT_SET: ((TOPOLOGY, "VAL"),) }
VALIDATORS = {   # reine S₀-Funktionen [CODE]
    TOPOLOGY: "topology.validate.seal(t)",
    GOVERNANCE: "governance.validate.validate_governance(g, topology_definition)",
    SCENARIO: "emulator.runner.validate_scenario(s, seal(t), g)",
    OBSERVATION_CONFIG: "observation.theta.validate_config(c, seal(t), g)",
    TARGET: "observation.theta.validate_target(x, observable_topology(c, seal(t)), observable_rules(c, g))",
    WEIGHT_SET: "metrics.weights.validate_weights(seal(t), w)  (neu, F06)",
    ANNOTATIONS: "Strukturprüfung: subject_refs ⊆ Attribut-/Knotenmenge, rule_ref ∈ Governance (neu, F10)" }
class CompatibilityResult(Frozen):
    base: ContentRef; result: Literal["COMPATIBLE","INCOMPATIBLE","UNVERIFIED"]; violations: tuple[str, ...]
class DefinitionRevision(Frozen):               # Typ definition_revision, Schreiber F10
    kind: DefinitionKind; id: VersionedId; parent_revision: int | None
    native_ref: ContentRef                      # vom nativen Feldschreiber geschrieben
    origin: Literal["SYNTHETIC","CUSTOMER"]     # CUSTOMER, sobald eine Kundenquelle beteiligt ist; vererbt sich
    derivation: Literal["AUTHORED","FROM_FIXTURE","FROM_SNAPSHOT","FROM_MAPPING"]
    derived_from: ContentRef | None
    bases: tuple[CompatibilityResult, ...]
    validation: ContentRef | None               # ValidationReport
    status: Literal["DRAFT","VALID","INVALID","REVIEW","FROZEN","STALE_BASE","RETIRED"]
    frozen_at: ConfigTime | None; frozen_note: Text | None
```
**Kompatibilität:** REF-Bindung ⇒ COMPATIBLE ⇔ die Referenz im Payload ist gleich der `ArtifactRef` der Basisrevision; eine neue Topologie-Revision verlangt deshalb neue Governance- und Szenario-Revisionen. VAL-Bindung ⇒ Validator gegen die Basisrevisionen. **Regeln:** Inhalt ändern ⇒ neue Revision. Nur FROZEN-Revisionen sind in Experimenten verwendbar. Einfrieren verlangt `status ∈ {VALID, REVIEW}` (bei REVIEW mit Owner-Notiz) und kompatible Basen. Ersetzt eine neue Basisrevision die alte, bleiben abhängige Revisionen für ihre alte Basis gültig; gegen die neue Basis gelten sie als UNVERIFIED bis zur Revalidierung. Ist eine Basis RETIRED, gelten Abhängige für neue Verwendungen als STALE_BASE; laufende Experimente sind davon unberührt, neue Sendungen prüfen den Status vor jedem Versand (08.3). F10 schreibt nie die nativen Typen; Transaktionskoordinator committet natives Artefakt und `definition_revision` gemeinsam.

```python
class DefinitionService:
    def create(self, txn: Txn, kind: DefinitionKind, payload: Mapping[str, Any] | None,
               derive_from: ContentRef | None) -> DefinitionRevision
    def revise(self, txn: Txn, kind: DefinitionKind, id: StableId, payload: Mapping[str, Any]) -> DefinitionRevision
    def validate(self, revision: ContentRef, bases: Mapping[DefinitionKind, ContentRef]) -> DefinitionRevision   # Job VALIDATE
    def freeze(self, revision: ContentRef, note: Text | None) -> DefinitionRevision
    def retire(self, revision: ContentRef) -> DefinitionRevision
    def dependents(self, revision: ContentRef) -> tuple[DefinitionRevision, ...]
    def resolve_set(self, refs: Mapping[DefinitionKind, ContentRef]) -> "DefinitionSet"
```

### 09.7 Definitionssatz und Snapshot

```python
class DefinitionSet(Frozen):                    # DTO
    topology: ContentRef; governance: ContentRef
    scenario: ContentRef; observation_config: ContentRef; target: ContentRef; weight_set: ContentRef
    annotations: ContentRef | None
    closure: Literal["CLOSED","OPEN_DEPENDENCY","STALE"]
    origin: Literal["SYNTHETIC","CUSTOMER"]     # CUSTOMER, wenn ein Element CUSTOMER ist
    set_hash: ContentHash                       # H₁('definition_set', scientific(refs) geordnet)
class DatasetSnapshot(Frozen):                  # Typ dataset_snapshot, Schreiber F10
    snapshot_hash: ContentHash; definitions: DefinitionSet
    sources: tuple[ContentRef, ...]; mappings: tuple[ContentRef, ...]
    fixture_basis: tuple[ContentRef, ...] | None; baseline_pin: str | None   # D0
    created_at: ConfigTime
class DatasetUseView(Frozen):                   # T36, an F08
    snapshot_hash: ContentHash; origin: Literal["SYNTHETIC","CUSTOMER"]; definition_status_ok: bool
```
Ein Snapshot ist nur bei `closure = CLOSED` und ausschließlich FROZEN-Elementen erzeugbar. S₀-Fixtures werden über `experiments/catalog.py` als `FROM_FIXTURE`-Revisionen mit `origin = SYNTHETIC` angeboten (D0). `origin` (SYNTHETIC/CUSTOMER) ist ein eigener Typ `DatasetOrigin` und nicht das S₀-`DataOrigin` der Provenienz (SYNTHETIC/FIXTURE/ENGINE/IMPORTED/ILLUSTRATIVE) [CODE common.py]; LIVE-Ergebnisse tragen in der Provenienz `ENGINE` wie heute [CODE orchestrator.py:_origin].

### 09.8 Θ-Vorschau

`theta_preview(definitions: DefinitionSet, ticks: range, limits) -> ThetaPreview`: reine Komposition aus F03-Emulation und F04-Beobachtung, nichts gespeichert, kein Bundle im Store, nie an F05/F08. Liefert je Tick bekannte/unbekannte/N/A-Beobachtungen, sichtbare Knoten, Kontextnutzung, `CONTEXT_INCOMPLETE`, M06-Projektion und `target_validity` (Ziel in diesem Beobachtungsraum auswertbar).

### 09.9 Intake-Ablauf

```python
class IntakeEvent(Frozen):                      # Typ intake_event
    intake_id: StableId; seq: int
    status: Literal["CREATED","UPLOADED","PARSED","MAPPED","VALIDATED","DEFINITIONS_CREATED","CANCELLED","FAILED"]
    source: ContentRef | None; mapping: ContentRef | None; result_definitions: tuple[ContentRef, ...]
    errors: tuple[ErrorRecord, ...]; at: ExecTime
```
Ein Intake erzeugt Definitionsrevisionen (`derivation = FROM_MAPPING`, `origin = CUSTOMER`, sofern die Quelle nicht als synthetisch markiert ist). Mapping-Änderung ⇒ neue Mapping-Revision ⇒ neuer Intake-Lauf ⇒ neue Revisionen.

---

## 10 · Dynamic Experiment Configuration (F09)

### 10.1 Experimentkonfiguration

```python
class ExperimentConfig(Frozen):                 # Typ experiment_config, Schreiber F09
    label: Text; snapshot: ContentRef           # DatasetSnapshot
    adapter: Literal["FIXTURE","IMPORT","LIVE"]
    forward_binding: ContentHash | None; inverse_binding: ContentHash | None   # LIVE: beide gesetzt und gleich (10.3)
    reference_mode: Literal["EMULATED"]
    sweep_ticks: tuple[Tick, ...] | Literal["ALL"]
    stability_tick: Tick | Literal["DISABLED"]
    metric_config: MetricConfig                 # S₀-Vertrag; hypothesis_policy = HP-B (Vermutungen eingeschlossen, Ausschluss als Sensitivität)
    config_hash: ContentHash                    # H₁('experiment_config', alles außer label)
```
**Übergang in S₀:** `ExperimentDefinition` (F03) existiert bereits und trägt Adapterwahl, Tickplan, Stabilität und Messkonfiguration [CODE f03.py]. F09 dupliziert das nicht: beim Start erzeugt `study/config.py` aus ExperimentConfig + Snapshot die S₀-Payloads (`seal` für `immutable_topology`) und eine `ExperimentDefinition` mit `adapter.kind = LIVE`, `adapter.config_ref = "bind:<hex>"` (StableId-konform), `sweep_schedule` = EXPLICIT/EVERY_TICK, `stability`, `metric_config`, und übergibt beides an `Orchestrator.create_from(defs, edef)` – den vorhandenen Einstiegspunkt, der beliebige Definitionen annimmt [CODE orchestrator.py:create_from]. Die S₀-Route `POST /experiments` bleibt auf Katalog-Fixtures beschränkt [CODE orchestrator.py:build_definition]. Alle S₁-Konfigurationen starten über `/s1/experiments/start`; FIXTURE liefert nur für fixture-abgeleitete Snapshots Daten (sonst ehrlich ENGINE_UNAVAILABLE ⇒ BLOCKED [CODE fixture.py]); IMPORT-Ergebnisse kommen danach über die S₀-Importroute. LIVE folgt Entwurf → Genehmigung → Start (13.2).

### 10.2 Versuchsreihe

```python
class Axis(str, Enum): MODEL="MODEL"; PROFILE="PROFILE"; THETA="THETA"; REPLICATE="REPLICATE"
class AxisClaim(Frozen):                        # versionierte Code-Konstante, über API lesbar
    axis: Axis; version: int
    varied_path: str                            # MODEL: binding.model; PROFILE: binding.profile; THETA: definitions.observation_config; REPLICATE: replicate_index
    fixed_paths: tuple[str, ...]                # alle übrigen Konfigurationspfade
    identity_claim: Literal["EACH_SIDE_PLANNED_IDENTITY","SAME_ACTUAL_IDENTITY","DESCRIPTIVE"]
class SeriesDefinition(Frozen):                 # Typ series_definition, Schreiber F09
    id: VersionedId; label: Text; base: ContentRef            # ExperimentConfig als Basis
    axes: tuple[tuple[Axis, tuple[ContentRef | int, ...]], ...]   # Werte: Bindungen, Profile, Θ-Revisionen, Replikatzahl
    replicates: int = 1; schedule: Literal["SEQUENTIAL","PARALLEL"]
```
**Gruppen:** Für jede Achse und jede feste Kombination der übrigen Koordinaten entsteht eine Gruppe; jede Zelle liegt in einer Gruppe je Achse. Höchstens **8 Zellen je Gruppe** (alle Paare werden bewertet, ≤ 28). MODEL-Werte sind vollständige Bindungen mit gleichem Profil und gleicher Parametersemantik; PROFILE-Werte variieren nur das Profil; THETA-Werte nur die Θ-Revision; das Ziel muss in allen Θ-Stufen auswertbar sein (Vorschau), sonst ist die Reihe ungültig.

### 10.3 Bindungsrichtung

Vertrag führt `forward_binding` und `inverse_binding`; in v1.0 müssen beide gleich sein (Validierung). Damit bleibt eine spätere Erweiterung schemafrei.

### 10.4 Zellplan und Genehmigung

```
cell_plan_hash = H₁('cell_plan', geordnete Zellen: (cell_key, Koordinaten, config_hash je Zelle))
Start (eine Transaktion): alle Zellen PLANNED + Slot-Plan je Zelle + Experiment-IDs + Jobs
LIVE-Zellen: Start nur mit RunApproval für (SeriesDefinition@r, cell_plan_hash); Limits gelten für die ganze Reihe gemeinsam
Planänderung ⇒ neue Reihenrevision ⇒ neue Genehmigung
```

### 10.5 Bedingungsnachweis und Vergleich

```python
class ConditionManifest(Frozen):                # nur F09/F06; enthält keine Bindung
    config_hash_without_binding: ContentHash
    actual_state_hash_by_tick: tuple[tuple[Tick, ContentHash], ...]
    bundle_hash_by_tick: tuple[tuple[Tick, ContentHash | Literal["INPUT_MISSING","CONTEXT_INCOMPLETE"]], ...]
    target_hash: ContentHash; metric_config_hash: ContentHash; weight_set_hash: ContentHash
    planned_stability_tick: Tick | Literal["DISABLED"]
    status: Literal["COMPLETE","INCOMPLETE","INVALID"]; violations: tuple[str, ...]
    fingerprint: ContentHash
class RealizationAttestation(Frozen):
    fingerprint: ContentHash
    sweeps: tuple[tuple[SweepDirection, Tick, int, ContentHash | None, ModelEvidence | None, str], ...]   # (Richtung, Tick, Versuch, request_hash, Modellbeleg, Ausgang)
    actual_stability_tick: Tick | Literal["NOT_REALIZED","DISABLED"]
class MetricPoint(Frozen):
    metric_key: "MetricKey"; state: Literal["EVALUATED","ZERO_DENOMINATOR","INPUT_MISSING","ABSENT"]
    numerator: Rational | None; denominator: Rational | None; value: Rational | None
    eligibility: "EligibilityStatus"
class ComparisonEvidence(Frozen):               # eingebettet in series_comparison_report
    group_id: StableId; left: StableId; right: StableId; axis_claim: tuple[Axis, int]
    controlled: Literal["MATCH","MISMATCH","UNVERIFIED"]
    identity: Literal["SUFFICIENT","REPORTED_ONLY","MISMATCH","UNKNOWN"]
    left_point: MetricPoint; right_point: MetricPoint
    state_comparison: Literal["COMPARABLE","DESCRIPTIVE_ONLY","NOT_COMPARABLE","UNVERIFIED"]
    numeric_comparison: Literal["EVALUABLE","NOT_EVALUABLE","DESCRIPTIVE_ONLY","NOT_COMPARABLE","UNVERIFIED"]
    difference: SignedRational | None; reasons: tuple[str, ...]
```

**Regeln:**

```
controlled(x,y) = UNVERIFIED, wenn ein Manifest nicht COMPLETE ist (gleiche Hashes unvollständiger Manifeste sind kein Beleg)
                = MATCH ⇔ Projektion(x, fixed_paths) = Projektion(y, fixed_paths) ∧ Realisierung ohne unerklärte Abweichung
                = MISMATCH sonst
identity        aus identity_claim und ModelEvidence: PINNED_ATTESTED je Seite ⇒ SUFFICIENT; CLAIM_REPORTED ⇒ REPORTED_ONLY
state_comparison:
  NOT_COMPARABLE  ⇔ controlled = MISMATCH ∨ MetricKey verschieden
  UNVERIFIED      ⇔ controlled = UNVERIFIED
  DESCRIPTIVE_ONLY⇔ identity_claim verlangt Identität ∧ identity ≠ SUFFICIENT,  oder ein Punkt INPUT_MISSING/ABSENT
  COMPARABLE      sonst
numeric_comparison = EVALUABLE ⇔ state_comparison = COMPARABLE ∧ beide EVALUATED (Nenner > 0) ∧ beide ELIGIBLE
difference = right.value − left.value (SignedRational) nur bei EVALUABLE
```
ZERO_DENOMINATOR und INPUT_MISSING sind verschieden und nie 0. Gleichheit der tatsächlich bestimmten Mengen (D_det) ist **keine** Vorbedingung – sie ist Ergebnis. Kein Rang, kein Gesamtindex. COMPARABLE ist nicht transitiv.

### 10.6 Metrikschlüssel und Serienstatistik

```python
class MetricKey(Frozen):
    metric_id: str; relation: str; subset: str; series_key: str   # S₀ aggregation.series_key inkl. Referenzraum (M04 je Funktion)
    aggregation: str; planned_ticks: str; hypothesis_policy: str; weight_set_hash: str | None; selection_rule: str
class StatisticValue(Frozen): value: Rational | SignedRational | None; status: Literal["DEFINED","NO_EVALUABLE_REPLICATES","INSUFFICIENT_REPLICATES"]
class ReplicateStatistics(Frozen):
    metric_key: MetricKey; n: int; mean: StatisticValue; sample_variance: StatisticValue
    minimum: StatisticValue; maximum: StatisticValue; sd_display: str | None
class SeriesComparisonReport(Frozen):           # Typ series_comparison_report
    series: ContentRef; revision: int
    groups: tuple[tuple[StableId, Axis, tuple[StableId, ...], tuple[ComparisonEvidence, ...]], ...]
    replicate_statistics: tuple[tuple[StableId, tuple[ReplicateStatistics, ...]], ...]
    cell_counts: Mapping[str, int]              # Σ = geplante Zellen
```
`mean = Σx/n` (n ≥ 1), `var = Σ(x − mean)²/(n − 1)` (n ≥ 2), exakt; sd nur Anzeige. Ausgefallene Replikate werden gezählt, nie imputiert.

### 10.7 Messselektion (COR-09)

```python
class MetricInputSelection(Frozen):
    metric_key: MetricKey; planned_slots: tuple["SlotKey", ...]
    selected_inputs: tuple[ContentRef, ...]     # genau diese Refs gehen in Report-Provenienz und data_origin
    expected_missing: tuple["SlotKey", ...]; rule: str
```
Standardregel: M01, M05, M07, M08, M11 auf attempt 0 der geplanten Ticks; M02/M03 R-Teil auf R-Support; M10 auf Stabilitätstick, attempts 0 und 1. Fehler wirken nur, wenn sie einen ausgewählten Slot betreffen. [CODE orchestrator.py:_evaluate, metrics/evaluate.py]: Die Metrikwerte lesen bereits attempt-genau ((t,0) je Tick, (t,0)/(t,1) für M10); die Vermischung betrifft nur `input_refs` (alle Einträge aller Versuche von vier Typen) und `data_origin` (über alle Rekonstruktionen). Für S₁-Läufe begrenzt die Auswahl genau diese beiden; S₀-Replay behält die alte Semantik. Die Metrikdateien bleiben blob-gleich.

### 10.8 M10-Zulässigkeit

```
EligibleM10 = gleicher Stabilitätstick ∧ attempts (0,1) ∧ gleiche Bundle-, Ziel-, Referenz-, Gewichts-, Policy-Identität
            ∧ beide Rekonstruktionen gültig ∧ Wiederholung RESWEEP_SAME_BUNDLE (keine bewahrte Kopie)
            ∧ FIXTURE: gleiche Fixture ⇒ Claim STATIC_REPRODUCTION
              IMPORT: nur mit belegter unabhängiger Ausführung, sonst PRESERVED_COPY
              LIVE:   gleiches Bindungspaar in beiden Versuchen ∧ ModelEvidence erfüllt den Claim
nicht erfüllt ⇒ m10.py rechnet unverändert; Anzeige LEGACY_ARITHMETIC_RESULT mit Grund
W(S_shared) = 0 ⇒ UNDEFINED
```
Versuchsnummern in S₁-Läufen: 0 = Planlauf, 1 = Stabilitätslauf, ≥ 2 = manuelle Wiederholungen. Die S₀-Wiederholung vergibt `max + 1` je Tick und kann damit auf einem Tick ohne Stabilitätslauf `a1` belegen, das M10 als zweiten Lauf lesen würde [CODE orchestrator.py:resweep, stability_tick]; S₁ vermeidet das durch die feste Zuordnung (C-18).

### 10.8a F06-Verträge (`contracts/eligibility.py`, Schreiber F06)

```python
class EligibilityStatus(str, Enum):
    ELIGIBLE="ELIGIBLE"; LEGACY_ARITHMETIC_RESULT="LEGACY_ARITHMETIC_RESULT"; UNDEFINED="UNDEFINED"; NOT_APPLICABLE="NOT_APPLICABLE"
class MeasurementEligibility(Frozen):           # Typ measurement_eligibility
    evaluation: ContentRef; manifest_fingerprint: ContentHash
    entries: tuple[tuple[MetricKey, EligibilityStatus, tuple[str, ...]], ...]   # (Schlüssel, Status, Gründe)
    selections: tuple[MetricInputSelection, ...]
class StabilityEvidence(Frozen):                # Typ stability_evidence
    tick: Tick; attempts: tuple[int, int]; repetition: Literal["RESWEEP_SAME_BUNDLE","PRESERVED_COPY"]
    claim: Literal["STATIC_REPRODUCTION","INDEPENDENT_EXECUTION","PRESERVED_COPY","NONE"]
    same_bundle: bool; same_binding_pair: bool | Literal["NOT_APPLICABLE"]
    model_evidence: tuple[ModelEvidence | None, ModelEvidence | None]
class MetricCoverageRecord(Frozen):             # Typ metric_coverage_record
    evaluation: ContentRef
    points: tuple[MetricPoint, ...]             # Zustand je Schlüssel (EVALUATED, ZERO_DENOMINATOR, INPUT_MISSING, ABSENT)
    reference_mass: tuple[tuple[MetricKey, Rational, Rational, Rational], ...] | None   # Zerlegung C + E + U der gewichteten Referenzmasse
```
Alle drei sind Begleitartefakte; `metrics/m01…m11.py` bleiben unverändert und werden nur mit der Auswahl aus 10.7 aufgerufen.

### 10.9 Vorab-Prüfung einer Reihe

`planned_comparability(series, base) -> PlannedComparability` (nicht persistiert): Gruppengröße ≤ 8, genau eine variierte Achse je Gruppe, `fixed_paths` gleich je Paar, Zielgültigkeit in allen Θ-Stufen, erwartete Identitätsbelegbarkeit (PINNED vs. ALIAS ⇒ Obergrenze DESCRIPTIVE_ONLY), strukturelle Mess-Eligibility (z. B. `W(A_app) > 0`), RunEstimate. Realisierung ist vorab immer UNVERIFIED.

### 10.10 Signaturen

```python
class ExperimentService:
    def create_config(self, txn: Txn, cfg: ExperimentConfig) -> ContentRef          # Snapshot FROZEN/CLOSED, Bindungen versiegelt
    def create_series(self, txn: Txn, s: SeriesDefinition) -> ContentRef
    def validate_series(self, s: ContentRef) -> tuple[ErrorRecord, ...]
    def preflight(self, s: ContentRef) -> PlannedComparability
    def estimate(self, subject: ContentRef) -> RunEstimate
    def start(self, subject: ContentRef, approval: ContentRef | None) -> tuple[StableId, ...]   # Job-IDs
    def cancel(self, subject: ContentRef) -> None
    def build_manifest(self, experiment_id: StableId) -> ConditionManifest
    def attest(self, experiment_id: StableId) -> RealizationAttestation
    def compare(self, series: ContentRef) -> SeriesComparisonReport
def assess(x: "CellView", y: "CellView", key: MetricKey, claim: AxisClaim) -> ComparisonEvidence
```

---

## 11 · Status und Ereignisse

### 11.1 Status über den Slot-Plan

```
planned = unveränderliche Slotmenge, vor Ausführung atomar angelegt
aggregate_terminal(p₁…pₙ), n ≥ 1, alle terminal:
  COMPLETED ⇔ alle COMPLETED; PARTIAL ⇔ ∃ COMPLETED/PARTIAL ∧ ∃ ≠ COMPLETED;
  FAILED ⇔ alle ∈ {FAILED, BLOCKED} ∧ ∃ FAILED; BLOCKED ⇔ alle BLOCKED
project_subject_status:
  leerer Plan (ticks = [])           ⇒ NOT_APPLICABLE
  ∃ aktiver Slot                     ⇒ RUNNING
  ∃ geplanter, nicht gestarteter Slot⇒ QUEUED / NOT_STARTED (nie COMPLETED)
  ungeklärte Unterbrechung           ⇒ INTERRUPTED
  Abbruch durch Owner                ⇒ CANCELLED (mit Zählungen)
  sonst                              ⇒ aggregate_terminal; abgebrochene Slots ⇒ PARTIAL mit Zählern
```
Lebenszyklus (CREATED, DRAFT, QUEUED, RUNNING, INTERRUPTED, CANCELLED, TERMINAL) und Ausführungsstatus werden getrennt geführt; RUNNING erscheint nie als PARTIAL.

### 11.2 Tickprüfung

`resweep(ticks)` mit Ticks außerhalb des geplanten Laufplans ⇒ 422 ohne Ereignisse (FB-26). `ticks = []` ⇒ NOT_APPLICABLE; `ticks = None` ⇒ alle geplanten.

### 11.3 StageEvent-Umschlag v2

```python
class SlotKey(Frozen):
    experiment_id: StableId; run_section: StableId; stage: StageName
    tick: Tick | None; direction: SweepDirection | Literal["NOT_APPLICABLE"]; attempt: int | Literal["NOT_APPLICABLE"]
class StageEventEnvelopeV2(Frozen):
    schema_version: Literal["cira.stage_event/2.0.0"]
    experiment_id: StableId; event_id: StableId; seq: int          # seq atomar mit Append
    producer: Literal["ORCHESTRATOR","HISTORICAL_IMPORT"]
    scope: Literal["SLOT","STAGE_AGGREGATE","SUBJECT"]
    stage: StageName; slot: SlotKey | None                         # Pflicht ⇔ SLOT
    execution_status: ExecutionStatus | None; lifecycle: str | None
    error: ErrorRecord | None; outcome_ref: ContentRef | None
```
Produzent ist der Orchestrator (`Orchestrator.stage`, `seq = Anzahl bisheriger Ereignisse` – nicht atomar, keine Ereignis-ID) [CODE orchestrator.py:stage]; der Store hängt einen Indexeintrag `kind = "stage"` an [CODE cas.py:stage]. v2-Ereignisse sind Indexeinträge `kind = "stage_v2"` mit `seq` aus der Store-Sperre. Für S₁-Läufe wird jeder Slot-Abschluss explizit als Ereignis geschrieben, gemeinsam mit dem Feldergebnis in einer Transaktion. S₀-Ereignisse und S₀-Bundle-Hash bleiben bytegleich; v2 ist ein eigener versionierter Ereignisbereich.

---

## 12 · Serialisierung und Replay

| Regel | Inhalt |
|---|---|
| SR-01 | Historische S₀-Schemata werden exakt mit ihrer Feldmenge, ihren Nullwerten und Defaults serialisiert (lesend und schreibend); kein globaler None-Filter |
| SR-02 | Neue Semantik ⇒ neue Schemaversion; Schema-Dispatch vor Validierung |
| SR-03 | S₀-`content_hash`/`artifact_id` unverändert; neue semantische Identitäten über `domain_hash` |
| SR-04 | `ContentRef.locator` nie in wissenschaftlichen Hashes |
| SR-05 | `Rational` bleibt nichtnegativ; Differenzen als `SignedRational` |
| SR-06 | Wanduhr nie in F05-Ergebnissen, Bundles, Manifesten, Metriken, Konfigurations-Hashes |
| SR-07 | Replay: gespeicherte Artefakte wiederverwenden · Rohantwort neu übersetzen (gleiche Ausgabe) · neuer LIVE-Aufruf (keine Gleichheitsgarantie) |
| SR-08 | `build_bundle` nimmt heute jeden Indexeintrag auf [CODE bundle.py:build_bundle]; neu filtert es auf die 27 S₀-Typen, und `GET /experiments/{id}/export` antwortet für Experimente mit S₁-Typen 422. S₁-Export ist nicht im Umfang; `ExperimentBundle`/`AnyEnvelope` bleiben über 27 Typen |
| SR-09 | Store-Transaktion: Objekte zuerst (CAS, idempotent), dann alle Indexzeilen der Transaktion in **einem** Schreibaufruf mit abschließender Zeile `{"kind":"txn_commit","txn":…,"n":k}`; Leser übernehmen Zeilen mit `txn` nur bei vorhandenem Commit. S₀-Zeilen ohne `txn` bleiben unverändert gültig [CODE cas.py:_append, _complete_lines] |

---

## 13 · Zustandsautomaten

### 13.1 Konfigurationsobjekte (F08, F05)

Provider-, Modell-, Parameter- und Profilrevisionen sind unveränderlich und haben keinen Zustand; „ändern“ heißt neue Revision. Credential:

```
PENDING ──commit──► ACTIVE ──rotate──► (neue Version ACTIVE, alte REVOKED) ; ACTIVE ──revoke──► REVOKED
```
Eine Genehmigung bindet die Credential-Version; nach Rotation braucht ein laufendes Subjekt eine neue Genehmigung (08.3 Prüfung 2). Bereits gesendete Aufrufe laufen regulär zu Ende.

### 13.2 Experiment und Versuchsreihe

```
                 ┌──────────── cancel ─────────────┐
DRAFT ─approve─► APPROVED ─start─► QUEUED ─► RUNNING ─► {COMPLETED, PARTIAL, FAILED, BLOCKED}
  │                                             │  ▲
  └─reject─► REJECTED                 Neustart  ▼  │ resume (Owner)
                                         INTERRUPTED ─cancel─► CANCELLED
```
FIXTURE/IMPORT: `DRAFT` optional, Start ohne Genehmigung (S₀-Verhalten). LIVE: Start nur aus APPROVED; Genehmigung gilt für exakt einen Plan-Hash (08.2). Lebenszyklus und Ausführungsstatus werden getrennt geführt (11.1); der Endstatus ist `aggregate_terminal` über den Slot-Plan. Eine Reihe aggregiert ihre Zellen genauso; `series_cell_event` trägt je Zelle PLANNED → QUEUED → RUNNING → Endstatus.

### 13.3 Definitionsrevision (F10)

```
DRAFT ─validate─► VALID | INVALID | REVIEW
VALID  ─freeze─► FROZEN            REVIEW ─freeze(note)─► FROZEN
INVALID ─(nur neue Revision)─►     FROZEN ─retire─► RETIRED
FROZEN ─(Basis RETIRED)─► STALE_BASE   (Markierung für neue Verwendung; Inhalt unverändert)
```

### 13.4 Intake

`CREATED → UPLOADED → PARSED → MAPPED → VALIDATED → DEFINITIONS_CREATED`; aus jedem Zustand `FAILED` (mit Fehlern) oder `CANCELLED`. Ein neuer Mapping-Lauf ist ein neuer Intake.

### 13.5 Aufrufprotokoll (`call_record`)

| von | nach | Bedingung |
|---|---|---|
| — | PREPARED | Request kompiliert, `request_hash` gesetzt |
| PREPARED | NOT_SENT_GUARD | eine Prüfung aus 08.3 (1)–(5) schlägt fehl; Reservierung nie angelegt |
| PREPARED | DISPATCH_INTENT | 08.3 (6) committed |
| DISPATCH_INTENT | NOT_SENT_CONFIRMED | Fehler vor Verbindungsaufbau (DNS, Connect, TLS); Reservierung freigegeben |
| DISPATCH_INTENT | SENT_CONFIRMED | Statuszeile der Antwort empfangen |
| DISPATCH_INTENT | SENT_UNKNOWN | Fehler nach Verbindungsaufbau, vor Statuszeile; oder Prozessende (Neustart) |
| SENT_CONFIRMED | RESPONSE_CAPTURED | Rohantwort vollständig, ≤ `max_response_bytes`, gespeichert |
| SENT_CONFIRMED | TERMINAL_ERROR | Provider-Fehler, Abbruch der Übertragung, Größenlimit, Prozessende |
| SENT_UNKNOWN | NOT_SENT_CONFIRMED | Owner-Abgleich `MARK_NOT_SENT` |
| SENT_UNKNOWN, TERMINAL_ERROR(`UNKNOWN`) | — | Owner-Abgleich `AUTHORIZE_RESEND` ⇒ neuer `transport_try` (neuer CallKey, eigene Reservierung, innerhalb `transport_max_sends`) |
| SENT_UNKNOWN | TERMINAL_ERROR | Owner-Abgleich `ABANDON` |

Endzustände je Versuch: NOT_SENT_GUARD, NOT_SENT_CONFIRMED, RESPONSE_CAPTURED, TERMINAL_ERROR. Ein neuer Transportversuch ist ein neuer CallKey; Wiederholungsregel 08.5.

**Absturzmatrix (Neustart, `recover_on_start`):**

| letzter Eintrag | Folge |
|---|---|
| PREPARED | NOT_SENT_GUARD (`INTERRUPTED`); Slot wieder ausführbar nach Resume |
| DISPATCH_INTENT | SENT_UNKNOWN; Slot BLOCKED (DISPATCH_UNCERTAIN) |
| SENT_CONFIRMED | TERMINAL_ERROR (`UNKNOWN`); Slot BLOCKED; Reservierung bleibt verbraucht |
| RESPONSE_CAPTURED ohne F05-Ergebnis | Rohantwort wird beim Resume übersetzt und geprüft (kein neuer Versand) |

---

## 14 · API und Projektionen

### 14.1 Regeln

- Präfix `/s1`; S₀-Routen bleiben in Pfad und Form (14.4). Antworten JSON; Fehler als S₀-`ErrorRecord` (15).
- Schreibende Operationen: Owner-Token (05.3) und `Idempotency-Key`; gleicher Schlüssel + gleicher Körper ⇒ gleiche Antwort; gleicher Schlüssel + anderer Körper ⇒ 409 `IDEMPOTENCY_CONFLICT`.
- `POST` auf eine vorhandene `id` legt eine neue Revision an (Antwort enthält `VersionedId`); Revisionen werden nie überschrieben oder gelöscht.
- Vorschauen (`preview`, `estimate`, `preflight`, `theta-preview`, `readiness`) sind nicht persistiert und nie eine Erlaubnis (`PreviewEnvelope{kind, computed_from, limits}`).
- Lange Arbeiten (Validierung, Intake, Snapshot, Lauf) erzeugen einen Job und antworten 202 mit `job_id`.

### 14.2 Operationen

| # | Methode und Pfad | Zweck | Auth |
|---|---|---|---|
| **AI** | | | |
| 1 | `GET /s1/ai/plugins` | Provider-Familien mit Schema-Refs und Fähigkeiten | OWNER |
| 2 | `POST /s1/ai/providers` | ProviderConfig anlegen/revidieren | OWNER |
| 3 | `GET /s1/ai/providers` | Liste mit Revisionen | OWNER |
| 4 | `POST /s1/ai/providers/{id}/probe` | Metadaten-Probe (kein Inhalt) | OWNER |
| 5 | `POST /s1/ai/models` | ModelConfig anlegen/revidieren | OWNER |
| 6 | `GET /s1/ai/models` | Liste | OWNER |
| 7 | `POST /s1/ai/parameter-sets` | ParameterSet anlegen/revidieren | OWNER |
| 8 | `GET /s1/ai/parameter-sets` | Liste | OWNER |
| 9 | `POST /s1/ai/credentials` | Geheimnis in Tresor, Referenz zurück | OWNER |
| 10 | `GET /s1/ai/credentials` | Metadaten | OWNER |
| 11 | `POST /s1/ai/credentials/{id}/rotate` | neue Version | OWNER |
| 12 | `POST /s1/ai/credentials/{id}/revoke` | widerrufen | OWNER |
| 13 | `POST /s1/ai/profiles` | EngineProfile anlegen/revidieren | OWNER |
| 14 | `GET /s1/ai/profiles` | Liste | OWNER |
| 15 | `POST /s1/ai/bindings` | Bindung versiegeln | OWNER |
| 16 | `GET /s1/ai/bindings/{hash}` | Bindung | OWNER |
| 17 | `GET /s1/ai/bindings/{hash}/readiness` | R0–R4 (Vorschau) | OWNER |
| **Daten** | | | |
| 18 | `GET /s1/data/parsers` | Parser-Plugins | OWNER |
| 19 | `GET /s1/data/transforms` | Transform-Plugins mit Argumentschemata | OWNER |
| 20 | `POST /s1/data/sources` | Quelle hochladen (SourceSnapshot) | OWNER |
| 21 | `POST /s1/data/mappings` | MappingSpec anlegen/revidieren | OWNER |
| 22 | `GET /s1/data/mappings` | Liste | OWNER |
| 23 | `POST /s1/data/mappings/{id}/preview` | Mapping-Vorschau auf Quelle | OWNER |
| 24 | `POST /s1/data/intakes` | Intake starten (Quelle + Mapping) | OWNER |
| 25 | `GET /s1/data/intakes/{id}` | Intake-Verlauf | OWNER |
| 26 | `GET /s1/data/definitions/kinds` | Definitionsarten, Abhängigkeiten, Schemata | OWNER |
| 27 | `POST /s1/data/definitions` | anlegen, ableiten, revidieren | OWNER |
| 28 | `GET /s1/data/definitions` | Liste mit Status, Herkunft | OWNER |
| 29 | `GET /s1/data/definitions/{kind}/{id}` | Revisionen, Abhängige, Bericht | OWNER |
| 30 | `POST /s1/data/definitions/{kind}/{id}/validate` | Validierung (Job) | OWNER |
| 31 | `POST /s1/data/definitions/{kind}/{id}/freeze` | einfrieren | OWNER |
| 32 | `POST /s1/data/definitions/{kind}/{id}/retire` | stilllegen | OWNER |
| 33 | `POST /s1/data/snapshots` | DatasetSnapshot erzeugen | OWNER |
| 34 | `GET /s1/data/snapshots/{hash}` | Snapshot | OWNER |
| 35 | `POST /s1/data/theta-preview` | Θ-Vorschau | OWNER |
| **Experiment** | | | |
| 36 | `POST /s1/experiments/configs` | ExperimentConfig anlegen | OWNER |
| 37 | `GET /s1/experiments/configs/{hash}` | Konfiguration | OWNER |
| 38 | `POST /s1/experiments/series` | SeriesDefinition anlegen/revidieren | OWNER |
| 39 | `GET /s1/experiments/series/{id}` | Reihe mit Zellen und Status | OWNER |
| 40 | `POST /s1/experiments/series/{id}/preflight` | PlannedComparability | OWNER |
| 41 | `POST /s1/experiments/estimate` | RunEstimate für Konfiguration oder Reihe | OWNER |
| 42 | `POST /s1/experiments/approvals` | RunApproval (genehmigen/ablehnen) | OWNER |
| 43 | `POST /s1/experiments/approvals/{id}/revoke` | widerrufen | OWNER |
| 44 | `POST /s1/experiments/start` | Start (Konfiguration oder Reihe) | OWNER |
| 45 | `POST /s1/experiments/{subject}/cancel` | Abbruch | OWNER |
| 46 | `GET /s1/experiments/{experiment_id}/status` | Slot-Plan-Projektion (11.1) | OWNER |
| 47 | `GET /s1/experiments/{experiment_id}/attestation` | RealizationAttestation-Projektion | OWNER |
| 48 | `GET /s1/experiments/series/{id}/comparison` | SeriesComparisonReport | OWNER |
| **Ausführung** | | | |
| 49 | `GET /s1/exec/jobs` | Jobs | OWNER |
| 50 | `GET /s1/exec/jobs/{id}` | Job-Ereignisse | OWNER |
| 51 | `POST /s1/exec/jobs/{id}/cancel` | Abbruch | OWNER |
| 52 | `POST /s1/exec/jobs/{id}/resume` | Fortsetzen nach INTERRUPTED | OWNER |
| 53 | `GET /s1/exec/calls` | Aufrufprotokoll je Experiment (zeitfreie Sicht + T_exec getrennt) | OWNER |
| 54 | `GET /s1/exec/calls/{call_key}/raw` | Rohantwort | OWNER |
| 55 | `POST /s1/exec/calls/{call_key}/reconcile` | `MARK_NOT_SENT` · `AUTHORIZE_RESEND` · `ABANDON` | OWNER |
| 56 | `GET /s1/events` | StageEvent v2, Job- und Call-Ereignisse ab `after_seq` (Polling/SSE) | OWNER |
| **Schemata und Betrieb** | | | |
| 57 | `GET /s1/schemas` | Index aller Formularschemata | OWNER |
| 58 | `GET /s1/schemas/{schema_ref}` | Schema mit UI-Annotationen | OWNER |
| 59 | `GET /readiness` | Betriebsbereitschaft (Store, Tresor, Worker) | PUBLIC |

**Zählung:** AI 17 · Daten 18 · Experiment 13 · Ausführung 8 · Schemata/Betrieb 3 = **59 neue Operationen**.

### 14.3 Schemata für dynamische Formulare

Die Oberfläche baut **alle** Konfigurationsformulare aus Schemata; sie kennt keine Provider, Parameter, Transformationen oder Definitionsfelder fest im Code.

| `schema_ref` | Quelle |
|---|---|
| `provider/{family}/config` · `provider/{family}/model` · `provider/{family}/parameters` | `ProviderPlugin.config_schema/model_schema/parameter_schema` |
| `transform/{id}/args` | `TransformPlugin.args_schema` |
| `parser/{format}/options` | Parser-Plugin |
| `definition/{kind}` | S₀-Vertragsschema der Definitionsart (aus `make sync`) |
| `contract/{name}` | S₁-Verträge (ProviderConfig, MappingSpec, ExperimentConfig, SeriesDefinition, ExecutionLimits …) |

```
UI-Annotationen (JSON-Schema-Erweiterung, rein darstellend):
  x-cira-ui: { order: int, group: str, widget: "text"|"textarea"|"select"|"secret"|"json"|"ref-picker"|"path-picker"|"number",
               ref_kind?: "provider"|"model"|"parameter_set"|"profile"|"binding"|"definition:<KIND>"|"snapshot",
               help?: str }
  x-cira-time-domain: "T_exp"|"T_exec"|"T_cfg"|"T_visual"
Schema-Antwort: { schema_ref, version, json_schema, ui_order[], examples? }   # nie Defaults für Modellparameter
```
Formulareingaben werden serverseitig gegen dasselbe Schema validiert; das Schema ist Teil der Revision (`plugin_version`), damit alte Revisionen mit altem Schema lesbar bleiben.

### 14.4 S₀-Routen

Pfad und Form unverändert. Änderungen: Owner-Token an POST; Tickprüfung 422 (11.2); Recovery-POST verlangt eine ausdrückliche Entscheidung (kein Default „genehmigt“); Leserechte nach 05.3; `POST /experiments` mit `adapter = LIVE` ⇒ 422 (LIVE nur über `/s1`); `GET /experiments/{id}/export` für Experimente mit S₁-Typen ⇒ 422 (SR-08). S₀-Altexperimente gelten als `origin = SYNTHETIC`. `/health` bleibt Lebenszeichen.

### 14.5 Projektionen

`api/projections_s1.py` liefert Sichten mit ProjectionHeader v2 (`origin`, `time_domains`); Lesezugriff nur über Capabilities. `condition_manifest` wird nie projiziert (nur F09/F06); die Oberfläche sieht Vergleichsbelege und Atteste. Die Oberfläche rechnet nicht: Status, Zählungen, Differenzen, Statistiken kommen fertig aus F06/F09.

---

## 15 · Fehler

| HTTP | ErrorCode | Recovery |
|---|---|---|
| 400 | SCHEMA_VIOLATION, PLUGIN_UNKNOWN | — |
| 401 | UNAUTHENTICATED | AUTHENTICATE |
| 404 | NOT_FOUND (auch PUBLIC auf CUSTOMER-Inhalte) | — |
| 409 | CONFLICT, IDEMPOTENCY_CONFLICT | — |
| 413 | PREVIEW_LIMIT_EXCEEDED, Quellgröße | — |
| 422 | MAPPING_INVALID, DEFINITION_INVALID, DEFINITION_NOT_FROZEN, DEFINITION_INCOMPATIBLE, PLAN_INVALID, AXIS_VIOLATION, CONDITIONS_UNVERIFIED, Tick außerhalb Plan | REVISE_MAPPING, REVISE_DEFINITION |
| 403 | NOT_APPROVED, CUSTOMER_DATA_NOT_ALLOWED | APPROVE_RUN |
| 424 | CREDENTIAL_INVALID | PROVIDE_CREDENTIAL |
| 503 | Tresor/Worker nicht verfügbar | WAIT_AND_RETRY |

Lauf-Fehler (RATE_LIMITED, PROVIDER_TIMEOUT, PROVIDER_ERROR, PROVIDER_QUOTA_EXHAUSTED, MODEL_REFUSED, OUTPUT_INVALID, EVIDENCE_INVALID, CAPABILITY_VIOLATION, LIMIT_REACHED, CONTEXT_EXCEEDS_ENGINE, CONTEXT_UNVERIFIED, DISPATCH_UNCERTAIN, INTERRUPTED) erscheinen nicht als HTTP-Fehler, sondern im Slot-Status, Job- und Call-Ereignis (08.5). Fehlertexte enthalten nie Geheimnisse, Token, Rohantwort-Inhalte oder Kundendatenwerte; Provider-Fehlertexte werden auf Code und Länge reduziert gespeichert.

---

## 16 · Invarianten

| ID | Invariante | MI | Test |
|---|---|---|---|
| INV-01 | F05 und F08 importieren und lesen weder F03/F04-Wahrheit noch F06/F09/F10-Inhalte | MI-01 | S1T-ARCH-02/03/04 |
| INV-02 | Modelleingabe = EIP/1; kein ΩA-, ID-, Hash-, Manifest-, Kosten-, Credential-Feld | MI-01 | S1T-EIP-01/02 |
| INV-03 | ΩA-Änderung außerhalb des öffentlichen Bundles ändert keinen `request_hash` | MI-01 | S1T-L5-01 |
| INV-04 | Forward und Inverse sind getrennte, zustandslose Aufrufe | MI-01 | S1T-L6-01/02 |
| INV-05 | `metrics/m01…m11.py` und Messhilfen blob-gleich zu Pin V | MI-02 | S1T-LEG-01 |
| INV-06 | S₀-Bytes, S₀-Hashes, S₀-Bundles, S₀-Ereignisse unverändert | MI-03 | S1T-LEG-02/03/04 |
| INV-07 | kein Ausführungsfehler erzeugt UNDETERMINED oder ein Ergebnis | MI-04 | S1T-EXEC-05 |
| INV-08 | Status nie COMPLETED bei offenen geplanten Slots; RUNNING nie PARTIAL | MI-05 | S1T-ST-01/02 |
| INV-09 | Metrik-Provenienz = genau `selected_inputs` | MI-06 | S1T-MS-01 |
| INV-10 | numerischer Kontrast nur bei EVALUABLE; unvollständige Manifeste ⇒ UNVERIFIED | MI-07 | S1T-CMP-01…05 |
| INV-11 | Wanduhr nie in F05-Ergebnis, Bundle, Manifest, Metrik, Konfigurations-Hash | MI-08 | S1T-TIME-01 |
| INV-12 | Textpolitik ist Profilbedingung und Teil des Bindungs-Hashes | MI-09 | S1T-EIP-03 |
| INV-13 | kein Versand ohne aktive Genehmigung für exakt Subjekt, Plan, Bindung, Credential-Version | — | S1T-EXEC-01 |
| INV-14 | CUSTOMER-Daten nur an Endpoints mit `customer_data_allowed` und Genehmigung mit `customer_data` | — | S1T-EXEC-02 |
| INV-15 | `calls_used + reserved ≤ max_calls`; Tokens analog; nie Überschreitung durch Nebenläufigkeit | — | S1T-EXEC-03 |
| INV-16 | SENT_UNKNOWN wird nie automatisch wiederholt | — | S1T-EXEC-04 |
| INV-17 | Geheimnisse nie in CAS, Logs, Fehlern, Projektionen | — | S1T-SEC-01 |
| INV-18 | nur FROZEN-Definitionen in Snapshots; Snapshot nur bei CLOSED | — | S1T-DEF-01/02 |
| INV-19 | Herkunft CUSTOMER vererbt sich über Revision, Satz, Snapshot, Experiment, Projektion | — | S1T-DATA-04 |
| INV-20 | Mapping deterministisch: gleiche Quelle + gleiche Mapping-Revision ⇒ gleiche Definitions-Hashes | MI-03 | S1T-MAP-01 |
| INV-21 | Revisionen unveränderlich; Bindung referenziert feste Revisionen | MI-03 | S1T-AI-02 |
| INV-22 | Merge nur mit `merge_capability` | MI-02 | S1T-F05-04 |
| INV-23 | M10 nur „eligible“ bei 10.8; sonst LEGACY_ARITHMETIC_RESULT | MI-02 | S1T-M10-01/02 |
| INV-24 | Oberfläche erhält jedes Formular aus einem Schema; keine Provider-/Parameterliste im UI-Code | — | S1T-UI-01 |

---

## 17 · Testregister

| Gruppe | Tests | Inhalt | Phase |
|---|---|---|---|
| ARCH | S1T-ARCH-01…04 | Feldmanifeste F08–F10, Import-Linter aus Matrix, Capabilities 54 Typen, TX01 parametrisiert | P0 |
| LEG | S1T-LEG-01…04 | Metrik-Blobs, S₀-Golden-Bytes, S₀-Bundle-Hash, S₀-Ereignisse | P0 |
| CANON | S1T-CAN-01…03 | doppelte Schlüssel, NFC-Kollision, domain_hash-Trennung | P0 |
| ST | S1T-ST-01…04 | Slot-Plan-Status, leere Ticks, Tickprüfung 422, Abbruchzähler | P0 |
| MS | S1T-MS-01…02 | Messselektion, Fehlerwirkung nur auf ausgewählte Slots | P0 |
| AUTH | S1T-AUTH-01…04 | Token, 401/404-Regeln, CUSTOMER-Leseschutz, Idempotenz | P0 |
| AI | S1T-AI-01…08 | Plugin-Registrierung, Revisionen, Schema-Validierung je Familie, Bindungs-Hash, Credential-Rotation, Tresor PENDING/COMMIT, Readiness-Kaskade, Probe ohne Inhalt | P1 |
| SEC | S1T-SEC-01…03 | Geheimnisse nirgends persistiert/geloggt, Fehlertext-Redaktion, Egress-Allowlist | P1 |
| UI | S1T-UI-01…03 | Schema-Index vollständig, UI-Annotationen gültig, Formular → Server-Validierung gleich | P1 |
| MAP | S1T-MAP-01…06 | Determinismus, Transformationen einzeln, null_policy, unmapped_policy, Pseudonym-Stabilität, Vorschau ohne Persistenz | P2 |
| DATA | S1T-DATA-01…05 | JSON-Parser-Grenzen, Intake-Kette, Datenregeln DR-01…07, Herkunftsvererbung, Gewichtsvalidierung | P2 |
| DEF | S1T-DEF-01…06 | Freeze-Regeln, Snapshot CLOSED, DEPENDS_ON inkl. Θ → Governance, STALE_BASE, native Schreiber, Fixture-Ableitung | P2 |
| THETA | S1T-TH-01…02 | Vorschau rein und nicht persistiert, Zielgültigkeit | P2 |
| EIP | S1T-EIP-01…03 | Whitelist, Ausschlüsse, Textpolitik | P3 |
| L5/L6 | S1T-L5-01, S1T-L6-01/02 | Nichtinterferenz, getrennte Aufrufe | P3 |
| F05 | S1T-F05-01…06 | DirectionResultDocument strikt, Evidenzprüfung, Transducer ohne Reparatur, Merge-Guard, ModelEvidence je Versuch, live_sweep_record, FAILED-Zweig in `_run` | P3 |
| EXEC | S1T-EXEC-01…10 | Genehmigungsbindung, Datenfreigabe, Limits unter Nebenläufigkeit, kein Auto-Retry, Fehlerabbildung, Ereignisfolge/Idempotenz, Absturzmatrix, Abgleich, Kontextprüfung, Ratenbegrenzung | P3 |
| EXP | S1T-EXP-01…06 | Konfiguration nur mit FROZEN/CLOSED, Gruppenbildung ≤ 8, Achsenregeln, Zellplan-Hash, Genehmigung je Plan, Vorab-Prüfung | P4 |
| CMP | S1T-CMP-01…05 | UNVERIFIED bei unvollständigem Manifest, MATCH/MISMATCH, Identitätsstufen, ZERO_DENOMINATOR ≠ INPUT_MISSING, keine Transitivität | P4 |
| STAT | S1T-STAT-01…03 | exakte Mittelwerte/Varianz, Status je Statistik, keine Imputation | P4 |
| M10 | S1T-M10-01…02 | Eligibility je Adapter, LEGACY_ARITHMETIC_RESULT | P4 |
| TIME | S1T-TIME-01 | Zeitdomänen in Schemata und Hashes | P4 |
| LIVE | S1T-LIVE-01…03 | Aufzeichnung/Abspielen mit Fake, echter Provider gegen Testendpunkt (manuell, außerhalb CI), Ende-zu-Ende einer Reihe | P5 |
| ACC | S1T-ACC-01…03 | Abnahmeszenarien 18.3 | P6 |

**Summe:** 4+4+3+4+2+4+8+3+3+6+5+6+2+3+3+6+10+6+5+3+2+1+3+3 = **99 Testkennungen**. CI nutzt ausschließlich FIXTURE, IMPORT und `fake`; kein Netz.

---

## 18 · Phasen

### 18.1 Abhängigkeiten

```text
I0 ─► P0 ─┬─► P1 (AI-Konfiguration) ─┐
          └─► P2 (Datenkonfiguration) ┼─► P3 (LIVE mit fake) ─► P4 (Experimente, Reihen) ─► P5 (echter Provider) ─► P6 (Abnahme)
                                      └──────────────────────────────────────────────────────▲ (P2 liefert Snapshots für P4)
```

### 18.2 Inhalte und Abschluss

| Phase | Inhalt | Abschluss |
|---|---|---|
| **I0** Abgleich | **erledigt am Code** (Anhang C); offen nur: Basislauf `make verify` auf `main` vor dem ersten Commit | Anhang C; Korrekturen in v1.1 eingearbeitet; ADR-S1-01 = dieser Abgleich |
| **P0** Fundament | Verträge 05; `canon_s1`, `domain_hash`; Store-Transaktion + `config_index`; Feldmanifeste F08–F10, Matrix, Linter, TX01 parametrisiert; Owner-Token; S₀-Härtung FB-19 (Status), FB-26 (Ticks), FB-20 (Merge-Guard), FB-10 (Locks), FB-22 (PRESERVED_ENGINE über FieldReader), FB-07, COR-09 (Messselektion); StageEvent v2; Job-Queue | ARCH, LEG, CANON, ST, MS, AUTH grün; S₀-Testsuite unverändert grün |
| **P1** AI | Plugin-Registry, `openai_compatible`, `fake`; Tresor; Registry-Service; Bindung; Readiness; Schema-Endpunkte | AI, SEC, UI grün |
| **P2** Daten | JSON-Parser; Mapping-Engine + 8 Transformationen; Definitionsbibliothek; Datenregeln; Snapshot; Θ-Vorschau; Intake | MAP, DATA, DEF, THETA grün |
| **P3** LIVE | EIP/1, Compiler, Transducer, Evidenzprüfung, LiveAdapter, Ausführungsdienst mit Genehmigung, Limits, Aufrufprotokoll, Abgleich – nur mit `fake` | EIP, L5/L6, F05, EXEC grün |
| **P4** Experimente | ExperimentConfig, Reihen, Zellplan, Manifest, Attest, Vergleich, Statistik, M10-Eligibility, Vorab-Prüfung | EXP, CMP, STAT, M10, TIME grün |
| **P5** Provider | Egress-Allowlist, Ratenbegrenzung, Kontextprüfung mit echtem Endpoint (nach T-3) | S1T-LIVE-01…03 |
| **P6** Abnahme | Szenarien 18.3 auf Staging | ACC grün; Freigabe OB |

### 18.3 Abnahmeszenarien

| ID | Szenario |
|---|---|
| S1T-ACC-01 | Über die Oberfläche: Provider, Modell, Parameter, Credential, Profil anlegen → Bindung versiegeln → Readiness R0–R4 sichtbar |
| S1T-ACC-02 | Kunden-JSON hochladen → Mapping anlegen und in Vorschau prüfen → Intake → Definitionen validieren, einfrieren → Snapshot; Herkunft CUSTOMER überall sichtbar |
| S1T-ACC-03 | Reihe über MODEL × THETA × REPLICATE auf synthetischem Snapshot: Vorab-Prüfung → Schätzung → Genehmigung → Lauf → Vergleichsbericht mit Zustands- und Zahlvergleich getrennt; Kundensnapshot an Endpoint ohne Freigabe wird vor Versand blockiert |

---

## 19 · Betrieb

### 19.1 Umgebung

| Variable | Bedeutung | Default |
|---|---|---|
| `CIRA_DATA` | Store-Wurzel | `/data` im Container, sonst `experiments` [CODE main.py, Dockerfile] |
| `CIRA_VAULT_DIR` | Tresorverzeichnis | `${CIRA_DATA}/_vault` |
| `CIRA_VAULT_KEY_FILE` | Tresorschlüssel (Secret-Mount) | `/run/secrets/cira_vault_key` |
| `CIRA_EGRESS_ALLOWLIST` | erlaubte Provider-Hosts, kommagetrennt | leer (kein Versand) |
| `CIRA_MAX_INFLIGHT` | gleichzeitige Provider-Aufrufe | 4 |
| `CIRA_JOB_WORKERS` | Worker | 2 |
| `CIRA_CORS_ORIGINS` | erlaubte Origins | heutige feste Liste `127.0.0.1:5173`, `localhost:5173` |
| `CIRA_PUBLIC_READ` | öffentliche Leserechte für SYNTHETIC (05.3) | `true` |
| `CIRA_PREVIEW_MAX_TICKS`, `CIRA_PREVIEW_MAX_NODES` | Vorschaugrenzen | 200, 5 000 |
| `CIRA_SOURCE_MAX_BYTES` | Quellgröße | 10 MiB |

### 19.2 Betrieb

Ein Container, ein Prozess (PM-A). Die S₀-Compose-Datei setzt keine Ressourcengrenzen und bindet Ports nur an 127.0.0.1; `CIRA_DATA=/data` kommt aus dem Dockerfile [CODE docker-compose.yml, backend/Dockerfile]. S₁ ergänzt Volume-Mount für den Tresor und den Secret-Mount; Nebenläufigkeit begrenzen `CIRA_MAX_INFLIGHT` und `CIRA_JOB_WORKERS`. Tresor- und Secret-Mounts; Egress nur über Allowlist (Netzwerkregel im Compose und Prüfung 08.3 (5)). Sicherung: `CIRA_DATA` inklusive `_vault` und `_identity`; Tresorschlüssel getrennt sichern. Rohantworten bleiben gespeichert (Aufbewahrungsfristen nicht im Umfang). Alle Arbeiten laufen in Entwicklungs- und Staging-Umgebungen; am Produktivsystem wird nichts verändert, der Übergang dorthin ist eine eigene Freigabe durch OB.

---

## 20 · Übergabe

| Wer | Was |
|---|---|
| **Claude** | Backend P0–P5 nach diesem Dokument; I0 nach Repo-Zugriff |
| **Gemini** | Oberfläche für die drei Konfigurationsbereiche ausschließlich über 14.2/14.3: (1) AI – Provider, Modelle, Parameter, Credentials, Profile, Bindungen, Readiness; (2) Daten – Quelle, Mapping-Editor mit Pfadauswahl und Vorschau, Intake-Verlauf, Definitionsbibliothek mit Abhängigkeiten, Validierung, Freeze, Θ-Vorschau, Snapshot; (3) Experimente – Konfiguration, Reihen-Builder mit Achsen und Gruppen, Vorab-Prüfung, Schätzung, Genehmigung, Laufmonitor, Abgleich unsicherer Aufrufe, Vergleichsbericht. Formulare aus Schemata (INV-24), keine Rechnung im Client, Herkunft CUSTOMER sichtbar markiert, Zustands- und Zahlvergleich getrennt dargestellt, die elf S₀-Sichten unverändert |
| **GPT** | Abgleich gegen den Code am Pin (I0-Unterstützung), Review je Phase gegen Invarianten 16 und Testregister 17 |
| **OB** | Aktionen Anhang B; Freigabe v1.0; Freigabe je Phase |

---

## Anhang A · Entscheidungen und Reduktion

### A.1 Technische Entscheidungen (45) in v1.0

| Gruppe | OD | v1.0 | Ort |
|---|---|---|---|
| A | 18 | übernommen | 07.6 |
| A | 27.a | übernommen | 12 SR-01 |
| A | 30 | übernommen | 05.1 |
| A | 30.a | übernommen | 11.3 |
| A | 31 | übernommen als P0 | 18.2 |
| A | 31.a | übernommen | 11.1 |
| A | 32 | übernommen | 14.2 #59, 14.4 |
| B | 04 | angepasst: ein Owner-Token statt Nutzerkonten; `current_principal` austauschbar | 05.3 |
| B | 06 | übernommen | 14.4 |
| C | 01 | übernommen; F09 heißt EXPERIMENT, F10 DATA | 01.2, 02.4 |
| C | 01.a | übernommen | 07.5 |
| C | 07 | angepasst: Datengate entfällt; Definitionen F10, Ausführung F08, Recovery F02 | 09.6, 08.2 |
| C | 02.a | angepasst: Achsen MODEL, PROFILE, THETA, REPLICATE | 10.2 |
| C | 15.a | übernommen | 07.4 |
| C | 20 | angepasst: kein eigener Typ; Zerlegung C + E + U als Feld von `metric_coverage_record` | 04.2 |
| C | 34 | übernommen | 18.2 (I0) |
| C | 35 | übernommen | 14.4, 20 |
| C | 36 | angepasst: ConditionManifest + AxisClaim; Plan = Vorab-Prüfung, Realisierung = `controlled` | 10.5, 10.9 |
| C | 39 | übernommen | 14.1, 14.4 |
| D | 38 | übernommen | 09.6 |
| D | 23.a | übernommen | 09.5 DR-06 |
| D | 24 | übernommen als Parser-Plugins | 09.2 |
| D | 27 | übernommen | 04.3, 14.5 |
| E | 08 | übernommen; Ereignisfolge statt Revisionen | 08.4 |
| E | 08.a | übernommen | 08.1, 13.2 |
| E | 08.b | übernommen | 08.3 (6) |
| E | 14 | übernommen | 08.5 |
| E | 14.a | übernommen | 08.5, 13.5 |
| E | 29 | angepasst: Budget → Aufruf- und Tokenlimits je Genehmigung | 08.2 |
| E | 29.a | übernommen | 08.6 |
| E | 33 | übernommen | 19 |
| F | 10 | übernommen | 10.3 |
| F | 12 | übernommen; Freigabe = Owner legt Profilrevision an | 06.3 |
| F | 13 | übernommen | 07.1 |
| F | 15 | übernommen | 08.5 |
| F | 16 | übernommen | 07.4 |
| F | 16.a | übernommen | 07.4 |
| G | 02 | übernommen | 10.2 |
| G | 02.b | angepasst: nur Gruppen ≤ 8 Zellen mit allen Paaren; Referenzzellenmodus entfällt | 10.2 |
| G | 02.c | entfällt | — |
| G | 09 | übernommen | 10.2 |
| G | 17 | übernommen | 10.1 |
| G | 19 | übernommen | 10.1 |
| G | 21 | übernommen | 10.6 |
| G | 22 | übernommen | 10.5 |

**Zählung:** 7 + 2 + 10 + 4 + 8 + 6 + 8 = 45; davon 34 übernommen, 10 angepasst, 1 entfallen.

### A.2 OB-Blöcke nach Umfangsreduktion

| OD | Stand in v1.0 | Grund |
|---|---|---|
| 03 | ein Owner, keine Workspaces | erweiterte Mandantenkonzepte nicht im Umfang |
| 05 | Demo bleibt öffentlich lesbar (nur SYNTHETIC), abschaltbar über `CIRA_PUBLIC_READ` | 05.3 |
| 37 | Schlüssel des Owners im Tresor | Abrechnung nicht im Umfang |
| 40 | Owner friert ein | ein Owner |
| 23 | D1 (Kundendefinitionen, Wahrheit simuliert) | Messkern M01–M11 bleibt gültig |
| 25 | Pseudonymisierung als Mapping-Transformation verfügbar, nicht erzwungen | Mapping-Architektur |
| 26 | Endpoint-Flag `customer_data_allowed` (Default aus) + Genehmigung mit `customer_data` | 08.3 (3); externer Einsatz nach T-7 |
| 28 | keine Frist; Rohantworten bleiben | Aufbewahrungsfristen nicht im Umfang |
| 12.a | Textpolitik je Profil; neue Profile mit `OMIT_OPTIONAL_DISPLAY_LABELS` vorbelegt | 06.3 |
| 11 | `openai_compatible` + `fake`; Endpoints frei konfigurierbar; weitere Familien als Plugin | 06.2 |
| 29.b | nur harte Grenzen (Aufrufe, Tokens) | kein Geld im Umfang |

### A.3 Entfernt gegenüber K3 und Decision Consolidation

| Element | Ersatz |
|---|---|
| Workspaces, Rollen (Operator, Data Steward, Viewer), Bereichsprüfung | Owner-Token |
| Preise, Geldbudgets, Kostenschranke `upper_single`, Abrechnungseinheiten | Aufruf-/Tokenlimits, RunEstimate |
| Datenklassen-Taxonomie, Anbieter-Policies je Datenklasse | `origin` + `customer_data_allowed` |
| Aufbewahrungsfristen, Löschjobs | — |
| D2/D3-Typen | — |
| Datengate-Entscheidungstyp | Freeze durch Owner |
| `reference_mass_report` | Feld in `metric_coverage_record` |
| Achsen BINDING_SYSTEM/BINDING_MODEL, DATASET | MODEL (vollständige Bindung) |
| Referenzzellen- und nachträgliche Bezugszellen-Ansicht | Gruppen ≤ 8 |
| OperationKind TOKEN_COUNT, Regeneration, INTERLEAVED, Pfad `/s1/scopes` | — |
| S₁-Export neuer Typen, Header-Versionierung | — |
| Sweep-Protokolle, Divergenzregister, Historie (K1–K3) | bleiben im Projekt als Herkunft |

### A.4 Kennzahlen

| Größe | K3 v0.3 | v1.0 |
|---|---|---|
| neue Typen | 39 (+2 bedingt) | **27** (mit S₀: 54) |
| Träger / Verbote | 38 / 11 | 38 / 11 |
| neue API-Operationen | 82 | **59** |
| Testkennungen | 219 | **99** |
| Phasen | 26 Knoten | **8** (I0, P0–P6) |
| offene Entscheidungen | 56 | **0** (Aktionen in B) |

---

## Anhang B · Offene Tatsachen und Aktionen

| ID | Inhalt | Wer | blockiert |
|---|---|---|---|
| T-1 | Lesezugriff auf `ottipc/syntx-cira` | — | **erledigt** (öffentliches Repo, gelesen am 2026-12-01) |
| T-2 | S₀-Typnamen und Schreiber der Definitionen, Validatoren als reine Funktionen (IG-19, IG-20) | — | **erledigt** (Anhang C, C-02/C-03) |
| T-3 | Server-Lesebefehle R8–R10; Netzfreigabe der Provider-Hosts für die Egress-Allowlist | OB | P5 |
| T-5 | Laufzeit der Θ-Vorschau bei großen Topologien (IG-21) | Messung in P2 | Vorschaugrenzen |
| T-7 | Rechtlicher Rahmen, bevor `customer_data_allowed` an einem `PUBLIC_API`-Endpoint gesetzt wird | OB | nur dieser Schalter |

---

## Anhang C · I0-Abgleich am Code

**Gegenstand:** `ottipc/syntx-cira`, gelesen am 2026-12-01 (nur lesend, keine Änderung). `main` = 42f352f (Pin M). Pin O = Branch `review/lnsfe-organism` (c1affe4, Tag `lnsfe-organism-cp11`), Pin V = Branch `feature/semiontic-gui-v2` (3f20dd0). Gegenüber `main` unterscheiden sich O und V nur in `tools/gen_semiontics.py` (und V zusätzlich in `backend/tests/integration/test_demo_flow.py`); `backend/app`, `contracts/`, `Makefile`, `docker-compose.yml` sind identisch. Basis für S₁ ist daher `main`. Gelesen: `core/{ids,hashing,canonical_json,errors}.py`, `contracts/{common,registry,f01–f06,experiments}.py` (Felder), `store/{cas,capabilities}.py`, `syntx_adapter/*` vollständig, `experiments/{orchestrator,control,bundle,catalog,replay}.py` vollständig, `api/{main,routers}.py` (Routen, CORS, Adapterprüfung), `metrics/{evaluate (Eingaben, Stabilität),m10,aggregation}.py`, `observation/bundle.py`, `contracts/coupling_matrix.json`, `tests/architecture/test_boundaries.py` (TX01/TX04), `docker-compose.yml`, `backend/Dockerfile`, `CLAUDE.md`.

### C.1 Bestätigt

| ID | Befund | Fundstelle | v1.1 |
|---|---|---|---|
| C-01 | StableId-Muster `^[a-z]+:[a-z0-9][a-z0-9_.:/\-]{0,190}$`; `attr:<node>/<name>` | `core/ids.py`, `contracts/common.py` | 04.1, 07.1 |
| C-02 | Definitionstypen und Schreiber: topology_definition F01, governance_definition F02, scenario_definition + consistency_annotation_set F03, observation_config + target_definition F04, weight_set F06; `immutable_topology` aus `seal` (F01) | `registry.py`, `orchestrator.py:create_from` | 04.2, 09.6 |
| C-03 | S₀-Validatoren sind reine Funktionen: `seal`, `validate_governance`, `validate_scenario`, `validate_config`, `validate_target`; Emulation `run_scenario` und Beobachtung `observe` ebenfalls rein (Θ-Vorschau ohne Store möglich) | `topology/validate.py`, `governance/validate.py`, `emulator/runner.py`, `observation/{theta,bundle}.py` | 09.6, 09.8 |
| C-04 | Prädikat-Union `eq, in, not, and, or, implies, transition_in`; Quellregister-Felder | `contracts/f02.py`, `f04_public.py` | 07.1 |
| C-05 | `AdapterKind`, `FieldId`, `ErrorCodeC`, `RecoveryAction` sind S₀-Enums; `ErrorCode` (core) dupliziert `ErrorCodeC` | `contracts/common.py`, `core/errors.py` | 00.3, 05.1 |
| C-06 | `put` liefert bei gleicher Payload die vorhandene Revision; ohne `experiment_id` kein Indexeintrag; Wanduhr nur im Index (`recorded_at`) | `store/cas.py:put, _append` | 08.4, 03.2 |
| C-07 | Merge übernimmt `ires.merged` ohne Fähigkeitsprüfung (FB-20) | `sweep.py:run_sweeps`, `merge.py` | 07.6 |
| C-08 | `_evaluate`: `input_refs` = alle Einträge von vier Typen, `data_origin` über alle Rekonstruktionen; Metrikwerte attempt-genau (COR-09 betrifft nur Provenienz) | `orchestrator.py:_evaluate`, `metrics/evaluate.py` | 10.7 |
| C-09 | PRESERVED_ENGINE liest über den rohen Store, `R5` ungenutzt (FB-22) | `orchestrator.py:_preserve_engine_outputs` | 03.2 |
| C-10 | `resweep(ticks)`: leere Liste ⇒ alle Ticks, keine Bereichsprüfung (FB-26) | `orchestrator.py:resweep` | 11.2 |
| C-11 | Status als „letzter Stand je Stage“; keine Slot-Planung (FB-19) | `orchestrator.py:status` | 11.1 |
| C-12 | Locks je Experiment werden nie entfernt (FB-10) | `orchestrator.py:_locks` | 03.2 |
| C-13 | Recovery-Entscheidung Default `APPROVED` | `control.py:recovery_variant` | 14.4 |
| C-14 | 24 Routen, 27 Typen (`assert len == 27`), 18 Kopplungen, 3 Verbote | `routers.py`, `registry.py`, `coupling_matrix.json` | 00.3 |
| C-15 | TX01 fest auf F01…F07; TX04 iteriert `FieldId` | `tests/architecture/test_boundaries.py` | 02.4 |

### C.2 Korrekturen gegenüber v1.0

| ID | Befund am Code | Fundstelle | Korrektur in v1.1 |
|---|---|---|---|
| C-16 | `sweep_run` kann keine v2-Felder bekommen: `model_dump` schreibt Defaults mit (neue Bytes), SweepRun ist in Forward/Inverse-Ergebnissen eingebettet | `contracts/f05.py`, `contracts/common.py:payload_json` | neuer Typ `live_sweep_record` statt `evidence_validation_record` + `sweep_run v2` (04.2, 04.3, 07.4); Typzahl bleibt 27 |
| C-17 | `app.syntx_adapter` darf `app.store`, `app.experiments` u. a. nicht importieren | `coupling_matrix.json: import_rules` | LiveAdapter über `LivePort` (07.7); F05-taugliche Verträge in `contracts/f05_live.py` (03.1, 02.3) |
| C-18 | Wiederholung vergibt `max + 1` je Tick und kann `a1` belegen, das M10 als Stabilitätslauf liest | `orchestrator.py:resweep, stability_tick` | feste Versuchsnummern 0/1/≥2 in S₁ (10.8) |
| C-19 | Präfixe `appr` (ApprovalRecord) und `src` (Beobachtungsquellen) sind belegt | Fixtures, `contracts/f02.py` | `runappr`, `srcsnap` (04.1, 04.2) |
| C-20 | `_run` macht aus jedem Adapterfehler BLOCKED; FAILED nur über TerminationRecord ohne Fehler | `sweep.py:_run` | FAILED-Zweig für `error` + `termination = ERROR` (03.2, 07.6) |
| C-21 | Definitionen kommen in S₀ nur aus dem Fixture-Katalog; `create_from(defs, edef)` nimmt beliebige Payloads | `orchestrator.py:build_definition, create_from` | Startpfad über `create_from` (10.1) |
| C-22 | `ExperimentDefinition` (F03) trägt bereits Adapter, Tickplan, Stabilität, MetricConfig; `config_ref` ist StableId | `contracts/f03.py` | ExperimentConfig ergänzt nur Snapshot und Bindung; `config_ref = bind:<hex>` (10.1) |
| C-23 | Querverweise der Definitionen sind `ArtifactRef` im Payload (Governance → Topologie, Szenario → Topologie/Governance, Annotationen → Szenario) | `contracts/f02.py`, `f03.py` | REF/VAL-Bindung, Mapping-Platzhalter `$def` (09.4, 09.6) |
| C-24 | `consistency_annotation_set` fehlte in der Bibliothek; ohne sie sind M07/M08 nicht auswertbar | `metrics/evaluate.py:gaps` | Definitionsart ANNOTATIONS (09.4, 09.6, 09.7) |
| C-25 | Kompaktierung ist bereits F04-Profil (`full` oder nur KNOWN) | `observation/bundle.py:serialize` | `serialization_profile` aus EngineProfile entfernt; F05 reduziert nichts (07.1, 06.3) |
| C-26 | `schema_version` aller Typen aus globaler `CONTRACT_VERSION = 1.0.2` | `contracts/registry.py` | Versionen je S₁-Typ in `registry_s1.py`; S₀ bleibt 1.0.2 (04.2) |
| C-27 | `build_bundle` exportiert jeden Indexeintrag; `ExperimentBundle.artifacts` ist `AnyEnvelope` über alle registrierten Typen | `experiments/bundle.py`, `registry.py` | getrennte Registry, Export nur S₀-Typen, 422 für S₁-Experimente (SR-08) |
| C-28 | `POST /experiments` akzeptiert jeden Wert von `AdapterKind`, nach der Erweiterung also auch LIVE; `/health` nutzt eine feste Liste von vier Adaptern | `api/routers.py` (`health`, Anlage-Route) | LIVE an der S₀-Route ⇒ 422; `/health` unverändert (03.2, 14.4) |
| C-29 | S₀-Hintergrundläufe sind Daemon-Threads ohne Dauerhaftigkeit | `control.py:_start` | S₁ über JobQueue; S₀-Pfad unverändert (08.7, 03.2) |
| C-30 | Stage-Ereignisse: `seq` = Anzahl, nicht atomar, ohne Ereignis-ID | `orchestrator.py:stage`, `cas.py:next_stage_seq` | v2 als `stage_v2`-Indexeintrag mit atomarer `seq` (11.3) |
| C-31 | Compose ohne Ressourcengrenzen; CORS-Origins fest im Code | `docker-compose.yml`, `api/main.py:39` | 19.1, 19.2 |
| C-32 | `DataOrigin` (Provenienz) kennt SYNTHETIC/FIXTURE/ENGINE/IMPORTED/ILLUSTRATIVE; Kollision mit S₁-Herkunft möglich | `contracts/common.py` | eigener Typ `DatasetOrigin` (09.7) |
| C-33 | `WeightEntry` verlangt Gewicht > 0; `default_weight` darf 0 sein (sparse) | `contracts/f06.py` | DR-06 unverändert gültig |

### C.3 Noch nicht am Code geprüft

Laufzeitverhalten (`make verify` als Basislauf, Messung der Θ-Vorschau bei großen Topologien, T-5) und Frontend-Code. Beides gehört in P0 bzw. P2.


*Ende – S₀ eingefroren. Dieses Dokument ist die normative Grundlage für S₁.1; Implementierung beginnt mit P0 (I0 ist abgeschlossen, Anhang C).*
