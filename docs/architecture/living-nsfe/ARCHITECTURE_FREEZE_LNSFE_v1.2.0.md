# CIRA — Architecture Freeze Record · Living NSFE GUI v1.2.0

| Feld | Wert |
|---|---|
| Eingefrorene Architektur | `SYNTX_CIRA_Living_Neurovisual_Semiontic_GUI_Field_Architecture_v1.2.0_FROZEN.md` (dieser Ordner), SSOT der organismischen GUI |
| Prüfsumme (Markdown) | `sha256:e5f2b132d9083087244a6f1725221fa841ecd13881b452ec265dc8e5abb810d3` |
| Freeze | 2026-11-28 · Vier-System-Bestätigung (GPT, Gemini, Claude, Systemarchitekt) · OWNER GO — ARCHITECTURE FREEZE |
| Implementierungsfreigabe | 2026-11-28, Owner (Ottavio Braun): IMPLEMENTATION GO, Umsetzung durch Claude, seriell, eine Instanz |
| Branch | `feature/living-nsfe` ab `4e08ec7` (`feature/semiontic-gui-v2`, Gate 05 bestanden); `main` und Präsentation unberührt |
| Rahmen-ADR | ADR-0009 |
| Übergeordnet | Paket v1.0.2 (Verträge, Metriken, Zustandsräume) und GUI-Architektur v2.0.3 bleiben in Kraft; ADR-0009 revidiert nur v2.0.3 05.14 (Kanäle V und Φ) |

## Beschlüsse (Kap. 22.2 der Architektur)

DQ-01 bis DQ-19 beschlossen. Ergänzend aus der Strategie-Kalibrierung (2026-11-28):

| Nr | Beschluss |
|---|---|
| SK-01 | VL3 wird implementiert und experimentell verfügbar gemacht; VL1 bleibt Standard (DQ-08) |
| SK-02 | Branch `feature/living-nsfe` ab `4e08ec7` |
| SK-03 | serielle Umsetzung durch eine Instanz |
| SK-04 | Halo-Schicht: Adressierung über `semAttrs` (`data-vit`), Schicht als Pseudoelement; SVG-Träger mit eigenem Halo-Element; Halo-Ausdehnung ≤ min(A·Größe, Abstand/2 − g_min) (F2-Präzisierung von R-X1, LNP-33) |

## Einheiten (Execution Strategy)

L0 Freeze-Doku · L1 Register + Generator · L2 Oracles · L3 Uhr/Pause/Stufen (CP-L1) · L4 Halo · L5 Spec/Phasen/Resonanz ·
L6 Raumfunktionen + Linter (CP-L2) · L7 Topologie-Schalen · L8 View 00 als Prüfstandsseite (CP-L3) · L9 VL3 experimentell + Gate (CP-L4).
