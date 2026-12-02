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
## 2026-11-27 — GUI-Generation v2, U00
- Freeze der Architektur v2.0.3 (F01–F03) nach Freigabe Owner, GPT, Gemini und Claude; Owner Implementation Release.
- Branch `feature/semiontic-gui-v2` ab `ac5073b` (der lokale README-Commit `5641f17` ist nicht Teil des Branches).
- Ausgangslage auf dem Branch: `make verify` grün (vitest 483/483, pytest grün, 0 Lint-Befunde).
- ADR-0008-Rahmen mit den eingefrorenen Owner-Entscheidungen; Architektur unter `docs/architecture/gui-v2/`.

## 2026-11-27 — GUI-Generation v2, U01–U15
- U01–U13 einzeln committet (siehe ADR-0008, Tabelle); Checkpoints CP1 (pixelgleich), CP2, CP3 getaggt und als Bundle übergeben.
- Korrekturen IC-19 (Registerliste DEC-01…08) und IC-20 (T09 deterministisch durch gehaltene Antwort; Erwartungen unverändert).
- U14/U15: Fokusfeld Ansicht 03. Befund: Chrome zeichnet 1,5-px-Rahmen als 1 px → SEM-038 als `inset`-Schatten; ererbte
  Textfarbe der gedämpften Zeile erreichte Abwesenheitsträger → Farbe nur auf nicht ausgenommene Zellen gesetzt.
- `make verify`: 560/560 vitest, pytest grün, 0 Skips, 0 Lint-Befunde.

## 2026-11-27 — GUI-Generation v2, U16–U17 (CP4)
- U16: Resolver aller Ansichten gegen Snapshots mit unabhängigem Orakel (V3T06/V2T20); Befund: Fokus-Ids müssen StableIds
  sein (K-01), sonst verwirft der URL-Parser sie — Felder, Stufen, Metrikkarten, Eimer-Einträge, Stufenereignisse
  erhalten StableId-Formen; Resolver 09/11 lieferten den Fokus selbst mit (durch Test gefunden, behoben).
- Zwei Layoutbefunde vor Baseline-Ersatz behoben (Stapelabstand durch Scope-Hülle, Griff ohne eigene Zeilenbox);
  2 Baselines ersetzt (01, 07) mit Protokoll `docs/gui/inspection/U16.md`.
- U17: Fokus-Carry (V2T21), CP4. `make verify` 589/589, 0 Skips.

## 2026-11-27 — GUI-Generation v2, U18–U20 (CP5)
- U18: Motion-Tokens, Phasenmaschine, MotionBoundary, `data-motion` an Blöcken.
- U19: MOT03/04/05/07/08/11/13/14 mit Bildaudit (08.4) und Kontaktbögen; Korrektur IC-21 (TX28 misst Schublade nach
  ihrer Eintrittsbewegung, Erwartungen unverändert).
- U20: MOT10/12/15/16/18, V2T09, V2T18, V3T14; MOT09/MOT17 an ihre Träger in U22/U21 gebunden.
- Befund Testumgebung: Software-Renderer ≈ 37 ms/Frame mit aktivem Umgebungsfeld → Governor schaltet korrekt auf static;
  Harness-Skript `steady-frames` nur für V2T18.
- `make verify` 631/631, 0 Skips. CP5.

## 2026-11-27 — GUI-Generation v2, U21–U27 (CP6)
- U21 TickRail, U22 RationalBar/Metrikkarten, U23 ViewFrame/Komposition (Korrektur IC-22: Kettenbasis wie in P0-R2
  gemessen), U24–U26 alle Ansichten in ViewFrame mit Kompositionsklasse, U27 Präsentationsskalengesetz in reinem CSS.
- Befund U27: Präsentationsmodus skalierte bisher nichts (Tokens bei `:root` aufgelöst, G3-29/G3-37) — jetzt Gesetz je
  Token in der Präsentationsschale; Rundungsartefakt 34,9996 px durch aufgerundeten vh-Koeffizienten behoben.
- `make verify` grün; CP6.

## 2026-11-27 — GUI-Generation v2, U28–U30 (CP7)
- U28: TX28 + 66 DE-Fälle (Befunde: Dokumentsprache, Leistenumbruch, kompakte Pille), TX29 auf 33 Baselines.
- U29: V2T25 (Befund IC-23 Zeichenumrisse; Ansicht-03-Zeilen ohne `data-focus-id`), V2T22, V2T06-Stress.
- U30: Vergleich Branch vs `main` (relativ), Wahrnehmungs-Kit, Review-Paket, Gate Phase 05.
- Gate Phase 05 (erster Lauf nach U30): **nicht bestanden** — V3T17(b) rot unter Last (Governor wechselte zwischen zwei Stichproben); Korrektur IC-24, Bericht dieses Laufs nicht übernommen, Gate neu gestartet.
- Gate Phase 05 (zweiter Lauf, Commit `90d77e5`): **bestanden** — 1027 Tests, 0 fehlgeschlagen, 0 übersprungen, alle Drift-Prüfungen grün, Bericht `docs/test-reports/phase-05.json` (`sha256:7dbd652a…`). CP7.

