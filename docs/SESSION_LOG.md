# SESSION_LOG (append-only)

## 2026-11-26 — Session 1 (Freeze & Release v1.0.2)
- Repository erfasst (README, Lizenz Apache-2.0). Lizenz entfernt → `COPYRIGHT.md` (All Rights Reserved). `.gitignore` angelegt.
- Architektur v1.0.2 als SSOT unter `docs/architecture/`, Vorversionen unter `history/`, Eingänge unter `inputs/`.
- `ARCHITECTURE_FREEZE_v1.0.2.md` geschrieben. Commit `3270a9e`.
- Push: Schreibzugriff auf `ottipc/syntx-cira` wurde in dieser Umgebung nicht gewährt (add_repo mit push abgelehnt);
  Arbeit erfolgt auf einem lokalen Klon, Commits liegen lokal vor.
- Phase 01: core, 27 Verträge, Schemaexport, TX14-Durchstich, Kopplungsmatrix + import-linter, CAS-Store mit Capabilities,
  topology, governance (K3), Golden Fixtures (22), Oracle, M01–M11, Nachweisfeld (registry, trace_check, report, status).
- Befunde IC-01–IC-05 (alle F2) → `docs/corrections.md`, ADR-0001, ADR-0002.

## 2026-11-26 — Session 2 (Phasen 02–04, fortgesetzt nach Kontextwechsel)
- Phase 02: Emulator (Szenariopaar FX-SCN-BASE/REC), Beobachtung (θ, ω, Profile, Budget), Orchestrator-Stufen
  Definitionen/Emulation/Beobachtung, SYNTHETIC-Replay. Gate 02 bestanden (`810cd5b`).
- Phase 03: F05-Adapter (Fixture, Import, Local/Api-Stubs mit ENGINE_UNAVAILABLE), unabhängige Sweeps, Merge
  engine_first/v1, Deltas, Registry-Labels; F06-Bewertung aller drei Räume, Vergleich (M09); 21 API-Einträge mit
  Projektionstypen; IC-06–IC-09, ADR-0003/0004. Gate 03 bestanden (`fed3197`).
