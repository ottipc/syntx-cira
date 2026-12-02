# S₁.2 — Einstieg „Studios“ in der Ansichtsleiste · Abnahme der Referenzbilder

Stand 2026-12-02 · Branch `s1/ui` · Commit e00ce46 · Auftrag: Studios-Knopf in die bestehende Navigation, nur die
betroffenen Referenzbilder anpassen, Änderung zur Abnahme dokumentieren. Keine neue Funktion.

## Änderung

- **Ort:** Ende der Ansichtsleiste (Zone B, `ViewRail`), nach „11 Zeitleiste“, durch eine Haarlinie abgesetzt:
  `▸ Studios`. Führt nach `/studio/data` in der aktuellen Sprache (`?lang=de` bleibt erhalten). Aus den Studios führt
  „Analyse“ zurück. Kontextleiste (Zone A), Arbeitsfläche, Zeitleiste und Bench bleiben unverändert.
- **Warum die Leiste statt der Kontextleiste:** In Zone A verschob ein zusätzlicher Knopf das Layout und schnitt bei
  1280 × 720 den Experimenttitel ab (Geometrietest: `ctx-exp 467 > 406`). In der Leiste ist unter Punkt 11 freier Raum;
  nichts verschiebt sich.
- **Dateien:** `frontend/src/shell/ViewRail.tsx` (ein Listeneintrag), `frontend/src/app.css` (eine Regel
  `.rail .rail-studios`), Begriff `s1.nav.studios` (vorhanden: „Studios“ EN/DE).
- **Mitgenommen, kein neues Verhalten:** die Bereitschaftsanzeige der Studios akzeptiert nur einen echten
  Bereitschaftsdatensatz (200/503). Ein älteres Backend ohne `/readiness` brachte die Studio-Kopfzeile vorher zum
  Absturz; jetzt steht dort „Nicht bereit“. Gefunden durch den neuen DOM-Test für den Einstieg.

## Referenzbilder (TX29)

Betroffen sind genau die 33 Referenzen der Ansichtsleiste: 11 Ansichten × (1440 × 900 EN, 1920 × 1080 Präsentation,
1280 × 720 DE). Keine anderen Bilder. Vergleich alt ↔ neu mit pixelmatch (Schwelle 0,1). Alle Abweichungen liegen im
Leistenband unterhalb von Punkt 11 (x 0–218); jedes andere Pixel ist identisch. Die Abweichung lag schon vor der
Neuabnahme unter der Toleranz von 0,1 %; die Referenzen wurden trotzdem neu geschrieben, damit sie den Knopf zeigen.