## 2026-11-28 — Organismische GUI, L0
- Owner IMPLEMENTATION GO für Living NSFE v1.2.0 FROZEN; Branch `feature/living-nsfe` ab `4e08ec7`.
- Wiedereinstieg nach E-11: STATUS (Gate 05 bestanden, 1027 Tests), NEXT, `make resume`.
- L0: Architektur v1.2.0 (Prüfsumme e5f2b132…), Freeze-Vermerk, ADR-0009 (Registry) ins Repository. Keine Codeänderung.
- L1: Register + Generator (REQ LF-02, LF-12, L1, L11, L12, L17, L19, L20, LNP-01, AC-17). Registertest `test/organism/register.test.ts` (13). Erster Verify: 2 rot (U18 Netzpuls 9000, TX23 DEC-Liste) → F2 IC-25, Erwartungen an v1.2.0 angeglichen, keine Lockerung. Zweiter Verify: Backend, Lints, trace_check grün; Frontend 793/793, 0 übersprungen; nur Drift der generierten Dateien (vor Commit erwartet).
- L2: Orakel (REQ LF-05, LF-07, LF-08, LF-09; K1–K5, C1–C3). 11 Orakeltests, beim ersten Lauf grün. Verify: 804/804, 0 übersprungen, alle Prüfungen grün.
- L3: Uhr, Pause, Stufen (REQ LF-03, LF-14, LF-15, LF-16, LNP-21, AC-03, SK-01). Tests: `clock.test.ts` (12), `controls.test.tsx` (5), Browser `[L3]` in `motion.test.ts` (3). F1 im eigenen Test (negatives Modulo); Testmodus-Markierung auf `window` umgestellt, weil `<html>` beim Init-Skript noch fehlt. Verify: 823/823, 0 übersprungen; nur Drift der generierten Begriffe vor Commit. Checkpoint CP-L1.
- L4: Halo (REQ LF-12, LF-02, SK-04, AC-12, LNP-28, MOT20, MOT26). Tests: `vital.test.ts` (7), `mot26.test.tsx` (2), Browser `[L4]` (4: Pseudoslot frei in 11 Sichten, Inhalt bitgleich über vier Phasen, Mastertakt/Pause, Ereignisvorrang). Befunde: Ring lag zunächst auf dem Rahmen (Inset misst ab Padding-Box) → Inset = Rahmenbreiten; Testausschnitt auf ganze Innenpixel (F1); V3T04 rot wegen Rohtoken → Rollenvariable (F1). Verify: 836/836, 0 übersprungen, EXIT 0.
- L5: Kopplung, Phasenspreizung, Resonanz (REQ LF-01, LF-05, AC-01, AC-05, L13, MOT23, MOT24). Befund beim Testentwurf: Ruhegraph aus den Resolver-Relationen hätte Fokuspartner immer schon phasengleich gemacht → G_R (Kopplungen) und G_F (Resolver) getrennt, wie LF-05 #6. Tests: `phase.test.ts` (20 inkl. AC-01 je Sicht), `phasefield.test.tsx` (3), Browser `[L5]` (2). Verify: 860/860, 0 übersprungen, EXIT 0.
- L6: Raumfunktionen + Linter (REQ LF-07, LF-08, LF-09, LF-10, LF-19, LF-20, LNP-35, LNP-37, LNP-38, LNP-39, L11–L26). `space.test.ts` (14) beim ersten Lauf grün; `laws.test.ts` (8): eigener L12-Checker lieferte zunächst einen falschen Treffer (Lookahead ließ `animation: none` durch) → F1. Verify: 880/880, 0 übersprungen, EXIT 0. Checkpoint CP-L2.
- L7: Topologie-Schalen (REQ LF-09, MOT27, L21, L25, LNP-35). `shells.test.ts` (8), Browser `[L7]` (1). Befunde: ALIGN/CELL behalten heutige Lagen (Machbarkeit nur für bewegte Schalen); Keyframes müssen absolute Lagen tragen (CSS-Transform ersetzt SVG-Attribut); Messung der gleichzeitig Bewegten auf exakte Zeitpunkte statt Frame-Intervalle umgestellt (dritte Korrektur dieses Tests, danach grün). Fehlendes CSS für Zellen und Kanten ergänzt. YAML-Begriff ohne Apostroph. Verify: 889/889, 0 übersprungen; nur Drift der generierten Begriffe vor Commit.
- L8: View 00 Prüfstand (REQ LF-18, DQ-04, L14, L23, L28, AC-18 teilweise). `bench.test.ts` (5), Browser `[L8]` (2, darunter L14 bitgleich über zwei Läufe). Sichtprüfung per Screenshot: Feldlabels und Glyphen unlesbar → Textfarbe für die Prüfstandsfläche; Membran mit zu kleiner Zeichenfläche angesetzt → echte Halbdiagonale, Rahmen wo kein Beweis. Verify: 896/896, 0 übersprungen; nur Drift des neuen Begriffs vor Commit. Checkpoint CP-L3.
- L9: VL3 experimentell, Leistung (REQ LF-16, AC-16, SK-01, 14.10). `perf.test.ts` (1), Browser `[L9]` (3), alle beim ersten Lauf grün. Verify: 900/900, 0 übersprungen, EXIT 0.
- Gate Living NSFE (Phase-05-Umfang auf Commit `10038b0`, `tools/report.py --out docs/test-reports/lnsfe-gate-l9.json`, damit `phase-05.json` und STATUS von `main` unberührt bleiben): **bestanden** — 1147 Tests, 0 fehlgeschlagen, 0 übersprungen, alle Drift-Prüfungen grün, Hash `sha256:a091ac81…`. CP-L4.
- 2026-11-28 — Visuelle Manifestation M1 (`review/lnsfe-visual`, Addendum v1.2.1), P1–P3: Membran D1/D2 nachgerechnet (Mittelwert-Schwelle bei dichten Nachbarlappen negativ), zertifizierte Abtastung; Kelch-Geometrie in semiontics; View 00 neu; Sichtprüfung per Screenshot gegen das Zielbild (Bogenlabels, Titel, Brückenklammer, Grund korrigiert). Verify: 908/908, 0 übersprungen; nur Drift der generierten Dateien vor Commit.
- P4: Aufnahmen M1 (3 Videos, EN/DE, echtes Backend); Gate auf `3990be5` bestanden (1155 Tests, 0 fehlgeschlagen, 0 übersprungen, `sha256:c3931044…`). Tag `lnsfe-visual-cp4`.
- P5: M1-Verdichtung (Licht, Körper, Kelch-Strom, DEC-09 nur am Rand), ADR-0009 Zeile P5; `calyx.test.ts` (7). Sichtprüfung per Screenshot: Füllung offener Hautpfade zerfiel in Sehnen → geschlossene Gewebekontur + offene Haut (F1); CSS-Füllung überdeckte Kugel-Verlauf (F1); Feldlabels kreuzten Stromspuren → Bogenlabels am Körper; Z1-Slot verdeckte Zellen → außerhalb des Organs. Verify 1: 2 rot ([L8] Membranzählung, [P3] Phasen) — Gewebekörper trug die Klasse der Haut (F1) → eigene Klasse `bench-organ-body`, Gewebe ruht, Haut atmet darüber.
- P5-Gate: Verify 2 grün (915/915, EXIT 0); Gate auf `56d2e7a` bestanden (1162 Tests, 0/0, `sha256:4f05cb8d…`). Tag `lnsfe-visual-cp5`. Aufnahmen M1 neu (echtes Backend).
- P6 (CP6): Abschlusskalibrierung M1, IC-28. Sichtprüfung EN/DE per Screenshot: Glanzlicht-Kreis von älterer CSS-Füllung überdeckt (F1); Lichtwelle blieb bei Pause aktiv, da spätere Regel gleicher Spezifität `animation` neu setzte (F1, eigene Pause-/Statik-Regel); Slots kollidierten mit Titeln und Bühnenrand → untere Hälfte, Randschulter; Bogenkicker kollidierte mit F04-Label (DE) → links unter die Zeitspirale.
- P6-Gate: Verify grün im ersten Lauf (918/918, EXIT 0); Gate auf `16b18c1` bestanden (1165 Tests, 0/0, `sha256:dc4d0743…`). Tag `lnsfe-visual-cp6`. Aufnahmen M1 neu (echtes Backend).
- P7 (CP7): Auren, gekoppelte Atmung, konzentrische Ordnung, Barriere als Licht/Schatten, Lupe mit Werten, View-00-Demo 80 s mit Sprechtext; IC-29 (CP6-Welle verletzte RES-05, eigener Befund), IC-30 (Lupe außerhalb D3). Sichtprüfung EN/DE: Erzählkarte als eigenes Grid-Element brach das Layout → Bühnenspalte (F1); Spannungsfelder blieben bei Demo-Abschwächung hell → Zone Ω_A (F1); Schattentest: F04 liegt auf der Wand (Fenster), Prüfung über Winkelausdehnung.
- P7-Gate: Verify grün im ersten Lauf (921/921, EXIT 0); Gate auf `bc94770` bestanden (1168 Tests, 0/0, `sha256:b26a168e…`). Tag `lnsfe-visual-cp7`. Aufnahmen: Ruhe, Demo EN, Demo DE, Lupe.
- O1 (Addendum v1.3, `review/lnsfe-organism` ab CP7): organismische Bewegungsgrammatik G1–G13, Lupe v1.3, Demo-Kopplungen, Sprechtext v1.3; ADR-0010, IC-31. Sichtprüfung: Pulswelle unsichtbar unter Weichzeichner (F1); Messung im Headless-Browser: Filter auf der Bühne vervielfachen die Rasterkosten → alle Bühnenfilter aus, DEC-09-Textur entfällt, Orbit-Körper einzeln rotiert; Begriffe dürfen keine Feld-IDs tragen (TX24, F1); Klassenname `og-res-imp` traf die Textprüfung (`p\b`) → `og-res-pulse`.
- O1 Verify 1: rot (trace_check: ADR-0010 ohne Status-Zeile im Registerformat und nicht im Register, F1) → Status ACCEPTED, Registereintrag.
- O1-Gate: Verify 2 grün (929/929, EXIT 0); Gate auf `d8a8d0a` bestanden (1176 Tests, 0/0, `sha256:e7bbe5d4…`). Tag `lnsfe-organism-cp8`. Aufnahmen: Organismus, Resonanz, Demo EN/DE, Lupe.
- O2 (CP9, Addendum v1.3.1): Harmonie, Plastizität, Phasenfeld, Leuchthäute, Kometen, Tick-Ereignis, Kohärenzring, Presets, Zeitstrom G14. Befunde: Hover schaltete Taktdauern um (Phasensprünge, eigener Befund aus CP8) → Resonanzkorona statt Tempowechsel; Bandtest erfasste Einmal-Ereignisse → Ereignisband ausgenommen; Inverse-Satelliten lagen nicht auf Feldwinkeln (F1); Zeitstrom-Knoten 1 am Rand abgeschnitten (F1).
- O2 Verify 1 grün (936/936). O2b: Lesbarkeit für die Präsentation (Owner): „Achte auf“-Zeilen, Legende „Bewegung lesen“, ruhigerer Grund.
- O2-Gate: Verify grün (937/937, EXIT 0); Gate auf `1599a03` bestanden (1184 Tests, 0/0, `sha256:be3de058…`). Tag `lnsfe-organism-cp9`.
- O3 (CP10, Addendum v1.3.2): Glow-Ränder, Rücksprung, gemeinsame 80-s-Demo über beide GUIs mit Demo-Zeiger. Durchlauf im Browser: alle Wechsel (Approve → Abschluss, Metriken, Topologie, Zustandsvergleich, Rückkehr) erreicht; Ziele am unteren Rand lagen unter dem Overlay → Ziel vor dem Zeigen in die Bildmitte, Arbeitsfläche mit Unterrand während der Demo (F1).
- 2026-11-29 · O3-Fix (IC-32): Verify rot (TX28 DE ctx-exp geklemmt, TX29 33 Baselines). Pille kompakt, DE „Organismus“, Baselines nach Sichtprüfung ersetzt; Teilläufe TX28 DE 66/66, TX29 33/33 grün.
- 2026-11-29 · O3-Gate: verify 940/940 (0 Skips), Gate 1187/0/0 sha256:ae35beed…; Tag lnsfe-organism-cp10. Nächstes: Owner-Review CP10 lokal.
- 2026-11-29 · O4 / CP11: Addendum v1.3.3 (Ruhe, Tiefe, Lesbarkeit) nach Kalibrierung A–D = ja; Tests zuerst (grammar v1.3.3, calyx Bogenzeile 11), Umsetzung Bench/CSS/Begriffe, IC-33 Governor-Aufwärmphase. Ebenen 71 ≤ CP10 73.
- 2026-11-29 · O4-Gate: verify 948/948 (0 Skips), Gate 1195/0/0 sha256:629401c3…; Tag lnsfe-organism-cp11.
