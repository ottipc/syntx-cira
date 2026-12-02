# SYNTX_CIRA_S1_2_AND_S1_3_ARCHITECTURE_v1.0

| | |
|---|---|
| **Gegenstand** | Konsolidierte Implementierungsarchitektur für **S₁.2 (Configuration & Interaction Architecture)** und **S₁.3 (Neurovisual Manifestation Architecture)** auf dem `F07`-Frontend |
| **Backend-Basis (abgeschlossen)** | `SYNTX_CIRA_S1_1_IMPLEMENTATION_ARCHITECTURE_v1.1` + `S₁.1 Konsolidierungsbericht` (Branch `s1/p6-consolidation` @ `d877841`, 376 Backend-Tests + 3/3 Abnahmeszenarien `S1T-ACC-01..03` bestanden) |
| **Baseline S₀ (unverändert)** | `SYNTX_CIRA_SYSTEM_FIELD_MASTER_ARCHITECTURE_v2.0.0` (Freeze 2026-11-30, `main` @ `42f352f` / Pin O `c1affe4` / Pin V `3f20dd0`) — strikt eingefroren |
| **Leitbild** | Schlanke, intuitive Oberfläche für generische Datenauswahl, generische KI-Auswahl, Rekonstruktion und Auswertung unter voller Erhaltung der neurovisuellen Identität (`Semiontik`, `Living Organism`, `180s`-Demo-Tauglichkeit). **Keine neuen Backend-Funktionen.** |
| **Autor** | Gemini (System Field Engineering · Verantwortungsbereich `S₁.2` & `S₁.3`) mit GPT & OB |
| **Stand** | `v1.0` · 2026-12-02 · `READY FOR IMPLEMENTATION (CLAUDE) · S₀ FROZEN` |

---

## 00 · Leitplanken & Die vier Integrationspunkte (`I-1` bis `I-4`)

### 00.1 Unveränderliche Systemgrenzen

1. **`S₀` bleibt unangetastet:** Die 11 analytischen Views (`VIEW_IDS`), `LivingBench` (`/bench/living/<exp>`), die Bewegungsgrammatik auf `S₀` (`clock.ts`, `grammar.ts`), der Messkern `M01–M11` und die 24 `S₀`-Routen bleiben unverändert.
2. **Kein Backend-Scope-Zuwachs:** Das Frontend nutzt ausschließlich die **59 verabschiedeten `/s1`-Operationen** (`v1.1 § 14.2`) sowie die bestehenden `S₀`-Endpunkte (`v1.1 § 14.4`).
3. **Rechenfreiheit im Client (`INV-24`, `MI-02`):** Im Browser finden keine fachlichen Berechnungen, Gewichtssummen, Token-Schätzungen, Differenzen oder Status-Aggregationen statt. Alle Werte, Brüche, Zählungen und Vorschauen kommen fertig aus Backend-Projektionen.
4. **180-Sekunden-Demonstrationsfähigkeit:** Der vollständige Arbeitsfluss (*Daten-Snapshot wählen $\rightarrow$ KI-Bindung wählen $\rightarrow$ Lauf genehmigen & starten $\rightarrow$ Rekonstruktion & Paarvergleich auswerten*) ist ohne Umwege über maximal vier Klick-Stationen in unter 180 Sekunden vorführbar.

### 00.2 Verankerung der vier Integrationspunkte aus dem `S₁.1`-Konsolidierungsbericht

