# Terminology (generated)

> Generated from `frontend/semiontics/cira.terms.yaml`. Do not edit.

| TERM | internal | EN | DE | meaning |
|---|---|---|---|---|
| `product.name` | SYNTX :: CIRA | CIRA | CIRA | product identity |
| `product.tagline` | Structural Cognition and Resilience Engineering Architecture | Structural reconstruction under controlled information | Strukturelle Rekonstruktion unter kontrollierter Information | research subject (REF 01) |
| `product.env` | synthetic service lab | Synthetic service lab — no real sites or infrastructure | Synthetisches Service-Labor — keine realen Standorte oder Infrastrukturen | REQ-080 |
| `layer.f01` | F01_DOMAIN_TOPOLOGY | Topology | Topologie | system layer |
| `layer.f02` | F02_GOVERNANCE | Rules & roles | Regeln & Rollen | system layer |
| `layer.f03` | F03_EMULATOR | Scenario emulator | Szenario-Emulator | system layer |
| `layer.f04` | F04_OBSERVATION | Observation | Beobachtung | system layer |
| `layer.f05` | F05_SYNTX_ENGINE | Reconstruction engine | Rekonstruktions-Engine | system layer |
| `layer.f06` | F06_METRICS | Evaluation | Auswertung | system layer |
| `layer.f07` | F07_INTERFACE | Workspace | Arbeitsoberfläche | system layer |
| `layer.generic` | system field | System layer | Systemschicht | replaces 'field' in the interface |
| `space.a` | Ω_A | Reference state · Ω_A | Referenzzustand · Ω_A | synthetic ground truth |
| `space.a.short` | Ω_A | Reference | Referenz | column heading |
| `space.a.hint` | — | Synthetic ground truth — never visible to the engine | Synthetische Grundwahrheit — für die Engine nie sichtbar | information barrier |
| `space.o` | Ω_O | Observed state · Ω_O | Beobachteter Zustand · Ω_O | mediated by θ |
| `space.o.short` | Ω_O | Observed | Beobachtet | column heading |
| `space.o.hint` | — | What the observation window reveals | Was das Beobachtungsfenster zeigt |  |
| `space.r` | Ω_R | Reconstructed state · Ω_R | Rekonstruierter Zustand · Ω_R | result of reconstruction |
| `space.r.short` | Ω_R | Reconstructed | Rekonstruiert | column heading |
| `space.r.hint` | — | Determined by the engine from observations only | Von der Engine nur aus Beobachtungen bestimmt | Ω_R(t) = R(Ω_O(0:t)) |
| `obs.known` | KNOWN | Observed | Beobachtet | value from an active source |
| `obs.known.stale` | KNOWN stale | Observed · delayed (t={k}) | Beobachtet · verzögert (t={k}) | known delayed value, not an error |
| `obs.unknown` | UNKNOWN | Not observed | Nicht beobachtet | no active source value; neither false nor absent |
| `obs.outside` | node outside θ | Outside observation window | Außerhalb des Beobachtungsfensters | not part of the observable topology |
| `app.applicable` | APPLICABLE | Applicable | Anwendbar | declared applicable |
| `app.na` | NOT_APPLICABLE | Not applicable | Nicht anwendbar | from declaration, not counted |
| `rec.determined` | DETERMINED | Reconstructed | Rekonstruiert | determined value with knowledge class |
| `rec.undetermined` | UNDETERMINED | Not determined | Nicht bestimmt | engine did not fix a value |
| `avail.available` | AVAILABLE | Available | Verfügbar | content present |
| `avail.none` | NOT_AVAILABLE_AT_TICK | No reconstruction at t={t} | Keine Rekonstruktion bei t={t} | no sweep at this tick, regular state |
| `dev.mismatch` | δ(a,r) = 1 | Differs from reference | Weicht vom Referenzwert ab | delivered by the server (K-63) |
| `rule.true` | TRUE | Satisfied | Erfüllt | g_j = 1 |
| `rule.false` | FALSE | Violated | Verletzt | g_j = 0 |
| `rule.unevaluable` | UNEVALUABLE | Not evaluable · ⊥ | Nicht auswertbar · ⊥ | g_j = ⊥, always with reason |
| `rule.reason.ok` | OK | evaluated | ausgewertet | EvalReason |
| `rule.reason.unknown_input` | UNKNOWN_INPUT | input not observed | Eingabe nicht beobachtet | EvalReason |
| `rule.reason.undetermined_input` | UNDETERMINED_INPUT | input not determined | Eingabe nicht bestimmt | EvalReason |
| `rule.reason.na_input` | NOT_APPLICABLE_INPUT | input not applicable | Eingabe nicht anwendbar | EvalReason |
| `rule.reason.requirement` | REQUIREMENT_NOT_MET | prerequisite rule not satisfied | Voraussetzungsregel nicht erfüllt | EvalReason |
| `rule.kind.state` | STATE | State rule | Zustandsregel | RuleKind |
| `rule.kind.transition` | TRANSITION | Transition rule | Übergangsregel | RuleKind |
| `rule.kind.function` | FUNCTION | Service function | Servicefunktion | RuleKind |
| `exec.created` | CREATED | Queued | Eingereiht | ExecutionStatus |
| `exec.running` | RUNNING | Running | Läuft | ExecutionStatus |
| `exec.completed` | COMPLETED | Completed | Abgeschlossen | ExecutionStatus |
| `exec.partial` | PARTIAL | Partially completed | Teilweise abgeschlossen | ExecutionStatus |
| `exec.failed` | FAILED | Failed | Fehlgeschlagen | ExecutionStatus |
| `exec.blocked` | BLOCKED | Blocked — dependency unavailable | Blockiert — Abhängigkeit nicht verfügbar | ExecutionStatus |
| `origin.synthetic` | SYNTHETIC | Synthetic | Synthetisch | emulator/observation |
| `origin.fixture` | FIXTURE | Test fixture — not an engine result | Testdaten — kein Engine-Ergebnis | P08 |
| `origin.engine` | ENGINE | Engine result | Engine-Ergebnis | real adapter only |
| `origin.imported` | IMPORTED | Imported result | Importiertes Ergebnis | schema-validated |
| `origin.illustrative` | ILLUSTRATIVE | Illustrative — not measured | Illustrativ — nicht gemessen | never as measurement |
| `origin.fixture.signet` | FIXTURE signet | TEST FIXTURE | TESTDATEN | achromatic signet text (INV-VIS-04) |
| `epi.src_obs` | SOURCE_OBSERVATION | From observation | Aus Beobachtung | EpistemicClass |
| `epi.src_stmt` | SOURCE_STATEMENT | From source statement | Aus Quellaussage | EpistemicClass |
| `epi.struct` | STRUCTURAL_DERIVATION | Structurally derived | Strukturell abgeleitet | EpistemicClass |
| `epi.hyp` | HYPOTHESIS | Hypothesis | Hypothese | EpistemicClass |
| `epi.open_ref` | OPEN_REFERENCE | Open reference | Offene Referenz | EpistemicClass |
| `cpl.effective` | EFFECTIVE | Active coupling | Wirksame Kopplung | CouplingStatus |
| `cpl.possible` | POSSIBLE | Possible coupling | Mögliche Kopplung | CouplingStatus |
| `cpl.unknown_open` | UNKNOWN_OPEN | Unknown — open | Unbekannt — offen | CouplingStatus |
| `cpl.absent` | ABSENT | No coupling | Keine Kopplung | CouplingStatus |
| `ref.resolved` | RESOLVED | Resolved | Aufgelöst | ReferenceStatus |
| `ref.unresolved` | UNRESOLVED | Unresolved | Nicht aufgelöst | ReferenceStatus |
| `ref.truncated` | TRUNCATED | Truncated | Abgeschnitten | ReferenceStatus |
| `ref.external` | EXTERNAL | External | Extern | ReferenceStatus |
| `run.reconstruction` | SweepRun | Reconstruction run | Rekonstruktionslauf |  |
| `run.forward` | FORWARD | Forward reconstruction | Vorwärtsrekonstruktion | without target |
| `run.inverse` | INVERSE | Target-guided reconstruction | Zielgeführte Rekonstruktion | with observation-based target |
| `run.merge` | MERGE | Combined reconstruction | Zusammengeführte Rekonstruktion | engine_first/v1 |
| `run.attempt` | attempt | Run {n} | Lauf {n} | attempt number |
| `run.stability` | STABILITY | Stability re-run | Stabilitäts-Wiederholung | same observation package |
| `run.no_target` | FORWARD target_ref = null | no target (by design) | kein Ziel (konstruktionsbedingt) | T08 |
| `run.adapter` | AdapterDescriptor | Adapter | Adapter |  |
| `run.context` | context_version | Context | Kontext |  |
| `run.steps` | steps_executed | {n} steps | {n} Schritte |  |
| `merge.conflict` | MergeConflict | Forward and target-guided results differ | Vorwärts- und zielgeführtes Ergebnis weichen ab |  |
| `merge.undetermined` | UNDETERMINED | left undetermined | nicht bestimmt belassen | MergeResolution |
| `merge.engine_resolved` | ENGINE_RESOLVED | Resolved by engine | Durch Engine aufgelöst | only with ENGINE or IMPORTED origin |
| `merge.engine_resolved.fixture` | ENGINE_RESOLVED + FIXTURE | Resolved in test fixture | In Testdaten aufgelöst | P08 (GK-20) |
| `term.converged` | CONVERGED | Converged | Konvergiert | TerminationReason |
| `term.engine_reported_stop` | ENGINE_REPORTED_STOP | Stopped by engine | Von Engine beendet | TerminationReason |
| `term.budget_exhausted` | BUDGET_EXHAUSTED | Budget exhausted | Budget erschöpft | TerminationReason |
| `term.truncated` | TRUNCATED | Output truncated | Ausgabe abgeschnitten | TerminationReason |
| `term.error` | ERROR | Error | Fehler | TerminationReason |
| `term.cancelled` | CANCELLED | Cancelled | Abgebrochen | TerminationReason |
| `term.label` | TerminationRecord | Termination | Terminierung |  |
| `target` | TargetDefinition | Reconstruction target | Rekonstruktionsziel | observation-based |
| `target.basis` | S-07 | based on observable structure only | nur auf beobachtbarer Struktur | S-07 |
| `target.met` | MET | Met | Erfüllt | TargetAssessment |
| `target.not_met` | NOT_MET | Not met | Nicht erfüllt | TargetAssessment |
| `target.undetermined` | UNDETERMINED | Not determined | Nicht bestimmt | TargetAssessment |
| `target.assessment` | target_assessment | Target assessment | Zielbewertung |  |
| `goal.rule_satisfied` | RULE_SATISFIED | rule satisfied | Regel erfüllt | GoalProperty |
| `goal.attribute_equals` | ATTRIBUTE_EQUALS | attribute equals | Attribut gleich | GoalProperty |
| `goal.gap_closed` | GAP_CLOSED | gap closed | Lücke geschlossen | GoalProperty |
| `gap.structural` | StructuralGap | Structural gap | Strukturelle Lücke | with source reference |
| `gap.open` | OPEN | Open | Offen |  |
| `gap.closed` | CLOSED_IN_RESULT | Closed in later result | In späterem Ergebnis geschlossen |  |
| `gap.open_relation` | OpenRelation | Open relation | Offene Relation |  |
| `gap.sources` | source_refs | sources | Quellen |  |
| `gap.subjects` | subject_refs | subjects | Subjekte |  |
| `gap.kind` | kind | engine kind | Engine-Art | engine label, datum |
| `match.tp` | TP | Matched | Zugeordnet |  |
| `match.fn` | FN | Missed case | Verfehlter Fall |  |
| `match.fp` | FP | Unmatched detection | Nicht zugeordnete Erkennung |  |
| `match.subset.all` | ALL | All cases | Alle Fälle |  |
| `match.subset.observable` | OBSERVABLE_CASES | Observable cases only | Nur beobachtbare Fälle |  |
| `match.by_group` | class_key | By node group | Nach Knotengruppe |  |
| `match.matcher` | gap_matcher | Matching | Zuordnung |  |
| `proposal` | RecoveryProposal | Recovery proposal | Wiederherstellungsvorschlag | never applied automatically |
| `proposal.status` | PROPOSED | proposed | vorgeschlagen |  |
| `authority` | AuthorityRecord | Authorization decision | Autorisierungsentscheidung | human as authority |
| `authority.approved` | APPROVED | Approved | Genehmigt |  |
| `authority.rejected` | REJECTED | Rejected | Abgelehnt |  |
| `loop.recovery` | mediated recursion | Recovery loop via human authorization | Wiederherstellungsschleife über menschliche Autorisierung | 05.5 |
| `barrier` | Ω_A ↛ F05 | Information barrier — the engine never sees the reference state | Informationsbarriere — die Engine sieht den Referenzzustand nie | core invariant |
| `engine.field` | SigmaRef | Engine analysis field | Engine-Analysefeld | frame for datum |
| `engine.operator` | OperatorRef | Engine operator | Engine-Operator | frame for symbol or code |
| `engine.label_source` | label_from_source | engine label | Engine-Bezeichnung |  |
| `engine.label_unavailable` | LABEL_UNAVAILABLE | Label not yet provided by the engine registry | Bezeichnung noch nicht von der Engine-Registry geliefert | DEP-08 |
| `engine.code_opaque` | R/I code | Engine code — meaning not provided | Engine-Code — Bedeutung nicht geliefert | DEP-01 |
| `engine.trace` | SweepTrace | Trace | Verlauf |  |
| `engine.trace.independent` | — | independent of forward run | unabhängig vom Vorwärtslauf |  |
| `obs.setup` | ObservationConfig θ | Observation setup | Beobachtungskonfiguration |  |
| `obs.source` | ObservationSource | Source | Quelle |  |
| `obs.sources` | sources | Sources | Quellen |  |
| `obs.context` | ContextBundle | Observation context | Beobachtungskontext |  |
| `obs.budget` | bundle_budget | Context budget | Kontextbudget | bundle level (K-12) |
| `obs.budget.items` | observations | items | Einträge |  |
| `obs.budget.bytes` | bytes | bytes | Bytes |  |
| `obs.profile` | serialization_profile | Serialization profile | Serialisierungsprofil |  |
| `obs.revision` | revision | revision | Revision |  |
| `obs.continuous` | CONTINUOUS | Continuous | Durchgehend |  |
| `obs.interrupted` | INTERRUPTED | Interrupted | Unterbrochen |  |
| `obs.continuity` | Continuity | Continuity | Kontinuität |  |
| `obs.lag` | lag_ticks | lag {n} | Verzögerung {n} |  |
| `obs.list` | observations | Observations | Beobachtungen |  |
| `obs.projected` | ω(i,t) | projected state at t={t} | projizierter Zustand bei t={t} |  |
| `obs.no_source` | source_id = null | no source | keine Quelle |  |
| `obs.visible_nodes` | visible_nodes | Visible components | Sichtbare Komponenten |  |
| `obs.gap_at` | gaps | gap | Lücke |  |
| `stage.definitions` | DEFINITIONS | Load definitions | Definitionen laden | StageName |
| `stage.emulation` | EMULATION | Emulate scenario | Szenario emulieren | StageName |
| `stage.observation` | OBSERVATION | Observe | Beobachten | StageName |
| `stage.forward` | FORWARD | Forward reconstruction | Vorwärtsrekonstruktion | StageName |
| `stage.inverse` | INVERSE | Target-guided reconstruction | Zielgeführte Rekonstruktion | StageName |
| `stage.merge` | MERGE | Combine results | Ergebnisse zusammenführen | StageName |
| `stage.stability` | STABILITY | Stability re-run | Stabilitäts-Wiederholung | StageName |
| `stage.evaluation` | EVALUATION | Evaluate | Auswerten | StageName |
| `stage.export` | EXPORT | Export | Exportieren | StageName |
| `stage.pipeline` | StageEvents | Pipeline | Ablauf |  |
| `openness` | ContentOpenness | Open information | Offene Information | separate from execution status |
| `openness.undetermined` | undetermined | not determined | nicht bestimmt | ContentOpenness |
| `openness.unknown_observations` | unknown_observations | not observed | nicht beobachtet | ContentOpenness |
| `openness.open_references` | open_references | open references | offene Referenzen | ContentOpenness |
| `openness.open_relations` | open_relations | open relations | offene Relationen | ContentOpenness |
| `openness.structural_gaps_open` | structural_gaps_open | structural gaps open | offene strukturelle Lücken | ContentOpenness |
| `openness.unevaluable_rules` | unevaluable_rules | rules not evaluable | nicht auswertbare Regeln | ContentOpenness |
| `event.applied` | APPLIED | Applied | Angewendet |  |
| `event.rejected` | REJECTED | Not applied | Nicht angewendet | K-66 |
| `event.set_attribute` | SET_ATTRIBUTE | set attribute | Attribut setzen |  |
| `event.apply_approval` | APPLY_APPROVAL | apply approval | Freigabe anwenden |  |
| `scenario.baseline` | BASELINE | Baseline | Ausgangsszenario |  |
| `scenario.recovery` | RECOVERY | Recovery variant | Wiederherstellungsvariante |  |
| `cmp.compatible` | compatible | Comparable | Vergleichbar |  |
| `cmp.incompatible` | COMPARISON_INCOMPATIBLE | Not comparable | Nicht vergleichbar | K-43 |
| `cmp.resolved` | resolved | Resolved | Aufgelöst |  |
| `cmp.persisting` | persisting | Persisting | Bestehend |  |
| `cmp.unevaluable` | unevaluable_in_recovery | Not evaluable in recovery | In Wiederherstellung nicht auswertbar |  |
| `cmp.new` | new | New violation | Neue Verletzung |  |
| `cmp.lineage` | fixture_lineage_id | lineage | Herkunftslinie |  |
| `cmp.tau` | comparison_tick | τ | τ | comparison tick |
| `cmp.select` | GET /comparisons | Select comparison | Vergleich wählen |  |
| `cmp.none` | — | No comparison selected | Kein Vergleich gewählt |  |
| `cmp.basis` | closure_basis | basis: state rules, reference state, final step | Basis: Zustandsregeln, Referenzzustand, letzter Schritt | S-05 |
| `action.export` | action | Export bundle | Paket exportieren | control |
| `action.new` | action | New experiment | Neues Experiment | control |
| `action.resweep` | action | Re-run reconstruction | Rekonstruktion erneut ausführen | control |
| `action.import_result` | action | Import result | Ergebnis importieren | control |
| `action.replay` | action | Replay experiment | Experiment wiederholen | control |
| `action.import_bundle` | action | Import bundle | Paket importieren | control |
| `action.compare` | action | Compare scenarios | Szenarien vergleichen | control |
| `action.authorize` | action | Record authorization decision | Autorisierungsentscheidung erfassen | control |
| `action.reload` | action | Reload | Neu laden | control |
| `action.confirm` | action | Confirm | Bestätigen | control |
| `action.cancel` | action | Cancel | Abbrechen | control |
| `action.control` | action | Control | Steuerung | control |
| `action.close` | action | Close | Schließen | control |
| `action.resume_demo` | action | Resume demo | Demo fortsetzen | control |
| `action.play_demo` | action | Play demo ({s} s) | Demo abspielen ({s} s) | hands-free run of all demo steps for recording |
| `action.stop_demo` | action | Stop demo | Demo anhalten | control |
| `action.next` | action | Next | Weiter | control |
| `action.previous` | action | Previous | Zurück | control |
| `action.authorize.readonly` | D-49 | Read-only in this version | In dieser Version nur lesend | D-49 |
| `action.failed` | ui | Command not accepted | Befehl nicht angenommen | command rejected without a catalogued error code |
| `action.summary` | — | Summary | Zusammenfassung |  |
| `action.accepted` | 202 | Accepted — running | Angenommen — läuft |  |
| `export.hash` | bundle_hash | Bundle hash (from server) | Paket-Hash (vom Server) |  |
| `msg.unavailable` | VIEW_DATA_UNAVAILABLE | Data for this time step could not be verified. Reload. | Daten für diesen Zeitschritt konnten nicht verifiziert werden. Neu laden. | quarantine |
| `msg.requested` | requested | requested | angefragt |  |
| `msg.received` | received | received | erhalten |  |
| `msg.undefined.zero` | ZERO_DENOMINATOR | Undefined — nothing to measure (0 / 0) | Undefiniert — nichts zu messen (0 / 0) | never 0 |
| `msg.undefined.missing` | INPUT_MISSING | Undefined — input not available | Undefiniert — Eingabe nicht verfügbar | never 0 |
| `msg.no_composite` | REQ-049 | No overall score — each metric stands for itself | Kein Gesamtwert — jede Metrik steht für sich | REQ-049 |
| `msg.viewport` | min viewport | This workspace needs at least 1280 × 720. | Diese Arbeitsoberfläche benötigt mindestens 1280 × 720. |  |
| `msg.loading` | LOADING | Loading | Lädt |  |
| `msg.select_experiment` | #9 | Select an experiment | Experiment wählen |  |
| `msg.unknown_focus` | focus | Focused element is not part of this view | Fokussiertes Element ist nicht Teil dieser Sicht |  |
| `msg.no_data` | — | No entries | Keine Einträge |  |
| `msg.fixture_note` | DEP-02 | Measured on test fixtures — engine connection pending | Gemessen auf Testdaten — Engine-Anbindung ausstehend | G05.1 |
| `prov.drawer` | Provenance Drawer | Provenance | Herkunft |  |
| `prov.technical` | Raw Contract Fields | Technical record | Technischer Datensatz | raw values only here |
| `prov.header` | ProjectionHeader | Header | Kopf |  |
| `prov.sources` | source_refs | Sources | Quellen |  |
| `prov.strategies` | strategies | Strategies | Strategien |  |
| `prov.experiment` | experiment_id | experiment | Experiment |  |
| `prov.schema` | schema_version | schema | Schema |  |
| `prov.origin` | data_origin | origin | Herkunft |  |
| `prov.guard` | guard_class | guard | Prüfklasse |  |
| `view.01` | SYSTEM_FIELD_OVERVIEW | System overview | Systemübersicht | ViewId |
| `view.02` | TOPOLOGY_GRAPH | Topology | Topologie | ViewId |
| `view.03` | TEMPORAL_STATE_EXPLORER | State comparison | Zustandsvergleich | ViewId |
| `view.04` | OBSERVATION_INSPECTOR | Observation details | Beobachtungsdetails | ViewId |
| `view.05` | FORWARD_SWEEP_INSPECTOR | Forward reconstruction | Vorwärtsrekonstruktion | ViewId |
| `view.06` | INVERSE_SWEEP_INSPECTOR | Target-guided reconstruction | Zielgeführte Rekonstruktion | ViewId |
| `view.07` | STRUCTURAL_GAP_INSPECTOR | Structural gaps | Strukturelle Lücken | ViewId |
| `view.08` | ARCHITECTURAL_CLOSURE_INSPECTOR | Closure & recovery | Schließung & Wiederherstellung | ViewId |
| `view.09` | STRUCTURAL_METRICS | Metrics | Metriken | ViewId |
| `view.10` | SCENARIO_COMPARISON | Scenario comparison | Szenariovergleich | ViewId |
| `view.11` | EVENT_TIMELINE | Timeline | Zeitleiste | ViewId |
| `metric.m01` | M01 | Reconstruction distance | Rekonstruktionsdistanz | metric name |
| `metric.m01.explain` | M01 | Share of reconstructed attributes that differ from the reference (weighted). Target 0. | Anteil rekonstruierter Attribute, die vom Referenzwert abweichen (gewichtet). Ziel 0. | relation named exactly |
| `metric.m02` | M02 | Relational coherence | Relationale Kohärenz | metric name |
| `metric.m02.explain` | M02 | Share of evaluable state rules that are satisfied, per state. | Anteil auswertbarer Zustandsregeln, die erfüllt sind, je Zustand. | relation named exactly |
| `metric.m03` | M03 | Temporal state consistency | Zeitliche Zustandskonsistenz | metric name |
| `metric.m03.explain` | M03 | Share of evaluable transitions between consecutive steps that are valid. | Anteil auswertbarer Übergänge zwischen aufeinanderfolgenden Schritten, die gültig sind. | relation named exactly |
| `metric.m04` | M04 | Functional continuity | Funktionale Kontinuität | metric name |
| `metric.m04.explain` | M04 | Share of time steps in which a service function holds. | Anteil der Zeitschritte, in denen eine Servicefunktion gilt. | relation named exactly |
| `metric.m05` | M05 | Reconstruction coverage | Rekonstruktionsabdeckung | metric name |
| `metric.m05.explain` | M05 | Share of applicable attributes the engine determined. | Anteil anwendbarer Attribute, die die Engine bestimmt hat. | relation named exactly |
| `metric.m06` | M06 | Observation completeness | Beobachtungsvollständigkeit | metric name |
| `metric.m06.explain` | M06 | Share of applicable attributes that are observed. | Anteil anwendbarer Attribute, die beobachtet sind. | relation named exactly |
| `metric.m07` | M07 | Gap detection coverage | Lückenerkennungsabdeckung | metric name |
| `metric.m07.explain` | M07 | Share of annotated consistency cases the engine detected. | Anteil annotierter Konsistenzfälle, die die Engine erkannt hat. | relation named exactly |
| `metric.m08` | M08 | Gap detection precision | Lückenerkennungspräzision | metric name |
| `metric.m08.explain` | M08 | Share of detected gaps that match an annotated case. | Anteil erkannter Lücken, die einem annotierten Fall entsprechen. | relation named exactly |
| `metric.m09` | M09 | Gap closure | Lückenschließung | metric name |
| `metric.m09.explain` | M09 | Share of baseline violations resolved in the recovery variant. | Anteil der Verletzungen des Ausgangsszenarios, die in der Wiederherstellungsvariante aufgelöst sind. | relation named exactly |
| `metric.m10` | M10 | Reconstruction stability | Rekonstruktionsstabilität | metric name |
| `metric.m10.explain` | M10 | Agreement of two runs on the same observations. | Übereinstimmung zweier Läufe auf denselben Beobachtungen. | relation named exactly |
| `metric.m11` | M11 | Reconstruction accuracy | Rekonstruktionsgenauigkeit | metric name |
| `metric.m11.explain` | M11 | 1 − reconstruction distance. Target 1. | 1 − Rekonstruktionsdistanz. Ziel 1. | relation named exactly |
| `metric.target` | target_value | target {v} | Ziel {v} |  |
| `metric.value` | MetricResult | Exact value | Exakter Wert |  |
| `metric.undefined` | UNDEFINED | Undefined | Undefiniert |  |
| `metric.band.observation` | band 1 | Observation (reference vs observed) | Beobachtung (Referenz gegen Beobachtung) |  |
| `metric.band.reconstruction` | band 2 | Reconstruction (reference × reconstructed) | Rekonstruktion (Referenz × Rekonstruktion) |  |
| `metric.band.gaps` | band 3 | Gaps · stability · closure | Lücken · Stabilität · Schließung |  |
| `metric.m11_is` | — | M11 = 1 − M01 | M11 = 1 − M01 | explanatory text, not a computation |
| `metric.fixture_deterministic` | S-06 | fixture: deterministic | Testdaten: deterministisch | M10 with FixtureAdapter |
| `metric.closure_in_comparison` | M09 | Gap closure is measured in a scenario comparison | Die Lückenschließung wird im Szenariovergleich gemessen |  |
| `aux.undetermined_count` | undetermined_count | not determined | nicht bestimmt | MetricAux |
| `aux.hypotheses_excluded` | hypotheses_excluded | hypotheses excluded | ausgeschlossene Hypothesen | MetricAux |
| `aux.unevaluable_count` | unevaluable_count | not evaluable | nicht auswertbar | MetricAux |
| `aux.not_in_validity` | not_in_validity | not in validity | außerhalb der Gültigkeit | MetricAux |
| `aux.stale_known` | stale_known | delayed observations | verzögerte Beobachtungen | MetricAux |
| `aux.tp` | tp | matched | zugeordnet | MetricAux |
| `aux.fp` | fp | unmatched | nicht zugeordnet | MetricAux |
| `aux.fn` | fn | missed | verfehlt | MetricAux |
| `aux.observable_cases` | observable_cases | observable cases | beobachtbare Fälle | MetricAux |
| `aux.shared_coverage` | shared_coverage | shared coverage | gemeinsame Abdeckung | MetricAux |
| `aux.persisting` | persisting | persisting | bestehend | MetricAux |
| `aux.new_inconsistencies` | new_inconsistencies | new | neu | MetricAux |
| `aux.unevaluable_in_recovery` | unevaluable_in_recovery | not evaluable in recovery | in Wiederherstellung nicht auswertbar | MetricAux |
| `aux.ticks_excluded` | ticks_excluded | steps excluded | ausgeschlossene Schritte | MetricAux |
| `aux.ticks_included` | ticks_included | steps included | einbezogene Schritte | MetricAux |
| `aux.function_ref` | function_ref | service function | Servicefunktion | MetricAux |
| `agg.pooled` | POOLED | pooled | gepoolt | Aggregation |
| `agg.per_tick` | PER_TICK | per step | je Schritt | Aggregation |
| `agg.time_mean` | TIME_MEAN_EXPLICIT | explicit time mean | expliziter Zeitmittelwert | Aggregation |
| `agg.label` | aggregation | aggregation | Aggregation |  |
| `agg.up_to` | to_tick | up to t={t} | bis t={t} |  |
| `relation.a` | A | Reference | Referenz | EvaluatedRelation |
| `relation.o` | O | Observed | Beobachtet | EvaluatedRelation |
| `relation.r` | R | Reconstructed | Rekonstruiert | EvaluatedRelation |
| `relation.a_o` | A_O | Reference vs observed | Referenz gegen Beobachtung | EvaluatedRelation |
| `relation.a_r` | A_R | Reference × reconstructed | Referenz × Rekonstruktion | EvaluatedRelation |
| `relation.annotation_r` | ANNOTATION_R | Annotation × reconstructed | Annotation × Rekonstruktion | EvaluatedRelation |
| `relation.r1_r2` | R1_R2 | Run 0 × run 1 | Lauf 0 × Lauf 1 | EvaluatedRelation |
| `relation.baseline_recovery` | BASELINE_RECOVERY | Baseline × recovery | Ausgangsszenario × Wiederherstellung | EvaluatedRelation |
| `space_kind.attribute` | ATTRIBUTE | attributes | Attribute | ReferenceSpaceKind |
| `space_kind.rule` | RULE | rules | Regeln | ReferenceSpaceKind |
| `space_kind.transition` | TRANSITION | transitions | Übergänge | ReferenceSpaceKind |
| `space_kind.tick` | TICK | steps | Schritte | ReferenceSpaceKind |
| `space_kind.case` | CASE | cases | Fälle | ReferenceSpaceKind |
| `space_kind.rule_key` | RULE_KEY | rule keys | Regelschlüssel | ReferenceSpaceKind |
| `ui.attribute` | ui | Attribute | Attribut | interface label |
| `ui.rules` | ui | Rules | Regeln | interface label |
| `ui.tick` | ui | t = {t} | t = {t} | interface label |
| `ui.tick_of` | ui | t = {t}/{n} | t = {t}/{n} | interface label |
| `ui.filter` | ui | Filter | Filter | interface label |
| `ui.filter.all` | ui | All | Alle | interface label |
| `ui.filter.changed` | ui | Changed | Geändert | interface label |
| `ui.filter.open` | ui | Open | Offen | interface label |
| `ui.filter.differs` | ui | Differs | Abweichend | interface label |
| `ui.show` | ui | Show | Zeigen | interface label |
| `ui.legend` | ui | Legend | Legende | interface label |
| `ui.values` | ui | Values | Werte | interface label |
| `ui.relations` | ui | Relations | Relationen | interface label |
| `ui.gaps` | ui | Gaps | Lücken | interface label |
| `ui.open_relations` | ui | Open relations | Offene Relationen | interface label |
| `ui.output` | ui | Output | Ausgabe | interface label |
| `ui.events` | ui | events | Ereignisse | interface label |
| `ui.reconstruction_step` | ui | reconstruction step | Rekonstruktionsschritt | interface label |
| `ui.step` | ui | Step | Schritt | interface label |
| `ui.seq` | ui | Seq | Seq | interface label |
| `ui.track` | ui | Track | Spur | interface label |
| `ui.type` | ui | Type | Art | interface label |
| `ui.status` | ui | Status | Status | interface label |
| `ui.effect` | ui | Effect | Wirkung | interface label |
| `ui.track.scenario` | ui | scenario | Szenario | interface label |
| `ui.track.pipeline` | ui | pipeline | Ablauf | interface label |
| `ui.tracks` | ui | tracks | Spuren | interface label |
| `ui.range` | ui | range t = {a} … {b} | Bereich t = {a} … {b} | interface label |
| `ui.compare_hint` | ui | Compare with target-guided result in Closure & recovery | Mit zielgeführtem Ergebnis in Schließung & Wiederherstellung vergleichen | interface label |
| `ui.prev_sweep` | ui | previous reconstruction step | vorheriger Rekonstruktionsschritt | interface label |
| `ui.next_sweep` | ui | next reconstruction step | nächster Rekonstruktionsschritt | interface label |
| `ui.configuration` | ui | Configuration | Konfiguration | interface label |
| `ui.quadrant.gaps` | ui | Gaps & relations | Lücken & Relationen | interface label |
| `ui.quadrant.disagreements` | ui | Disagreements & termination | Abweichungen & Terminierung | interface label |
| `ui.quadrant.recovery` | ui | Recovery loop (human authorization) | Wiederherstellungsschleife (menschliche Autorisierung) | interface label |
| `ui.quadrant.closure` | ui | Gap closure (comparison) | Lückenschließung (Vergleich) | interface label |
| `ui.open_in_comparison` | ui | Open in scenario comparison | Im Szenariovergleich öffnen | interface label |
| `ui.metric` | ui | Metric | Metrik | interface label |
| `ui.baseline` | ui | Baseline | Ausgangsszenario | interface label |
| `ui.recovery` | ui | Recovery variant | Wiederherstellungsvariante | interface label |
| `ui.vs` | ui | vs | gegen | interface label |
| `ui.strategies` | ui | strategies | Strategien | interface label |
| `ui.within_budget` | ui | within budget | innerhalb des Budgets | interface label |
| `ui.experiment` | ui | Experiment | Experiment | interface label |
| `ui.language` | ui | Language | Sprache | interface label |
| `ui.mode.presentation` | ui | Presentation | Präsentation | interface label |
| `ui.mode.standard` | ui | Standard | Standard | interface label |
| `ui.demo_step` | ui | Step {n}/{m} | Schritt {n}/{m} | interface label |
| `ui.nodes` | ui | components | Komponenten | interface label |
| `ui.component` | ui | Component | Komponente | interface label |
| `ui.relation.depends_on` | ui | depends on | hängt ab von | interface label |
| `ui.relation.reports_to` | ui | reports to | berichtet an | interface label |
| `ui.relation.provides` | ui | provides | stellt bereit | interface label |
| `ui.id` | ui | ID | ID | interface label |
| `ui.value` | ui | Value | Wert | interface label |
| `ui.class` | ui | Class | Klasse | interface label |
| `ui.source` | ui | Source | Quelle | interface label |
| `ui.observed_at` | ui | delayed t={k} | verzögert t={k} | interface label |
| `ui.run` | ui | Run | Lauf | interface label |
| `ui.goal` | ui | Goal | Ziel | interface label |
| `ui.subject` | ui | Subject | Subjekt | interface label |
| `ui.property` | ui | Property | Eigenschaft | interface label |
| `ui.engine_label` | ui | engine label | Engine-Bezeichnung | interface label |
| `ui.coupling` | ui | Coupling | Kopplung | interface label |
| `ui.pipeline_status` | ui | Pipeline | Ablauf | interface label |
| `ui.none` | ui | none | keine | interface label |
| `ui.count` | ui | {n} | {n} | interface label |
| `ui.weight` | ui | weight | Gewicht | interface label |
| `ui.members` | ui | Reference space | Referenzraum | interface label |
| `ui.numerator` | ui | numerator | Zähler | interface label |
| `ui.denominator` | ui | denominator | Nenner | interface label |
| `ui.case` | ui | Case | Fall | interface label |
| `ui.gap` | ui | Gap | Lücke | interface label |
| `ui.verdict` | ui | Verdict | Urteil | interface label |
| `ui.observable` | ui | observable | beobachtbar | interface label |
| `ui.not_observable` | ui | not observable | nicht beobachtbar | interface label |
| `ui.reason` | ui | Reason | Grund | interface label |
| `ui.message` | ui | Message | Meldung | interface label |
| `ui.forward_short` | ui | forward | vorwärts | interface label |
| `ui.inverse_short` | ui | target-guided | zielgeführt | interface label |
| `ui.adapter_fixture` | ui | test fixture adapter | Testdaten-Adapter | interface label |
| `ui.adapter_import` | ui | import adapter | Import-Adapter | interface label |
| `ui.adapter_local` | ui | local engine adapter | lokaler Engine-Adapter | interface label |
| `ui.adapter_api` | ui | engine API adapter | Engine-API-Adapter | interface label |
| `ui.scenario` | ui | Scenario | Szenario | interface label |
| `ui.observation_setup` | ui | Observation setup | Beobachtungskonfiguration | interface label |
| `ui.target` | ui | Target | Ziel | interface label |
| `ui.adapter` | ui | Adapter | Adapter | interface label |
| `ui.schedule` | ui | Schedule | Zeitplan | interface label |
| `ui.ticks` | ui | steps | Schritte | interface label |
| `schedule.final` | FINAL | final step | letzter Schritt | ScheduleMode |
| `schedule.every_tick` | EVERY_TICK | every step | jeder Schritt | ScheduleMode |
| `schedule.explicit` | EXPLICIT | explicit steps | ausgewählte Schritte | ScheduleMode |
| `replay.synthetic` | SYNTHETIC | synthetic replay | synthetische Wiederholung | ReplayMode |
| `replay.preserved` | PRESERVED_ENGINE | replay with preserved engine results | Wiederholung mit erhaltenen Engine-Ergebnissen | ReplayMode |
| `replay.identical` | IDENTICAL | Identical | Identisch |  |
| `replay.divergent` | DIVERGENT | Divergent | Abweichend |  |
| `adapter.fixture` | FIXTURE | test fixture adapter | Testdaten-Adapter | AdapterKind |
| `adapter.local` | LOCAL | local engine adapter | lokaler Engine-Adapter | AdapterKind |
| `adapter.api` | API | engine API adapter | Engine-API-Adapter | AdapterKind |
| `adapter.import` | IMPORT | import adapter | Import-Adapter | AdapterKind |
| `adapter.live` | LIVE | live model adapter | Live-Modell-Adapter | AdapterKind |
| `error.invalid_topology` | INVALID_TOPOLOGY | Invalid topology | Ungültige Topologie | ErrorCode |
| `error.invalid_rule` | INVALID_RULE | Invalid rule | Ungültige Regel | ErrorCode |
| `error.invalid_transition` | INVALID_TRANSITION | Invalid transition | Ungültiger Übergang | ErrorCode |
| `error.context_incomplete` | CONTEXT_INCOMPLETE | Observation context incomplete | Beobachtungskontext unvollständig | ErrorCode |
| `error.engine_unavailable` | ENGINE_UNAVAILABLE | Engine unavailable | Engine nicht verfügbar | ErrorCode |
| `error.metric_undefined` | METRIC_UNDEFINED | Metric undefined | Metrik undefiniert | ErrorCode |
| `error.view_data_unavailable` | VIEW_DATA_UNAVAILABLE | View data unavailable | Sichtdaten nicht verfügbar | ErrorCode |
| `error.schema_violation` | SCHEMA_VIOLATION | Request does not match the contract | Anfrage entspricht nicht dem Vertrag | ErrorCode |
| `error.not_found` | NOT_FOUND | Not found | Nicht gefunden | ErrorCode |
| `error.conflict` | CONFLICT | Conflict | Konflikt | ErrorCode |
| `error.access_violation` | ACCESS_VIOLATION | Access violation | Zugriffsverletzung | ErrorCode |
| `error.import_invalid` | IMPORT_INVALID | Import invalid | Import ungültig | ErrorCode |
| `error.comparison_incompatible` | COMPARISON_INCOMPATIBLE | Not comparable | Nicht vergleichbar | ErrorCode |
| `recovery.submit_valid_definition` | SUBMIT_VALID_DEFINITION | submit a valid definition | gültige Definition einreichen | RecoveryAction |
| `recovery.revert_to_version` | REVERT_TO_VERSION | revert to the last valid version | zur letzten gültigen Version zurückkehren | RecoveryAction |
| `recovery.replay_from_initial` | REPLAY_FROM_INITIAL | replay from the initial state | ab dem Initialzustand wiederholen | RecoveryAction |
| `recovery.reserialize` | RESERIALIZE | use the next serialization profile | nächstes Serialisierungsprofil verwenden | RecoveryAction |
| `recovery.resweep` | RESWEEP | re-run reconstruction | Rekonstruktion erneut ausführen | RecoveryAction |
| `recovery.import_result` | IMPORT_RESULT | import a result | Ergebnis importieren | RecoveryAction |
| `recovery.recompute` | RECOMPUTE | recompute | neu berechnen | RecoveryAction |
| `recovery.refetch` | REFETCH | reload | neu laden | RecoveryAction |
| `error.unauthenticated` | UNAUTHENTICATED | Sign-in required | Anmeldung erforderlich | ErrorCode (S₁) |
| `error.credential_invalid` | CREDENTIAL_INVALID | Access key invalid | Zugangsschlüssel ungültig | ErrorCode (S₁) |
| `error.rate_limited` | RATE_LIMITED | Rate limit reached | Ratenlimit erreicht | ErrorCode (S₁) |
| `error.provider_quota_exhausted` | PROVIDER_QUOTA_EXHAUSTED | Provider quota exhausted | Kontingent des Anbieters erschöpft | ErrorCode (S₁) |
| `error.provider_timeout` | PROVIDER_TIMEOUT | Provider timeout | Zeitüberschreitung beim Anbieter | ErrorCode (S₁) |
| `error.provider_error` | PROVIDER_ERROR | Provider error | Fehler beim Anbieter | ErrorCode (S₁) |
| `error.context_exceeds_engine` | CONTEXT_EXCEEDS_ENGINE | Input exceeds model context | Eingabe überschreitet den Modellkontext | ErrorCode (S₁) |
| `error.context_unverified` | CONTEXT_UNVERIFIED | Context limit not verifiable | Kontextgrenze nicht prüfbar | ErrorCode (S₁) |
| `error.model_refused` | MODEL_REFUSED | Model refused | Modell hat abgelehnt | ErrorCode (S₁) |
| `error.output_invalid` | OUTPUT_INVALID | Output invalid | Ausgabe ungültig | ErrorCode (S₁) |
| `error.evidence_invalid` | EVIDENCE_INVALID | Evidence invalid | Belege ungültig | ErrorCode (S₁) |
| `error.capability_violation` | CAPABILITY_VIOLATION | Capability not declared | Fähigkeit nicht deklariert | ErrorCode (S₁) |
| `error.limit_reached` | LIMIT_REACHED | Limit reached | Grenze erreicht | ErrorCode (S₁) |
| `error.not_approved` | NOT_APPROVED | Not approved | Nicht genehmigt | ErrorCode (S₁) |
| `error.customer_data_not_allowed` | CUSTOMER_DATA_NOT_ALLOWED | Customer data not allowed for this endpoint | Kundendaten für diesen Endpunkt nicht erlaubt | ErrorCode (S₁) |
| `error.mapping_invalid` | MAPPING_INVALID | Mapping invalid | Mapping ungültig | ErrorCode (S₁) |
| `error.definition_invalid` | DEFINITION_INVALID | Definition invalid | Definition ungültig | ErrorCode (S₁) |
| `error.definition_not_frozen` | DEFINITION_NOT_FROZEN | Definition not frozen | Definition nicht eingefroren | ErrorCode (S₁) |
| `error.definition_incompatible` | DEFINITION_INCOMPATIBLE | Definition incompatible | Definition nicht kompatibel | ErrorCode (S₁) |
| `error.conditions_unverified` | CONDITIONS_UNVERIFIED | Conditions not verified | Bedingungen nicht belegt | ErrorCode (S₁) |
| `error.axis_violation` | AXIS_VIOLATION | Axis rule violated | Achsenregel verletzt | ErrorCode (S₁) |
| `error.plan_invalid` | PLAN_INVALID | Plan invalid | Plan ungültig | ErrorCode (S₁) |
| `error.dispatch_uncertain` | DISPATCH_UNCERTAIN | Delivery uncertain | Zustellung ungewiss | ErrorCode (S₁) |
| `error.idempotency_conflict` | IDEMPOTENCY_CONFLICT | Repeated request differs | Wiederholte Anfrage weicht ab | ErrorCode (S₁) |
| `error.interrupted` | INTERRUPTED | Interrupted | Unterbrochen | ErrorCode (S₁) |
| `error.preview_limit_exceeded` | PREVIEW_LIMIT_EXCEEDED | Preview limit exceeded | Vorschaugrenze überschritten | ErrorCode (S₁) |
| `error.plugin_unknown` | PLUGIN_UNKNOWN | Plug-in unknown | Plug-in unbekannt | ErrorCode (S₁) |
| `recovery.authenticate` | AUTHENTICATE | sign in | anmelden | RecoveryAction (S₁) |
| `recovery.provide_credential` | PROVIDE_CREDENTIAL | provide an access key | Zugangsschlüssel hinterlegen | RecoveryAction (S₁) |
| `recovery.approve_run` | APPROVE_RUN | approve the run | Lauf genehmigen | RecoveryAction (S₁) |
| `recovery.wait_and_retry` | WAIT_AND_RETRY | wait and retry | warten und erneut versuchen | RecoveryAction (S₁) |
| `recovery.revise_mapping` | REVISE_MAPPING | revise the mapping | Mapping überarbeiten | RecoveryAction (S₁) |
| `recovery.revise_definition` | REVISE_DEFINITION | revise the definition | Definition überarbeiten | RecoveryAction (S₁) |
| `recovery.resume_decision` | RESUME_DECISION | decide on resuming | über Fortsetzung entscheiden | RecoveryAction (S₁) |
| `recovery.reconcile_dispatch` | RECONCILE_DISPATCH | reconcile the delivery | Zustellung abgleichen | RecoveryAction (S₁) |
| `layer.f08` | F08_EXECUTION | Execution | Ausführung | system layer (S₁) |
| `layer.f09` | F09_EXPERIMENT_CONFIGURATION | Experiment design | Versuchsplanung | system layer (S₁) |
| `layer.f10` | F10_DATA | Data | Daten | system layer (S₁) |
| `lang.en` | en | English | Englisch | Lang |
| `lang.de` | de | German | Deutsch | Lang |
| `mode.standard` | standard | Standard | Standard | Mode |
| `mode.presentation` | presentation | Presentation | Präsentation | Mode |
| `mode.presentation.frame` | SEM-036 | Presentation mode | Präsentationsmodus |  |
| `guard.timed` | TIMED | timed | timed | GuardClass (technical) |
| `guard.timeless` | TIMELESS | timeless | timeless | GuardClass (technical) |
| `guard.range` | RANGE | range | range | GuardClass (technical) |
| `guard.comparison` | COMPARISON | comparison | comparison | GuardClass (technical) |
| `guard.global` | GLOBAL | global | global | GuardClass (technical) |
| `reltype.depends_on` | depends_on | depends on | hängt ab von | RelationType |
| `reltype.reports_to` | reports_to | reports to | berichtet an | RelationType |
| `reltype.provides` | provides | provides | stellt bereit | RelationType |
| `metric.mid` | MetricId | {id} | {id} | metric id datum |
| `dir.forward` | FORWARD | Forward | Vorwärts |  |
| `dir.inverse` | INVERSE | Target-guided | Zielgeführt |  |
| `view_status.idle` | IDLE | Idle | Bereit |  |
| `view_status.loading` | LOADING | Loading | Lädt |  |
| `view_status.ready` | READY | Ready | Bereit |  |
| `view_status.unavailable` | VIEW_DATA_UNAVAILABLE | Data could not be verified | Daten nicht verifiziert |  |
| `focus` | SEM-034 | Focus | Fokus |  |
| `organism.coresp` | SEM-039 | Breathes with its declared coupling | Atmet mit seiner deklarierten Kopplung | shared breath phase of a declared coupling component (ADR-0009, LNP-18) |
| `organism.seal` | SEM-040 | Decision seal | Entscheidungssiegel | human approval or rejection recorded as AuthorityRecord (ADR-0009, LNP-39) |
| `organism.motion` | ui | Motion | Bewegung | interface label: organism controls (ADR-0009, LF-14) |
| `organism.pause` | ui | Pause motion | Bewegung anhalten | interface label: freezes every continuous motion in one frame (LNP-21, WCAG 2.2.2) |
| `organism.level.vl0` | ui | Static | Statisch | interface label: motion level VL0, no motion (LF-16) |
| `organism.level.vl1` | ui | Events only | Nur Ereignisse | interface label: motion level VL1, event and phase band only (LF-16, default) |
| `organism.level.vl2` | ui | Breathing ground | Atmender Grund | interface label: motion level VL2, membranes and ground breathe (LF-16) |
| `organism.level.vl3` | ui | Full organism (experimental) | Voller Organismus (experimentell) | interface label: motion level VL3, full respiration, experimental (LF-16, SK-01) |
| `organism.shell` | ui | Topology form | Topologieform | interface label: shell of the topology view (ADR-0009, LF-09) |
| `organism.shell.align` | ui | Aligned | Ausgerichtet | interface label: aligned layers, the existing layout (ADR-0009, LF-09) |
| `organism.shell.orbit` | ui | Orbit | Orbit | interface label: ordered ring of nodes (ADR-0009, LF-09) |
| `organism.shell.cell` | ui | Tissue | Gewebe | interface label: cells around the nodes (ADR-0009, LF-09) |
| `organism.shell.hyper` | ui | Focus disc | Fokusscheibe | interface label: hyperbolic disc around the focus (ADR-0009, LF-09) |
| `bench.living` | ui | Living field (test bench) | Lebendes Feld (Prüfstand) | interface label: View 00 test-bench page outside the eleven views (ADR-0009, DQ-04) |
| `bench.field` | ui | Experiment field | Experimentfeld | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.pipeline` | ui | Pipeline · cascade | Pipeline · Kaskade | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.hitl` | ui | Human in the loop | Mensch in der Schleife | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.hitl.text` | ui | The engine marks hypotheses; you approve or reject; a new round starts. It stops when nothing more is reconstructable. | Die Engine markiert Hypothesen; du gibst frei oder lehnst ab; eine neue Runde beginnt. Sie endet, wenn nichts mehr rekonstruierbar ist. | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.approve` | ui | Approve | Freigeben | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.reject` | ui | Reject | Ablehnen | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.hitl.equal` | ui | Equal salience · nothing pre-selected | Gleiche Salienz · nichts vorausgewählt | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.legend` | ui | Living signs · one ring per certainty | Lebende Zeichen · ein Ring je Bestimmtheit | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.v3` | ui | sourced · determined | belegt · bestimmt | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.v2` | ui | derived · delayed | abgeleitet · verzögert | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.v1` | ui | hypothesis · open | Hypothese · offen | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.v0` | ui | silence · unknown | Stille · unbekannt | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.vx` | ui | fixed · barrier, seal | fix · Barriere, Siegel | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.focus` | ui | Focus | Fokus | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.focus.none` | ui | Select a cell — one attribute, three spaces. | Wähle eine Zelle — ein Attribut, drei Räume. | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.focus.sub` | ui | One attribute, three spaces — declared partners. | Ein Attribut, drei Räume — deklarierte Partner. | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.resonance` | ui | Resonance | Resonanz | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.resonance.text` | ui | Partners lock onto the focus breath in about 0.8 s — only the declared ones. | Partner rasten in etwa 0,8 s auf den Atem des Fokus ein — nur die deklarierten. | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.organism` | ui | Organism | Organismus | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.phases` | ui | Breath phases | Atemphasen | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.amp` | ui | Breath amplitude (profile) | Atemamplitude (Profil) | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.portals` | ui | Portals · object constancy | Portale · Objektkonstanz | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.escape` | ui | Escape returns everything to rest. Values never move; only halos breathe. | Escape bringt alles zur Ruhe. Werte bewegen sich nie; nur Halos atmen. | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.time` | ui | Time | Zeit | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.process` | ui | Process | Prozess | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.window` | ui | Observation · the only window | Beobachtung · das einzige Fenster | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.barrier` | ui | Information barrier | Informationsbarriere | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.barrier.sub` | ui | the engine never sees the truth Ω_A | die Engine sieht die Wahrheit Ω_A nie | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.violated` | ui | violated | verletzt | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.slot` | ui | Z1 slot · opened by focus | Z1-Slot · durch Fokus geöffnet | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.bridge` | ui | Evaluation | Auswertung | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.bridge.bracket` | ui | distance & accuracy: one base · coverage separate | Abstand & Genauigkeit: eine Basis · Abdeckung getrennt | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.periphery` | ui | Human decision | Entscheidung | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.periphery.pending` | ui | Open decisions: {n} | Offene Entscheidungen: {n} | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.periphery.r2` | ui | Approve and Reject weigh the same | Freigabe und Ablehnung wiegen gleich | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.periphery.r4` | ui | boundary sign: nothing left to reconstruct | Grenzzeichen: nichts mehr zu rekonstruieren | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.heart` | ui | CIRA · step {t} of {n} | CIRA · Schritt {t} von {n} | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens` | ui | Calibration lens | Kalibrier-Lupe | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens.amp` | ui | Breath amplitude | Atemamplitude | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens.alpha` | ui | Ring opacity | Ring-Deckkraft | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens.lum` | ui | Luminance swing | Helligkeitshub | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens.ring` | ui | Ring width | Ringbreite | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.lens.export` | ui | Export calibration | Kalibrierung exportieren | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.manifest` | ui | Manifestation | Manifestation | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.m1` | ui | Calyx | Kelch | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.m2` | ui | Stream | Strom | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.m3` | ui | Tissue | Gewebe | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.m4` | ui | Focus disc | Fokusscheibe | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.m5` | ui | Spiral | Spirale | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.deferred` | ui | deferred (M2–M5 stay in scope) | zurückgestellt (M2–M5 bleiben im Umfang) | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.level` | ui | Motion level | Bewegungsstufe | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.clock.run` | ui | breathing | atmet | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.clock.still` | ui | at rest | ruht | View 00 M1 manifestation (addendum v1.2.1) |
| `bench.field.f01` | ui | what connects | was verbunden ist | View 00 M1 field body arc label (short form; full term in layer.f01) |
| `bench.field.f02` | ui | what must hold | was gelten muss | View 00 M1 field body arc label (short form; full term in layer.f02) |
| `bench.field.f03` | ui | synthetic truth | erzeugt Wahrheit | View 00 M1 field body arc label (short form; full term in layer.f03) |
| `bench.field.f04` | ui | the only window | einziges Fenster | View 00 M1 field body arc label (short form; full term in layer.f04) |
| `bench.field.f05` | ui | from observations | aus Beobachtungen | View 00 M1 field body arc label (short form; full term in layer.f05) |
| `bench.field.f06` | ui | never decides | entscheidet nie | View 00 M1 field body arc label (short form; full term in layer.f06) |
| `bench.field.f07` | ui | you see & decide | sehen & entscheiden | View 00 M1 field body arc label (short form; full term in layer.f07) |
| `bench.demo` | ui | Demo · 80 sec | Demo · 80 Sek. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.pause` | ui | Pause demo | Demo anhalten | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.resume` | ui | Resume demo | Demo fortsetzen | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.stop` | ui | Stop demo | Demo beenden | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.1` | ui | One heart sets the beat. Information flows only along declared paths. | Ein Herz gibt den Takt. Information fließt nur auf deklarierten Wegen. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.2` | ui | Select an information packet: its partners in all three spaces resonate. | Ein Informationspaket auswählen: Seine Partner in allen drei Räumen schwingen mit. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.3` | ui | Every time step is a heartbeat. States change; values never move. | Jeder Zeitschritt ist ein Herzschlag. Zustände ändern sich, Werte bewegen sich nie. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.4` | ui | The engine only proposes. A human decides and opens the analytic view. | Die Engine schlägt nur vor. Ein Mensch entscheidet und öffnet die analytische Sicht. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.5` | ui | Exact fractions with numerator and denominator. No overall score. | Exakte Brüche mit Zähler und Nenner. Kein Gesamtscore. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.6` | ui | Topology: where a node sits and which relations carry it. | Topologie: wo ein Knoten sitzt und welche Relationen ihn tragen. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.7` | ui | One attribute, three spaces: reference, observed, reconstructed. | Ein Attribut, drei Räume: Referenz, Beobachtung, Rekonstruktion. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.demo.8` | ui | Back to the living organism: same experiment, same moment. | Zurück zum lebenden Organismus: dasselbe Experiment, derselbe Moment. | View 00 demo, 80 s inside the 180 s presentation (1:10–2:30) |
| `bench.lens.og` | ui | Organism intensity | Organismus-Intensität | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.heart` | ui | Heart | Herz | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.aura` | ui | Auras | Auren | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.impulse` | ui | Impulses | Impulse | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.rotation` | ui | Rotation | Rotation | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.cells` | ui | Cells | Zellen | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.lens.og.depth` | ui | Depth | Tiefe | View 00 calibration lens, organism intensity (addendum v1.3) |
| `bench.demo.stream` | ui | Demo time stream | Zeitstrom der Demo | View 00 (addendum v1.3.1) |
| `bench.coherence` | ui | Coherence r | Kohärenz r | View 00 (addendum v1.3.1) |
| `bench.coherence.rest` | ui | at rest | in Ruhe | View 00 (addendum v1.3.1) |
| `bench.coherence.locked` | ui | locked | eingerastet | View 00 (addendum v1.3.1) |
| `bench.lens.preset.studio` | ui | Studio | Studio | View 00 (addendum v1.3.1) |
| `bench.lens.preset.screen` | ui | Screen | Leinwand | View 00 (addendum v1.3.1) |
| `bench.lens.preset.calm` | ui | Calm | Ruhig | View 00 (addendum v1.3.1) |
| `bench.demo.phase.1` | ui | Organism | Organismus | View 00 (addendum v1.3.1) |
| `bench.demo.phase.2` | ui | Resonance | Resonanz | View 00 (addendum v1.3.1) |
| `bench.demo.phase.3` | ui | Time | Zeit | View 00 (addendum v1.3.1) |
| `bench.demo.phase.4` | ui | Decision | Entscheidung | View 00 (addendum v1.3.1) |
| `bench.demo.phase.5` | ui | Metrics | Metriken | View 00 (addendum v1.3.1) |
| `bench.demo.phase.6` | ui | Topology | Topologie | View 00 (addendum v1.3.1) |
| `bench.demo.phase.7` | ui | Relations | Relationen | View 00 (addendum v1.3.1) |
| `bench.demo.phase.8` | ui | Return | Rückkehr | View 00 (addendum v1.3.1) |
| `bench.demo.watch.1` | ui | Watch: the heartbeat, the ring of light, impulses on the lanes. | Achte auf: den Herzschlag, den Lichtring, die Impulse auf den Bahnen. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.2` | ui | Watch: the pointer selects node five, then node eight; lines run to the heart and the partners. | Achte auf: Der Zeiger wählt Knoten fünf, dann Knoten acht; Linien laufen zum Herz und zu den Partnern. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.3` | ui | Watch: the time spiral; every step sends a wave through the organism. | Achte auf: die Zeitspirale; jeder Schritt schickt eine Welle durch den Organismus. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.4` | ui | Watch: the pointer on Approve; the analytic view opens. | Achte auf: den Zeiger auf Freigeben; die analytische Sicht öffnet sich. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.5` | ui | Watch: distance and accuracy share one denominator. | Achte auf: Distanz und Genauigkeit teilen einen Nenner. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.6` | ui | Watch: node eight and its relations light up. | Achte auf: Knoten acht und seine Relationen leuchten auf. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.7` | ui | Watch: the row of node eight across the three spaces. | Achte auf: die Zeile von Knoten acht über die drei Räume. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.demo.watch.8` | ui | Watch: the pointer on Living organism; back to the heart. | Achte auf: den Zeiger auf Organismus; zurück zum Herz. | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read` | ui | Reading the motion | Bewegung lesen | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.1` | ui | Heartbeat — the system clock | Herzschlag — der Systemtakt | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.2` | ui | Light impulse — information flows | Lichtimpuls — Information fließt | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.3` | ui | Turning rings — reconstruction forward and inverse | Drehende Ringe — Rekonstruktion vorwärts und invers | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.4` | ui | Dark, slow breath — not observed | Dunkler, langsamer Atem — nicht beobachtet | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.5` | ui | Red double rings — a rule is violated | Rote Doppelringe — eine Regel ist verletzt | View 00 presentation legibility (addendum v1.3.1) |
| `bench.read.6` | ui | Red line — barrier; only the window lets light through | Rote Linie — Barriere; nur das Fenster lässt Licht durch | View 00 presentation legibility (addendum v1.3.1) |
| `bench.return` | ui | Living organism | Organismus | joint demo / bidirectional navigation (addendum v1.3.2) |
| `bench.field.title.f01` | ui | STRUCTURE | STRUKTUR | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f02` | ui | RULES | REGELN | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f03` | ui | SIMULATE | SIMULATION | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f04` | ui | OBSERVE | BEOBACHTEN | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f05` | ui | RECONSTRUCT | REKON-STRUKTION | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f06` | ui | EVALUATE | AUSWERTEN | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.field.title.f07` | ui | INTERFACE | SCHNITT-STELLE | View 00 field body function title inside the body (addendum v1.3.3 M7; hyphen = line break) |
| `bench.time.sub` | ui |  · one step, one heartbeat |  · ein Schritt, ein Herzschlag | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.process.sub` | ui |  · one run, in order |  · ein Lauf, in Folge | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.bridge.sub` | ui |  · truth vs. reconstruction |  · Wahrheit gegen Rekonstruktion | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.periphery.sub` | ui |  · the engine proposes, you decide |  · die Engine schlägt nur vor | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.status` | ui | rules broken: {v} · open decisions: {d} | Regelbrüche: {v} · offen: {d} | View 00 status line under the heart (addendum v1.3.3 M8) |
| `bench.rule.broken` | ui | Rule broken: {r} | Regel verletzt: {r} | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.organ.a.sub` | ui | the hidden truth — the engine never sees it | die verborgene Wahrheit — die Engine sieht sie nie | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.organ.o.sub` | ui | what the window lets through | was das Fenster durchlässt | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.organ.r.sub` | ui | what the engine infers from observations | was die Engine aus Beobachtungen erschließt | View 00 stage legibility (addendum v1.3.3 M7) |
| `bench.stage.definitions` | ui | Definitions | Definitionen | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.emulation` | ui | Emulation | Emulation | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.observation` | ui | Observation | Beobachtung | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.forward` | ui | Forward | Vorwärts | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.inverse` | ui | Inverse | Invers | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.merge` | ui | Merge | Abgleich | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.stability` | ui | Stability | Stabilität | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.evaluation` | ui | Evaluation | Evaluation | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `bench.stage.export` | ui | Export | Export | short stage name on the process arc of View 00 (addendum v1.2.1) |
| `focus.linked` | SEM-038 | Linked to selection | Mit Auswahl verknüpft | documented relation of the focused item (architecture v2.0.3, 04.4) |
| `focus.absent` | FOCUS_ABSENT | Selected item is not shown in this view | Ausgewähltes Element ist in dieser Ansicht nicht enthalten | Q.focus set but not present in the view (04.2) |
| `metric.bar` | RationalBar | {v} on a scale from 0 to 1 | {v} auf einer Skala von 0 bis 1 | accessible name of the optional 0–1 bar; repeats the exact fraction (03.9) |
| `metric.complement` | M01/M11 | Accuracy is the complement of distance on the same determined subset | Genauigkeit ist das Komplement der Distanz auf derselben bestimmten Teilmenge | static catalog note beside M01 and M11 (04.9); a term, no calculation |
| `delta` | SEM-023 | Change | Änderung |  |
| `exec` | SEM-032 | Execution status | Ausführungsstatus |  |
| `epi` | SEM-018 | Knowledge class | Wissensklasse |  |
| `term` | SEM-029 | Termination | Terminierung |  |
| `obs.continuity.sem` | SEM-030 | Source continuity | Quellenkontinuität |  |
| `cpl` | SEM-037 | Coupling | Kopplung |  |
| `demo` | SEM-033 | Demo | Demo |  |
| `demo.1` | DemoStep | Three states of one synthetic system, and a barrier between them | Drei Zustände eines synthetischen Systems und eine Barriere dazwischen | narration |
| `demo.2` | DemoStep | The reference changes; the observation window sees it | Der Referenzzustand ändert sich; das Beobachtungsfenster sieht es | narration |
| `demo.3` | DemoStep | What the observation cannot see stays honestly open | Was die Beobachtung nicht sieht, bleibt ehrlich offen | narration |
| `demo.4` | DemoStep | The engine fills gaps from observations alone, and we see where it differs | Die Engine füllt Lücken nur aus Beobachtungen, und wir sehen, wo sie abweicht | narration |
| `demo.5` | DemoStep | Two independent reconstruction paths, each with its own trace | Zwei unabhängige Rekonstruktionswege mit je eigenem Verlauf | narration |
| `demo.6` | DemoStep | Exact fractions, no overall score | Exakte Brüche, kein Gesamtwert | narration |
| `demo.7` | DemoStep | A recovery variant, approved by a human, measured against the baseline | Eine von einem Menschen freigegebene Wiederherstellungsvariante, gemessen am Ausgangsszenario | narration |
| `demo.8` | DemoStep | Everything is exportable and reproducible | Alles ist exportierbar und reproduzierbar | narration |
| `demo.v1` | deep path | How do you know the engine is blind? | Woher weiß man, dass die Engine blind ist? | deep-dive path |
| `demo.v2` | deep path | Are these real results? | Sind das echte Ergebnisse? | deep-dive path |
| `demo.v3` | deep path | How exact is the evaluation? | Wie exakt ist die Auswertung? | deep-dive path |
| `demo.v4` | deep path | What happens with recovery proposals? | Was passiert mit Wiederherstellungsvorschlägen? | deep-dive path |
| `demo.v5` | deep path | Where are the gaps? | Wo sind die Lücken? | deep-dive path |
| `authority.pending` | PENDING | Pending | Ausstehend | Decision3 |
| `s1.nav.label` | ui | Studios | Studios | studio navigation label |
| `s1.nav.studios` | ui | Studios | Studios | link from the analysis to the S1 studios |
| `s1.nav.analysis` | ui | Analysis | Analyse | back to the S0 analysis views |
| `s1.nav.data` | ui | Data | Daten | data studio |
| `s1.nav.ai` | ui | AI | KI | AI studio |
| `s1.nav.run` | ui | Run & series | Lauf & Reihe | run and series studio |
| `s1.step.data` | ui | Choose and freeze the data the run will see. | Daten wählen und einfrieren, die der Lauf sehen wird. | data studio purpose line |
| `s1.step.ai` | ui | Choose the AI and seal it into a binding. | KI wählen und als Bindung versiegeln. | AI studio purpose line |
| `s1.step.run` | ui | Plan, approve, run and compare. | Planen, freigeben, laufen lassen, vergleichen. | run studio purpose line |
| `s1.status.service` | ui | Service | Dienst | liveness of the backend |
| `s1.status.ready` | ui | Ready | Bereit | readiness ready |
| `s1.status.not_ready` | ui | Not ready | Nicht bereit | readiness not ready |
| `s1.status.no_vault` | ui | Secret store unavailable | Geheimnisspeicher nicht verfügbar | vault not available |
| `s1.status.interrupted` | ui | {n} jobs interrupted at start | {n} Aufträge beim Start unterbrochen | jobs interrupted on process start |
| `s1.token.label` | ui | Owner token | Eigentümer-Token | owner token input |
| `s1.token.remember` | ui | Keep for this tab | Für diesen Tab merken | store token in session storage |
| `s1.token.use` | ui | Use token | Token verwenden | apply token |
| `s1.token.set` | ui | Owner | Eigentümer | owner token present |
| `s1.token.clear` | ui | Sign out | Abmelden | forget the owner token |
| `s1.token.needed` | ui | The studios work with the owner token. | Die Studios arbeiten mit dem Eigentümer-Token. | token missing |
| `s1.loading` | ui | Loading… | Lädt… | pending read |
| `s1.schema_unavailable` | ui | Form not available | Formular nicht verfügbar | schema could not be read |
| `s1.form.unset` | ui | not set | nicht gesetzt | unset field (never filled with a default) |
| `s1.form.json_invalid` | ui | Not valid JSON | Kein gültiges JSON | json field parse error |
| `s1.save_revision` | ui | Save revision | Revision speichern | store a new revision |
| `s1.new_revision` | ui | New revision | Neue Revision | start the next revision from the latest |
| `s1.remove` | ui | Remove | Entfernen | remove from selection |
| `s1.to_run` | ui | To run & series | Zu Lauf & Reihe | hand over to the run studio |
| `s1.open_bench` | ui | Open organism | Organismus öffnen | open the living bench for an experiment |
| `s1.open_analysis` | ui | Open analysis | Analyse öffnen | open the S0 views for an experiment |
| `s1.rec.authenticate` | ui | Enter the owner token. | Eigentümer-Token eingeben. | recovery 401 |
| `s1.rec.approve` | ui | An owner approval is needed. | Eine Freigabe des Eigentümers ist nötig. | recovery 403 |
| `s1.rec.reload` | ui | Changed meanwhile – reload and try again. | Zwischenzeitlich geändert – neu laden und erneut versuchen. | recovery 409 |
| `s1.rec.reduce` | ui | Too large for a preview – reduce it. | Zu groß für eine Vorschau – verkleinern. | recovery 413 |
| `s1.rec.fix` | ui | Correct the marked field. | Das markierte Feld korrigieren. | recovery 422 |
| `s1.rec.credential` | ui | Provide a valid credential. | Gültige Zugangsdaten hinterlegen. | recovery 424 |
| `s1.rec.wait` | ui | Service not ready – try again shortly. | Dienst nicht bereit – gleich erneut versuchen. | recovery 503 |
| `s1.rec.not_found` | ui | Not found. | Nicht gefunden. | recovery 404 |
| `s1.rec.none` | ui | No further step offered. | Kein weiterer Schritt vorgesehen. | no recovery offered |
| `s1.rec.not_sent` | ui | Not sent | Nicht gesendet | reconcile MARK_NOT_SENT |
| `s1.rec.resend` | ui | Allow resend | Erneutes Senden erlauben | reconcile AUTHORIZE_RESEND |
| `s1.rec.abandon` | ui | Abandon | Aufgeben | reconcile ABANDON |
| `s1.ai.catalog` | ui | Building blocks | Bausteine | AI building blocks |
| `s1.ai.providers` | ui | Providers | Anbieter | tab |
| `s1.ai.credentials` | ui | Credentials | Zugangsdaten | tab |
| `s1.ai.models` | ui | Models | Modelle | tab |
| `s1.ai.parameters` | ui | Parameters | Parameter | tab |
| `s1.ai.profiles` | ui | Profiles | Profile | tab |
| `s1.ai.presets` | ui | Start from | Ausgehend von | presets fill the form; every value stays editable |
| `s1.ai.probe` | ui | Check | Prüfen | probe the provider |
| `s1.ai.models_listed` | ui | {n} models listed | {n} Modelle gelistet | probe model list size |
| `s1.ai.customer_data` | ui | Customer data | Kundendaten | customer data release of the provider |
| `s1.ai.customer_on` | ui | Customer data released | Kundendaten freigegeben | provider allows customer data |
| `s1.ai.customer_off` | ui | Synthetic data only | Nur synthetische Daten | provider blocks customer data |
| `s1.ai.store_secret` | ui | Store in vault | Im Tresor ablegen | create credential |
| `s1.ai.secret_note` | ui | The secret goes straight into the vault and is never shown again. | Das Geheimnis geht direkt in den Tresor und wird nie wieder angezeigt. | secret handling |
| `s1.ai.new_secret` | ui | New secret | Neues Geheimnis | rotation input |
| `s1.ai.rotate` | ui | Rotate | Rotieren | rotate credential |
| `s1.ai.revoke` | ui | Revoke | Widerrufen | revoke credential |
| `s1.ai.params_unset` | ui | Only the values you set are sent. | Nur gesetzte Werte werden gesendet. | unset parameters stay unset |
| `s1.ai.binding` | ui | Binding | Bindung | sealed binding section |
| `s1.ai.seal` | ui | Seal binding | Bindung versiegeln | create binding |
| `s1.ai.sealed` | ui | Sealed | Versiegelt | binding sealed |
| `s1.ai.r0` | ui | Parts complete | Bausteine vollständig | readiness R0 |
| `s1.ai.r1` | ui | Credential | Zugangsdaten | readiness R1 |
| `s1.ai.r2` | ui | Profile and contract | Profil und Vertrag | readiness R2 |
| `s1.ai.r3` | ui | Run approval | Laufreigabe | readiness R3 |
| `s1.ai.r4` | ui | Endpoint reachable | Endpunkt erreichbar | readiness R4 |
| `s1.data.way_a` | ui | Own data | Eigene Daten | way A: customer source |
| `s1.data.way_b` | ui | Definition library | Definitionsbibliothek | way B: library |
| `s1.data.selection` | ui | Selection | Auswahl | chosen definitions |
| `s1.data.file` | ui | File | Datei | upload file |
| `s1.data.upload` | ui | Upload | Hochladen | create source |
| `s1.data.source` | ui | Source | Quelle | source picker |
| `s1.data.mapping` | ui | Mapping | Zuordnung | mapping picker |
| `s1.data.preview_mapping` | ui | Preview mapping | Zuordnung vorschauen | mapping preview |
| `s1.data.previewing` | ui | Preview is being computed… | Vorschau wird berechnet… | pending preview |
| `s1.data.intake` | ui | Take in | Übernehmen | start intake |
| `s1.data.derive_hint` | ui | Start from a fixture, an earlier revision or your own content. | Aus einer Vorlage, einer früheren Revision oder eigenem Inhalt beginnen. | definition creation hint |
| `s1.data.create` | ui | Create definition | Definition anlegen | create definition |
| `s1.data.choose` | ui | Choose | Wählen | select revision |
| `s1.data.validate` | ui | Validate | Prüfen | validate definition |
| `s1.data.validating` | ui | Validation running… | Prüfung läuft… | pending validation |
| `s1.data.freeze` | ui | Freeze | Einfrieren | freeze revision |
| `s1.data.retire` | ui | Retire | Zurückziehen | retire revision |
| `s1.data.theta` | ui | Preview observation | Beobachtung vorschauen | theta preview |
| `s1.data.theta_pending` | ui | Observation preview is being computed… | Beobachtungsvorschau wird berechnet… | pending theta preview |
| `s1.data.limits` | ui | Preview limit: {nodes} nodes · {ticks} ticks | Vorschaugrenze: {nodes} Knoten · {ticks} Ticks | server preview limits |
| `s1.data.visible_nodes` | ui | Visible nodes | Sichtbare Knoten | theta |
| `s1.data.observable_attributes` | ui | Observable attributes | Beobachtbare Attribute | theta |
| `s1.data.target_validity` | ui | Target | Zielbild | theta target validity |
| `s1.data.tick` | ui | Tick | Tick | column |
| `s1.data.known` | ui | Known | Bekannt | column |
| `s1.data.unknown` | ui | Unknown | Unbekannt | column |
| `s1.data.na` | ui | Not applicable | Nicht anwendbar | column |
| `s1.data.bundle` | ui | Context | Kontext | bundle availability |
| `s1.data.m06` | ui | Observed share | Beobachteter Anteil | m06 projection |
| `s1.data.snapshot` | ui | Freeze dataset | Datensatz einfrieren | create snapshot |
| `s1.data.snapshotting` | ui | Dataset is being frozen… | Datensatz wird eingefroren… | pending snapshot |
| `s1.data.snapshot_frozen` | ui | Dataset frozen | Datensatz eingefroren | snapshot present |
| `s1.run.step_config` | ui | 1 · Configuration | 1 · Konfiguration | section |
| `s1.run.step_series` | ui | 2 · Series | 2 · Reihe | section |
| `s1.run.step_approve` | ui | 3 · Check and approve | 3 · Prüfen und freigeben | section |
| `s1.run.step_monitor` | ui | 4 · Run | 4 · Lauf | section |
| `s1.run.step_compare` | ui | 5 · Comparison | 5 · Vergleich | section |
| `s1.run.snapshot` | ui | Dataset | Datensatz | chosen snapshot |
| `s1.run.need_snapshot` | ui | Choose a dataset first | Zuerst einen Datensatz wählen | link to data studio |
| `s1.run.need_binding` | ui | Seal an AI binding | Eine KI-Bindung versiegeln | link to AI studio |
| `s1.run.no_binding` | ui | No AI (stored results) | Ohne KI (gespeicherte Ergebnisse) | fixture adapter |
| `s1.run.all_ticks` | ui | all ticks | alle Ticks | sweep ticks unset |
| `s1.run.stability_off` | ui | off | aus | stability tick unset |
| `s1.run.save_config` | ui | Save configuration | Konfiguration speichern | create config |
| `s1.run.replicates` | ui | {n} repeats | {n} Wiederholungen | replicate preset |
| `s1.run.plan_series` | ui | Plan series | Reihe planen | create series |
| `s1.run.cells` | ui | {n} cells | {n} Zellen | cell count from the server |
| `s1.run.preflight` | ui | Check plan | Plan prüfen | preflight / estimate |
| `s1.run.checking` | ui | Plan is being checked… | Plan wird geprüft… | pending preflight |
| `s1.run.planned_calls` | ui | Planned calls | Geplante Aufrufe | estimate |
| `s1.run.max_calls` | ui | At most, with retries | Höchstens, mit Wiederholungen | estimate |
| `s1.run.in_tokens` | ui | Input tokens at most | Eingabe-Token höchstens | estimate |
| `s1.run.out_tokens` | ui | Output tokens at most | Ausgabe-Token höchstens | estimate |
| `s1.run.customer_release` | ui | I release customer data for this run. | Ich gebe Kundendaten für diesen Lauf frei. | approval customer data |
| `s1.run.approve` | ui | Approve | Freigeben | approval APPROVED |
| `s1.run.reject` | ui | Reject | Ablehnen | approval REJECTED |
| `s1.run.approved` | ui | Owner decision | Entscheidung des Eigentümers | approval stored |
| `s1.run.start` | ui | Start | Starten | start run |
| `s1.run.cancel` | ui | Cancel | Abbrechen | cancel subject |
| `s1.run.resume` | ui | Resume | Fortsetzen | resume interrupted job |
| `s1.run.calls` | ui | Calls | Aufrufe | call protocol |
| `s1.run.open_cell` | ui | Details | Details | open one cell |
| `s1.run.completed` | ui | Completed | Abgeschlossen | run state |
| `s1.run.partial` | ui | Partial | Teilweise | run state |
| `s1.run.running` | ui | Running | Läuft | run state |
| `s1.run.queued` | ui | Waiting | Wartet | run state |
| `s1.run.sent_unknown` | ui | Sent? unknown | Gesendet? unbekannt | dispatch outcome unknown |
| `s1.run.interrupted` | ui | Interrupted | Unterbrochen | run state |
| `s1.run.cancelled` | ui | Cancelled | Abgebrochen | run state |
| `s1.run.failed` | ui | Failed | Fehlgeschlagen | run state |
| `s1.run.blocked` | ui | Blocked | Blockiert | run state |
| `s1.run.na` | ui | Not applicable | Nicht anwendbar | run state |
| `s1.run.unknown` | ui | Unknown state | Unbekannter Zustand | unmapped state |
| `s1.cmp.no_ranking` | ui | Pairs side by side – no ranking. | Paare nebeneinander – keine Rangfolge. | comparison rule |
| `s1.cmp.metric` | ui | Metric | Kennzahl | column |
| `s1.cmp.pair` | ui | Pair | Paar | column |
| `s1.cmp.controlled` | ui | Controlled | Kontrolliert | column |
| `s1.cmp.identity` | ui | Identity | Identität | column |
| `s1.cmp.left` | ui | Left | Links | column |
| `s1.cmp.right` | ui | Right | Rechts | column |
| `s1.cmp.state` | ui | State comparison | Zustandsvergleich | column |
| `s1.cmp.numeric` | ui | Difference | Differenz | column |
| `s1.sem.dispatch` | ui | Send outcome unknown | Sendeergebnis unbekannt | SEM-041 |
| `s1.sem.maturity` | ui | Maturity | Reifegrad | SEM-042 |
| `s1.sem.origin` | ui | Origin | Herkunft | SEM-043 |
| `s1.sem.preview` | ui | Preview | Vorschau | SEM-044 |
| `s1.sem.absent` | ui | Not evaluable | Nicht auswertbar | SEM-045 |
| `s1.sem.m10` | ui | Repeat evidence | Wiederholungsnachweis | SEM-046 |
| `s1.sem.owner` | ui | Owner decision | Entscheidung des Eigentümers | SEM-047 |
| `s1.sem.run` | ui | Run state | Laufzustand | SEM-048 |
| `s1.mat.draft` | ui | Draft | Entwurf | maturity |
| `s1.mat.valid` | ui | Valid | Gültig | maturity |
| `s1.mat.review` | ui | Needs review | Zu prüfen | maturity |
| `s1.mat.invalid` | ui | Invalid | Ungültig | maturity |
| `s1.mat.frozen` | ui | Frozen | Eingefroren | maturity |
| `s1.mat.stale` | ui | Outdated | Veraltet | maturity |
| `s1.mat.retired` | ui | Retired | Zurückgezogen | maturity |
| `s1.origin.customer` | ui | Customer data | Kundendaten | dataset origin |
| `s1.origin.synthetic` | ui | Synthetic | Synthetisch | dataset origin |
| `s1.absent.zero_den` | ui | No basis (0) | Keine Basis (0) | zero denominator |
| `s1.absent.missing` | ui | Missing | Fehlt | value missing |
| `s1.absent.not_planned` | ui | Not planned | Nicht geplant | not planned |
| `s1.m10.eligible` | ui | Repeat evidence | Wiederholung belegt | eligibility |
| `s1.m10.static` | ui | Static case | Statischer Fall | eligibility |
| `s1.m10.legacy` | ui | Earlier run | Früherer Lauf | eligibility |
| `s1.m10.not` | ui | No repeat evidence | Keine Wiederholung | eligibility |
| `s1.f.label` | ui | Label | Bezeichnung | field |
| `s1.f.id` | ui | Existing id (new revision) | Bestehende ID (neue Revision) | field |
| `s1.f.family_id` | ui | Interface family | Schnittstellenfamilie | field |
| `s1.f.endpoint` | ui | Endpoint | Endpunkt | field |
| `s1.f.endpoint_class` | ui | Endpoint class | Endpunktklasse | field |
| `s1.f.auth_scheme` | ui | Authentication | Authentifizierung | field |
| `s1.f.auth_header_name` | ui | Header name | Header-Name | field |
| `s1.f.settings` | ui | Settings | Einstellungen | field |
| `s1.f.customer_data_allowed` | ui | Customer data allowed | Kundendaten erlaubt | field |
| `s1.f.rate_limit_rpm` | ui | Requests per minute | Anfragen pro Minute | field |
| `s1.f.rate_limit_tpm` | ui | Tokens per minute | Token pro Minute | field |
| `s1.f.provider` | ui | Provider | Anbieter | field |
| `s1.f.model` | ui | Model | Modell | field |
| `s1.f.model_id` | ui | Model id | Modell-ID | field |
| `s1.f.pinning` | ui | Pinning | Festlegung | field |
| `s1.f.context_window_tokens` | ui | Context window (tokens) | Kontextfenster (Token) | field |
| `s1.f.max_output_tokens` | ui | Max. output tokens | Max. Ausgabe-Token | field |
| `s1.f.context_bound` | ui | Context bound | Kontextgrenze | field |
| `s1.f.values` | ui | Values | Werte | field |
| `s1.f.parameters` | ui | Parameters | Parameter | field |
| `s1.f.profile` | ui | Profile | Profil | field |
| `s1.f.credential` | ui | Credential | Zugangsdaten | field |
| `s1.f.alias` | ui | Alias | Alias | field |
| `s1.f.secret` | ui | Secret | Geheimnis | field |
| `s1.f.purpose` | ui | Purpose | Zweck | field |
| `s1.f.forward_instructions` | ui | Instruction forward | Anweisung vorwärts | field |
| `s1.f.inverse_instructions` | ui | Instruction inverse | Anweisung invers | field |
| `s1.f.format` | ui | Format | Format | field |
| `s1.f.origin` | ui | Origin | Herkunft | field |
| `s1.f.kind` | ui | Kind | Art | field |
| `s1.f.payload` | ui | Content | Inhalt | field |
| `s1.f.derive_from_fixture` | ui | From fixture | Aus Vorlage | field |
| `s1.f.derive_from_revision` | ui | From revision | Aus Revision | field |
| `s1.f.library_id` | ui | Library id | Bibliotheks-ID | field |
| `s1.f.source_format` | ui | Source format | Quellformat | field |
| `s1.f.targets` | ui | Targets | Ziele | field |
| `s1.f.collections` | ui | Collections | Sammlungen | field |
| `s1.f.scalars` | ui | Single values | Einzelwerte | field |
| `s1.f.unmapped_policy` | ui | Unmapped fields | Nicht zugeordnete Felder | field |
| `s1.f.binding` | ui | AI binding | KI-Bindung | field |
| `s1.f.sweep_ticks` | ui | Reconstruction ticks | Rekonstruktions-Ticks | field |
| `s1.f.stability_tick` | ui | Repeat tick | Wiederholungs-Tick | field |
| `s1.f.max_calls` | ui | Max. calls | Max. Aufrufe | field |
| `s1.f.max_output_tokens_total` | ui | Max. output tokens total | Max. Ausgabe-Token gesamt | field |
| `s1.f.rationale` | ui | Rationale | Begründung | field |
| `s1.f.note` | ui | Note | Notiz | field |
| `s1.sem.verdict_ok` | ui | Holds | Trifft zu | SEM-049 |
| `s1.sem.verdict_partial` | ui | Holds in part | Trifft teilweise zu | SEM-050 |
| `s1.sem.verdict_halt` | ui | Does not hold | Trifft nicht zu | SEM-051 |
| `s1.sem.verdict_unknown` | ui | Unknown | Unbekannt | SEM-052 |
| `s1.sem.verdict_na` | ui | Not applicable | Nicht zutreffend | SEM-056 |
| `s1.sem.studio_data` | ui | Data studio | Daten-Studio | SEM-053 |
| `s1.sem.studio_ai` | ui | AI studio | KI-Studio | SEM-054 |
| `s1.sem.studio_run` | ui | Run studio | Lauf-Studio | SEM-055 |
| `s1.ref.show` | ui | Show full reference | Vollständige Referenz zeigen | hash toggle |
| `s1.ref.hide` | ui | Shorten reference | Referenz kürzen | hash toggle |
| `s1.cmp.legend` | ui | Reading the signs | Die Zeichen lesen | comparison legend title |
| `s1.cmp.key` | ui | Measurement key | Messschlüssel | planned ticks, hypothesis policy and selection rule of the compared metric |
| `s1.cmp.values` | ui | Left · right | Links · rechts | comparison column |
| `s1.cmp.verdicts` | ui | Controlled · identity · state · number | Kontrolliert · Identität · Zustand · Zahl | comparison column |
| `s1.e.ready.ready` | READY | Ready | Bereit | server value ready.READY in the studios |
| `s1.e.ready.not_ready` | NOT_READY | Not ready | Nicht bereit | server value ready.NOT_READY in the studios |
| `s1.e.ready.not_evaluated` | NOT_EVALUATED | Not evaluated | Nicht ausgewertet | server value ready.NOT_EVALUATED in the studios |
| `s1.e.ready.unknown` | UNKNOWN | Unknown | Unbekannt | server value ready.UNKNOWN in the studios |
| `s1.e.controlled.match` | MATCH | Controlled | Kontrolliert | server value controlled.MATCH in the studios |
| `s1.e.controlled.mismatch` | MISMATCH | Not controlled | Nicht kontrolliert | server value controlled.MISMATCH in the studios |
| `s1.e.controlled.unverified` | UNVERIFIED | Control unverified | Kontrolle ungeprüft | server value controlled.UNVERIFIED in the studios |
| `s1.e.identity.sufficient` | SUFFICIENT | Identity sufficient | Identität ausreichend | server value identity.SUFFICIENT in the studios |
| `s1.e.identity.reported_only` | REPORTED_ONLY | Identity reported only | Identität nur gemeldet | server value identity.REPORTED_ONLY in the studios |
| `s1.e.identity.mismatch` | MISMATCH | Identity differs | Identität abweichend | server value identity.MISMATCH in the studios |
| `s1.e.identity.unknown` | UNKNOWN | Identity unknown | Identität unbekannt | server value identity.UNKNOWN in the studios |
| `s1.e.scmp.comparable` | COMPARABLE | States comparable | Zustände vergleichbar | server value scmp.COMPARABLE in the studios |
| `s1.e.scmp.descriptive_only` | DESCRIPTIVE_ONLY | Descriptive only | Nur beschreibend | server value scmp.DESCRIPTIVE_ONLY in the studios |
| `s1.e.scmp.not_comparable` | NOT_COMPARABLE | Not comparable | Nicht vergleichbar | server value scmp.NOT_COMPARABLE in the studios |
| `s1.e.scmp.unverified` | UNVERIFIED | Unverified | Ungeprüft | server value scmp.UNVERIFIED in the studios |
| `s1.e.ncmp.evaluable` | EVALUABLE | Difference evaluable | Differenz auswertbar | server value ncmp.EVALUABLE in the studios |
| `s1.e.ncmp.descriptive_only` | DESCRIPTIVE_ONLY | Descriptive only | Nur beschreibend | server value ncmp.DESCRIPTIVE_ONLY in the studios |
| `s1.e.ncmp.not_comparable` | NOT_COMPARABLE | Not comparable | Nicht vergleichbar | server value ncmp.NOT_COMPARABLE in the studios |
| `s1.e.ncmp.not_evaluable` | NOT_EVALUABLE | Not evaluable | Nicht auswertbar | server value ncmp.NOT_EVALUABLE in the studios |
| `s1.e.ncmp.unverified` | UNVERIFIED | Unverified | Ungeprüft | server value ncmp.UNVERIFIED in the studios |
| `s1.e.bound.comparable` | COMPARABLE | At most comparable | Höchstens vergleichbar | server value bound.COMPARABLE in the studios |
| `s1.e.bound.descriptive_only` | DESCRIPTIVE_ONLY | At most descriptive | Höchstens beschreibend | server value bound.DESCRIPTIVE_ONLY in the studios |
| `s1.e.realization.unverified` | UNVERIFIED | Realization not yet verified | Ausführung noch nicht geprüft | server value realization.UNVERIFIED in the studios |
| `s1.e.validity.valid` | VALID | Valid | Gültig | server value validity.VALID in the studios |
| `s1.e.validity.invalid` | INVALID | Invalid | Ungültig | server value validity.INVALID in the studios |
| `s1.e.validity.not_applicable` | NOT_APPLICABLE | No target | Kein Zielbild | server value validity.NOT_APPLICABLE in the studios |
| `s1.e.bundle.available` | AVAILABLE | Context complete | Kontext vollständig | server value bundle.AVAILABLE in the studios |
| `s1.e.bundle.context_incomplete` | CONTEXT_INCOMPLETE | Context incomplete | Kontext unvollständig | server value bundle.CONTEXT_INCOMPLETE in the studios |
| `s1.e.cred.active` | ACTIVE | Active | Aktiv | server value cred.ACTIVE in the studios |
| `s1.e.cred.pending` | PENDING | Pending | Ausstehend | server value cred.PENDING in the studios |
| `s1.e.cred.revoked` | REVOKED | Revoked | Widerrufen | server value cred.REVOKED in the studios |
| `s1.e.call.prepared` | PREPARED | Prepared | Vorbereitet | server value call.PREPARED in the studios |
| `s1.e.call.dispatch_intent` | DISPATCH_INTENT | About to send | Wird gesendet | server value call.DISPATCH_INTENT in the studios |
| `s1.e.call.sent_confirmed` | SENT_CONFIRMED | Sent | Gesendet | server value call.SENT_CONFIRMED in the studios |
| `s1.e.call.response_captured` | RESPONSE_CAPTURED | Answer received | Antwort erhalten | server value call.RESPONSE_CAPTURED in the studios |
| `s1.e.call.not_sent_confirmed` | NOT_SENT_CONFIRMED | Not sent | Nicht gesendet | server value call.NOT_SENT_CONFIRMED in the studios |
| `s1.e.call.not_sent_guard` | NOT_SENT_GUARD | Held back by a guard | Von einer Schranke zurückgehalten | server value call.NOT_SENT_GUARD in the studios |
| `s1.e.call.sent_unknown` | SENT_UNKNOWN | Sent? unknown | Gesendet? unbekannt | server value call.SENT_UNKNOWN in the studios |
| `s1.e.call.terminal_error` | TERMINAL_ERROR | Error | Fehler | server value call.TERMINAL_ERROR in the studios |
| `s1.e.intake.created` | CREATED | Created | Angelegt | server value intake.CREATED in the studios |
| `s1.e.intake.uploaded` | UPLOADED | Uploaded | Hochgeladen | server value intake.UPLOADED in the studios |
| `s1.e.intake.parsed` | PARSED | Read | Gelesen | server value intake.PARSED in the studios |
| `s1.e.intake.mapped` | MAPPED | Mapped | Zugeordnet | server value intake.MAPPED in the studios |
| `s1.e.intake.validated` | VALIDATED | Validated | Geprüft | server value intake.VALIDATED in the studios |
| `s1.e.intake.definitions_created` | DEFINITIONS_CREATED | Definitions created | Definitionen angelegt | server value intake.DEFINITIONS_CREATED in the studios |
| `s1.e.intake.cancelled` | CANCELLED | Cancelled | Abgebrochen | server value intake.CANCELLED in the studios |
| `s1.e.intake.failed` | FAILED | Failed | Fehlgeschlagen | server value intake.FAILED in the studios |
| `s1.e.disposition.mapped` | MAPPED | Mapped | Zugeordnet | server value disposition.MAPPED in the studios |
| `s1.e.disposition.lossy_declared` | LOSSY_DECLARED | Mapped, declared lossy | Zugeordnet, verlustbehaftet erklärt | server value disposition.LOSSY_DECLARED in the studios |
| `s1.e.disposition.ambiguous` | AMBIGUOUS | Ambiguous | Mehrdeutig | server value disposition.AMBIGUOUS in the studios |
| `s1.e.disposition.context_incomplete` | CONTEXT_INCOMPLETE | Context incomplete | Kontext unvollständig | server value disposition.CONTEXT_INCOMPLETE in the studios |
| `s1.e.disposition.unmapped` | UNMAPPED | Not mapped | Nicht zugeordnet | server value disposition.UNMAPPED in the studios |
| `s1.e.disposition.input_missing` | INPUT_MISSING | Input missing | Eingabe fehlt | server value disposition.INPUT_MISSING in the studios |
| `s1.e.disposition.excluded` | EXCLUDED | Excluded | Ausgeschlossen | server value disposition.EXCLUDED in the studios |
| `s1.e.axis.model` | MODEL | Model | Modell | server value axis.MODEL in the studios |
| `s1.e.axis.profile` | PROFILE | Profile | Profil | server value axis.PROFILE in the studios |
| `s1.e.axis.theta` | THETA | Observation | Beobachtung | server value axis.THETA in the studios |
| `s1.e.axis.replicate` | REPLICATE | Repeat | Wiederholung | server value axis.REPLICATE in the studios |
| `s1.e.kind.topology` | TOPOLOGY | Topology | Topologie | server value kind.TOPOLOGY in the studios |
| `s1.e.kind.governance` | GOVERNANCE | Rules & roles | Regeln & Rollen | server value kind.GOVERNANCE in the studios |
| `s1.e.kind.scenario` | SCENARIO | Scenario | Szenario | server value kind.SCENARIO in the studios |
| `s1.e.kind.annotations` | ANNOTATIONS | Annotations | Annotationen | server value kind.ANNOTATIONS in the studios |
| `s1.e.kind.observation_config` | OBSERVATION_CONFIG | Observation setup | Beobachtungseinstellung | server value kind.OBSERVATION_CONFIG in the studios |
| `s1.e.kind.target` | TARGET | Target | Zielbild | server value kind.TARGET in the studios |
| `s1.e.kind.weight_set` | WEIGHT_SET | Weights | Gewichte | server value kind.WEIGHT_SET in the studios |
| `s1.e.derivation.authored` | AUTHORED | Own content | Eigener Inhalt | server value derivation.AUTHORED in the studios |
| `s1.e.derivation.from_fixture` | FROM_FIXTURE | From fixture | Aus Vorlage | server value derivation.FROM_FIXTURE in the studios |
| `s1.e.derivation.from_mapping` | FROM_MAPPING | From mapping | Aus Zuordnung | server value derivation.FROM_MAPPING in the studios |
| `s1.e.derivation.from_revision` | FROM_REVISION | From revision | Aus Revision | server value derivation.FROM_REVISION in the studios |
| `s1.e.derivation.from_snapshot` | FROM_SNAPSHOT | From dataset | Aus Datensatz | server value derivation.FROM_SNAPSHOT in the studios |
| `s1.e.binding.ref` | REF | refers to | verweist auf | server value binding.REF in the studios |
| `s1.e.binding.val` | VAL | checked against | geprüft gegen | server value binding.VAL in the studios |
| `s1.e.pinning.pinned` | PINNED | Pinned | Festgelegt | server value pinning.PINNED in the studios |
| `s1.e.pinning.alias` | ALIAS | Alias | Alias | server value pinning.ALIAS in the studios |
| `s1.e.pinning.unknown` | UNKNOWN | Not stated | Nicht angegeben | server value pinning.UNKNOWN in the studios |
| `s1.e.policy.omit_optional_display_labels` | OMIT_OPTIONAL_DISPLAY_LABELS | Without display labels | Ohne Anzeigenamen | server value policy.OMIT_OPTIONAL_DISPLAY_LABELS in the studios |
| `s1.e.policy.full_public_declaration` | FULL_PUBLIC_DECLARATION | Full declaration | Vollständige Angabe | server value policy.FULL_PUBLIC_DECLARATION in the studios |