- Phase 04 (F07): Semiontik-SSOT + Katalog EN/DE → Generatoren; TS-Verträge (Wire-Form); Teilfelder Session, Access,
  Provenance, Sprache, Shell, Zeit, Steuerung (#21 vorbereitet, gesperrt), Demo; Sichten 01–11; Kompositionswurzel.
- Prüfwerkzeuge: lint-arch (TX24/TX26/kanonische Zeichen/Token-CSS), dependency-cruiser aus G03.3 (TX25),
  vitest-Suiten TX15/19/22/23/24/27/30/33, T09, Browser-Suiten TX28/29/32 mit Chrome for Testing 153.
- Snapshots in Client-URL-Form, viertes Experiment mit dünnem Sweep-Plan (Nicht-Sweep-Ticks).
- Befunde IC-10–IC-14 (alle F2), ADR-0005. Sichtprüfung der Baselines führte zu Korrekturen (Topologie-Lesbarkeit,
  Formel-Schreibweise, Zone D) und zu neuen TX28-Regeln.
- Push weiterhin nicht möglich (Schreibrecht in dieser Umgebung nicht gewährt); alle Commits lokal.
- Gate 04 bestanden (667 Tests, `sha256:22c44834…`).
- Phase 05: Demo-Flow-Test (8 Schritte gegen die API), eingefrorene Regressionsbündel (4 Fälle), TX20/TX31 gegen
  laufendes uvicorn + Produktions-Build in Chrome, Compose/Dockerfiles/Smoke (Daemon fehlt → DEP-07a), README.
- Befunde IC-15 (07.7-Aggregation unvollständig, gespeichert ≠ Neuaggregation), IC-16 (Fokuszeichen, Maskierung von
  Mehrfachblöcken), IC-17 (Steuerungsmenü außerhalb des Viewports) — alle F2, ADR-0006.
- DEP-GUI-01 geschlossen (TX30), DEP-GUI-02 gepinnt.
- Nach Gate 05: freihändige 80-s-Demo („Play demo“), IC-18 (Lesen während Lauf), Push durch OB von seinem Rechner.
- Gestaltung nach Auftrag OB (ADR-0007): Logo-Zeichen (ohne Schriftzug), Markenfarbe, neuronales Feld, Kette in Sicht 01,
  Dekor als eigener bedeutungsfreier Registerabschnitt mit Prüfungen.

## 2026-12-01 — S₁.1 Session 1 (I0 + P0)
- Grundlage: `docs/s1/SYNTX_CIRA_S1_1_IMPLEMENTATION_ARCHITECTURE_v1.1.md` (verbindlich laut OB).
- Basislauf `make verify` auf `main` 42f352f grün (247 Backend + 483 Frontend).
- P0 Fundament auf Branch `s1/p0-foundation`: S₁-Vertragsbasis, Store-Transaktion und Konfigurationsindex,
  S₁-Matrix F08–F10, Owner-Token, JobQueue, S₀-Härtung (FB-10/20/22/26, COR-09, OD-06), Slot-Plan und v2-Ereignisse.
- `make verify` grün: Backend 279, Frontend 483. Präzisierungen ADR-S1-02; Bericht `docs/s1/reports/P0.md`.
- Push nicht möglich (nur Lesezugriff in dieser Umgebung); Übergabe als Git-Bundle.
- P0-Gegenprüfung bei OB: Backend grün (Python 3.10), Frontend 471/483 umgebungsbedingt (TX29 Schriftglättung,
  T09 zeitabhängig; identisch auf `main`). Arbeitspaket „Frontend-Testbarkeit“ für S₁.2/S₁.3 dokumentiert.
- P1 Dynamic AI Configuration auf `s1/p1-ai-config`: Verträge, Plugins `openai_compatible`/`fake`, Tresor,
  AIConfigService, Bindung, Bereitschaft, Probe, `/s1/ai/*`, Formularschemata. `make verify` grün: Backend 295,
  Frontend 483. Präzisierungen ADR-S1-03; Bericht `docs/s1/reports/P1.md`.
- P2 Dynamic Data Configuration auf `s1/p2-data-config`: Parser/Transform-Plugins, Mapping-Engine, Definitions-
  bibliothek mit nativen Schreibern und S₀-Prüffunktionen, Datenregeln, Snapshots, Θ-Vorschau, Intake, `/s1/data/*`.
  `make verify` grün: Backend 314, Frontend 483. Präzisierungen ADR-S1-04; Bericht `docs/s1/reports/P2.md`.
- P3 LIVE-Pfad mit `fake` auf `s1/p3-live-execution`: EIP/1, Compiler, Transducer, Evidenzprüfung, LiveAdapter über
  LivePort, Laufgenehmigung, Limits, Aufrufprotokoll mit Absturzmatrix und Abgleich, Ratenbegrenzung, Experiment-
  konfiguration und Start, `/s1/experiments/*` (#36/#37, #42–#46), `/s1/exec/*`, `/s1/events`. `make verify` grün:
  Backend 339, Frontend 483. Präzisierungen ADR-S1-05; Bericht `docs/s1/reports/P3.md`.
- P4 Dynamic Experiment Configuration auf `s1/p4-experiments`: Versuchsreihen (Achsen, Zellplan, Gruppen),
  Genehmigung je Reihe mit gemeinsamen Limits, Bedingungsnachweis und Realisierungsattest, F06-Zulässigkeit/
  Stabilitätsbeleg/Abdeckung, Vergleichsbericht, Replikatstatistik, M10-Eligibility, Vorab-Prüfung, Schätzung
  (Aufrufe/Tokens). `make verify` grün: Backend 356, Frontend 483. Präzisierungen ADR-S1-06; Bericht `docs/s1/reports/P4.md`.
- P5 echter Provider auf `s1/p5-provider`: OpenAI als Konfiguration der Familie `openai_compatible` (Presets),
  Byte-Level-BPE-Schranke für die Kontextprüfung, familienspezifische Ausgabegrenze, Attest-Schalter für datierte
  Snapshots, Aufzeichnen/Abspielen echter Läufe, Werkzeug `tools/cira_live.py`. `make verify` grün: Backend 363 + 1
  manuell übersprungen, Frontend 483. Präzisierungen ADR-S1-07; Bericht `docs/s1/reports/P5.md`.
- P5 erster echter Lauf bei OB (2026-12-02): Durchstich bis OpenAI bestätigt, Antwort 429 `credit_balance_exhausted`
  (kein Guthaben), Verbrauch 0. Nachtrag P5.1: Einordnung „kein Guthaben“ über `error.type`/`code`, Backoff ohne
  Retry-After, Probe mit HTTP-Code, `cira_live.py --new-key`, Wiederholungslauf im selben lokalen Ordner.
- Erster erfolgreicher OpenAI-Lauf (2026-12-02 08:50): 2 Aufrufe erfasst, 8 754 / 1 789 Tokens, INVERSE COMPLETED,
  FORWARD OUTPUT_INVALID (`reference_status` außerhalb der Wertemenge). Nachtrag P5.2: Ausgabevertrag mit allen
  Objektformen und Wertemengen, aus dem Schema generiert.
- Zweiter OpenAI-Lauf (09:11): FORWARD `target_assessment: []` ⇒ T08, INVERSE Ziel-IDs in `values` ⇒ Evidenz.
  Nachtrag P5.3: zwei Formregeln im Ausgabevertrag, Validierung und Profil unverändert, Regressionstest.
- Dritter OpenAI-Lauf (09:41): Formregeln 1–2 erfüllt, FORWARD-Werte gleich den beobachteten, `derived_from` fehlt
  ⇒ Evidenz. Nachtrag P5.4: Abgleich aller Prüfungen mit dem gesendeten Vertrag, Formregeln (1)–(10) gesammelt,
  Validatoren/Transducer/Profil unverändert, Audit-Test mit 33 Verstoßfällen.
- Vierter OpenAI-Lauf (10:04) mit P5.4-Vertrag: FORWARD und INVERSE COMPLETED, 11 242 / 1 021 Tokens. Inhalt:
  FORWARD 8/9 gleich Referenz (n05 Stand t0), INVERSE `goal:n03_healthy` NOT_MET bei erfüllter Regel. P5 abgeschlossen.
- P6 Abnahme auf `s1/p6-acceptance`: S1T-ACC-01…03 als Werkzeug `tools/cira_acceptance.py` (CI im Prozess, Staging
  über HTTP mit eigenem Backend-Prozess), Befund Job-Ergebnis nach 202 im Hintergrundbetrieb behoben
  (`GET /s1/exec/jobs/{id}/result`), Import-Skript `tools/cira-import.sh`. `make verify` grün: Backend 373 + 1,
  Frontend 483. Präzisierungen ADR-S1-08; Bericht `docs/s1/reports/P6.md`.
- Konsolidierung `s1/p6-consolidation` (Auftrag über OB, Review GPT): PARTIAL bei blockiertem Kundenlauf als
  vertragskonform belegt (11.1); `cira_admin.py` ins Image; `docker-compose.s1.yml` in echten Containern geprüft;
  T-5 gemessen ⇒ Vorschaugrenzen 1000 × 50; `/readiness` nach 14.2. `make verify` 376 + 1 / 483. ADR-S1-09,
  Bericht `docs/s1/reports/S1_1_CONSOLIDATION.md` mit Owner-Entscheidungen O-1…O-8.
- Review GPT zur Konsolidierung: 11.1 bestätigt; Integrationspunkte I-1…I-4 (reguläres Basisimage, Egress-Netzregel,
  Job-Ergebnis-Recovery für die UI – Recovery-Weg geprüft, Θ-Ladezustände) und GPT-Vorschläge zu O-1…O-8 im
  Konsolidierungsbericht festgehalten. Nur Doku; fährt mit der nächsten Lieferung mit.