| Referenz | SHA-256 alt (12) | SHA-256 neu (12) | abweichende Pixel | Anteil | Bereich |
|---|---|---|---|---|---|
| `ARCHITECTURAL_CLOSURE_INSPECTOR.png` | 45b297db4d7b | 741ecd4877d8 | 313 | 0.024% | x 0-218 y 468-498 |
| `ARCHITECTURAL_CLOSURE_INSPECTOR__1280x720__de.png` | 8d11b04c84e3 | dd5ae164be89 | 313 | 0.034% | x 0-218 y 487-517 |
| `ARCHITECTURAL_CLOSURE_INSPECTOR__1920x1080__presentation.png` | c81f89116de2 | e2a844daaf82 | 359 | 0.017% | x 0-218 y 644-681 |
| `EVENT_TIMELINE.png` | c7a29e1c45f5 | c8d79b2780a3 | 313 | 0.024% | x 0-218 y 468-498 |
| `EVENT_TIMELINE__1280x720__de.png` | 8467c31c52fd | 81895ce7d6f1 | 313 | 0.034% | x 0-218 y 487-517 |
| `EVENT_TIMELINE__1920x1080__presentation.png` | 5a6fa33bb736 | e4ec8cb8328d | 359 | 0.017% | x 0-218 y 644-681 |
| `FORWARD_SWEEP_INSPECTOR.png` | e59fbf937072 | 3cacc20c7acd | 313 | 0.024% | x 0-218 y 468-498 |
| `FORWARD_SWEEP_INSPECTOR__1280x720__de.png` | 6b169650ea5b | b1d09c9b1239 | 313 | 0.034% | x 0-218 y 487-517 |
| `FORWARD_SWEEP_INSPECTOR__1920x1080__presentation.png` | da5c7e0a9126 | e55b6c9aba91 | 359 | 0.017% | x 0-218 y 644-681 |
| `INVERSE_SWEEP_INSPECTOR.png` | 53f3e07656ed | d6eb10d71255 | 313 | 0.024% | x 0-218 y 468-498 |
| `INVERSE_SWEEP_INSPECTOR__1280x720__de.png` | db0ad7a72cdd | 4b84b9b70d94 | 313 | 0.034% | x 0-218 y 487-517 |
| `INVERSE_SWEEP_INSPECTOR__1920x1080__presentation.png` | 62996f83d4d6 | 5eeaa85c412d | 359 | 0.017% | x 0-218 y 644-681 |
| `OBSERVATION_INSPECTOR.png` | f00499aa1629 | f290135b3fdc | 313 | 0.024% | x 0-218 y 468-498 |
| `OBSERVATION_INSPECTOR__1280x720__de.png` | d9d82c22e2a4 | 7e0c37d704ee | 313 | 0.034% | x 0-218 y 487-517 |
| `OBSERVATION_INSPECTOR__1920x1080__presentation.png` | 6798224db8da | 1371b7180506 | 359 | 0.017% | x 0-218 y 644-681 |
| `SCENARIO_COMPARISON.png` | 182742a39bb8 | a1853ad68ab8 | 313 | 0.024% | x 0-218 y 468-498 |
| `SCENARIO_COMPARISON__1280x720__de.png` | 5e873cfddc1c | 3c662e26f42b | 313 | 0.034% | x 0-218 y 487-517 |
| `SCENARIO_COMPARISON__1920x1080__presentation.png` | e75374e1b14c | 3217820e9e49 | 359 | 0.017% | x 0-218 y 644-681 |
| `STRUCTURAL_GAP_INSPECTOR.png` | 64f7ce50ecb5 | 0af436ca8c7b | 313 | 0.024% | x 0-218 y 468-498 |
| `STRUCTURAL_GAP_INSPECTOR__1280x720__de.png` | 02dd05417241 | 53d10d9c74c4 | 313 | 0.034% | x 0-218 y 487-517 |
| `STRUCTURAL_GAP_INSPECTOR__1920x1080__presentation.png` | d9bbb0e8fdcd | 2aaac2b5193b | 359 | 0.017% | x 0-218 y 644-681 |
| `STRUCTURAL_METRICS.png` | 89a2a81876ff | d499127e63e4 | 313 | 0.024% | x 0-218 y 468-498 |
| `STRUCTURAL_METRICS__1280x720__de.png` | c401297bb981 | 98b54bca9832 | 313 | 0.034% | x 0-218 y 487-517 |
| `STRUCTURAL_METRICS__1920x1080__presentation.png` | d8e14e5e4fbb | 7bd097107002 | 359 | 0.017% | x 0-218 y 644-681 |
| `SYSTEM_FIELD_OVERVIEW.png` | aca15020089f | e70530f7c6dc | 313 | 0.024% | x 0-218 y 468-498 |
| `SYSTEM_FIELD_OVERVIEW__1280x720__de.png` | 01091f755262 | f55afe79560d | 313 | 0.034% | x 0-218 y 487-517 |
| `SYSTEM_FIELD_OVERVIEW__1920x1080__presentation.png` | 181450250d21 | 390c18fa5b64 | 359 | 0.017% | x 0-218 y 644-681 |
| `TEMPORAL_STATE_EXPLORER.png` | fc01375106e1 | 2b2e169cbafd | 313 | 0.024% | x 0-218 y 468-498 |
| `TEMPORAL_STATE_EXPLORER__1280x720__de.png` | 4768b3496977 | e26ddebac258 | 313 | 0.034% | x 0-218 y 487-517 |
| `TEMPORAL_STATE_EXPLORER__1920x1080__presentation.png` | 65247e1bf741 | c8c04c906d59 | 359 | 0.017% | x 0-218 y 644-681 |
| `TOPOLOGY_GRAPH.png` | 8f48ff43355b | 2a45644343e8 | 313 | 0.024% | x 0-218 y 468-498 |
| `TOPOLOGY_GRAPH__1280x720__de.png` | acd6f823d724 | f9ef763f2a82 | 313 | 0.034% | x 0-218 y 487-517 |
| `TOPOLOGY_GRAPH__1920x1080__presentation.png` | 9680300cb707 | d2642521f106 | 359 | 0.017% | x 0-218 y 644-681 |

Neu geschrieben mit `CIRA_UPDATE_BASELINES=1 npx vitest run test/browser/browser.test.ts -t TX29`, gesichtet, dann
ohne Update-Schalter geprüft (siehe „Prüfung“).

## Prüfung

- Neuer DOM-Test: Ansichtsleiste → `[data-action="to-studios"]` → `/studio/data?lang=de`, Studio-Kopfzeile erscheint.
- `make verify`: siehe Bericht `S1_2_S1_3.md`, Abschnitt „Nachtrag Einstieg“.