| Punkt | Backend-Befund (`S₁.1` Konsolidierungsbericht) | Verbindliche Umsetzung in `S₁.2` (Interaktion) & `S₁.3` (Manifestation) |
|---|---|---|
| **`I-1` · Slot-genaue Status-Ehrlichkeit (`PARTIAL` vs. `BLOCKED`)** | In `S1T-ACC-03` (Kundenlauf ohne Freigabe) laufen `EMULATION` und `OBSERVATION` lokal durch (`COMPLETED`), während alle Modell-Slots (`FORWARD`/`INVERSE`) mit `CUSTOMER_DATA_NOT_ALLOWED` blockieren (`0` versendet). Nach `v1.1 § 11.1` ergibt das den Gesamtstatus **`PARTIAL`** (`Befund #1`, `Kritisch #1`). | `S₁.2` zeigt bei `PARTIAL` immer die disjunkte **Slot-Partition** (`local COMPLETED` vs. `model BLOCKED` + `ErrorRecord`-Grund). `S₁.3` ersetzt die `S₀`-Mehrdeutigkeit (`rhythmOf`: `COMPLETED == PARTIAL`) in den `S₁`-Studios durch eine **injektive 7-Zustands-Rhythmus- und Zeichenkodierung** (`03.2`). |
| **`I-2` · Betriebs-Readiness (`/readiness` #59), Auth & Neustart-Verhalten** | `GET /readiness` (#59) meldet `200` nur bei `Store ∧ Tresor ∧ Worker` und `503` im reinen `S₀`-Setup (`Befund #6`, `Kritisch #6`). Job-Ergebnisse nach `202` liegen im In-Memory-Cache (max. 1000, überleben keinen Container-Neustart; CAS-Artefakte und Tresor bleiben erhalten, `Kritisch #5`). | `S₁.2` prüft `GET /readiness` beim Eintritt in die Studios (degradiert gracefully auf `S₀`-Lesemodus bei `503`), hält das Owner-Token im flüchtigen Session-Speicher (`401`-Interceptor) und liest nach einem Neustart den Zustand direkt aus den persistierten CAS-Endpunkten (`/status`, `/attestation`, `/exec/calls`, `/exec/jobs`). |
| **`I-3` · Strenge Sendeschranken, `SENT_UNKNOWN` & Vorschaugrenzen** | `Θ`-Vorschauen sind standardmäßig auf **`1000 Knoten × 50 Ticks`** begrenzt (`T-5`, `O-2`). Kundenläufe (`origin = CUSTOMER`) werden ohne `provider.customer_data_allowed = true` und `approval.customer_data = true` am Guard blockiert (`08.3`, `O-4`). Unsichere Versände (`SENT_UNKNOWN`) blockieren den Slot bis zum Owner-Abgleich (`13.5`). | `S₁.2` blendet bei `ThetaPreview` die aktiven Grenzen (`limits`) ein, sperrt den `customer_data`-Schalter im Genehmigungsdialog, wenn der Provider `customer_data_allowed = false` meldet, und erzwingt für `SENT_UNKNOWN` einen expliziten Reconcile-Dialog (`MARK_NOT_SENT`, `AUTHORIZE_RESEND`, `ABANDON`). `S₁.3` trennt `PreviewEnvelope` (`not_a_permit`) und `SENT_UNKNOWN` visuell strikt von Messwerten. |
| **`I-4` · Generische Schema-Formulare & `S₀`-Kontinuität** | Alle Formulare werden aus `GET /s1/schemas` (`x-cira-ui`, `x-cira-time-domain`) erzeugt (`14.3`, `INV-24`). `POST /experiments` lehnt `adapter=LIVE` mit `422` ab; S₁-Experimente verbieten Legacy-Export (`422`), verlinken aber über ihre `experiment_id` direkt in die unveränderten `S₀`-Sichten (`10.1`, `14.4`). | `S₁.2` kapselt alle `/s1`-Formulare in einer einzigen `SchemaFormEngine` ohne fest verdrahtete Provider-/Parameter-/Transform-Listen und bietet an jeder Experimentzelle den direkten **1-Klick-Sprung** in `LivingBench` (`/bench/living/<id>`) und die 11 `S₀`-Views. |

---

## Teil I · `S₁.2` Configuration & Interaction Architecture

### 01 · Gesamtnavigation & Global Shell Layer

Die Oberfläche erweitert die bestehende `F07`-Shell um eine schmale **Top-Level-Navigation** und einen **zentralen Auth-/Status-Layer**, ohne `VIEW_IDS` (`session/params.ts`) zu verändern.

```text
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│  SYNTX :: CIRA   [ ◉ Organismus & Analyse (S₀) ]  │  [ ⚙ AI ]  [ ◈ Daten ]  [ ▶ Lauf & Reihe ]  │
│  Status: ● Health OK   ● Readiness (Store/Tresor/Worker)   🔑 Owner-Token   ⏱ Jobs (n aktiv)     │
└────────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                 │
       ┌─────────────────────────────────────────┼─────────────────────────────────────────┐
       ▼                                         ▼                                         ▼
┌─────────────────────┐             ┌─────────────────────┐             ┌─────────────────────┐
│  1. AI STUDIO       │             │  2. DATA STUDIO     │             │  3. RUN & SERIES    │
│  (F08 / F05)        │             │  (F10 / F01–F06)    │             │     STUDIO (F09/F08)│
│                     │             │                     │             │                     │
│ · Provider-Plugins  │             │ · Quell-Upload &    │             │ · Einzel-Config &   │
│ · Provider, Model,  │             │   Mapping-Editor    │             │   Reihen-Matrix     │
│   Params, Profile   │             │   (+ Live-Preview)  │             │   (≤ 8 Zellen/Grp)  │
│ · Tresor-Credentials│             │ · Definitions-      │             │ · Preflight &       │
│ · Binding-Sealer &  │             │   Bibliothek (7×)   │             │   RunEstimate       │
│   R0–R4 Readiness   │             │ · Θ-Vorschau &      │             │ · RunApproval-Gate  │
│                     │             │   DatasetSnapshot   │             │ · Live-Monitor &    │
└─────────────────────┘             └─────────────────────┘             │   Pair Comparison   │
                                                                        └──────────┬──────────┘
                                                                                   │ 1-Klick-Sprung
                                                                                   ▼
                                                                        ┌─────────────────────┐
                                                                        │  S₀ ANALYSE & BENCH │
                                                                        │  (unverändert)      │
                                                                        │  /bench/living/<id> │
                                                                        │  /exp/<id>/<view>   │
                                                                        └─────────────────────┘

```

01.1 Authentisierung, Token-Haltung & Fehler-Interceptor (v1.1 § 05.3, 14.1, 15)
 * Token-Speicher: Das Owner-Token wird ausschließlich im flüchtigen Client-Memory (optional sessionStorage) gehalten — niemals in URL-Parametern (session/params.ts), localStorage oder Logs (INV-17).
 * Öffentlicher vs. geschützter Modus:
   * Ohne Token: S₀-Views für SYNTHETIC-Experimente bleiben öffentlich lesbar (CIRA_PUBLIC_READ=true).
   * Mit Token: Authorization: Bearer <token> wird automatisch an alle /s1-Requests und alle S₀-POST-Requests angehängt.
 * Zentraler HTTP-Response-Handler (15):
   * 401 UNAUTHENTICATED (recovery: AUTHENTICATE): Öffnet einen kompakten Token-Prompt; nach Eingabe wird die Anfrage automatisch wiederholt.
   * 403 FORBIDDEN (NOT_APPROVED / CUSTOMER_DATA_NOT_ALLOWED, recovery: APPROVE_RUN): Öffnet direkt die Genehmigungskarte bzw. den Hinweis auf customer_data_allowed.
   * 404 NOT_FOUND: Neutrale „Nicht gefunden“-Anzeige (identisch für fehlende IDs und PUBLIC-Zugriffe auf CUSTOMER-Experimente).
   * 409 CONFLICT / IDEMPOTENCY_CONFLICT: Lädt den aktuellen Revisionsstand neu und vergibt einen neuen Idempotency-Key (UUIDv4).
   * 413 PREVIEW_LIMIT_EXCEEDED: Zeigt die überschrittene Grenze (1000 Knoten × 50 Ticks oder 10 MiB Quellgröße) und erlaubt sofortige Reduktion des Tickbereichs.
   * 422 (MAPPING_INVALID, DEFINITION_INVALID, DEFINITION_NOT_FROZEN, DEFINITION_INCOMPATIBLE, PLAN_INVALID, AXIS_VIOLATION, CONDITIONS_UNVERIFIED): Mappt ErrorRecord.path direkt auf das betroffene Formularfeld.
   * 424 CREDENTIAL_INVALID (recovery: PROVIDE_CREDENTIAL): Springt direkt zur Credential-Rotation des betroffenen Providers.
   * 503 (/readiness fehlgeschlagen, recovery: WAIT_AND_RETRY): Sperrt LIVE-Starts und Tresor-Schreibaktionen und zeigt den Komponentenstatus (Store, Tresor, Worker).
02 · Generischer SchemaFormRenderer (v1.1 § 14.3, INV-24)
Alle Konfigurationsmasken der drei Studios werden durch eine einzige generische Engine gerendert:
 * Schema-Abruf: GET /s1/schemas liefert den Index; GET /s1/schemas/{schema_ref} liefert { schema_ref, version, json_schema, ui_order[], examples? }.
 * Revisions-Unveränderlichkeit (00.3 #3):
   * Bestehende Revisionen (VersionedId) werden stets schreibgeschützt (read-only) angezeigt.
   * Klick auf „Neue Revision ableiten“ kopiert die Werte in einen lokalen Entwurf; das Speichern (POST /s1/... mit Idempotency-Key) erzeugt immer revision + 1.
 * Null-Default-Garantie für Modellparameter (14.3):
   * Im ParameterSet-Formular (provider/{family}/parameters) werden unberührte Felder beim Absenden ausgelassen (UNSET), niemals mit 0 oder Schema-Defaults aufgefüllt.
 * Widget-Auflösung über x-cira-ui:
   * text / textarea \rightarrow Texteingabe mit Pattern-/Pflichtfeldprüfung aus json_schema.
   * number \rightarrow Exakte Zahl- oder Bruch-Eingabe (SignedRational/Rational), leeres Feld = UNSET.
   * select \rightarrow Dropdown aus json_schema.enum.
   * secret \rightarrow Passwortfeld (autocomplete="off"), sendet nur an /s1/ai/credentials oder …/rotate und nullt den lokalen Buffer unmittelbar nach dem Request (INV-17).
   * ref-picker \rightarrow Gefilterte Auswahl bestehender Revisionen nach x-cira-ui.ref_kind (provider, model, parameter_set, profile, binding, definition:<KIND>, snapshot); markiert nicht-eingefrorene (DRAFT, STALE_BASE, RETIRED) als nicht wählbar.
   * path-picker \rightarrow Auswahl von JSON-Pfaden ($.a.b, $.a[*].b) im Mapping-Editor.
   * json \rightarrow Strukturierter JSON-Editor für generische settings oder Definitions-Payloads.
03 · Die drei schlanken Studios (Workflows & Endpunkt-Kopplung)
03.1 Studio 1 · AI Studio (F08 / F05) — Generische KI-Auswahl
 * Zweck: Aufbau und Siegelung beliebiger Modell-Bindungen aus registrierten Provider-Plugins (openai_compatible, fake, etc.).
 * Zwei-Spalten-Layout (180s-tauglich):
   * Links (Baustein-Katalog): Tabs für Provider (GET/POST /s1/ai/providers), Credentials (GET/POST /s1/ai/credentials, rotate, revoke), Modelle (GET/POST /s1/ai/models), Parameter (GET/POST /s1/ai/parameter-sets) und Engine-Profile (GET/POST /s1/ai/profiles).
   * Rechts (Binding-Sealer & Readiness-Prüfstand):
     * Auswahl je einer Revision (Provider + Model + ParameterSet + EngineProfile + CredentialRef).
     * Anzeige von ProviderConfig.customer_data_allowed (Schloss-Badge: Nur Synthetisch vs. Kundendaten freigegeben) und EngineProfile.text_policy (OMIT_OPTIONAL_DISPLAY_LABELS / FULL_PUBLIC_DECLARATION).
     * Button „Bindung versiegeln“ (POST /s1/ai/bindings \rightarrow unveränderlicher binding_hash).
     * Readiness-Leiter (GET /s1/ai/bindings/{hash}/readiness): Zeigt R0 (Plugin) \rightarrow R1 (Validierung) \rightarrow R2 (Credential/Tresor) \rightarrow R3 (Genehmigung) \rightarrow R4 (Kontextschranke/Egress/Rate) als nicht-autorisierende Vorschau (PreviewEnvelope). Optional „Metadaten-Probe“ (POST /s1/ai/providers/{id}/probe).
03.2 Studio 2 · Data Studio (F10 + F01–F06) — Generische Daten- & Definitionsauswahl
 * Zweck: Bereitstellung synthetischer (ORIGIN: SYNTHETIC) oder kundenspezifischer (ORIGIN: CUSTOMER) Systemstrukturen und Konfigurationen bis zum eingefrorenen DatasetSnapshot.
 * Zwei Einstiegswege in einer Oberfläche:
   * Weg A · Kunden-Intake & Mapping (09.1–09.3, 09.9):
     * Quelle hochladen: POST /s1/data/sources (JSON bis 10 MiB \rightarrow SourceSnapshot).
     * Mapping konfigurieren: POST /s1/data/mappings mit CollectionRules und FieldRules (Transformationen aus GET /s1/data/transforms: identity, rename, enum_map, id_compose, pseudonymize, constant, tick_map, unit_scale).
     * Mapping-Vorschau (PreviewEnvelope): POST /s1/data/mappings/{id}/preview zeigt Stichproben (sample = 50) und dispositions (MAPPED, UNMAPPED, AMBIGUOUS, LOSSY_DECLARED) ohne Persistenz.
     * Intake ausführen: POST /s1/data/intakes (GET /s1/data/intakes/{id} verfolgt CREATED → … → DEFINITIONS_CREATED) und erzeugt abgeleitete DefinitionRevisions mit origin = CUSTOMER.
   * Weg B · Definitionsbibliothek & Snapshot (09.6–09.8):
     * 7 Definitionskarten (GET /s1/data/definitions/kinds): TOPOLOGY, GOVERNANCE, SCENARIO, ANNOTATIONS, OBSERVATION_CONFIG (\Theta), TARGET, WEIGHT_SET.
     * Anlegen / Ableiten (POST /s1/data/definitions): Aus Leer-Vorlage, S₀-Fixture (FROM_FIXTURE), Snapshot oder Vorgängerrevision (parent_revision).
     * Validieren & Einfrieren: POST …/validate (Job \rightarrow ValidationReport aus S₀-Validatoren + DR-01..07 + validate_weights + DEPENDS_ON-Kompatibilität) \rightarrow POST …/freeze (FROZEN; retire setzt Abhängige auf STALE_BASE).
     * \Theta-Vorschau (POST /s1/data/theta-preview): Simuliert F03 + F04 rein im Speicher (bis 1000 Knoten × 50 Ticks, I-3) und zeigt bekannte/unbekannte/N/A-Beobachtungen, M06-Projektion und target_validity als PreviewEnvelope.
     * Snapshot einfrieren (POST /s1/data/snapshots): Prüft closure = CLOSED und alle 7 Elemente FROZEN \rightarrow erzeugt DatasetSnapshot (snapshot_hash).
03.3 Studio 3 · Run & Series Studio (F09 / F08) — Rekonstruktion & Auswertung
 * Zweck: Zusammenstellung von Einzelexperimenten oder Versuchsreihen, Vorab-Prüfung, Laufgenehmigung, Live-Steuerung und wissenschaftlicher Paarvergleich.
 * Drei klare Stufen in einer Ansicht:
   * Konfiguration & Vorab-Check:
     * Einzelexperiment (POST /s1/experiments/configs): DatasetSnapshot + adapter (FIXTURE | IMPORT | LIVE) + ExecutionBinding + sweep_ticks + stability_tick + metric_config (HP-B).
     * Versuchsreihe (POST /s1/experiments/series): Basis-ExperimentConfig + Achsen (MODEL, PROFILE, THETA, REPLICATE, UI begrenzt jede Gruppe auf \le 8 Zellen).
     * Preflight & Schätzung: POST /s1/experiments/series/{id}/preflight (PlannedComparability) + POST /s1/experiments/estimate (RunEstimate: planned_calls, max_calls_with_retries, input_tokens_upper, output_tokens_upper, BOUNDED / PARTIAL_BOUND / UNKNOWN).
   * Genehmigungs-Gate & Start (08.2, 13.2):
     * Laufgenehmigung (POST /s1/experiments/approvals): Pflicht für LIVE. Setzt max_calls, max_output_tokens_total, optional max_input_tokens_total, customer_data (nur aktivierbar bei customer_data_allowed = true) und explizite Entscheidung APPROVED | REJECTED + Begründung.
     * Start (POST /s1/experiments/start): Erzeugt Jobs (202 Accepted) und legt bei Reihen alle Zellen atomar als PLANNED an.
   * Live-Monitor & Auswertung:
     * Fortschritt & Slot-Partition (I-1): GET /s1/exec/jobs, GET /s1/events?after_seq=..., GET /s1/experiments/{id}/status zeigen Zell- und Slot-Zustände sowie Limit-Verbrauch (calls_used/reserved, tokens_used/reserved).
     * Eingriffe: cancel (Job/Subjekt), resume (nach INTERRUPTED), GET /s1/exec/calls/{call_key}/raw (Rohantwort-Diagnose) und Call-Abgleich (POST /s1/exec/calls/{call_key}/reconcile mit expliziter Wahl MARK_NOT_SENT | AUTHORIZE_RESEND | ABANDON bei SENT_UNKNOWN).
     * Reihen-Vergleich (GET /s1/experiments/series/{id}/comparison): Gruppen-Matrix (Achse × Stratum) mit getrennten Spalten für Bedingungen (MATCH/MISMATCH/UNVERIFIED), Modellidentität (SUFFICIENT/REPORTED_ONLY), Zustandsvergleich (COMPARABLE/DESCRIPTIVE_ONLY/NOT_COMPARABLE/UNVERIFIED) und Zahlenkontrast (EVALUABLE mit exaktem SignedRational vs. NOT_EVALUABLE bei ZERO_DENOMINATOR/INPUT_MISSING). Kein Gesamtindex, kein Ranking (MI-02).
     * 1-Klick-Sprung in S₀ (I-4): Jede Experimentzelle verlinkt direkt in /bench/living/<experiment_id> und /exp/<experiment_id>/SYSTEM_FIELD_OVERVIEW.
Teil II · S₁.3 Neurovisual Manifestation Architecture
S₁.3 überträgt die bestehende semiontische und organismische Grammatik aus S₀ (v2.0.0 § E4.6, ADR-0009@O, ADR-0010, Addendum v1.3.3) auf die neuen S₁-Studios, ohne die eingefrorenen S₀-Views zu modifizieren.
04 · Semiontische Erweiterung & Zeichen-Disjunktheit
Jeder Systemzustand besitzt genau eine unverwechselbare visuelle Kodierung (G-2). Insbesondere werden die bisherigen S₀-Unschärfen (COR-14, FB-27) für S₁-Räume aufgelöst:
| Semiontische Klasse (S₁.3) | Fachlicher Zustand (S₁.1 v1.1) | Visuelle Manifestation (Form, Kontrast, Bewegung) | Strikte Abgrenzung (Darf niemals verwechselt werden mit …) |
|---|---|---|---|
| SEM-S1-01 · Ausführungsunsicherheit | DispatchState.SENT_UNKNOWN (DISPATCH_UNCERTAIN) | Gestrichelter Bernstein-Puls (amber-dashed, 2 s Doppelimpuls mit Pause) + Fragezeichen-Indikator | Epistemischer Offenheit (UNKNOWN / Diagonalschraffur in F04/F05) oder FAILED |
| SEM-S1-02 · Reifegrad & Freeze (T_cfg) | DRAFT · VALID / REVIEW · FROZEN · STALE_BASE · RETIRED | DRAFT: offene Kontur (1px dashed) · VALID: geschlossene Kontur · FROZEN: doppelter Siegelring (2px solid) · STALE_BASE: gebrochener Außenring mit Warnpunkt · RETIRED: entsättigt (opacity: 0.45, durchgestrichen) | Laufzeit-Status (RUNNING, COMPLETED) |
| SEM-S1-03 · Datenherkunft (DatasetOrigin) | SYNTHETIC vs. CUSTOMER | SYNTHETIC: kühles Cyan-Abzeichen (--col-brand-core) · CUSTOMER: warmes Terrakotta-/Kupfer-Siegel mit Schloss-Glyph (vererbt sich sichtbar über Definitionen, Snapshots und Experimente, INV-19) | S₀-DataOrigin (FIXTURE, IMPORTED, ENGINE) |
| SEM-S1-04 · Vorschau-Rahmung (PreviewEnvelope) | MappingPreview, ThetaPreview, Readiness R0–R4, PlannedComparability, RunEstimate | Feiner Punktrahmen + Kopfleiste „VORSCHAU · KEINE FREIGABE“ (not_a_permit), inklusive Anzeige der aktiven Grenzen (z. B. max 1000 Knoten × 50 Ticks) | Persistierten Messwerten oder aktiven RunApprovals |
| SEM-S1-05 · Numerische Nicht-Auswertbarkeit | ZERO_DENOMINATOR vs. INPUT_MISSING vs. ABSENT | ZERO_DENOMINATOR: n / 0 (Bruch sichtbar, Wert —) · INPUT_MISSING: ∅ (fehlende Eingabe) · ABSENT: · (nicht geplant). Niemals 0 oder 0.00! | Dem echten Messwert 0 (M01 = 0 bei perfekter Übereinstimmung) |
| SEM-S1-06 · M10-Stabilitäts-Beleg | ELIGIBLE_MEASUREMENT vs. STATIC_REPRODUCTION vs. LEGACY_ARITHMETIC_RESULT | ELIGIBLE: grüner Prüfhaken · STATIC_REPRODUCTION: Schloss-Icon (Fixture) · LEGACY_ARITHMETIC_RESULT: gedimmtes Ausrufezeichen mit Begründung | Gültiger stochastischer Wiederholungsmessung |
| SEM-S1-07 · Genehmigung vs. Konflikt | RunApproval / freeze / reconcile vs. MergeConflict | Menschliche Entscheidungen tragen ein Hand-/Siegel-Symbol (OWNER); technische Rekonstruktionskonflikte (F05) tragen das Gabelungs-Symbol (Behebung von FB-27). | Dem S₀-Label „offene Entscheidungen“ für Merge-Konflikte |
05 · Organismus- & Bewegungsgrammatik für S₁-Monitore (COR-14-Auflösung)
Während S₀ (grammar.ts:rhythmOf) eingefroren bleibt, verwendet der Run & Series Monitor in S₁.3 eine 7-stufige, injektive Bewegungsgrammatik auf Basis der 14 s-Meisterperiode (VL0–VL3, R-4 Budgetgrenze p95 ≤ 33,3 ms bleibt aktiv):
| Zustand (11.1, 13.2, 13.5) | Rhythmus-Signatur (S₁.3) | Periode / Takt | Bedeutung im Studio |
|---|---|---|---|
| COMPLETED | Ruhige, symmetrische Grundatmung (calm-harmonic) | 14 s (Harmonik 1×) | Alle geplanten Slots vollständig und gültig abgeschlossen |
| PARTIAL (I-1) | Asymmetrische Doppelwelle (partial-split): innerer Kern ruhig (14 s), äußere Membran mit markiertem Segment-Stopp | 14 s + statischer Segment-Anker | Teilmenge abgeschlossen, Teilmenge blockiert/abgebrochen (z. B. local COMPLETED + model BLOCKED in ACC-03) |
| RUNNING / QUEUED | Aktiver Arbeits-Oberton (active-pulse) | 7 s (2× Harmonische) | Laufende Emulation, Beobachtung oder Provider-Anfrage |
| SENT_UNKNOWN | Unregelmäßiger Such-Impuls (uncertain-beacon) | 2 s Doppelimpuls + 4 s Pause | Versand an Provider ungewiss — wartet auf Owner-Abgleich (reconcile) |
| INTERRUPTED | Eingefrorener Phasenstand (paused-phase) | statisch (0 Hz) mit Resume-Marker | Durch Prozessneustart unterbrochen — wartet auf resume |
| CANCELLED | Sanftes Ausklingen (decayed-still) | statisch (0 Hz, gedimmt) | Vom Owner abgebrochen (bereits gesendete Calls verbucht) |
| FAILED / BLOCKED | Harter Phasenabbruch (stutter-halt) | 1,75 s Stotter-Impuls \rightarrow Stillstand | FAILED: ungültige Modellantwort / Verweigerung · BLOCKED: vor Versand am Guard gestoppt |
05.1 Kopplung der vier Zeitdomänen (T_exp, T_exec, T_cfg, T_visual) in S₁.3
 * T_visual (14 s-Organismus-Takt) treibt ausschließlich die oben genannten Bewegungs-Signaturen und einmalige Fokus-/Ereignis-Impulse (event-surge 1.75s). Es gibt keine Rückwirkung auf Domänendaten (COR-13, MI-08).
 * T_exp (Tick) wird in ThetaPreview und den verlinkten S₀-Views als diskrete Schrittskala (t = 0 … N) dargestellt.
 * T_exec (UTC-Wanduhr) erscheint ausschließlich als Zeitstempel in Job-Events, Call-Occurrences und Genehmigungs-Stempeln.
 * T_cfg (Freeze-/Revisionszeit) erscheint ausschließlich in den Versions-Bäumen von AI Studio und Data Studio.
06 · 180-Sekunden-Vorführpfad (End-to-End-Choreografie für Demos & Abnahme)
Damit das gesamte System inkl. S₁ innerhalb von 180 Sekunden schlüssig demonstriert werden kann (S1T-ACC-01..03), folgt die Oberfläche einem durchgängigen 4-Schritte-Faden:
 * 0:00–0:40 · Daten- & \Theta-Konfiguration (Data Studio):
   * Auswahl eines DatasetSnapshot (oder Live-Upload eines Kunden-JSON mit Mapping-Vorschau) \rightarrow Öffnen der \Theta-Vorschau (PreviewEnvelope) \rightarrow Sichtbarer Informationsverlust (KNOWN vs. UNKNOWN, M06-Kurve) bei geschützter Grundwahrheit \Omega_A.
 * 0:40–1:15 · KI-Bindung & Bereitschaft (AI Studio):
   * Auswahl einer versiegelten ExecutionBinding (Provider + Model + ParameterSet + EngineProfile mit OMIT_OPTIONAL_DISPLAY_LABELS) \rightarrow Blick auf die Readiness-Leiter R0–R4 und das customer_data_allowed-Siegel.
 * 1:15–2:00 · Reihen-Preflight, Genehmigung & Lauf (Run & Series Studio):
   * Auswahl einer 2- oder 3-Zellen-Reihe (MODEL × THETA) \rightarrow Preflight & RunEstimate prüfen \rightarrow RunApproval mit explizitem Token-/Call-Limit erteilen \rightarrow Start (202) und Live-Beobachtung der getrennten FORWARD- und INVERSE-Slots im Monitor.
 * 2:00–3:00 · Paarvergleich & Sprung in den lebenden Organismus (Comparison \rightarrow S₀ LivingBench):
   * Gegenüberstellung der Zellen im Paarvergleich (getrennter Zustands- und Zahlenkontrast ohne Ranking-Index) \rightarrow 1-Klick-Sprung auf eine Zelle \rightarrow Öffnen von LivingBench (VL3) und STRUCTURAL_METRICS (M01–M11) zur tiefen Inspektion der Rekonstruktion unter Informationsverlust.
07 · Implementierungs-Checkliste für Claude (S₁.2 + S₁.3 Frontend)
Die Umsetzung im frontend/-Paket (React/TypeScript, Einhaltung der dependency-cruiser-Schichtregeln und make verify mit 0 Fehlern / 0 Skips) gliedert sich in vier schlanke Pakete:
 * F-P0 · Auth, API-Client & Zeitdomänen-Typen:
   * make sync ausführen (übernimmt x-cira-time-domain und alle 59 /s1-Typen nach contracts/generated).
   * Zentralen /s1-Client (access/s1Client.ts) mit Bearer-Token-Injection, Idempotency-Key-Generator und 401/403/409/413/422/424/503-Handler bauen; S₀-Endpoints unverändert lassen.
   * Top-Level-Navigation (S₀ Analyse vs. AI Studio / Data Studio / Run & Series Studio) + /health & /readiness-Statusleiste integrieren.
 * F-P1 · Generischer SchemaFormRenderer & AI Studio:
   * SchemaFormRenderer auf Basis von GET /s1/schemas + x-cira-ui (ohne Parameter-Defaults, Read-Only für bestehende Revisionen, „Neue Revision ableiten“).
   * AI Studio Views (Provider, Credentials + Rotate/Revoke, Modelle, Parameter, Engine-Profile, Binding-Sealer, R0–R4 Readiness-Leiter).
 * F-P2 · Data Studio (Intake, Mapping, Definitionsbibliothek, \Theta-Vorschau, Snapshot):
   * Upload + Mapping-Editor + MappingPreview (PreviewEnvelope).
   * 7-Karten-Definitionsbibliothek (TOPOLOGY, GOVERNANCE, SCENARIO, ANNOTATIONS, OBSERVATION_CONFIG, TARGET, WEIGHT_SET) inkl. validate (Job-Polling), freeze, retire (STALE_BASE), ThetaPreview (1000 × 50-Limit-Anzeige) und DatasetSnapshot.
 * F-P3 · Run & Series Studio, S₁.3-Semiontik & Abnahme (S1T-ACC-01..03):
   * ExperimentConfig & SeriesDefinition (\le 8 Zellen/Gruppe) + Preflight + RunEstimate + RunApproval-Dialog + Live-Monitor (GET /s1/events, Slot-Partition bei PARTIAL, cancel, resume, reconcile bei SENT_UNKNOWN, raw-Viewer).
   * SeriesComparisonReport (4-dimensionale Paar-Matrix) + 1-Klick-Link nach /bench/living/<id> und /exp/<id>/SYSTEM_FIELD_OVERVIEW.
   * Semiontische Tokens SEM-S1-01..07 + 7-Zustands-Rhythmen in cira.terms.yaml (EN+DE) und semiontics eintragen (TX22, TX23, TX24 grün) und S1T-ACC-01..03 über die UI durchlaufen (O-5).
Ende — bereit zur Übergabe an Claude für die Implementierung von S₁.2 und S₁.3.

---

## Nachtrag v1.0.1 · Abgleich Claude ↔ Gemini (2026-12-02, von Gemini bestätigt)

1. **`PreviewEnvelope.limits` der Θ-Vorschau:** Das Backend liefert die aktiven Grenzen in der Antwort mit; die
   Oberfläche zeigt sie an und verdrahtet keine Zahlen (INV-24).
2. **Client-Katalog:** neben den 59 Operationen aus v1.1 § 14.2 auch `GET /s1/exec/jobs/{id}/result` (ADR-S1-08 #5)
   und `GET /s1/experiments/axes` (ADR-S1-06 #3).
3. **Neustart-Recovery und Ladezustand** (Konsolidierungsbericht I-3/I-4): nach einem Neustart liest die UI
   Validierung und Intake aus den Ressourcen, den Snapshot durch erneutes `POST /s1/data/snapshots` (inhaltsadressiert,
   gleicher `snapshot_hash`); die Θ-Vorschau zeigt einen expliziten Ladezustand (bis ≈ 11 s an den Grenzen).
4. **Drei Studios** (AI, Daten, Lauf & Reihe); `make verify` mit genau einem absichtlich übersprungenen Test (manueller
   OpenAI-Lauf).

Hinweis Integration: Die neurovisuelle Oberfläche (LivingBench, Organismus) liegt auf `review/lnsfe-organism`
(Pin O); die S₁-Oberfläche baut auf der Zusammenführung von Pin O mit dem S₁.1-Backend auf (Branch `s1/ui`).

## Nachtrag v1.0.2 · Umsetzungsentscheidungen F-P0…F-P3 (2026-12-02)

1. **Einstieg:** die Studios liegen unter `/studio/data`, `/studio/ai`, `/studio/run` (außerhalb `VIEW_IDS`, wie die
   Bench). Ein Link in der S₀-Kontextleiste ändert die S₀-Bildreferenzen (TX29, 11 Ansichten); er ist deshalb nicht
   gesetzt. Die Studio-Navigation führt zurück in die Analyse. Ein Einstieg aus S₀ heraus braucht eine
   Baseline-Aktualisierung und ist als Eigentümerentscheidung offen.
2. **Freigabe-Gegenstand:** wird beim „Plan prüfen“ festgehalten (Reihe oder Konfiguration). Ist eine Reihe in der URL,
   wartet die Prüfung, bis sie gelesen ist — sie wird nie stillschweigend durch ihre Konfiguration ersetzt. Freigabe
   und Start verwenden genau diesen Gegenstand.
3. **Zustandszeichen:** Bereitschaft R0–R4, Probe und Planprüfung zeigen das Zustandswort des Servers mit einem
   Punkt; der Laufrhythmus (SEM-048) bleibt Laufzuständen vorbehalten (Teilnehmer, Slots, Jobs).
4. **SEM-043** (Herkunftssiegel) trägt `ink.secondary`: `brand.core` ist dekorativ und für Zeichen gesperrt (TX22).
5. **Lauf ohne KI:** in der Konfiguration wählbar (Adapter FIXTURE: gespeicherte Ergebnisse, keine Modellaufrufe); mit Bindung LIVE.

## Nachtrag v1.0.3 · Einstieg aus der Analyse (2026-12-02, Eigentümerfreigabe)

Nachtrag v1.0.2 #1 ist erledigt: Die Ansichtsleiste endet mit „▸ Studios“ (Haarlinie, nach Ansicht 11) und führt nach
`/studio/data` in der aktuellen Sprache. Die 33 Referenzbilder der Ansichten sind neu abgenommen; sie weichen nur im
Leistenband unter Ansicht 11 ab (Nachweis: `docs/s1/reports/S1_2_ENTRY_BASELINES.md`). Die Kontextleiste bleibt
unverändert.

## Nachtrag v1.0.4 · Register-Synchronisation der Studios (2026-12-02, Claude · GPT · Gemini · Owner)

1. **Serverwerte:** jeder in den Studios gezeigte Serverwert läuft über einen Begriff `s1.e.<gruppe>.<wert>` (EN/DE);
   gemeinsame Werte über die S₀-Begriffe (Stufe, Richtung, Aggregation, Kennzahl, Relation, Fallmenge). Ein Wert
   ohne Begriff bleibt als Code sichtbar.
2. **Urteilszeichen:** SEM-049 trifft zu (Scheibe, `eval.coherent`), SEM-050 trifft teilweise zu (halbe Scheibe,
   `eval.partial`), SEM-051 trifft nicht zu / nicht vergleichbar (Scheibe im Doppelring, `eval.violation`), SEM-052
   unbekannt / ungeprüft (Ring mit offener Schraffur, `open.epistemic`, V0), SEM-056 nicht zutreffend (gepunktetes
   leeres Quadrat, `open.absent`, V0); nicht auswertbar bleibt SEM-045, Sendeergebnis unbekannt SEM-041. Die vier
   Arten „keine Antwort“ teilen nie ein Zeichen.
3. **Studio-Gegenstand:** SEM-053 Daten (□ `space.actual`), SEM-054 KI (⊡ `space.reconstructed`), SEM-055 Lauf
   (○ Tinte). DEC-10 Studio-Akzent, DEC-11 Studio-Kette. Das Markenlicht trägt keinen Zustand (TX22): FROZEN,
   Eigentümerflagge und RUNNING in Tinte.
4. **Vergleich:** Kennzahl-Blöcke; je Paar Relation (mit S₀-Raumsilhouette), Fallmenge, Aggregation und Serienschlüssel;
   Koordinaten statt Zellschlüssel; Urteilskette kontrolliert → Identität → Zustand → Zahl als kompakte Zeichen
   (Name und Tooltip je Zeichen), Aufklappen zeigt alle Begriffe, Messschlüssel und `reasons[]` im Klartext; Legende.
5. **Referenzen:** Inhalts-Hashes als Fingerabdruck (`#a54b39…7efb`), ein Klick zeigt die volle Referenz.
