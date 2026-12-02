# NEXT

## Organismische Bewegungsgrammatik (Branch `review/lnsfe-organism`, Addendum v1.3, ADR-0010)

Stand: **O1–O3 erledigt** (O3: Addendum v1.3.2, Glow-Ränder, Rücksprung, gemeinsame Demo; Gate `lnsfe-organism-cp10`; CP8/CP9 als Tags erhalten). Offen: Endwerte der Lupe v1.3, Leistung auf Präsentationshardware (Governor 05.6.3), Grammatik über View 00 hinaus (bisher nur G13-Aufladung in allen Sichten).

## Visuelle Manifestation M1 (Branch `review/lnsfe-visual`, Addendum v1.2.1)

Beschlüsse D1–D9: `docs/architecture/living-nsfe/ADDENDUM_v1.2.1_Kalibrierung.md`. Stand: **P1–P7 erledigt** (P7: Auren, Ordnung, Barriere aus Licht/Schatten, Demo 80 s; Gate `lnsfe-visual-cp7`). Demo: `/bench/living/<exp>?tick=3&demo=1` (EN) bzw. `&lang=de`. **D3-Kalibrierung vorbereitet:** Prüfstand `/bench/living/<exp>?tick=3`, Kalibrier-Lupe öffnen, vier Regler mit Live-Werten in den D3-Bereichen (Amplitude 0,06–0,08, Ring-Alpha 0,35–0,45 — steuert auch die Bahnen —, Hub 0–0,08, Ring 1–2 px) in EN und DE bei VL3 einstellen, „Export“ liefert `cira-calibration-manifest.json`; die gemeinsam bestätigten Werte gehen als Token-Änderung `tokens.manifest` mit ADR-Zeile ein. Offen: D3-Endwerte aus der Lupe, M2–M5, Z2, Anziehung ≤ 8 px.

## Organismische GUI (Branch `feature/living-nsfe`, ADR-0009)

Architektur Living NSFE v1.2.0 FROZEN (`docs/architecture/living-nsfe/`), Owner IMPLEMENTATION GO 2026-11-28.
Einheiten L0–L9 seriell (Freeze-Vermerk). Stand: **L0–L9 erledigt, Gate bestanden, CP-L4** (`lnsfe-cp-l4`; Bericht `docs/test-reports/lnsfe-gate-l9.json`, 1147 Tests, 0/0). Offen: Prüfstand PE-01…PE-21 mit Menschen (extern), Referenzhardware (DEP-V3-05), L27 Frame-Audit K1–K7, View-00-Restteile (Pipeline-Bogen, Spirale, Siegel, DEC-09-Textur, Klammer M01–M11), Kalibrierbefunde L8 (Flächenschranke für Gewebe, Z0-Kompaktform für ORBIT/HYPER); CR-ORG-01/02 erst nach Prüfstand (F3). Push und Merge-Entscheid beim Owner.
Ab `4e08ec7`; `main` und Präsentation unberührt; Übergabe je Checkpoint (CP-L1…CP-L4) als Git-Bundle.

## GUI-Generation v2 (Branch `feature/semiontic-gui-v2`, ADR-0008)

Architektur v2.0.3 eingefroren, Owner Implementation Release erteilt (2026-11-27). Einheiten U00–U30 nach
Kapitel 09.2/12 der Architektur. Stand: **U00–U30 erledigt** (CP1–CP7 getaggt `v2-cp1…7`; U14 FocusScope, U15 Fokusfeld
Ansicht 03, U16 Resolver und Fokusfeld in allen übrigen Ansichten, U17 ansichtsübergreifender Fokus). Alle Einheiten erledigt. Offen/extern: V2T24 (Wahrnehmungsstudie mit Menschen, Kit liegt bereit), absolute
Performance auf Referenz-Hardware (DEP-V3-05), Schließbewegung Zone E (MOT08, bewusst offen), AK-10 (DEP-07a).
Review-Paket: `docs/gui/review/README.md`. Push und Merge-Entscheid beim Owner.
Vermerkt für U27: Schließen der Zone E mit Bewegung.
`main` bleibt auf `ac5073b`; Übergabe je Checkpoint als Git-Bundle.

Offen aus U15 für spätere Einheiten: schmale Attributspalte in Ansicht 03 bei DE-Präsentation 1280×720 (Umbruch
„Weicht vom Referenzwert ab“) gehört zur Kompositionsarbeit U23/U27.

## Vorher offen (unverändert)

Phasen 01–05 abgeschlossen (Gate 05 bestanden, Report `docs/test-reports/phase-05.json`). Offen und außerhalb dieser
Umgebung bzw. dieses Mandats:

1. **AK-10 / DEP-07a** — auf einem Rechner mit Docker-Daemon: `make compose` (compose up --build --wait + `tools/smoke.sh`),
   danach `make gate PHASE=05`; der Report führt dann die Suite `smoke` und setzt AK-10 nach ihrem Ergebnis.
2. **DEP-02** — reale Engine anbinden (LocalAdapter/ApiAdapter); bis dahin bleiben alle Rekonstruktionen FIXTURE.
3. **DEP-01 / DEP-08** — R/I-Operatorsemantik und Σ02–Σ29-Bezeichnungen aus dem Engine-Register; GUI zeigt
   „Label not yet provided“ (LABEL_UNAVAILABLE).
4. **RV-GUI-07** — Demo-Zeitfenster und Hauptsequenz bestätigen (`frontend/src/demo/demo.steps.json`, Test AK-11).
5. Push: Schreibzugriff auf `ottipc/syntx-cira` in dieser Umgebung nicht gewährt — Commits liegen lokal; Übergabe als
   Git-Bundle/Patch möglich.
- 2026-11-29 · O4 (Addendum v1.3.3, CP11) erledigt, Gate `lnsfe-organism-gate-o4` bestanden, Tag `lnsfe-organism-cp11`. Nächstes: Owner-Review CP11 lokal.
