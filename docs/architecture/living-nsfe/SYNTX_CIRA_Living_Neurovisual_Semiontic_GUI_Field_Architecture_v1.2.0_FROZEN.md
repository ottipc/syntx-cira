---
title: "SYNTX CIRA — LIVING NEUROVISUAL SEMIONTIC GUI FIELD ARCHITECTURE"
subtitle: "Scientific, Organismic and Software Field Reference Architecture"
---

<section class="cover">
<img class="cover-mark" src="emblem-calyx.png" alt="">
<p class="cover-kicker">SYNTX · System Field Engineering · Architecture First</p>
<h1 class="cover-title">SYNTX CIRA — LIVING NEUROVISUAL SEMIONTIC GUI FIELD ARCHITECTURE</h1>
<p class="cover-sub">Scientific, Organismic and Software Field Reference Architecture</p>
<p class="cover-version">Version v1.2.0 · FROZEN · 28.11.2026</p>
<table class="cover-meta">
<tr><td>Dateiname</td><td><code>SYNTX_CIRA_Living_Neurovisual_Semiontic_GUI_Field_Architecture_v1.2.0_FROZEN.pdf</code></td></tr>
<tr><td>Methodik</td><td>System Field Engineering · Architecture First · autonome rekursive Architekturentwicklung</td></tr>
<tr><td>Phase</td><td>Architecture Only — keine Implementierung, kein Code im Repository, keine schreibende Repository-Operation</td></tr>
<tr><td>Repository</td><td><code>ottipc/syntx-cira</code>, nur lesend; Arbeitsstand Branch <code>feature/semiontic-gui-v2</code> auf <code>4e08ec7</code> (Gate 05 bestanden, CP7); <code>main</code> unberührt</td></tr>
<tr><td>Eingangsfeld</td><td>SYNTX Living NSFE v1.0.0 (18 S.) · SYNTX NSFE v0.1 (Claude-Durchgang) · CIRA-Repository · Auftrag „Living Neurovisual Semiontic GUI Field Architecture“ · Architektur v1.0.0 (Claude) · Kalibrierungsrückgabe Gemini · Kalibrierungsposition GPT · Freeze-Bestätigung (GPT, Gemini, Systemarchitekt)</td></tr>
<tr><td>Verfasser</td><td>Claude (Opus 5.5); kalibriert mit GPT und Gemini; eingefroren durch den Systemarchitekten</td></tr>
<tr><td>Status</td><td><strong>ARCHITECTURE FROZEN</strong> — Vier-System-Bestätigung (GPT · Gemini · Systemarchitekt · Claude), OWNER GO 28.11.2026; DQ-01 bis DQ-19 beschlossen (Kap. 22.2)</td></tr>
</table>
<p class="cover-note">ARCHITECTURE FROZEN · IMPLEMENTATION GO IS NOT GRANTED. Die Umsetzung beginnt erst nach gesonderter Freigabe, in einem neuen Branch, nach Kap. 22.7.</p>
</section>

<div class="pb"></div>

# 00 — Lesart, Kennzeichnung, Grenzen {.unnumbered}

## 00.1 Aussageklassen

Jede tragende Aussage trägt eine Marke. Die Marken setzen die Konvention der Living NSFE v1.0.0 fort und ergänzen eine Klasse für Befunde aus dem Repository.

| Marke | Bedeutung | Prüfbarkeit |
|---|---|---|
| **[R]** | Repository-Befund: in dieser Sitzung aus einer genannten Datei gelesen | Datei und Stelle sind angegeben |
| **[E]** | Empirischer oder theoretischer Literaturbefund | Quelle im Register (Kap. 23) mit Belegart |
| **[F]** | Formale Ableitung, in dieser Sitzung hergeleitet; wo gekennzeichnet zusätzlich numerisch nachgerechnet (Kap. 24) | Herleitung im Text |
| **[G]** | Architekturgesetz, das im künftigen Feld gelten soll und durch einen Test oder Linter geprüft wird | Prüfungs-ID genannt |
| **[H]** | Experimentelle Hypothese mit Falsifier; Status NOT_EXECUTED | Experiment-ID genannt |
| **[O]** | Offen, ungeklärt oder ausdrücklich der Vier-System-Kalibrierung vorgelegt | CAL-/DQ-ID genannt |

**Belegart bei [E].** (A) Abstract, Auszug oder Bibliografie in dieser Sitzung gelesen. (Ü) Aus einem Eingangsdokument übernommen, in dieser Sitzung nicht erneut geprüft. (V) Vorwissen, in dieser Sitzung nicht geprüft. Volltexte wurden nicht gelesen.

## 00.2 ID-Schema

| Präfix | Gegenstand | Herkunft |
|---|---|---|
| LF-01 … LF-18 | Organismische Softwarefelder dieser Architektur | neu |
| N01 … N12 | Implementierungsfelder der GUI-Generation v2 (bestehend) | Repository, Architektur v2.0.3 |
| LNP-01 … LNP-12 | Living Neurovisual Laws | Living NSFE v1.0.0 |
| LNP-13 … LNP-30 | CIRA-spezifische organismische Gesetze | neu |
| NP-, DK-, H-, E-, L1–L8, KP- | Gesetze, Dynamikprinzipien, Hypothesen, Experimente, Linter, Kalibrierpunkte | NSFE v0.1 |
| L9, L10, LH-, LE-, LC-, LK-, EF-, CAL-01 … CAL-08, KON-01/02 | Linter, Hypothesen, Experimente, Konzepte, Relationen, Felder, Kalibrierpunkte, Konflikte | Living NSFE v1.0.0 |
| L11 … L20, OH-, PE-, KON-03 …, CAL-09 …, DQ-, CR-ORG-, SI-, AC-, MOT20 … | Linter, Hypothesen, Experimente, Konflikte, Kalibrierpunkte, Entscheidungsfragen, Change-Request-Kandidaten, Integritätsbedingungen, Akzeptanzkriterien, Motion-Klassen | v1.0.0 |
| LF-19, LF-20, LNP-31 … 40, L21 … L28, OH-17 … 22, PE-16 … 21, KR-01 … 10, DQ-13 … 19, G-1 … G-4, GPT-01 … 05 | Felder, Gesetze, Linter, Hypothesen, Experimente, Kalibrierungsrelationen, Entscheidungsfragen, Gemini- und GPT-Punkte | v1.1.0 (Kap. 21); beschlossen im Freeze v1.2.0 (Kap. 22) |

## 00.3 Grenzen, die für das ganze Dokument gelten

1. **Keine Implementierung.** Es wurde keine Datei im Repository geändert, kein Branch angelegt, kein Commit erzeugt, keine Abhängigkeit installiert. Arbeitsbaum vor und nach der Sitzung: sauber (Kap. 24).
2. **Keine erfundenen Ergebnisse (E-02).** Kein Wahrnehmungseffekt dieses Dokuments ist gemessen. Alle Wirkungen sind [H] mit Status NOT_EXECUTED. Die numerischen Prüfungen in Kap. 24 prüfen Mathematik, nicht Wahrnehmung.
3. **Bestand bleibt.** Datenverträge, Metriken, Zustandsräume, funktionale Semantik, Zeichenregister, eingefrorene Regressionsbündel und `main` bleiben unverändert. Wo ein Vorschlag eine dieser Grenzen berühren würde, ist er als Change-Request-Kandidat (CR-ORG-…) der Klasse F3 markiert und nicht Teil der Architektur, die ohne Freigabe umsetzbar wäre.
4. **Darstellung kann nur deklarierten Wissensstatus treu zeigen.** Ob ein deklarierter Status stimmt, liegt im Datenvertrag der Quelle. Die Lebendigkeit des Organismus macht keinen Status wahrer.

## 00.4 Leseweg

Kap. 1–4 erschließen das Eingangsfeld, das Repository und die Grundlagen, und führen die beiden Untersuchungsrichtungen zusammen. Kap. 5–9 sind der Kern: Felder, Kopplung, Verträge, Mathematik. Kap. 10–13 beschreiben Bewegung, Sprache, Geometrie und Komposition. Kap. 14–16 bilden alles auf das Repository ab, mit View 00 als experimentellem Wahrnehmungsfeld. Kap. 17–20 enthalten Prüfstand, Diagramme, Akzeptanzkriterien und die Kalibrierungsagenda. Kap. 21 konsolidiert die Rückgaben von Gemini und GPT. Kap. 22 ist der Freeze: Beschlussregister, normativer Bestand, Änderungskontrolle und Eintrittsbedingungen der Implementierung. Kap. 23–24 enthalten Quellen und das Protokoll der ausgeführten Operationen.

## 00.5 Kernthese in fünf Sätzen

1. **Lebendigkeit ist in CIRA ein Zeichen, nicht Dekoration:** Eine ruhige, langsame Eigendynamik zeigt „hier ist ein Zustand gesichert“. Stille zeigt „hier fehlt Wissen“ [F].
2. **Lebendigkeit läuft auf eigenen Kanälen,** die mit den bedeutungstragenden Kanälen eines Zeichens disjunkt sind. Ein Wert, eine Farbe, eine Form, eine Position auf einer Skala ändert sich nie durch Atmung [G].
3. **Jede Kopplung im Organismus braucht eine Rechtfertigung im Vertrag.** Gemeinsamer Rhythmus, Anziehung und Membranen entstehen nur aus deklarierten Relationen. Alles Unverbundene wird gezielt phasenversetzt und auf Abstand gehalten [G].
4. **Der Organismus rechnet den Überblick nicht aus.** Er zeigt die Einzelzeichen so, dass das Ensemble-System des Menschen den Gist bildet. Damit bleibt das Rechenverbot im Frontend (TX26) gewahrt [F, R].
5. **Alles Lebendige hat eine statische Äquivalenz ohne Informationsverlust,** und der Mensch kann es jederzeit anhalten (WCAG 2.2.2) [G, E].
6. **Der Organismus bleibt in jeder Gestalt derselbe** (Identitätssignatur) und **verstärkt die Schleife mit dem Menschen nicht:** Seine Darstellung ist gedächtnislos gegenüber früheren Entscheidungen, und Zustimmung wie Ablehnung sind gleich auffällig (v1.1.0) [G].

## 00.6 Änderungsprotokoll v1.0.0 → v1.1.0

| Nr | Änderung | Anlass | Ort |
|---|---|---|---|
| Ä-01 | DQ-01 bis DQ-12 von Claude, Gemini und GPT übereinstimmend beantwortet; als vorläufig angenommen markiert | Kalibrierung | 20.10, 21.2 |
| Ä-02 | **Evaluationsbrücke** in View 00: drei getrennte Bänder M01/M05/M11 außerhalb der Barriere, Abweichungsnähte nur aus Server-Flag; kein Dreieck (LNP-40) | Gemini G-1, abgewandelt | 15.20, 21.3.1 |
| Ä-03 | Stillsaum als harte Projektionszone im Potentialfeld (LNP-38) | Gemini G-2 | LF-07, LF-13, 21.3.2 |
| Ä-04 | Typografische Invarianz (LNP-31) mit `swap` und metrik-angeglichener Ersatzschrift statt `block`; Korrektur: CIRA nutzt DejaVu Mono, nicht Plex Mono | Gemini G-3, GPT-05 | 21.3.3, 21.4.5 |
| Ä-05 | Audit-Isolation (LNP-32) | Gemini G-3 | LF-15, 21.3.3 |
| Ä-06 | Raumtreue in drei Ebenen (Zeichen, Region, Slot) statt globaler Flächen-Disjunktheit (LNP-36) | Gemini G-4, präzisiert | 9.1, 21.3.4 |
| Ä-07 | Perzeptive Kanaldisjunktheit mit vier Übersprechwegen, Konstruktionsregeln R-X1–R-X4 und Garner-Nachweis (LNP-33) | GPT-01 | LF-12, 21.4.1 |
| Ä-08 | Semantische Kontinuität K1–K7 bei Homotopien; Biegung nachgerechnet (LNP-34) | GPT-02 | 21.4.2 |
| Ä-09 | Identitätssignatur ID(O), Uhr ohne Rückstellung, neues Feld LF-19 (LNP-35) | GPT-03 | 21.4.3 |
| Ä-10 | Rekursionsgesetze R1–R4 der Mensch-System-Symbiose, neues Feld LF-20 (LNP-39) | GPT-04 | 21.4.4 |
| Ä-11 | Phasenmetrik auf S¹ mit verbotener Zwischenzone; Membranzugehörigkeit ganzer Zeichenflächen über Lipschitz-Schranke, nachgerechnet (LNP-37); Wahrnehmungstreue Δ_T | GPT-05 | 9.6, 21.4.5 |
| Ä-12 | Kopplungsmatrix auf 20 Felder; Kreisprüfung und Planungsordnung neu | Folge | 7.2, 7.4 |
| Ä-13 | Linter L21–L28, Hypothesen OH-17–22, Experimente PE-16–21, Akzeptanz AC-19/AC-20 | Folge | 17, 19, 21.7 |
| Ä-14 | Neues Kapitel 21; Quellen und Operationsprotokoll werden Kapitel 22 und 23 | Struktur | — |

## 00.7 Änderungsprotokoll v1.1.0 → v1.2.0 FROZEN

| Nr | Änderung | Ort |
|---|---|---|
| F-01 | GPT bestätigt DQ-13 und stimmt DQ-01–DQ-19 zu; Gemini und Systemarchitekt bestätigen; OWNER GO — ARCHITECTURE FREEZE | 22.1 |
| F-02 | Alle 19 Entscheidungen als beschlossen eingetragen; Beschlussregister | 20.10, 21.2, 21.9, 22.2 |
| F-03 | Neues Kapitel 22 Architecture Freeze: normativer Bestand, nicht eingefrorene Parameter mit festen Bändern, Erhaltungsgarantie, Änderungskontrolle, Eintrittsbedingungen der Implementierung, Integrität | 22 |
| F-04 | Quellen und Operationsprotokoll werden Kapitel 23 und 24 | — |
| F-05 | Keine inhaltliche Änderung an Feldern, Gesetzen, Mathematik oder Verträgen gegenüber v1.1.0 | — |

<div class="pb"></div>


# 1 Aggregiertes Architekturfeld

## 1.1 Bestandteile des Eingangsfelds

| ID | Ressource | Umfang | Rolle in dieser Architektur | Gelesen |
|---|---|---|---|---|
| IN-1 | SYNTX — Living Neurovisual Semiontic Field Engineering, Consolidated Scientific and Organismic Reference Architecture v1.0.0 | 18 Seiten, Kap. 01–17 | Organismische Referenzarchitektur: ΩL-0 … ΩL-6, LNP-01–12, LVML-8-Tupel, LC-01–08, LH-01–08, CAL-01–08, ORG-01–08 | vollständig (Text, 838 Zeilen) |
| IN-2 | SYNTX NSFE Forschungs- und Referenzarchitektur v0.1 (Claude-Durchgang) | Projekt-Dokument | Wissenschaftliches Fundament: NP-01–14, DK-01–09, H01–H16, E01–E15, SFG, Funktor, Gruppentreue GT, KP1–KP8 | vollständig |
| IN-3 | CIRA-Repository `ottipc/syntx-cira`, Branch `feature/semiontic-gui-v2` @ `4e08ec7` | 153 Dateien `frontend/src`, 82 Python-Module `backend/app`, 28 JSON-Schemas, 7 Feldverträge | Softwarearchitekturfeld: Verträge, Zeichenregister, Tokens, GUI-Felder N01–N12, Prüfungen | gezielt, siehe Kap. 2 und 22 |
| IN-4 | Architektur v2.0.3 (GUI-Generation, eingefroren) im Repository | 2758 Zeilen | Gesetze der bestehenden GUI: Isolationsgesetze, Motion-Klassen MOT01–19, Schichten L0–L10, Platzierungsgesetz | Kap. 01, 02, 04.1, 04.4, 05.5–05.7, 05.13–05.14 |
| IN-5 | Auftrag „Living Neurovisual Semiontic GUI Field Architecture“ | 15 Abschnitte | Zielboundary, Pflichtinhalte, Integritätsboundary | vollständig |
| IN-6 | Kalibrierungsrückgabe Gemini zu v1.0.0 | DQ-Votum, Schärfungen G-1–G-4 | Kalibrierung (Kap. 21) | vollständig |
| IN-7 | Kalibrierungsposition GPT zu v1.0.0 | DQ-Votum, Relationen GPT-01–05 (Überschriften) | Kalibrierung (Kap. 21) | vollständig (Kurzfassung) |

INP-01 (Gemini NSFE v1.0.0) liegt nicht direkt vor; es ist über IN-1 vermittelt (Ü).

## 1.2 Was das Eingangsfeld bereits entschieden hat

| Bereich | Stand nach IN-1 und IN-2 | Klasse |
|---|---|---|
| Zwei Regime der Vitalität | Grundrespiration 0,04–0,10 Hz, Amplitude ≤ 4 %, nur auf der Trägerschicht ΩL-1; Zustandsänderungen im Ereignisband 80–200 ms (LNP-01) | Ü, [G] in IN-1 |
| Epistemische Stille | Alle Abwesenheitsklassen bewegungslos, Kopplung K = 0, offen konturiert, schraffiert (LNP-02, INV-ORG-05) | Ü |
| Vertragsgebundene Kraft und Phase | Anziehung und Kuramoto-Kopplung nur bei deklarierter Relation (LNP-03); Mindest-Abstoßung zwischen Unverbundenen (INV-ORG-02) | Ü |
| Atomare Zustandswahrheit | Kein Zwischenbild zeigt einen nicht existierenden Wert (LNP-05) | Ü |
| Drei Achsen der Epistemik | Geltung G, Evidenz Ev, Auswertbarkeit Au, getrennt kodiert (LNP-06, KP1) | Ü |
| Irreduzible Rationalität | Kein Gesamtindex, Brüche n/d sichtbar (LNP-07) | Ü |
| Gestufte Homotopie | Drei Phasen beim Schalenwechsel; Mengenvergleich in der ausgerichteten Schale (LNP-10) | Ü |
| Statische Äquivalenz | Reduzierte Bewegung und Leistungsengpass ohne Informationsverlust (LNP-11, Σ11) | Ü |
| Quarantäne-Vorrang | Header-Mismatch friert in 0 ms ein (LNP-12) | Ü |
| Prüfstand | Perception Test Bench mit getrennten Wahrnehmungs- und Urteilsstudien (ΩL-6, IN-2 Kap. 12) | Ü |

## 1.3 Was das Eingangsfeld offen lässt

| Nr | Offene Stelle | Wo | Wird hier bearbeitet in |
|---|---|---|---|
| O1 | Wie Lebendigkeit **über die Hintergrundschicht hinaus** auf Zeichen, Membranen, Relationen und Komponenten kommt, ohne NP-07 und LNP-01 zu brechen | Auftrag 08; IN-1 hält Respiration auf ΩL-1 | Kap. 4.3, 5, 10 (Vitalitätszeichen) |
| O2 | Abbildung der drei Achsen auf die tatsächlichen CIRA-Enums | CAL-03 | Kap. 6 (LF-02), Kap. 8 |
| O3 | Wie Kuramoto-Kopplung ohne spuriöse Synchronität umgesetzt wird (minimale Phasendifferenz) | CAL-05 | Kap. 9.4 (Phasenspreizung, nachgerechnet) |
| O4 | Wie Turing-Hüllen Gruppentreue **garantieren** statt nur nahelegen | IN-1 09.4, CAL-04 | Kap. 9.6 (Membran-Invariante) |
| O5 | Präzisionsgewichtete Salienz Π(s)·ε(s), obwohl CIRA keine Präzision liefert | IN-1 LNP-08 vs. Repository | Kap. 2.6, 9.9, CAL-14 |
| O6 | Leistung auf realer Hardware und im Software-Renderer | IN-1 nennt 60-Hz-Budget; Repository-Messung U30 | Kap. 6 (LF-16), Kap. 14.9 |
| O7 | Determinismus der Darstellung (visuelle Baselines, TX33) bei Dauerbewegung | nicht behandelt | Kap. 6 (LF-03), Kap. 14.10 |
| O8 | View 00 existiert im Vertrag nicht (11 ViewIds) | Repository | Kap. 14.11, CR-ORG-01 |
| O9 | Pflicht zur Pause bei Dauerbewegung (WCAG 2.2.2) | nicht behandelt | Kap. 6 (LF-03), LNP-21 |
| O10 | Gefahr, dass Lebendigkeit als „Live-Engine“ gelesen wird, obwohl CIRA nur FIXTURE/IMPORTED zeigt | nicht behandelt | KON-07, OH-09 |

## 1.4 Das aggregierte Feld als Ausgangsraum

[F] Das Ausgangsfeld dieser Architektur ist

```text
Ω₀ = IN-1 ⊕ IN-2 ⊕ IN-3|IN-4 ⊕ IN-5
```

Dabei ist IN-3|IN-4 das Repository **mit** seinen eingefrorenen Gesetzen. Das ist die wichtigste Verschiebung gegenüber IN-1: IN-1 entstand ohne Repository-Inspektion (IN-1, Kap. 15). Viele seiner Gesetze treffen im Repository auf schon geltende, strengere oder anders geschnittene Gesetze (Kap. 2.8). Wo beide sich widersprechen, gilt hier folgende Reihenfolge:

| Rang | Quelle | Begründung |
|---|---|---|
| 1 | Datenverträge, Zeichenregister, eingefrorene Architekturgesetze des Repositorys (v1.0.2, v2.0.3) | Sie sind freigegeben und getestet; ihre Änderung ist F3 |
| 2 | IN-5 Zielboundary und Integritätsboundary | Auftrag des Systemarchitekten |
| 3 | IN-1 Gesetze LNP-01–12 | konsolidierte, aber noch nicht kalibrierte Referenz |
| 4 | IN-2 Gesetze und Hypothesen | Vorstufe von IN-1 |
| 5 | Eigene Ableitungen dieser Architektur | stehen unter Kalibrierungsvorbehalt |

Wo Rang 2 (lebendiger Organismus über alle Ebenen) mit Rang 1 (z. B. „keine Bewegung in Panels oder nahe Zeichen“, v2.0.3 05.14) kollidiert, löst diese Architektur den Konflikt nicht durch Überschreiben. Sie schlägt eine Gesetzesrevision vor (ADR-Kandidat ADR-0009, Kap. 14.12), die in der Vier-System-Kalibrierung entschieden wird.

<div class="pb"></div>

# 2 Repository-Architekturrekonstruktion

Alle Aussagen dieses Kapitels sind [R] und beziehen sich auf den Stand `4e08ec7`. Die rekonstruierten Gesetze stammen aus Architektur v2.0.3 und dem Konsolidierten Paket v1.0.2, die im Repository liegen.

## 2.1 Systemfelder des Backends (F01–F07)

| Feld | Verantwortung | Verträge (Auswahl) | Ort |
|---|---|---|---|
| F01 Topologie | Knoten, Attribute, Wertdomänen, Relationen `depends_on`, `reports_to`, `provides` | `ImmutableTopology`, `NodeView`, `RelationView` | `backend/app/contracts/f01.py` |
| F02 Governance | Regeln, dreiwertige Auswertung TRUE/FALSE/UNEVALUABLE, Entscheidungen | `GovernanceDefinition`, `RuleView`, `Decision2` (APPROVED/REJECTED), `Decision3` | `f02.py` |
| F03 Szenario/Ist-Zustand | Szenarien, Ereignisse, Ist-Zustand Ω_A, Experiment-Ansicht | `ActualState`, `ExperimentView` (inkl. `openness`, `stage_status`) | `f03.py` |
| F04 Beobachtung | Beobachtungsfenster, Quellen, Beobachtungsdatensätze, Kontinuität, Verzögerung | `ObservationBundle`, `ProjectedValue.stale`, `DeltaStateO`, `Continuity` | `f04_public.py`, `f04_record.py` |
| F05 Rekonstruktion | Vorwärts- und Zielsweep, Lücken, offene Relationen, Zusammenführung, Abbruch | `ForwardResult`, `InverseResult`, `StructuralGap`, `OpenRelation`, `MergeConflict`, `TerminationReason`, `DeltaStateR`, `DeltaCoupling` | `f05.py` |
| F06 Metriken | M01–M11 als exakte Brüche, Aggregation, Lückenabgleich | `MetricResult`, `MetricStatus`, `UndefinedReason`, `GapMatch`, `Verdict` | `f06.py`, `metrics/m01.py … m11.py` |
| F07 Interface | Projektionen mit Header-Guard, Sitzung, Sichten | `ProjectionHeader`, `Block`, `ExperimentSession`, `ViewId`, `ViewStatus`, `GuardClass` | `f07.py`, `api/projections.py` |

**Verbotene Kopplungen** (`contracts/coupling_matrix.json`): F03 → F05, F06 → F05, F07 → F05. Das ist die Informationsbarriere: Die Rekonstruktion sieht den Ist-Zustand nie. In der GUI ist sie das Zeichen SEM-019 „Information barrier“ (Doppellinie in `eval.violation`).

## 2.2 Zustandsräume und Wissensstatus (Enums)

| Enum | Werte | Bedeutung für den Organismus |
|---|---|---|
| `StateSpace` | A, O, R | drei Räume: Referenz (Ist), Beobachtung, Rekonstruktion |
| `Applicability` | APPLICABLE, NOT_APPLICABLE | Achse Geltung G |
| `ObservationStatus` | KNOWN, UNKNOWN, NOT_APPLICABLE | Evidenz im Raum O |
| `ReconstructionStatus` | DETERMINED, UNDETERMINED, NOT_APPLICABLE | Bestimmtheit im Raum R |
| `EpistemicClass` | SOURCE_OBSERVATION, SOURCE_STATEMENT, STRUCTURAL_DERIVATION, HYPOTHESIS, OPEN_REFERENCE | Achse Evidenz Ev (Herkunft des Wissens) |
| `RuleResult` | TRUE, FALSE, UNEVALUABLE | Achse Auswertbarkeit Au |
| `MetricStatus` · `UndefinedReason` | EVALUATED, UNDEFINED · ZERO_DENOMINATOR, INPUT_MISSING | Undefiniertheit mit Grund |
| `ContentAvailability` | AVAILABLE, NOT_AVAILABLE_AT_TICK | Abwesenheit zu einem Tick |
| `CouplingStatus` | EFFECTIVE, POSSIBLE, UNKNOWN_OPEN | Status rekonstruierter Kopplungen |
| `GapStatus` | OPEN, CLOSED_IN_RESULT | strukturelle Lücken |
| `AssessmentStatus` | MET, NOT_MET, UNDETERMINED | Zielbewertung im Zielsweep |
| `TerminationReason` | CONVERGED, ENGINE_REPORTED_STOP, BUDGET_EXHAUSTED, TRUNCATED, ERROR, CANCELLED | Abbruchsiegel |
| `DataOrigin` | SYNTHETIC, FIXTURE, ENGINE, IMPORTED, ILLUSTRATIVE | Herkunft der Daten |
| `ExecutionStatus` | CREATED, RUNNING, COMPLETED, PARTIAL, FAILED, BLOCKED | Ausführungszustand |
| `ViewStatus` | IDLE, LOADING, READY, VIEW_DATA_UNAVAILABLE | Guard-Zustand einer Sicht |

**Befund [R].** Kein Vertrag enthält eine Präzision, Konfidenz oder Wahrscheinlichkeit (Suche nach `confidence|precision|probab|certainty` in `backend/app/contracts/`: kein Treffer). Der Wissensstatus ist in CIRA vollständig **kategorial**. Für die Architektur folgt daraus: Π(s) aus LNP-08 ist für CIRA nicht belegt (Kap. 9.9).

**Befund [R].** `ContentOpenness` liefert sechs Zähler: `undetermined`, `unknown_observations`, `open_references`, `open_relations`, `structural_gaps_open`, `unevaluable_rules`. Gesamtmengen werden nicht geliefert, also lässt sich keine „Anteil offen“-Größe ohne Rechnung im Frontend bilden.

## 2.3 Frontend-Teilfelder und Importmatrix

| Nr | Teilfeld | Ordner | Darf importieren (G03.3, TX25) |
|---|---|---|---|
| F07.1 | Session | `session/` | nichts |
| F07.2 | Access | `access/` | Session |
| F07.3 | Provenance | `provenance/` | Session, Access |
| F07.4 | Semiontic Core | `semiontics/` (generierte Tokens, 24 Primitive, Fokus, Motion) | Language |
| F07.5 | Language | `language/` | — |
| F07.6 | Shell | `shell/` (AppShell, AmbientField, NeuralField, stageAnchor, Wordmark, ProvenanceDrawer …) | alles außer Views |
| F07.7 | Views | `views/01 … 11`, `_common` | Session, Access, Provenance, Semiontic, Language, Control |
| F07.8 | Time | `time/` (TickRail) | Session, Access, Semiontic, Language |
| F07.9 | Control | `control/` (Dialoge, AuthorizeDialog, Export) | Session, Access, Semiontic, Language |
| F07.10 | Demo | `demo/` (8 Schritte à 10 s) | Session, Semiontic, Language |

`contracts/generated` dürfen nur Access, Provenance und `views/*/model.ts` importieren. **Rechenverbot (INV-STR-07, TX26):** ViewModels und Komponenten enthalten keine Arithmetik und keine Vergleiche auf Domänenwerten. Erlaubt ist Layout-Arithmetik in `shell/` und `semiontics/`. Ein AST-Lint (`scripts/lint-arch.mjs`) prüft das.

**Folgerung [F].** Jede organismische Rechnung (Phasen, Potentiale, Membranen, Homotopien) muss in `semiontics/` oder `shell/` liegen und rein über Props gespeist werden. Views dürfen dem Organismus nur auswählen und ordnen.

## 2.4 Zeichenregister (38 SEM, 8 DEC)

Quelle: `frontend/semiontics/cira.semiontics.yaml` v1.1.0 (handgepflegt, Generator `tools/gen_semiontics.py`).

| Gruppe | SEM | Kanäle (Form · Farbe · Glyphe · Muster) |
|---|---|---|
| Raumanker | 001 Referenz · 002 Beobachtung · 003 Rekonstruktion | Rechteck scharf · gefast · Achteck doppelt; `space.actual` / `.observed` / `.reconstructed` |
| Beobachtung | 004 beobachtet ● · 005 verzögert ◐ · 006 nicht beobachtet ○? | 006 gestrichelter Rahmen, Schraffur `open.hatch`, nie rot |
| Rekonstruktion | 007 nicht bestimmt ○/ · 009 keine Rekonstruktion zum Tick —@t | 007 Achteck offen mit Schrägstrich, Schraffur |
| Geltung | 008 nicht anwendbar N/A | gepunktetes leeres Rechteck, `open.absent`, zählt nicht als Lücke |
| Auswertung | 010 erfüllt ◆1 · 011 verletzt ◆0 · 012 nicht auswertbar ◇⊥ | Raute; 012 schraffiert, immer mit Grund |
| Herkunft | 013 Fixture · 014 synthetisch · 015 Engine · 016 importiert · 017 illustrativ | Kapsel (OriginBadge) |
| Epistemik | 018 Epistemische Klasse | Kapsel; OPEN_REFERENCE nie bei DETERMINED |
| Struktur | 019 Informationsbarriere ‖ · 020 Recovery-Schleife · 037 Kopplungslinie | 019 Doppellinie, kein Durchgriff |
| Metrik | 021 rationale Metrik · 022 undefinierte Metrik ∅ | 021 nie ohne n/d, nie Gesamtindex; 022 nie 0,00 |
| Zeit/Änderung | 023 Zustandsänderung · 030 Kontinuitätsband · 031 außerhalb Beobachtungsfenster | — |
| Lücken | 024 offene Lücke · 025 geschlossene Lücke · 026 Zusammenführungskonflikt | — |
| System | 027 Engine-Datum · 028 Quarantäne ⚠ · 029 Abbruchsiegel ▣ · 032 Ausführungsstatus | 028 maskiert veraltete Daten sofort |
| Interaktion | 033 Erzählkarte · 034 Fokusring · 035 Abweichungsnaht · 036 Präsentationsrahmen · 038 Mit Auswahl verknüpft | 038: 1,5 px `ink.secondary`, 3 px Außenabstand; nie Ähnlichkeit |

DEC-01 … DEC-08 sind ausdrücklich bedeutungslos: Markenzeichen, neuronales Feld, Kettenverbinder, Emblem-Wasserzeichen, Radialbögen, Emblem-Achsen, Vignette, Emblem-Licht.

## 2.5 Tokens, die den Organismus bereits vorbereiten

| Token-Gruppe | Werte [R] | Bezug |
|---|---|---|
| `motion` | tick 180 · loading 100 · drawer 160 · stage 200 · hover 80 · focus 120 · scrub 140 · carry 160 · network.pulse 9000 · brand.breath 14000 · ambient.drift 36000 · decor.yield 480 · quarantine 0 | Ereignisband 80–200 ms ist bereits gelebte Praxis |
| `easing` | settle `cubic-bezier(0.2, 0.8, 0.2, 1)` · exit · linear · sine | slow-in/slow-out-artig |
| `depth` | ambient 0 · content 1 · relational 2 · focus 3 · context 4 · quarantine 6 | Tiefenordnung |
| `decor` | alpha.text 0,11 · alpha.reserve 0,20 · alpha.damped 0,14 · light.alpha 0,05 · drift.px 8 · occupancy.pad 14 | Budget für Hintergrund |
| `light` | shadow.length 8 · bias 4 · blur 24 · spread −6 · alpha 0,55 | eine Lichtquelle am Emblem |
| `comp` | reserve 0,32 · ring.k 0,40 · ring.min 84 · ring.max 320 · anchor.cy 0,50 | Bühnenkomposition |
| `contrast_rules` | text_min 4,5 · graphic_min 3,0 · ΔE semantischer Paare ≥ 15 | Kontrastgarantie |
| `transitions` | bewiesene animierte Farbpaare (Abschwächung, Fokus) | Generator prüft das Pfadminimum |

**Befund [F, aus R].** Als Frequenzen gelesen: `brand.breath` 0,0714 Hz liegt im Respirationsband der Living NSFE (0,04–0,10 Hz). `ambient.drift` 0,0278 Hz liegt darunter, `network.pulse` 0,111 Hz knapp darüber (Abb. A4, Kap. 10.2). Die Harmonisierung ist Kalibrierpunkt CAL-16.

## 2.6 GUI-Felder N01–N12 und ihre Gesetze (Architektur v2.0.3)

| Feld | Inhalt | Für den Organismus wiederverwendbar |
|---|---|---|
| N01 Register & Tokens | Generator, abgeleitete Farben, Präsentationsskala | ja: Vitalitäts- und Bandtokens werden hier ergänzt |
| N02 Geometrie & Raum | deterministischer Emblem-Anker `stageAnchor(W0, H)`, Kompositionsklassen `reserve`/`plate` | ja: Herz des Organismus, Lichtquelle |
| N03 Tiefe | Schichten L0–L10, eine Stapelordnung | ja, erweitert |
| N04 Umgebung | AmbientField (64 Knoten, 11 Pulse), Governor, R11-Dämpfung (ein Bit) | ja: wird zur Trägerschicht ΩL-1 |
| N05 Zeichen | 24 Primitive, Abwesenheitsträger gehärtet | ja: erhalten Vitalitätsprofile |
| N06 Fokus & Resonanz | FocusScope, Resolver je Sicht (reine Auswahl), SEM-038 | **ja, zentral:** die Resolver sind bereits die deklarierten Kopplungen |
| N07 Motion | Phasenmaschine, MotionBoundary, MOT01–19 | ja, erweitert um MOT20 ff. |
| N08 Zeit | TickRail | ja |
| N09 Mathematik | RationalMetric, RationalBar | unverändert (keine Bewegung auf Werten) |
| N10 Sichtkomposition | ViewFrame, `data-composition` | ja |
| N11 Präsentation | Präsentationsmodus, Demo | ja |
| N12 Prüfung | Browser-Audits, Bildaudits, Perzeptions-Kit V2T24 | ja: Grundlage des Prüfstands |

**Isolationsgesetze [R] (v2.0.3, 01.2/01.2a).** ∂P/∂B = 0, ∂P/∂F = 0, ∂P/∂M = 0, ∂Q/∂M = 0, ∂S/∂B = 0. Bedingt gilt ∂B/∂P |\_{b, stage, occupancy, env} = 0. Unbedingt gelten ∂B/∂(Fokusziel) = ∂B/∂(Resonanzmenge) = ∂B/∂(Werte) = ∂B/∂(Tick) = 0. Die Umgebung B erhält aus dem Fokuszustand genau ein Bit b.

**Bewegungsgesetze [R] (v2.0.3, 05.7, 05.14).**

- Dekor bewegt sich nur auf L0/L1, in Zyklen ≥ 9 s, und nie in Panels, nahe Zeichen, mit Pfeilen oder in Datenfarben.
- Verboten sind animierte Textdeckkraft, animierte Zahlen, wachsende Balken, Schleifenleuchten auf Zeichen und jede Bewegung auf Abwesenheitsträgern, OriginBadge, Barriere, Gate und Abweichungsnaht.

**Leistungsbefund [R] (Review-Paket U30, `docs/gui/review/README.md`).**

- Headless Chrome mit Software-Rendering, 30 s Demo bei 1920×1080:
  - Median-Frame-Intervall 16,7 ms auf `main` und Branch;
  - p95 33,4 ms auf `main`, 66,6 ms auf dem Branch bei laufendem Umfeld.
- Long Tasks: keine.
- Der Governor schaltet nach 120 Frames korrekt auf `static`.

Daraus folgt: Schon die heutige Hintergrundbewegung überschreitet im Software-Renderer das p95-Budget. Ein Organismus mit lebenden Zeichen muss deshalb abgestuft und kompositor-gebunden sein (LF-16).

## 2.7 Interaktions- und Zustandsmechanik

| Komponente | Bedeutung | Eigentümer [R] |
|---|---|---|
| Q | URL-Sitzung `/exp/:id/:VIEW?tick&attempt&revision&…&focus&filter&lang&mode&demoStep` | `session/params.ts`; Vertrag `ExperimentSession` (kein Geometrie-Parameter) |
| P | header-geprüfte Projektionen aus 24 API-Operationen | `access/*` (`useProjection` → `Verified<T>`) |
| S | Zeichen- und Termregister | generiert aus `frontend/semiontics/*.yaml` |
| U | flüchtiger UI-Zustand (Hover, Schublade, Dialog, Scroll) | React-lokal |
| F | Fokus, Resonanz, Abschwächung | FocusScope, rein aus (Q, P) |
| M | Motion-Phase je Block | MotionBoundary (`data-motion`) |
| B | Umgebung | AmbientField; Governor: `active`/`static`/`suspended` |

**Determinismus [R].** Das Graph-Layout ist eine reine Funktion (`views/02-topology/layout.ts`, TX33): Schichten nach Tiefe, Sortierung nach StableId, keine DOM-Messung. Die visuellen Baselines (TX29, 33 Bilder) laufen mit `animations: "disabled"`.

**Datenvolumen [R].** Das Topologie-Fixture `fx_04_11.json` hat 10 Knoten und 9 Relationen.

## 2.8 Spannungen zwischen Eingangsfeld und Repository

| Nr | IN-1/IN-5 fordert | Repository legt fest [R] | Art |
|---|---|---|---|
| T1 | Lebendigkeit in Zeichen, Membranen, Komponenten (IN-5 §08) | keine Dekorbewegung in Panels oder nahe Zeichen; keine Schleifen auf Zeichen (05.14, 05.7) | formaler Konflikt → KON-03 |
| T2 | Kuramoto-Kopplung nach deklarierten Relationen (LNP-03) | Umgebung B darf nichts aus P außer einem Bit lesen (01.2a) | kein Konflikt, wenn die Kopplung in einem **neuen** Feld liegt statt in B → LF-05 |
| T3 | Präzisionsgewichtete Salienz Π·ε (LNP-08) | keine Präzision im Vertrag | Lücke → CAL-14 |
| T4 | Gist-Ordnungsparameter „Anteil offen“ (LK-03) | Rechenverbot TX26; keine Gesamtmengen | Konflikt → Lösung „Ensemble statt Zahl“ (Kap. 4.3) |
| T5 | Organische Kraftfelder (ORG-06) | deterministisches Layout TX33, Baselines | lösbar durch deterministische Gleichgewichte (Kap. 9.5) |
| T6 | Dauerhafte Respiration | Baselines `animations: disabled`; WCAG 2.2.2 (Pause-Pflicht) | lösbar durch eingefrorene Organismuszeit im Test und Pause-Steuerung (LF-03) |
| T7 | View 00 (IN-5 §11) | `ViewId` hat 11 Werte; Sitzung ist Vertrag | F3 → CR-ORG-01 |
| T8 | Geometrietransformation unter Interaktion (IN-5 §09) | kein Geometrie-Parameter in Q | U-Zustand oder F3 → CR-ORG-02 |
| T9 | 60-Hz-Budget (IN-1 §13) | p95 66,6 ms im Software-Renderer bereits heute | Leistungsarchitektur mit Stufen → LF-16 |
| T10 | Siegel menschlicher Entscheidung (LNP-12, LC-06) | `AuthorityRecord` mit `Decision2` existiert; eigenes Entscheidungszeichen fehlt im Register | F2-Registererweiterung → SEM-Kandidat (Kap. 11.4) |

<div class="pb"></div>


# 3 Wissenschaftliche und mathematische Grundlagen

Dieses Kapitel führt die Grundlagen aus IN-1 und IN-2 zusammen, in Ü-Klasse, wo sie übernommen sind. Es ergänzt sie um Befunde, die für eine **dauerhaft bewegte** Oberfläche entscheidend sind und im Eingangsfeld fehlen. Die Ergänzungen wurden in dieser Sitzung über Bibliografie und Abstract geprüft (A).

## 3.1 Bewegung als Wahrnehmungskanal

| Befund | Klasse | Quelle | Konsequenz |
|---|---|---|---|
| Einfache Bewegungscodes (Moticons) werden besonders in der Peripherie oft besser entdeckt und erkannt als Farb- und Formcodes; bestimmte Bewegungsarten lenken stärker ab und irritieren mehr als andere | [E] (A) | Bartram, Ware, Calvert 2003 (Q-N05) | Bewegung ist ein **starker** Aufmerksamkeitskanal. Dauerbewegung konkurriert mit jedem semantischen Zeichen |
| Wird bei Berührung eines Knotens der eng verbundene Teilgraph in Oszillation versetzt, beantworten Personen visuelle Abfragen schneller und mit weniger Fehlern als bei statischer Hervorhebung | [E] (A) | Ware & Bobrow 2004; 2005 (Q-N01, Q-N02) | Direkte empirische Stütze für **fokusinduzierte, relationsgebundene** Bewegung (LF-05) |
| Für Trendanalyse ist Animation die am wenigsten effektive Form: statische Darstellungen sind schneller, Small Multiples genauer; Animation wird als angenehm erlebt und führt zu vielen Fehlern | [E] (A) | Robertson et al. 2008 (Q-N03) | Analyse findet in ruhigen, ausgerichteten Schalen statt. Die Lebendigkeit darf nicht zum Ablesen gezwungen werden (LNP-10, LNP-17) |
| Die Literaturübersicht findet für Animation wenig Vorteil gegenüber gleichwertigen statischen Grafiken beim Vermitteln komplexer Systeme; Vorteile eher bei Echtzeit-Reorientierung in Raum und Zeit | [E] (A) | Tversky, Morrison, Betrancourt 2002 (Q-N04) | Bewegung wird für **Reorientierung** eingesetzt (Übergänge, Fokus), nicht als Erklärmedium |
| Gestufte animierte Übergänge verbessern Wahrnehmung gegenüber harten Schnitten | [E] (Ü) | Heer & Robertson 2007 | Homotopie in Stufen (LF-08) |
| Slow-in/slow-out schneidet bei der Objektverfolgung in animierten Übergängen am besten ab; sonst gilt „keinen Schaden anrichten“ (konstante Geschwindigkeit) | [E] (A) | Dragicevic et al. 2011 (Q-N06) | Easing der Homotopie- und Fokuspfade; bestätigt `easing.settle` |
| Menschen können mehrere identisch aussehende, unabhängig bewegte Ziele parallel verfolgen; typischerweise etwa vier | [E] (A) | Pylyshyn & Storm 1988; Folgeliteratur (Q-N07) | Obergrenze gleichzeitig bewegter **Bedeutungsträger** während eines Übergangs |
| Einfache Bewegungen geometrischer Formen erzeugen schnell, automatisch und kaum unterdrückbar Eindrücke von Kausalität und Belebtheit | [E] (A) | Scholl & Tremoulet 2000 (Q-N08) | Gemeinsames Schicksal und zeitliche Nähe erzeugen Kausalitätsanmutung. Begründet LNP-03 und die Phasenspreizung |
| Eine kurze Pause am Kontaktpunkt zerstört den Eindruck von Anstoßkausalität (Michotte, berichtet in Sekundärliteratur) | [E] (A, Sekundär) | Q-N08-Umfeld | Fokusantwort muss **ohne Latenz** beginnen, sonst wird sie nicht dem eigenen Akt zugeschrieben (LF-13) |
| Bewegtes, automatisch startendes Material, das länger als 5 s läuft und parallel zu anderem Inhalt steht, braucht eine Möglichkeit zum Pausieren, Stoppen oder Ausblenden (WCAG 2.2.2, Stufe A) | [E] (A) | W3C 2.2.2 (Q-N09) | **Pflichtsteuerung** für den Organismus (LNP-21) |

## 3.2 Organismik und Dynamik (aus IN-1, ergänzt)

| Modell | Kernbefund | Klasse | Verwendung hier |
|---|---|---|---|
| Kuramoto-Oszillatoren | Oberhalb einer kritischen Kopplung synchronisieren Teile einer Population spontan, die anderen bleiben inkohärent; Ordnungsparameter r | [E] (Ü) Kuramoto 1975, Acebrón et al. 2005; (A) Strogatz 2000 (Q-N10) | Phasenresonanz LF-05, aber in **geschlossener Form** (Kap. 9.4) |
| Reaktions-Diffusion | Lokale Aktivierung mit weitreichender Hemmung erzeugt stabile Muster (Turing); das Gray-Scott-Modell zeigt eine große Vielfalt irregulärer raumzeitlicher Muster als Antwort auf endliche Störungen | [E] (Ü) Turing 1952; (A) Pearson 1993 (Q-N11) | Statische, einmal erzeugte Grundtextur. Für Membranen wird ein Aktivator-Inhibitor-**Analogon** mit garantierter Gruppentreue verwendet (Kap. 9.6) |
| Synergetik | Nahe Instabilitäten bestimmen wenige langsame Ordnungsparameter das Verhalten; schnelle Moden werden versklavt | [E] (Ü) Haken & Portugali 2016, 2021 | Versklavungsprinzip als **Leistungsarchitektur**: ein Mastertakt, abhängige Phasen (Kap. 9.3) |
| Kraftbasierte Layouts | Anziehung auf Kanten, Abstoßung zwischen allen Paaren → selbstorganisierende Konfiguration | [E] (Ü) Fruchterman & Reingold 1991 | Deterministisches Gleichgewicht in topologischen Schalen (Kap. 9.5) |
| Biologische Bewegung | Wenige kohärent bewegte Lichtpunkte erzeugen unmittelbare Belebtheit | [E] (Ü) Johansson 1973; Lappe 2012 | Vitalität entsteht aus **Kohärenz**, nicht aus Amplitude. Kleine, kohärente Bewegung genügt [H] |
| Active Inference, Markov-Decke | Selbstorganisierende Systeme erhalten ihre Form durch Minimierung freier Energie über eine Decke aus sensorischen und aktiven Zuständen | [E] (Ü) Friston et al. 2015; Parr, Pezzulo, Friston 2022 | Formale Gestalt der Mensch-System-Membran LF-13 |
| Autopoiese, strukturelle Kopplung | Lebende Systeme reagieren auf Störungen nach eigener Struktur | [E] (Ü) Maturana & Varela 1980; Maturana 2002 | Der Organismus ändert sich nur über **deklarierte Perturbationen** |

## 3.3 Raum, Fokus und Kontext

| Befund | Klasse | Quelle | Verwendung |
|---|---|---|---|
| Fischaugen-Sichten verbinden Detail nahe am Fokus mit groben Landmarken in der Ferne; formal über eine Interessensfunktion aus A-priori-Wichtigkeit und Abstand zum Fokus | [E] (A) | Furnas 1986 (Q-N12) | Semantischer Zoom LF-09: DOI aus **Strukturabstand**, nie aus Werten |
| Der hyperbolische Browser legt eine Hierarchie gleichmäßig auf die hyperbolische Ebene und bildet sie auf eine Kreisscheibe ab; Fokus und Kontext gehen glatt ineinander über, der Fokus lässt sich kontinuierlich umlenken | [E] (A) | Lamping, Rao, Pirolli 1995 (Q-N13) | Hyperbolische Schale; Fokuswechsel als Möbius-Transformation (Kap. 9.7) |
| Position an gemeinsamer Skala ist der genaueste elementare Ablesekanal | [E] (Ü) | Cleveland & McGill 1984 | Gesetz: Potentiale wirken **nie** dort, wo Position Bedeutung trägt (LNP-15) |

## 3.4 Mathematische Werkzeuge

| Werkzeug | Zweck | Herkunft |
|---|---|---|
| Phasenoszillatoren auf Graphen, Ordnungsparameter r·e^{iψ} | Resonanz, Kohärenz | (Ü) IN-1 09.2 |
| Geschlossene Lösung des Zwei-Oszillator-Kuramoto-Systems | Resonanzübergang ohne numerische Integration pro Frame | [F] hier, Kap. 9.4, nachgerechnet |
| Gleichverteilung mod 1 nach dem Goldenen Schnitt, Drei-Abstände-Eigenschaft | Phasenspreizung unverbundener Komponenten | [E] (V) Drei-Abstände-Satz; [F] hier nachgerechnet für n ≤ 20 |
| Kritisch gedämpfte lineare Systeme | Einrasten ohne Überschwingen | (V) Standardmechanik; [F] Einschwingkonstanten nachgerechnet |
| Implizite Flächen (Summen von Gauß-Kernen) mit Schwellwert | Membranen mit beweisbarer Mitgliedschaft | [F] hier, Kap. 9.6 |
| Familie konstanter Krümmung ρ_κ(s) (stereographisch, euklidisch, Poincaré) | eine Homotopie für sphärische, ebene und hyperbolische Schalen | [F] hier, Kap. 9.7, Reihe nachgerechnet |
| Biegungshomotopie Streifen → Ring | ausgerichtete ↔ orbitale Schale | [F] hier |
| Hybride Automaten (diskrete Modi mit kontinuierlichem Fluss) | Verbindung von Ereignis- und Dauerdynamik | (V) Standardformalismus; Anwendung [F] |
| Interessensfunktion DOI = API − D | semantischer Zoom | [E] (A) Furnas 1986 |
| Funktor F: D → V, Gruppentreue GT | Strukturerhaltung | (Ü) IN-2 09.4/09.5 |

<div class="pb"></div>

# 4 Rekursive Architekturerschließung

## 4.1 Vorwärtsrichtung: vom Feld zur Architektur

Vorwärtsoperatoren lesen das aggregierte Feld Ω₀ und leiten Folgerungen ab. Jede Folgerung nennt ihre Herkunft.

| Nr | Vorwärtsbefund | Herkunft | Klasse |
|---|---|---|---|
| V1 | Die Repository-Resolver der Fokusresonanz (N06, v2.0.3 04.4) sind bereits eine vollständige, geprüfte Liste deklarierter Relationen je Sicht. Sie sind der natürliche Kopplungsgraph des Organismus | R: `views/*/model.ts` | [F] |
| V2 | Die Umgebung B ist bewusst informationsarm (ein Bit). Ein lebender Organismus, der Kopplungen zeigt, ist **informationstragend**. Er kann deshalb nicht in B liegen, sondern braucht ein eigenes Feld mit eigenen Isolationsgesetzen | R: v2.0.3 01.2a; IN-1 LNP-03 | [F] |
| V3 | Bewegung ist ein starker Aufmerksamkeitskanal (Q-N05). Jede Dauerbewegung, die nichts bedeutet, verletzt die Salienzordnung NV-09 (Quarantäne > Barriere > Fokus > Verletzung > Werte > Offenheit > Chrome > Dekor) | E + R | [F] |
| V4 | Fokusinduzierte Oszillation eines Teilgraphen verbessert Abfragen messbar (Q-N01) | E | [F] → stützt LF-05 |
| V5 | Analyse in Animation ist langsamer und fehleranfälliger (Q-N03). Ablesen muss in Ruhe geschehen | E | [F] → LNP-17 |
| V6 | CIRA-Wissensstatus ist kategorial und hat für jeden Raum eigene Enums. Daraus lässt sich eine Bestimmtheitsordnung ableiten, ohne neue Zahlen zu erfinden | R | [F] → LF-02 |
| V7 | `brand.breath` (14 s) erfüllt das Respirationsband bereits. Die Grundrespiration lässt sich aus dem bestehenden Emblem-Atem ableiten; ein neuer, konkurrierender Takt ist unnötig | R + IN-1 | [F] → LF-03 |
| V8 | Kompositor-gebundene Eigenschaften (Transform, Deckkraft nicht-textueller Schichten) sind die einzigen, die auf breiter Hardware billig bewegt werden können. Der U30-Befund zeigt, dass schon heute das Budget im Software-Renderer überschritten wird | R + (V) Browser-Rendering | [F] → LF-16 |
| V9 | Membranen aus echter Reaktions-Diffusion pro Frame sind teuer und garantieren Gruppentreue nicht. Eine implizite Fläche mit Aktivator- und Inhibitor-Kernen garantiert sie unter einer prüfbaren Bedingung | IN-1 09.4 + [F] | [F] → LF-07 |
| V10 | Hyperbolische und sphärische Darstellungen sind Spezialfälle einer Familie konstanter Krümmung. Eine einzige Homotopie deckt sie ab | [F] | [F] → LF-08 |

## 4.2 Inverse Richtung: von der Zielboundary zu den Voraussetzungen

Die Zielboundary T_org aus IN-5 §02 lautet: Das Wahrnehmungsfeld lebt, atmet, pulsiert, dehnt sich und zieht sich zusammen, zieht an und stößt ab, koppelt und entkoppelt, bildet Membranen, transformiert Geometrien, zeigt Licht, Schatten und Tiefe, reagiert auf den Menschen und reorganisiert sich. Das soll bereits in Ruhe deutlich wahrnehmbar sein. Rückwärts rekonstruiert:

| Nr | Zieleigenschaft | Notwendige Voraussetzung | Konflikt, der dabei sichtbar wird | Schließung |
|---|---|---|---|---|
| I1 | Leben und Atmen in Ruhe, deutlich wahrnehmbar | Kontinuierliche Eigendynamik über der Bewegungswahrnehmungsschwelle | „Sub-attentiv“ (IN-1 LNP-01: ≤ 4 %, ≤ 0,1 Hz) und „deutlich wahrnehmbar“ widersprechen sich, sobald die Bewegung bedeutungslos ist (V3) | **Vitalität als Zeichen:** Wenn Atmen „gesichert“ bedeutet, darf es wahrnehmbar sein. Die Amplitude bleibt so begrenzt, dass die Salienzordnung erhalten bleibt (LNP-13, KON-03) |
| I2 | Pulsieren und Oszillieren | Rhythmen mit Bedeutung | Rhythmus ohne Bedeutung ist dekorativer Takt (NP-07, DK-02) | Zwei Rhythmen mit festen Bedeutungen: Atem = Präsenz gesicherten Zustands; Resonanzwelle = Antwort auf Fokus. Kein dritter Rhythmus |
| I3 | Ausdehnen und Zusammenziehen | Skalierbare Träger | Skalierung von Text erzeugt Flimmern und Unschärfe; Skalierung verändert Flächenwerte | Skalierung nur auf nichttextuellen Halo- und Membranschichten, nie auf Inhalt, Balken, Zahlen (LNP-14) |
| I4 | Anziehen und Abstoßen | Kraftfelder | Position trägt in ausgerichteten Schalen Bedeutung; Nähe erzeugt Gruppierung (Gestalt) | Kräfte nur in topologischen Schalen und nur aus deklarierten Relationen; Barriere als harte Projektion (LNP-15, LNP-16) |
| I5 | Koppeln und Entkoppeln | Phasenkopplung | Synchronität suggeriert gemeinsame Ursache (Q-N08) | Phasengleichheit nur in einer verbundenen Komponente des deklarierten Graphen; sonst garantierte Mindestphasendifferenz (LNP-18) |
| I6 | Organische Membranen | Hüllen um Gruppen | Organische Formen umschließen leicht Nichtmitglieder (spuriöse Gestalt) | Membran-Invariante: Mitgliedschaft aller Mittelpunkte bleibt für alle t konstant (LNP-19) |
| I7 | Geometrie transformieren | Homotopie zwischen Schalen | Mengenablesung bricht in gekrümmten Schalen | Ablesen nur in der ausgerichteten Schale; Übergänge dreistufig, Werte konstant (LNP-10, übernommen) |
| I8 | Licht, Schatten, Tiefe dynamisch | Lichtquelle und Tiefenstufen | Tiefe wird als Bedeutung gelesen (H12, KP8); Kontrast kann unter 4,5 : 1 fallen | Eine Lichtquelle am Emblem; Tiefe trägt Rolle (Schicht), nie Datum; Kontrast entlang jedes animierten Pfades bewiesen (LNP-20) |
| I9 | Auf Interaktion reagieren | Kopplung Mensch ↔ Feld | Antwort mit Verzögerung wird nicht dem eigenen Akt zugeschrieben | Antwortbeginn im selben Frame, Verlauf im Ereignis- bzw. Phasenband (LNP-22) |
| I10 | Relational reorganisieren | Neue Raumkonfiguration | Objektkonstanz geht verloren; mehr als ca. 4 gleichzeitig bewegte Träger überfordern | Höchstens k_mov gleichzeitig bewegte Bedeutungsträger je Übergangsstufe, der Rest wartet (LNP-23) |
| I11 | Alles davon wahrhaftig | Bedeutung bleibt exakt | Fluenz durch Schönheit erzeugt Überverlass (Reber et al. 2004, Ü) | Vitalität folgt der Bestimmtheit, nie der Valenz; Hypothesen bleiben unruhiger und offen konturiert (LNP-09, LNP-24) |
| I12 | Alles davon zugänglich | Steuerbarkeit | Dauerbewegung > 5 s braucht eine Pause (Q-N09) | Pause-Steuerung in Zone A und statische Äquivalenz (LNP-11, LNP-21) |

## 4.3 Rekursive Zusammenführung in vier Runden

Jede Runde speist ihr Ergebnis in beide Richtungen zurück. Die Runden sind analytische Operationen dieser Sitzung, keine automatisierten Läufe.

**Runde R1 — Ort der Lebendigkeit.**

- *Eingabe:* V2, V3, I1, I2, T1.
- *Befund:* Lebendigkeit in B (Hintergrund) ist informationsarm, also für die Zielboundary zu wenig. Lebendigkeit in Zeichen ohne Bedeutung verletzt die Salienzordnung und NP-07. Der einzige widerspruchsfreie Ort ist ein **neues Bedeutungsregister**: Vitalität als epistemisches Zeichen.
- *Rückspeisung vorwärts:* Die Bestimmtheitsordnung V6 wird zur Quelle der Amplitude.
- *Rückspeisung invers:* I1 ist erfüllbar, wenn Vitalität Präsenz gesicherten Wissens bedeutet und Stille Abwesenheit. Die Living NSFE (LNP-02) verwendet Stille bereits so. Damit wird ihre Gegenform, die Vitalität, ebenfalls zum Zeichen.
- *Neue Relation:* Lebendigkeit und Stille bilden **ein** Zeichenpaar (Kap. 11.3).

**Runde R2 — Kopplung und Rechenverbot.**

- *Eingabe:* V1, T2, T4, I5.
- *Befund:* Der Kopplungsgraph liegt in den Resolvern bereits vor. Phasen, Potentiale und Membranen sind Layout-Arithmetik und dürfen nach INV-STR-07 in `semiontics/` liegen, wenn sie nur Ids und Status erhalten.
- *Konflikt T4:* Ein Gist-Ordnungsparameter „Anteil offen“ müsste gezählt werden.
- *Auflösung:* Der Organismus berechnet den Gist nicht. Er zeigt jeden Slot als eigenes kleines Zeichen in der Grundtextur, und das Ensemble-System des Menschen bildet daraus Mittelwert und Verteilung (IN-2 S26, Ü). Die Synergetik verschiebt sich damit: Der Ordnungsparameter entsteht im Betrachter, nicht im Programm.
- *Rückspeisung:* LK-03 aus IN-1 wird umformuliert (Kap. 20.2).

**Runde R3 — Determinismus, Leistung, Zugänglichkeit.**

- *Eingabe:* V8, T5, T6, T9, I12.
- *Befund:* Pro Frame wird nichts simuliert. Alles wird beim Ereignis geplant und dann vom Kompositor abgespielt. Das ergibt drei Folgerungen:
  1. **Versklavung als Technik:** ein Mastertakt, alle Phasen als feste Versätze, in CSS als negative Animationsverzögerung.
  2. **Geschlossene Formen:** Kuramoto-Übergang, kritische Dämpfung und Homotopie haben analytische Lösungen und werden als Keyframes vorausberechnet.
  3. **Organismuszeit** ist eine eigene, einfrierbare Uhr. Im Test steht sie auf Phase 0, sodass die Baselines bestehen bleiben; bei Pause steht sie für den Menschen still.
- *Rückspeisung:* Die Leistungsstufen VL0–VL3 werden zu einem Feld (LF-16).

**Runde R4 — Wahrhaftigkeit des Lebendigen.**

- *Eingabe:* I11, O10, Q-N08.
- *Befund 1:* Vitalität könnte als „live verbunden“ gelesen werden. CIRA zeigt aber nur FIXTURE- oder IMPORTED-Daten (DEP-02) (KON-07). Die Herkunft bleibt deshalb im OriginBadge, die Vitalität ist herkunftsneutral, und eine Hypothese prüft die Fehllesung (OH-09).
- *Befund 2:* Vitalität könnte als Valenz gelesen werden („lebendig = gut“). Verletzte Regeln (FALSE) sind ebenso bestimmt wie erfüllte. Beide atmen gleich (LNP-24).
- *Rückspeisung:* Zwei neue Linterregeln, L19 Herkunftsneutralität und L20 Valenzneutralität.

**Rückkopplung R4 → R1.** Wenn Vitalität ein Zeichen ist, unterliegt sie allen Zeichengesetzen:

- Referenzpflicht: Sie hat einen Referenten im Status.
- Duale Kodierung: Sie ist nie der einzige Träger, Form und Wort tragen den Status schon.
- Kanalexklusivität: Sie hat eigene Kanäle.
- Statische Äquivalenz: Ohne Bewegung geht nichts verloren, weil sie redundant ist.

Damit ist der Kreis geschlossen: Die Lebendigkeit ist ein **redundantes drittes Zeichen** für Bestimmtheit. Weil sie redundant ist, darf sie fehlen (reduzierte Bewegung, Pause, Leistungsengpass), ohne dass Information verloren geht. Weil sie ein Zeichen ist, darf sie wahrnehmbar sein.

## 4.4 Neu entstandene Architekturrelationen

| ID | Relation | Herkunft | Klasse |
|---|---|---|---|
| NR-01 | Vitalität ⟷ Stille als ein Zeichenpaar über Bestimmtheit | R1 | [F] |
| NR-02 | Resolver der Fokusresonanz = Kopplungsgraph des Organismus | V1, R2 | [F] |
| NR-03 | Ensemble-Gist im Betrachter statt Ordnungsparameter im Programm | R2 | [F], Wirkung [H] OH-05 |
| NR-04 | Versklavungsprinzip als Rendering-Technik (ein Takt, feste Versätze) | R3 | [F] |
| NR-05 | Organismuszeit ≠ Datenzeit ≠ Uhrzeit; einfrierbar | R3 | [F] |
| NR-06 | Positionsgesetz: Kräfte nur dort, wo Position keine Skala trägt | I4 | [F] |
| NR-07 | Krümmungsfamilie ρ_κ als eine Schale für Sphäre, Ebene, Hyperbel | V10 | [F] |
| NR-08 | Membran als Aktivator-Inhibitor-Analogon mit beweisbarer Gruppentreue | V9 | [F] |
| NR-09 | Herkunfts- und Valenzneutralität der Vitalität | R4 | [G] |
| NR-10 | Fokusantwort beginnt im selben Frame; Phase rastet in ≈ 0,5–1,2 s ein (Phasenband Φ) | I9, Q-N08, Kap. 9.4 | [F], Wirkung [H] OH-03 |

<div class="pb"></div>


# 5 Autonom entwickelte Softwarefelder

## 5.1 Feldbildung

Die Felder ergeben sich aus der Erschließung in Kap. 4. Ein Feld entsteht dort, wo eine Verantwortung **eigene Invarianten** hat, die keine andere Verantwortung tragen kann. Fünf Strata ordnen sie. v1.1.0 ergänzt LF-19 (Identität) und LF-20 (Runden) aus der Kalibrierung (Kap. 21.8). Ein Stratum fasst Felder mit gleicher Art von Zustand zusammen: Vertrag, Zeit, Raum, Erscheinung, Kopplung/Regulation.

<figure class="diagram">
<svg viewBox="0 0 760 430" xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, DejaVu Sans" font-size="11">
<defs><marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L8 4L0 8z" fill="#33475A"/></marker></defs>
<rect x="0" y="0" width="760" height="430" fill="#FAFBFC"/>
<g font-weight="600" fill="#1C2833" font-size="10.5">
<text x="14" y="36">V · KOPPLUNG &amp;</text><text x="14" y="49">REGULATION</text>
<text x="14" y="122">IV · ERSCHEINUNG</text>
<text x="14" y="198">III · RAUM</text>
<text x="14" y="274">II · ZEIT</text>
<text x="14" y="350">I · GRUND</text>
</g>
<g stroke="#C9D3DD" fill="none"><line x1="120" y1="80" x2="750" y2="80"/><line x1="120" y1="156" x2="750" y2="156"/><line x1="120" y1="232" x2="750" y2="232"/><line x1="120" y1="308" x2="750" y2="308"/></g>
<g fill="#FFFFFF" stroke="#33475A" stroke-width="1">
<rect x="130" y="18" width="84" height="44" rx="2"/><rect x="218" y="18" width="84" height="44" rx="2"/><rect x="306" y="18" width="84" height="44" rx="2"/><rect x="394" y="18" width="84" height="44" rx="2"/><rect x="482" y="18" width="84" height="44" rx="2" stroke="#7C5CD6" stroke-width="1.6"/><rect x="570" y="18" width="84" height="44" rx="2"/><rect x="658" y="18" width="84" height="44" rx="2"/>
<rect x="170" y="96" width="150" height="44" rx="2"/><rect x="340" y="96" width="150" height="44" rx="2"/><rect x="510" y="96" width="150" height="44" rx="2"/>
<rect x="150" y="172" width="130" height="44" rx="2"/><rect x="295" y="172" width="130" height="44" rx="2"/><rect x="440" y="172" width="150" height="44" rx="2"/><rect x="605" y="172" width="130" height="44" rx="2"/>
<rect x="150" y="248" width="130" height="44" rx="2"/><rect x="295" y="248" width="150" height="44" rx="2"/><rect x="460" y="248" width="130" height="44" rx="2"/><rect x="605" y="248" width="130" height="44" rx="2"/>
<rect x="230" y="324" width="170" height="44" rx="2"/><rect x="420" y="324" width="170" height="44" rx="2"/>
</g>
<g fill="#1C2833" font-size="10">
<text x="136" y="35" font-weight="600">LF-14</text><text x="136" y="50" font-size="9">Mensch-System</text>
<text x="224" y="35" font-weight="600">LF-15</text><text x="224" y="50" font-size="9">Integrität</text>
<text x="312" y="35" font-weight="600">LF-16</text><text x="312" y="50" font-size="9">Stoffwechsel</text>
<text x="400" y="35" font-weight="600">LF-17</text><text x="400" y="50" font-size="9">Kalibrierung</text>
<text x="488" y="35" font-weight="600" fill="#7C5CD6">LF-18</text><text x="488" y="50" font-size="9">View 00</text>
<text x="576" y="35" font-weight="600">LF-19</text><text x="576" y="50" font-size="9">Identität</text>
<text x="664" y="35" font-weight="600">LF-20</text><text x="664" y="50" font-size="9">Runden</text>
<text x="178" y="113" font-weight="600">LF-11</text><text x="178" y="128">Licht &amp; Tiefe</text>
<text x="348" y="113" font-weight="600">LF-12</text><text x="348" y="128">Lebendige Zeichen</text>
<text x="518" y="113" font-weight="600">LF-13</text><text x="518" y="128">Epistemische Stille</text>
<text x="158" y="189" font-weight="600">LF-07</text><text x="158" y="204">Potentialfeld</text>
<text x="303" y="189" font-weight="600">LF-08</text><text x="303" y="204">Membranfeld</text>
<text x="448" y="189" font-weight="600">LF-09</text><text x="448" y="204">Geometrieschalen</text>
<text x="613" y="189" font-weight="600">LF-10</text><text x="613" y="204">Semantischer Zoom</text>
<text x="158" y="265" font-weight="600">LF-03</text><text x="158" y="280">Taktfeld</text>
<text x="303" y="265" font-weight="600">LF-04</text><text x="303" y="280">Respiration / Homöostase</text>
<text x="468" y="265" font-weight="600">LF-05</text><text x="468" y="280">Phasenresonanz</text>
<text x="613" y="265" font-weight="600">LF-06</text><text x="613" y="280">Ereignisdynamik</text>
<text x="238" y="341" font-weight="600">LF-01</text><text x="238" y="356">Organismusvertrag</text>
<text x="428" y="341" font-weight="600">LF-02</text><text x="428" y="356">Epistemische Bestimmtheit</text>
</g>
<rect x="130" y="390" width="614" height="30" fill="#EEF3F7" stroke="#33475A"/>
<text x="140" y="409" font-size="10.5" fill="#1C2833"><tspan font-weight="600">P</tspan> verifizierte Projektionen (F07, Header-Guard) · <tspan font-weight="600">Q</tspan> URL-Sitzung · <tspan font-weight="600">S</tspan> Register — unverändert, nur gelesen</text>
<g stroke="#33475A" marker-end="url(#ar)"><line x1="315" y1="390" x2="315" y2="370"/><line x1="505" y1="390" x2="505" y2="370"/></g>
</svg>
<figcaption>Abbildung D1 — Fünf Strata mit 20 organismischen Feldern über der unveränderten Vertragsbasis (P, Q, S). LF-18 ist das experimentelle Kompositionsfeld der View 00; LF-19 und LF-20 sind in v1.1.0 hinzugekommen.</figcaption>
</figure>

## 5.2 Feldkatalog

| Feld | Stratum | Verantwortung in einem Satz | Ort (Vorschlag) | Bezug ΩL (IN-1) | Bezug N (v2.0.3) |
|---|---|---|---|---|---|
| LF-01 Organismusvertrag | I | Wählt aus verifizierten Projektionen die strukturelle Eingabe des Organismus aus, ohne zu rechnen | `views/<n>/model.ts` (Selektor), Typ in `semiontics/organism/` | ΩL-0 | N06 Resolver |
| LF-02 Epistemische Bestimmtheit | I | Bildet CIRA-Enums auf drei Achsen und vier Vitalitätsklassen ab | Register `cira.semiontics.yaml` → generiert | ΩL-2 | N05 |
| LF-03 Taktfeld | II | Führt eine einfrierbare Organismuszeit mit Bändern und Pause | `semiontics/organism/clock` + Provider in `shell/` | ΩL-1/ΩL-3 | N07 |
| LF-04 Respiration & Homöostase | II | Erzeugt den Grundatem und regelt seine Amplitude nach Last und Zustand | `semiontics/organism/breath` | ΩL-1 | N04, MOT02, MOT19 |
| LF-05 Phasenresonanz | II | Ordnet Phasen nach deklarierter Kopplung, spreizt Unverbundenes, plant Resonanzübergänge | `semiontics/organism/phase` | ΩL-3 | N06 |
| LF-06 Ereignisdynamik | II | Spielt verifizierte Zustandsänderungen atomar und identitätserhaltend ab | `semiontics/motion` (erweitert) | ΩL-3 | N07, MOT05/09/10 |
| LF-07 Potentialfeld | III | Berechnet deterministische Gleichgewichte und begrenzte Fokusauslenkungen in topologischen Schalen | `semiontics/organism/potential` | ΩL-3/ΩL-4 | N02 |
| LF-08 Membranfeld | III | Erzeugt atmende Hüllen deklarierter Gruppen mit beweisbarer Mitgliedschaft | `semiontics/organism/membrane` | ΩL-3 | — (neu) |
| LF-09 Geometrieschalen & Homotopie | III | Bettet dieselbe Struktur in acht Schalen ein und führt bedeutungserhaltende Übergänge | `semiontics/organism/shell` | ΩL-4 | N02, N10 |
| LF-10 Semantischer Zoom | III | Wählt Granularität nach Strukturabstand zum Fokus | `semiontics/organism/zoom` | ΩL-4 | N10 |
| LF-11 Licht & Tiefe | IV | Führt eine Lichtquelle und diskrete Tiefenstufen mit Kontrastbeweis | `shell/` (bestehend) + Tokens | ΩL-1/ΩL-2 | N03, N04 |
| LF-12 Lebendige Zeichen | IV | Gibt jedem Primitiv ein Vitalitätsprofil auf disjunkten Kanälen | `semiontics/primitives` (Halo-Schicht) | ΩL-2 | N05 |
| LF-13 Epistemische Stille | IV | Hält Abwesenheit still, offen und reserviert, mit Stillsaum | `semiontics/primitives` + Lint | ΩL-3 | N05 |
| LF-14 Mensch-System-Membran | V | Definiert die Decke aus sensorischen und aktiven Zuständen, Siegel und Perturbationen | `semiontics/focus` (erweitert), `control/` | ΩL-5 | N06, Control |
| LF-15 Integritätsfeld | V | Prüft alle organismischen Gesetze statisch und zur Laufzeit | `frontend/test/organism/`, Lint | ΩL-2/ΩL-6 | N12 |
| LF-16 Stoffwechsel | V | Teilt das Bewegungsbudget zu und schaltet Leistungsstufen | `shell/` Governor (erweitert) | — (neu) | N04 Governor |
| LF-17 Wahrnehmungskalibrierung | V | Hält strukturelle und perzeptive Parameter getrennt und versioniert | Register + Prüfstand | ΩL-6 | N12 |
| LF-18 View-00-Komposition | V | Komponiert alle Felder zur experimentellen Gesamtsicht | `views/00-living/` (nach CR-ORG-01) | ΩL-4/ΩL-5 | N10 |
| LF-19 Identitätsfeld (v1.1.0) | V | Berechnet die Identitätssignatur ID(O) und prüft ihre Invarianz bei jedem Gestaltwechsel | `semiontics/organism/identity.ts` | ΩL-6 | — (neu) |
| LF-20 Rundenfeld (v1.1.0) | V | Führt Runden, Siegelspur und Grenzsignatur; sichert die Rekursionsgesetze R1–R4 | `semiontics/organism/rounds.ts` | ΩL-5 | — (neu) |

## 5.3 Hierarchie und Granularität

[F] Die Felder sind nicht gleichrangig. Es gibt drei Ordnungen:

1. **Bedeutungsordnung.** LF-01 und LF-02 bestimmen, *was* lebt. Kein anderes Feld darf eine Vitalität erzeugen, die LF-02 nicht vergibt.
2. **Zeitordnung.** LF-03 ist die einzige Uhr. LF-04, LF-05 und LF-06 sind ihr versklavt (Kap. 9.3).
3. **Regulationsordnung.** LF-15 und LF-16 dürfen jede Dynamik dämpfen oder anhalten, aber nie Bedeutung erzeugen. LF-14 ist die einzige Quelle für Perturbationen von außen.

Granularität: Ein Feld bleibt so klein, dass seine Invarianten in einem Satz sagbar und mit einem Test prüfbar sind. LF-07 und LF-08 bleiben getrennt, obwohl beide räumlich sind: Das Potentialfeld verschiebt Mittelpunkte, das Membranfeld zieht Konturen. Ihre Invarianten (Barriere, Positionsgesetz vs. Mitgliedschaft) sind verschieden.

<div class="pb"></div>

# 6 Vollständige individuelle Feldarchitekturen

Jedes Feld wird in den 15 Punkten des Auftrags beschrieben. Formeln stehen ausführlich in Kap. 9, Verträge in Kap. 8. Hier steht das, was das Feld **als Feld** ausmacht.

## LF-01 — Organismusvertrag

| Punkt | Architektur |
|---|---|
| 1 Identität & Verantwortung | Einzige Eintrittsstelle von Daten in den Organismus. Wählt aus den verifizierten Projektionen einer Sicht Entitäten, deklarierte Relationen, Gruppen, Abwesenheiten, Deltas und Entscheidungen aus |
| 2 Grundlagen | FieldSpec (IN-2 13.2), ΩL-0 (IN-1); Funktor F: D → V verlangt, dass jede Struktur im Bild ein Urbild in D hat (Referenzpflicht NP-12); Markov-Decke: Daten treten nur über diese Grenze ein |
| 3 Interne Architektur | Je Sicht ein reiner Selektor `organism(vm)` in `views/<n>/model.ts`. Er nutzt die **bestehenden** Resonanz-Resolver (N06) als Relationsquelle und eine Nachschlagetabelle aus LF-02 für den Status. Ausgabe: ein unveränderlicher Wert `OrganismSpec` (Kap. 8.2) |
| 4 Zustandsraum | Ein Wert je abgeschlossener Render-Transaktion; Schlüssel (Experiment, Tick, Sicht, Query-Echo). Kein eigener veränderlicher Zustand |
| 5 Feldgrenzen | Enthält keine Werte und keine Zahlen aus der Domäne, nur StableIds, Enum-Status und Relations-Ids. Werte bleiben in den bestehenden Primitiven (ValueText, RationalMetric) |
| 6 Ein-/Ausgang | Ein: `Verified<T>` im Zustand READY je Projektion, Q.focus. Aus: `OrganismSpec` an LF-02 … LF-14 |
| 7 Schnittstellen | `organism(vm): OrganismSpec` je Sicht; Typ `OrganismSpec` in `semiontics/organism/spec.ts` |
| 8 Abhängigkeiten | `access` (Verified), `contracts/generated` (nur in `model.ts`), `semiontics` (Typ, Tabelle) |
| 9 Transformationen | Auswahl, Ordnung nach StableId, Tabellen-Nachschlag Enum → Klasse. Keine Arithmetik, keine Zählung, kein Vergleich von Werten zwischen Räumen (TX26) |
| 10 Kopplungen | → LF-02 (Status), LF-05 (Kopplungsgraph), LF-07/08 (Relationen, Gruppen), LF-10 (Fokus, Strukturabstand), LF-13 (Abwesenheiten), LF-06 (Deltas), LF-14 (Entscheidungen) |
| 11 Zeitlich | Ändert sich nur beim Commit einer Transaktion (05.6.1), nie dazwischen |
| 12 Invarianten | ∂P/∂O = 0 (O schreibt nie in P). ids(Spec) ⊆ ids(vm(P)). Jede Relation in Spec hat ein Quellfeld in P (keine erschlossene Relation). Spec(P) ist deterministisch: gleiche P → gleiche Spec (tiefe Gleichheit) |
| 13 Manifestation | keine eigene |
| 14 Evaluation | Einheitstest Relationen(Spec) = Resolver-Resonanzquellen (v2.0.3 04.4); TX26-Lint; Determinismustest über alle 426 Projektions-Snapshots |
| 15 Akzeptanz | AC-01 (Kap. 19): TX26 grün; Relationsmenge je Sicht identisch mit der Resolver-Menge; Spec enthält keinen Zahlwert aus P |

## LF-02 — Epistemische Bestimmtheit

| Punkt | Architektur |
|---|---|
| 1 Identität | Bildet jeden Status einer CIRA-Entität auf das Tripel (G, Ev, Au) und auf eine Vitalitätsklasse V0–V3 oder die Fixklasse VX ab |
| 2 Grundlagen | Drei-Achsen-Epistemik (IN-2 08.3, IN-1 LNP-06); Halbordnung ⊑ auf Evidenz (IN-2 09.2); VSUP-Prinzip (Correll et al. 2018, Ü): weniger Ausdruck bei mehr Unsicherheit |
| 3 Interne Architektur | Eine generierte Nachschlagetabelle `DETERMINACY` aus einem neuen Abschnitt `vitality:` im Register; pro SEM ein Eintrag `vitality: V0|V1|V2|V3|VX` (Kap. 8.6) |
| 4 Zustandsraum | Endliche Menge K = {V0, V1, V2, V3, VX}, Ordnung V0 < V1 < V2 < V3; VX unvergleichbar (Fixzeichen) |
| 5 Feldgrenzen | Bestimmt nur, *wie stark* ein Zeichen leben darf, nicht *wie* (das ist LF-12) und nicht *wann* (LF-03/04) |
| 6 Ein-/Ausgang | Ein: Enum-Werte aus Spec. Aus: Klasse je Entität |
| 7 Schnittstellen | `determinacy(status): K`; generiert, kein Handcode |
| 8 Abhängigkeiten | Register, Generator `tools/gen_semiontics.py` |
| 9 Transformationen | Tabellen-Nachschlag, Abbildung siehe Tabelle unten |
| 10 Kopplungen | → LF-04 (Amplitude), LF-05 (Teilnahme an Kopplung), LF-08 (Konturgeschlossenheit), LF-12, LF-13 |
| 11 Zeitlich | statisch je Commit |
| 12 Invarianten | **Monotonie:** e ⊑ e′ ⇒ K(e) ≤ K(e′). **Valenzneutralität:** TRUE und FALSE, MET und NOT_MET erhalten dieselbe Klasse. **Herkunftsneutralität:** DataOrigin ändert die Klasse nie. **Abwesenheit = V0:** alle Abwesenheitsträger (SEM-006/007/008/009/012/022/024/031). **Fixzeichen = VX:** Barriere, Herkunft, Quarantäne, Siegel, Naht, Gate |
| 13 Manifestation | indirekt über LF-12 |
| 14 Evaluation | Registertest (Erweiterung TX22): jedes SEM hat genau eine Klasse; Monotonietest über die Ordnung; L19, L20 |
| 15 Akzeptanz | AC-02: Tabelle vollständig, monoton, valenz- und herkunftsneutral |

**Abbildung der CIRA-Zustände [F, aus R].**

| CIRA-Zustand | G | Ev | Au | Klasse | Begründung |
|---|---|---|---|---|---|
| ObservationStatus KNOWN (SEM-004) | 1 | beobachtet | — | V3 | direkt belegt |
| KNOWN + `stale` (SEM-005) | 1 | beobachtet, verzögert | — | V2 | belegt, aber gealtert |
| DETERMINED + SOURCE_OBSERVATION / SOURCE_STATEMENT | 1 | quellbelegt | — | V3 | Quelle trägt |
| DETERMINED + STRUCTURAL_DERIVATION | 1 | abgeleitet | — | V2 | strukturell abgeleitet |
| DETERMINED + HYPOTHESIS | 1 | Hypothese | — | V1 | vorläufig; offene Kontur bleibt |
| OPEN_REFERENCE | 1 | offen | — | V0 | nie bei DETERMINED (Registerausschluss) |
| UNKNOWN (SEM-006), UNDETERMINED (SEM-007) | 1 | ⊥ | — | V0 | Wissen fehlt |
| NOT_APPLICABLE (SEM-008) | 0 | — | — | V0 | gilt nicht; kein Lückenzähler |
| NOT_AVAILABLE_AT_TICK (SEM-009), außerhalb Fenster (SEM-031) | 1 | ⊥ zum Tick | — | V0 | Abwesenheit zu t |
| RuleResult TRUE / FALSE (SEM-010/011) | 1 | — | 1 | V3 | auswertbar; Valenz egal |
| UNEVALUABLE (SEM-012) | 1 | — | 0 | V0 | nicht auswertbar, mit Grund |
| MetricStatus EVALUATED (SEM-021) | 1 | — | 1 | V3 | Rahmen lebt, Bruch nie |
| UNDEFINED (SEM-022) | 1 | — | 0 | V0 | Slot mit Grund |
| GapStatus OPEN (SEM-024) | 1 | bekannte Lücke | — | V0 | bekannte Abwesenheit bleibt still |
| CLOSED_IN_RESULT (SEM-025) | 1 | geschlossen | — | V2 | in Rekonstruktion geschlossen |
| CouplingStatus EFFECTIVE / POSSIBLE / UNKNOWN_OPEN (SEM-037) | 1 | wirksam / möglich / offen | — | V2 / V1 / V0 | Linien selbst bleiben unbewegt (RES-05); die Klasse gilt für die Kopplung der **Endpunkte** |
| AssessmentStatus MET / NOT_MET / UNDETERMINED | 1 | — | 1 / 1 / 0 | V3 / V3 / V0 | Zielbewertung |
| SEM-013–017 Herkunft, 019 Barriere, 020 Recovery-Gate, 028 Quarantäne, 029 Siegel, 035 Naht, 032 Ausführungsstatus | — | — | — | VX | Fixzeichen bewegen sich nie |

## LF-03 — Taktfeld

| Punkt | Architektur |
|---|---|
| 1 Identität | Die einzige Uhr des Organismus. Führt die Organismuszeit τ, getrennt von Datenzeit (Tick) und Wanduhr; definiert Bänder und Pause |
| 2 Grundlagen | Bänder aus IN-1 (Band ∅, R, E, 0 ms); neues Phasenband Φ (Kap. 9.4); WCAG 2.2.2 (Q-N09); Blitzgrenze WCAG 2.3.1 (V); Synergetik: ein langsamer Ordnungsparameter versklavt schnelle Moden |
| 3 Interne Architektur | Ein Mastertakt mit Phase Ψ(τ) = ω_R·τ; alle Dauerdynamiken sind CSS- bzw. WAAPI-Animationen mit gemeinsamer Zeitleiste und festen Phasenversätzen als negative `animation-delay`. Steuerung über `animation-play-state` und WAAPI `currentTime` |
| 4 Zustandsraum | {RUNNING, PAUSED_USER, SUSPENDED_ENV, FROZEN_TEST, STATIC_REDUCED} × τ ∈ ℝ≥0 |
| 5 Feldgrenzen | Erzeugt nie einen Tick; liest den Tick nie als Takt; bestimmt nicht, *was* lebt |
| 6 Ein-/Ausgang | Ein: Sichtbarkeit, `prefers-reduced-motion`, Modal offen, Quarantäne-Bit, Pause-Steuerung, Testmodus. Aus: Zustand und τ an LF-04/05/06/16 |
| 7 Schnittstellen | `OrganismClock` (Kontext aus `semiontics`, bereitgestellt in `shell/`); Attribut `data-organism-clock` am Shell-Wurzelelement |
| 8 Abhängigkeiten | `shell/` (Umgebungssignale), Tokens (`band.*`) |
| 9 Transformationen | Zustandsautomat; τ steht in allen Zuständen außer RUNNING |
| 10 Kopplungen | → LF-04, LF-05, LF-06, LF-08 (Takt); ← LF-14 (Pause), LF-16 (Suspend), LF-15 (Testmodus) |
| 11 Zeitlich | Band ∅ 0 Hz · Band R 0,04–0,10 Hz · Band Φ 0,5–1,2 s · Band E 80–200 ms · Band 0 0 ms |
| 12 Invarianten | ∂Tick/∂τ = 0. Keine Dynamik außerhalb ihres Bandes. FROZEN_TEST ⇒ τ = 0 ⇒ alle Phasen auf Ψ = 0 ⇒ Bild deterministisch. Keine periodische Helligkeitsänderung ≥ 3 Hz |
| 13 Manifestation | Pause-Schalter in Zone A (Term aus `cira.terms.yaml`); keine weitere |
| 14 Evaluation | Browser-Test: Pause friert alle Animationen (getAnimations().every(paused)); Baselines mit FROZEN_TEST bitgleich; Frequenzlint über alle Bandtokens |
| 15 Akzeptanz | AC-03: Pause wirkt in ≤ 1 Frame; Baselines unverändert; kein Token außerhalb seines Bandes |

## LF-04 — Respiration & Homöostase

| Punkt | Architektur |
|---|---|
| 1 Identität | Erzeugt den Grundatem β(τ) und regelt die Amplitude jedes lebenden Trägers nach Bestimmtheit und Gesamtlast |
| 2 Grundlagen | Grundrespiration (IN-1 LNP-01, LC-01); Homöostase als Regelung auf einen Sollwert; biologische Bewegung: Kohärenz statt Größe (Ü) |
| 3 Interne Architektur | β(τ) = sin(Ψ(τ) + ψ_i); Amplitude A_i = A_max · v(K_i) · h(τ). Regler h folgt erster Ordnung mit τ_h = `decor.yield` (480 ms) auf h* = Sollwert aus Lastzuständen (Kap. 9.2). h wird ereignisweise neu geplant, nicht pro Frame |
| 4 Zustandsraum | h ∈ [0, 1]; Lastzustände {Ruhe, Fokus aktiv, Übergang, Last, Quarantäne, Pause} |
| 5 Feldgrenzen | Ändert nur Vitalkanäle (Kap. 8.5); nie Inhalt, Farbe semantischer Zeichen, Werte, Positionen auf Skalen |
| 6 Ein-/Ausgang | Ein: Klasse K_i (LF-02), Phasenversatz ψ_i (LF-05), Zustand der Uhr (LF-03), Last (LF-16), Fokus-Bit (LF-14). Aus: Amplitude und Phase je Träger an LF-08/11/12 |
| 7 Schnittstellen | CSS-Variablen `--vit-a`, `--vit-phase` je Träger; Animationsname `vital-breath` |
| 8 Abhängigkeiten | LF-02, LF-03, LF-05, LF-16 |
| 9 Transformationen | Multiplikation von Faktoren in `semiontics` (Layout-Arithmetik) |
| 10 Kopplungen | ← LF-02, LF-03, LF-05, LF-14, LF-16; → LF-08, LF-11, LF-12 |
| 11 Zeitlich | Band R; Reglerübergänge 480 ms |
| 12 Invarianten | v(V0) = 0 ⇒ A_i = 0. A_i ≤ A_max (Parameter, Startwert 4 % der Trägergröße, CAL-01). Fokus aktiv ⇒ h ≤ h_focus (Startwert 0,6, wie R11-Dämpfung MOT19). Quarantäne ⇒ h = 0 in 0 ms |
| 13 Manifestation | ruhiges, gemeinsames Atmen gesicherter Zeichen und ihrer Membranen; der Emblem-Atem (MOT02) ist die Quelle |
| 14 Evaluation | Laufzeit-Audit: A = 0 für alle V0-Träger; Frame-Audit gegen Kontrastminimum; Experimente PE-01, PE-02 |
| 15 Akzeptanz | AC-04: keine Bewegung auf V0/VX; Amplitudenbudget eingehalten; Quarantäne friert in 0 ms |

## LF-05 — Phasenresonanz

| Punkt | Architektur |
|---|---|
| 1 Identität | Ordnet jedem lebenden Träger eine Phase zu: gleiche Phase innerhalb einer deklarierten Kopplungskomponente, gespreizte Phase zwischen Komponenten; plant Resonanzübergänge bei Fokus |
| 2 Grundlagen | Kuramoto (Ü), Strogatz 2000 (A); Ware & Bobrow 2004 (A): fokusinduzierte Oszillation verbessert Abfragen; Scholl & Tremoulet 2000 (A): Synchronität erzeugt Kausalitätsanmutung |
| 3 Interne Architektur | **Ruhephase:** ψ_i = ψ_{c(i)}, c(i) = Komponente von i im Ruhe-Kopplungsgraphen; ψ_c = 2π·{rank(c)·φ⁻¹} (Goldener-Schnitt-Spreizung, Kap. 9.4). **Fokusphase:** Partner des Fokus relaxieren nach der geschlossenen Kuramoto-Lösung auf die Phase des Fokus; vorausberechnete Keyframes |
| 4 Zustandsraum | ψ ∈ [0, 2π)^N; Modi {REST, LOCKING, LOCKED, RELEASING} |
| 5 Feldgrenzen | Erzeugt nie Kopplung; nimmt sie nur aus LF-01. Zeigt r nie als Zahl |
| 6 Ein-/Ausgang | Ein: Ruhegraph G_R und Fokusgraph G_F aus Spec, Klassen (nur V ≥ V1 nimmt teil), Fokus. Aus: ψ_i und Keyframes an LF-04 |
| 7 Schnittstellen | `phasePlan(spec, focus) → {psi: Map<id, rad>, transient?: Keyframes}` |
| 8 Abhängigkeiten | LF-01, LF-02, LF-03 |
| 9 Transformationen | Komponentenzerlegung (Union-Find über sortierte Ids), Rangordnung, geschlossene Lösung tan(Δ/2) = tan(Δ₀/2)·e^{−2Kt} |
| 10 Kopplungen | ← LF-01, LF-02, LF-03, LF-14; → LF-04, LF-08 |
| 11 Zeitlich | Ruhe: Band R. Übergang: Band Φ (Startwert K so, dass Δ < 0,05 rad nach ≈ 0,8 s; nachgerechnet K = 3, Δ₀ = 2,5 rad → 0,80 s) |
| 12 Invarianten | **Kopplungslegitimität:** ψ_i = ψ_j in Ruhe nur, wenn i und j in derselben Komponente von G_R liegen. **Mindestabstand:** zwischen Komponenten |ψ_c − ψ_d| ≥ Δψ_min (Parameter; Golden-Spreizung liefert für n ≤ 8 Komponenten ≥ 32,46°, nachgerechnet). V0/VX nehmen nie teil (K_ij = 0). Antwortbeginn im selben Frame wie der Fokuswechsel |
| 13 Manifestation | Gekoppelte Teile atmen als ein Körper; bei Fokus „holen“ die verknüpften Partner den Atem des Fokus in unter einer Sekunde ein; Unverbundene atmen versetzt |
| 14 Evaluation | L13 (Kopplungslegitimität) als Laufzeit-Assertion; PE-03 (Erkennung gekoppelter Teile), PE-04 (spuriöse Kausalität) |
| 15 Akzeptanz | AC-05: kein phasengleiches Paar ohne Kopplung; Mindestabstand eingehalten oder Komponente auf Ruhephase ohne Synchronität degradiert (Kap. 9.4.4) |

## LF-06 — Ereignisdynamik

| Punkt | Architektur |
|---|---|
| 1 Identität | Spielt verifizierte Änderungen (Tick-Commit, Deltas, Stufenstatus, Kopplungsänderungen) als atomare, identitätserhaltende Übergänge ab |
| 2 Grundlagen | Atomare Zustandswahrheit (LNP-05); Objektkonstanz (NP-07, DK-03); gestufte Übergänge (Heer & Robertson 2007, Ü) |
| 3 Interne Architektur | Erweiterung der bestehenden Motion-Phasenmaschine (05.6.2) und der Klassen MOT05/09/10. Neue Klasse MOT26 „Zustandsübergang mit Identität“ für Statuswechsel V-Klasse → V-Klasse (z. B. UNDETERMINED → DETERMINED) |
| 4 Zustandsraum | Motion-Phase {idle, entering, settled, suspended} je Block (bestehend) × Übergangsart |
| 5 Feldgrenzen | Interpoliert nie Werte oder Zahlen; Werte wechseln im Commit-Frame. Breitet keine Änderung entlang von Relationen aus (keine Kausalitätsillusion) |
| 6 Ein-/Ausgang | Ein: Deltas aus P (`DeltaStateO`, `DeltaStateR`, `DeltaCoupling`), Commit-Ereignis. Aus: Übergangsklasse je Träger |
| 7 Schnittstellen | `data-motion`, `data-transition` (neu) |
| 8 Abhängigkeiten | `semiontics/motion` |
| 9 Transformationen | Klassenwechsel V_a → V_b: Amplitude geht in 480 ms vom alten auf den neuen Wert; Kontur schließt in Band E (offen → geschlossen) |
| 10 Kopplungen | ← LF-01 (Deltas), LF-03; → LF-04, LF-12, LF-13 |
| 11 Zeitlich | Band E; Quarantäne Band 0 |
| 12 Invarianten | Jeder Übergang ist ein Pfad mit gleicher Id. Kein Zwischenbild zeigt einen Wert, der nicht in P steht. Übergänge beginnen erst nach Guard-Match (05.6.1) |
| 13 Manifestation | ein kurzer Bestätigungsrand am geänderten Träger (bestehend MOT05); neu: ein Zeichen, das aus der Stille ins Leben übergeht, „atmet ein“ |
| 14 Evaluation | Frame-Audit: kein Zwischenwert; V2T06 (bestehend); PE-07 |
| 15 Akzeptanz | AC-06: alle bestehenden Motion-Tests grün; neuer Übergangstest |

## LF-07 — Potentialfeld

| Punkt | Architektur |
|---|---|
| 1 Identität | Berechnet Gleichgewichtslagen in topologischen Schalen aus deklarierten Relationen und plant begrenzte Fokusauslenkungen |
| 2 Grundlagen | Fruchterman & Reingold 1991 (Ü); Gestalt: Nähe gruppiert (IN-2 S25, Ü); Positionsgesetz aus Cleveland & McGill (Ü) |
| 3 Interne Architektur | (a) Gleichgewicht beim Commit: deterministische Iteration mit fester Schrittzahl und Abkühlplan; nur +, −, ×, ÷, √ (IEEE-exakt). (b) Barriere als harte Projektion nach jedem Schritt. (c) Fokusauslenkung als kritisch gedämpfte Bewegung in geschlossener Form, begrenzt auf δ_foc |
| 4 Zustandsraum | Lagen x ∈ ℝ^{2N}; Modi {EQUILIBRIUM, FOCUS_OFFSET, RETURN} |
| 5 Feldgrenzen | Wirkt **nur** in Schalen ohne Skalenposition (CELL, ORBIT-Topologie, HYPER, CALYX-Peripherie). In ALIGN, CASCADE und SPIRAL-Zeitachse ist es aus |
| 6 Ein-/Ausgang | Ein: Entitäten, Relationen, Barrieren, Schale, Fokus. Aus: Lagen und Versatzpfade an LF-08/09 |
| 7 Schnittstellen | `equilibrium(spec, shell, seed) → positions`; `focusOffset(focus, partners) → keyframes` |
| 8 Abhängigkeiten | LF-01, LF-09 |
| 9 Transformationen | Kräfte: Anziehung d²/k₀ entlang deklarierter Kanten; Abstoßung k₀²/d zwischen allen; Fokusanziehung nur zu Partnern |
| 10 Kopplungen | ← LF-01, LF-09, LF-14; → LF-08, LF-09, LF-11 (Schatten) |
| 11 Zeitlich | Gleichgewicht beim Commit (nicht animiert, außer als Teil einer Homotopie); Fokusversatz Band E |
| 12 Invarianten | **Determinismus:** gleiche Spec und Schale → bitgleiche Lagen (TX33-Erweiterung). **Barriere:** kein Ω_R-Träger im Ω_A-Gebiet und umgekehrt, zu keinem Zeitpunkt. **Mindestabstand** d_min zwischen Unverbundenen. **Stillsaum (v1.1.0, LNP-38):** Abstand jedes lebenden Trägers zu jeder Stille-Insel ≥ s_q, als Projektion. **Positionsgesetz:** Potential = 0 in Skalenschalen. |δ_foc| ≤ `space.8` |
| 13 Manifestation | verknüpfte Teile rücken bei Fokus leicht zusammen, Unverbundene halten Abstand; die Barriere ist eine Wand, die nichts durchdringt |
| 14 Evaluation | Determinismustest über Engines; Barriere-Assertion je Frame im Test; PE-05 (Gruppentreue GT) |
| 15 Akzeptanz | AC-07: bitgleich, Barriere nie verletzt, Positionsgesetz statisch geprüft |

## LF-08 — Membranfeld

| Punkt | Architektur |
|---|---|
| 1 Identität | Zieht weiche, atmende Hüllen um deklarierte Gruppen (⊂ H). Mitgliedschaft im Bild ist beweisbar identisch mit der deklarierten |
| 2 Grundlagen | Turing-Hüllen (IN-1 09.4); Aktivator-Inhibitor-Prinzip; Gruppentreue GT (IN-2 09.5); gemeinsame Region als Gestaltprinzip (Ü) |
| 3 Interne Architektur | Implizite Funktion f_H(x) = Σ_{j∈H} G_σ(x − x_j) − λ·Σ_{k∉H} G_σ(x − x_k). Kontur f_H = θ(τ). Für sternförmige Gruppen: Kontur als Radialfunktion r(φ) an M festen Winkeln (gleiche Pfadstruktur ⇒ interpolierbar); sonst nur Skalenatmung um den Schwerpunkt |
| 4 Zustandsraum | Gruppen H₁ … H_m; je Gruppe θ₀, a, Offenheitsmaske |
| 5 Feldgrenzen | Bildet nur deklarierte Gruppen ab; erfindet keine. Hüllen über Skalenpositionen (ALIGN) nur als Rahmen, nicht als organische Form |
| 6 Ein-/Ausgang | Ein: Gruppen aus Spec, Lagen aus LF-07/09, Klassen der Mitglieder, Amplitude aus LF-04. Aus: Konturpfade, Lückenmasken |
| 7 Schnittstellen | `membrane(group, positions) → {path, theta0, aMax, gaps}` |
| 8 Abhängigkeiten | LF-01, LF-02, LF-04, LF-07 |
| 9 Transformationen | Konturfindung beim Commit (Marching Squares auf grobem Raster oder Radialabtastung); Atmung über θ(τ) = θ₀(1 + a·β(τ)) |
| 10 Kopplungen | ← LF-02/04/05/07/09; → LF-11, LF-12, LF-15 |
| 11 Zeitlich | Kontur: beim Commit. Atmung: Band R. Öffnung/Schließung bei Statuswechsel: Band E |
| 12 Invarianten | **Membran-Invariante:** min_{j∈H} f_H(x_j) > θ₀(1 + |a|) und max_{k∉H} f_H(x_k) < θ₀(1 − |a|) für alle τ; dann ist die Mitgliedschaft für alle Phasen konstant (Kap. 9.6). Ist |a| > a_max(H), wird a auf a_max gesetzt. **Offenheit:** enthält H ein Mitglied mit K ≤ V1, hat die Kontur eine Lücke im Sektor dieses Mitglieds |
| 13 Manifestation | Gruppen wie Zellen mit atmender Haut; offene Mitglieder zeigen sich als Öffnung in der Haut |
| 14 Evaluation | Statische Prüfung der Invariante je Gruppe; Stichprobe über Phasen im Test; PE-05 (freie Gruppierung) |
| 15 Akzeptanz | AC-08: Invariante bewiesen für jede gerenderte Membran; GT = 1 für deklarierte Gruppen im Linter |

## LF-09 — Geometrieschalen & Homotopie

| Punkt | Architektur |
|---|---|
| 1 Identität | Bettet dieselbe Struktur in eine von acht Schalen ein und führt den Wechsel als gestufte, bedeutungserhaltende Homotopie |
| 2 Grundlagen | LNP-10 (Ü); Heer & Robertson 2007 (Ü); Dragicevic et al. 2011 (A); Lamping et al. 1995 (A); Krümmungsfamilie ρ_κ (Kap. 9.7) |
| 3 Interne Architektur | Schalen S = {ALIGN, CASCADE, ORBIT, CELL, SPHERE, HYPER, CALYX, SPIRAL}. Jede Schale ist eine Einbettung e_S: Spec → Lagen. Übergang H(x, λ) in drei Stufen. Erlaubte direkte Übergänge stehen im Übergangsgraphen (Kap. 12.3) |
| 4 Zustandsraum | (Schale, λ ∈ [0, 1]); Modi {STABLE, DECOUPLE, PATH, SNAP} |
| 5 Feldgrenzen | Ändert keine Bedeutung; Mengenablesung nur in ALIGN |
| 6 Ein-/Ausgang | Ein: Spec, Zielschale (aus LF-14), Lagen (LF-07). Aus: Pfade je Träger, Phase der Homotopie an LF-04 (Atmung gedämpft während PATH) |
| 7 Schnittstellen | `embed(spec, shell)`, `homotopy(from, to) → staged keyframes` |
| 8 Abhängigkeiten | LF-01, LF-07, LF-10 |
| 9 Transformationen | Biegung (ALIGN ↔ ORBIT), Krümmung κ (CELL/Ebene ↔ SPHERE ↔ HYPER), Möbius-Fokuswechsel (HYPER), Voronoi-Gewebe (CELL) |
| 10 Kopplungen | ← LF-07, LF-10, LF-14; → LF-04, LF-07, LF-08, LF-11 |
| 11 Zeitlich | Homotopie gesamt 600–900 ms (Parameter), Stufen 25/50/25 %; slow-in/slow-out je Stufe |
| 12 Invarianten | ∀λ: id, Status, Herkunft, Wert, n/d konstant. Keine zwei Träger näher als d_min (kollisionsfrei). Höchstens k_mov gleichzeitig bewegte Bedeutungsträger je Stufe (Startwert 4). Atmung während PATH auf h ≤ 0,25 |
| 13 Manifestation | derselbe Organismus kann sich als Reihe, Ring, Gewebe, Kugel, Hyperbel, Kelch, Spirale oder Strom zeigen |
| 14 Evaluation | Frame-Audit (Wertkonstanz, Kollisionsfreiheit); PE-07 (Objektverfolgung) |
| 15 Akzeptanz | AC-09: Invarianten für alle λ im Test; LNP-10 |

## LF-10 — Semantischer Zoom

| Punkt | Architektur |
|---|---|
| 1 Identität | Wählt Granularität (Z0 Gist, Z1 Slot und Metrik, Z2 Relationsfeld) nach Strukturabstand zum Fokus |
| 2 Grundlagen | Furnas 1986 (A); DK-08 (IN-2, Ü): Bedeutung jedes Kanals bleibt beim Skalenwechsel; LC-08 dreistufige Lesbarkeitstiefe (IN-1, Ü) |
| 3 Interne Architektur | DOI(x | f) = API(x) − D(x, f). API ist ein fester Rang je Strukturebene (Feld > Raum > Knoten > Attribut). D ist der Abstand im deklarierten Graphen. Stufe je Träger aus Schwellwerten |
| 4 Zustandsraum | Zoomstufe je Träger ∈ {Z0, Z1, Z2}; globale Zoomstufe der Sicht |
| 5 Feldgrenzen | Nutzt nie Werte für DOI (kein „wichtig, weil groß“) |
| 6 Ein-/Ausgang | Ein: Spec, Fokus, globale Stufe (LF-14). Aus: Stufe je Träger |
| 7 Schnittstellen | `zoomPlan(spec, focus, level)` |
| 8 Abhängigkeiten | LF-01 |
| 9 Transformationen | Breitensuche ab Fokus (nur Ids), Rangtabelle |
| 10 Kopplungen | → LF-09, LF-12 (Detailtiefe), LF-18 |
| 11 Zeitlich | Wechsel Band E |
| 12 Invarianten | Kanalbedeutung konstant über Stufen; ein Träger in Z0 trägt dieselbe Klasse wie in Z2 |
| 13 Manifestation | aus der Ferne ein ruhiges Gewebe; nahe am Fokus die exakten Werte und Brüche |
| 14 Evaluation | PE-08 (Gist-Schätzung), PE-09 (Orientierung) |
| 15 Akzeptanz | AC-10: keine Wertabhängigkeit im DOI; Kanalbedeutung konstant (Linter L3) |

## LF-11 — Licht & Tiefe

| Punkt | Architektur |
|---|---|
| 1 Identität | Führt eine Lichtquelle (Emblem-Anker), diskrete Tiefenstufen und Schatten, mit bewiesenem Kontrast auf jedem animierten Pfad |
| 2 Grundlagen | v2.0.3 05.18 (eine Umgebung, ein Licht), DEC-08; IN-2 H12/KP8 (Skepsis gegen Tiefe als Bedeutung); IN-1 INV-ORG-07 |
| 3 Interne Architektur | Bestehende Elemente bleiben: `stageAnchor`, Schattenvektor R12, Licht-Atem MOT02, Dämpfung MOT19. Neu: Membranen und lebende Halos werfen keinen eigenen Schatten; Fokushebung bleibt zweistufig (v2.0.3 NV-04) |
| 4 Zustandsraum | Tiefenstufe je Schicht (L0 … L10); Lichtintensität ∈ {voll, gedämpft} |
| 5 Feldgrenzen | Tiefe trägt Rolle, nie Datum. Licht folgt Bühne und Atem, nie Werten |
| 6 Ein-/Ausgang | Ein: Bühne (W0, H), Atem β, Fokus-Bit, Zustand der Uhr. Aus: Lichtgradient, Schattenvektor |
| 7 Schnittstellen | bestehende CSS-Variablen `--light-dx`, `--light-dy`, `--amb-cx`, `--amb-cy` |
| 8 Abhängigkeiten | `shell/stageAnchor` |
| 9 Transformationen | Kontrastbeweis im Generator für jedes animierte Paar (bestehender Mechanismus `transitions:`) |
| 10 Kopplungen | ← LF-03/04/14; → LF-12 (Halo-Grund) |
| 11 Zeitlich | Band R (Licht-Atem), Band E (Fokushebung) |
| 12 Invarianten | Text ≥ 4,5 : 1, Grafik ≥ 3,0 : 1 zu jedem Zeitpunkt jedes Übergangs (Pfadminimum). Keine globale Containerdeckkraft (LNP-04, Ü) |
| 13 Manifestation | das Emblem als Herz und einzige Lichtquelle; Schatten fallen radial vom Herz weg |
| 14 Evaluation | V2T25 (bestehend, 22 Fälle) erweitert um Vitalpfade; L17 |
| 15 Akzeptanz | AC-11: Kontrastmatrix für alle neuen Paare im Generator bewiesen |

## LF-12 — Lebendige Zeichen

| Punkt | Architektur |
|---|---|
| 1 Identität | Gibt jedem Primitiv ein Vitalitätsprofil, das nur auf Vitalkanälen wirkt, die mit seinen semantischen Kanälen disjunkt sind |
| 2 Grundlagen | Kanalexklusivität (IN-2 NP-05, C2); duale Kodierung (NP-11); Bewegung als starker Kanal (Q-N05) |
| 3 Interne Architektur | Jedes Primitiv erhält eine nichttextuelle Halo-Schicht (`::before` oder SVG-Rahmenduplikat). Vitalkanäle: (a) Halo-Skalierung um den Mittelpunkt ≤ A, (b) Halo-Leuchtdichte innerhalb ΔL_vit, (c) Schattenlänge ± (nur L3-Panels), (d) Membran-Schwelle θ (LF-08). Inhalt, Glyphe, Farbe, Form, Muster, Text bleiben unbewegt. v1.1.0: ruhiger Spalt g ≥ g_min zwischen Inhalt und Halo, achromatischer Halo, zentrische Atmung, keine Laufwellen (R-X1–R-X4, Kap. 21.4.1) |
| 4 Zustandsraum | Profil je SEM: {Klasse, erlaubte Vitalkanäle} |
| 5 Feldgrenzen | Erzeugt keine eigene Bedeutung außer „Bestimmtheit“ (LF-02) |
| 6 Ein-/Ausgang | Ein: Klasse, A, ψ. Aus: CSS-Variablen auf der Halo-Schicht |
| 7 Schnittstellen | Registerfelder `vitality`, `vital_channels` je SEM (Kap. 8.6) |
| 8 Abhängigkeiten | LF-02, LF-04, LF-05 |
| 9 Transformationen | keine Rechnung; Bindung von Variablen |
| 10 Kopplungen | ← LF-02/04/05/06/11; → LF-15 |
| 11 Zeitlich | Band R; Übergänge Band E |
| 12 Invarianten | Ch_vit(SEM) ∩ Ch_sem(SEM) = ∅ (L11). Kein Text wird skaliert oder in der Deckkraft animiert. VX-Zeichen haben Ch_vit = ∅ |
| 13 Manifestation | belegte Werte, ausgewertete Regeln und Metrikrahmen atmen leise mit; ihr Inhalt steht ruhig |
| 14 Evaluation | L11 statisch über Register und CSS; Bildaudit: Inhaltspixel konstant über Phasen; PE-01, PE-06 |
| 15 Akzeptanz | AC-12: L11 grün; Inhaltsbereich jedes lebenden Zeichens bitgleich über die Phasen 0, π/2, π, 3π/2 |

## LF-13 — Epistemische Stille

| Punkt | Architektur |
|---|---|
| 1 Identität | Hält jede Abwesenheit still, offen konturiert, schraffiert und räumlich reserviert, mit einem Stillsaum gegen lebende Nachbarn |
| 2 Grundlagen | LNP-02, INV-ORG-05, LK-04, EF-04 (Ü); NP-02/NP-13 (Ü); Abwesenheitsgrammatik (IN-2 08.3) |
| 3 Interne Architektur | Bestehende Abwesenheitsträger (gehärtet in N05) bleiben. Neu: **Stillsaum** — ein Rand der Breite s_q um jede Stille-Insel, in den keine Halo, keine Membranatmung und keine Fokusauslenkung hineinreicht. Neu: Unterscheidung lokaler Stille (Insel) und globaler Ruhe (Pause, Quarantäne, reduzierte Bewegung) |
| 4 Zustandsraum | Stilleklassen S1 (still), S2 (still + offen), S3 (still + offen + reserviert) je Abwesenheitsart |
| 5 Feldgrenzen | Kein Abwesenheitsträger nimmt je an Phase, Kraft, Membranatmung teil |
| 6 Ein-/Ausgang | Ein: Abwesenheiten aus Spec. Aus: Sperrmasken an LF-04/07/08 |
| 7 Schnittstellen | `silenceMask(spec, positions)` |
| 8 Abhängigkeiten | LF-01, LF-02 |
| 9 Transformationen | Masken aus Rechtecken (wie die bestehende Belegungsmaske im AmbientField) |
| 10 Kopplungen | → LF-04, LF-05, LF-07, LF-08; ← LF-06 (Übergang aus der Stille) |
| 11 Zeitlich | Band ∅ |
| 12 Invarianten | ω_i = 0, K_ij = 0, A_i = 0 für Stille (Ü). Keine lebende Kontur schneidet den Stillsaum. Kein Träger wird in den Saum verschoben (v1.1.0: harte Projektionszone in LF-07, LNP-38). Globale Ruhe ist von lokaler Stille unterscheidbar, weil lokale Stille in jeder Form auch statisch kodiert ist (Schraffur, offene Kontur, Grund) |
| 13 Manifestation | ruhige Inseln im atmenden Feld; in globaler Ruhe tragen allein Form und Wort |
| 14 Evaluation | V2T18 (bestehend) erweitert; L12; PE-02 |
| 15 Akzeptanz | AC-13: keine Animation auf Abwesenheitsträgern und im Stillsaum; statische Kodierung unverändert |

## LF-14 — Mensch-System-Membran

| Punkt | Architektur |
|---|---|
| 1 Identität | Die Decke zwischen Mensch und Organismus. Definiert, welche menschlichen Akte das Feld verändern dürfen und wie Entscheidungen als Siegel in den Zustand eingehen |
| 2 Grundlagen | Markov-Decke (Ü); strukturelle Kopplung (Ü); verteilte Kognition (IN-2 S21, Ü); Automationsbias (Romeo & Conti 2025, Ü); Kausalitätswahrnehmung braucht unmittelbare Antwort (Q-N08) |
| 3 Interne Architektur | Sensorische Zustände s = {Zeiger, Tastatur, Demo-Schritt}. Aktive Zustände a = {Q.focus, Zoomstufe, Schale, Pause, Befehle über bestehende Dialoge}. Interne Zustände = Organismus. Externe = Backend. Perturbationsklassen (Kap. 8.4) |
| 4 Zustandsraum | Fokus {NEUTRAL, FOCUS_LOCKED, FOCUS_ABSENT, SUSPENDED} (bestehend 05.6.4) × Zoom × Schale × Pause × Siegelspur |
| 5 Feldgrenzen | Der Organismus schreibt nur Q.focus (bestehend). Entscheidungen laufen ausschließlich über bestehende POST-Dialoge (AuthorizeDialog → AuthorityRecord); das Feld erzeugt keine Entscheidung |
| 6 Ein-/Ausgang | Ein: Ereignisse des Menschen, AuthorityRecords aus P. Aus: Perturbationen an LF-03/05/07/09/10 |
| 7 Schnittstellen | bestehendes `FocusScope`; neu: `OrganismControls` (Pause, Schale, Zoom) in Zone A |
| 8 Abhängigkeiten | `semiontics/focus`, `control/`, `session/` |
| 9 Transformationen | Ereignis → Perturbation (Tabelle Kap. 8.4) |
| 10 Kopplungen | → LF-03 (Pause), LF-05 (Fokusresonanz), LF-07 (Fokusanziehung), LF-09 (Schale), LF-10 (Zoom); ← LF-01 (Siegel) |
| 11 Zeitlich | Antwortbeginn im selben Frame; Verlauf Band E oder Φ |
| 12 Invarianten | Siegel sind unbewegt, scharfkantig, achromatisch und irreversibel sichtbar (LC-06, Ü). Hover verändert nie die Abschwächung (bestehend). Kein Siegel ohne AuthorityRecord in P |
| 13 Manifestation | das Feld antwortet auf Fokus sofort; Entscheidungen stehen als ruhige Marken im lebenden Feld |
| 14 Evaluation | PE-10 (Interaktionskohärenz), PE-11 (Siegel gegen Automationsbias) |
| 15 Akzeptanz | AC-14: Antwortlatenz ≤ 1 Frame nach Eingabe; Siegel nur aus P |

## LF-15 — Integritätsfeld

| Punkt | Architektur |
|---|---|
| 1 Identität | Prüft alle organismischen Gesetze statisch (Register, CSS, AST) und zur Laufzeit (Assertions im Testmodus) |
| 2 Grundlagen | Feldlinter L1–L8 (IN-2), L9–L10 (IN-1); geschachteltes Validierungsmodell (Munzner 2009, Ü): Linter decken die Ebene „Kodierung“ ab, nicht „Domäne“ |
| 3 Interne Architektur | Neue Regeln L11–L20 (Kap. 19.2) als Erweiterung von `scripts/lint-arch.mjs`, des Registertests (TX22/TX23) und der Browser-Audits |
| 4 Zustandsraum | Befundliste; leer = grün |
| 5 Feldgrenzen | Ändert nichts; meldet nur |
| 6 Ein-/Ausgang | Ein: Register, CSS, Quelltext, Laufzeitzustand im Testmodus. Aus: Befunde |
| 7 Schnittstellen | `make verify` (bestehend) |
| 8 Abhängigkeiten | Test-Harness (N12) |
| 9 Transformationen | statische Analyse, Laufzeitprüfung |
| 10 Kopplungen | ← alle Felder; → LF-03 (Testmodus FROZEN_TEST) |
| 11 Zeitlich | im Verify-Lauf |
| 12 Invarianten | 0 Befunde, 0 Skips (E-09). v1.1.0: jede Prüfung schreibt in einen eigenen, worker-isolierten Artefaktpfad (LNP-32) |
| 13 Manifestation | keine |
| 14 Evaluation | Mutationstests: jede Regel erkennt ihre Fixture-Verletzung (wie bestehend bei TX26) |
| 15 Akzeptanz | AC-15: alle Regeln mit Fixture-Gegenprobe |

## LF-16 — Stoffwechsel (Leistung & Energie)

| Punkt | Architektur |
|---|---|
| 1 Identität | Teilt das Bewegungsbudget zu und schaltet Leistungsstufen, damit Lebendigkeit nie Bedeutung oder Bedienbarkeit kostet |
| 2 Grundlagen | v2.0.3 05.13 Budgets (Median ≈ 16,7 ms, p95 < 33,3 ms); U30-Befund (R); Kompositor-Prinzip (V) |
| 3 Interne Architektur | Vier Stufen: **VL3** voll (Respiration, Resonanz, Membranatmung, Homotopie). **VL2** Respiration nur auf Membranen und Grund, Zeichen ohne Halo-Atem. **VL1** nur Ereignis- und Phasenband, keine Dauerbewegung. **VL0** statisch. Governor (bestehend) erweitert um Stufenabstieg mit Hysterese |
| 4 Zustandsraum | Stufe ∈ {VL3, VL2, VL1, VL0}; Messfenster 120 Frames |
| 5 Feldgrenzen | Senkt nur ab; hebt erst nach stabilem Budget wieder an (Hysterese 2 s, wie bestehend) |
| 6 Ein-/Ausgang | Ein: Frame-Intervalle, Zahl animierter Schichten. Aus: Stufe an LF-03/04 |
| 7 Schnittstellen | `data-organism-level` am Shell-Wurzelelement |
| 8 Abhängigkeiten | `shell/AmbientField` Governor |
| 9 Transformationen | p95 über Fenster; Stufenautomat |
| 10 Kopplungen | → LF-03, LF-04, LF-05, LF-08, LF-09 |
| 11 Zeitlich | Abstieg sofort nach Fenster; Aufstieg nach 2 s stabil; Budgetabstieg bleibt für die Sitzung, wie bestehend |
| 12 Invarianten | Nur Kompositor-Eigenschaften (transform, opacity auf nichttextuellen Schichten, filter nur auf Grund) werden dauerhaft animiert. Keine Layout-auslösende Eigenschaft in Dauerbewegung. Zahl dauerhaft animierter Schichten ≤ N_anim (Parameter). 0 Long Tasks durch den Organismus |
| 13 Manifestation | keine eigene; die Stufe ist am Pause-Schalter ablesbar |
| 14 Evaluation | Perf-Inspektion (bestehend `inspect:perf`) erweitert; Referenzhardware (DEP-V3-05) |
| 15 Akzeptanz | AC-16: auf Referenzhardware VL3 im Budget; im Software-Renderer automatischer Abstieg ohne Informationsverlust |

## LF-17 — Wahrnehmungskalibrierung

| Punkt | Architektur |
|---|---|
| 1 Identität | Hält strukturelle Parameter (aus Gesetzen) und perzeptive Parameter (aus Studien) getrennt, versioniert und begründet |
| 2 Grundlagen | IN-2 09.3 (δ_min, ε, k als Profilparameter); Davis et al. 2022 (Ü): Individualunterschiede |
| 3 Interne Architektur | Neuer Registerabschnitt `perception_profile:` mit Werten, Herkunft (Startwert, Studie, ADR) und Gültigkeit (Kap. 20.7) |
| 4 Zustandsraum | Profil P_v (versioniert); Nutzeroptionen (Pause, reduzierte Bewegung, Amplitude niedrig) |
| 5 Feldgrenzen | Persönliche Profile werden nicht gespeichert (keine Profilbildung über Personen); Nutzeroptionen bleiben flüchtig oder in der Systemeinstellung |
| 6 Ein-/Ausgang | Ein: Studienergebnisse (künftig), Nutzeroptionen. Aus: Parameter an alle Felder |
| 7 Schnittstellen | generierte Tokens `perception.*` |
| 8 Abhängigkeiten | Generator, Prüfstand |
| 9 Transformationen | keine zur Laufzeit |
| 10 Kopplungen | → alle parametrisierten Felder |
| 11 Zeitlich | ändert sich nur durch Freigabe (ADR) |
| 12 Invarianten | Kein perzeptiver Parameter ohne Herkunftsangabe; Startwerte sind als Startwerte markiert |
| 13 Manifestation | keine |
| 14 Evaluation | Registertest: Herkunft vorhanden |
| 15 Akzeptanz | AC-17: jeder Parameter hat Herkunft und Status |

## LF-18 — View-00-Komposition

| Punkt | Architektur |
|---|---|
| 1 Identität | Komponiert alle Felder zu einer zusammenhängenden lebenden Gesamtsicht des Experiments: das experimentelle Wahrnehmungsfeld der ganzen Architektur |
| 2 Grundlagen | Alle oben; LC-01 … LC-08 (Ü); Kap. 15 |
| 3 Interne Architektur | Kap. 15: Kelch-Strom-Organismus als Referenzmanifestation, vier weitere Manifestationen |
| 4 Zustandsraum | Manifestation × Schale × Zoom × Fokus × Uhr |
| 5 Feldgrenzen | Zeigt nur, was bestehende Endpunkte liefern; keine neue Domänenrechnung, kein neuer Endpunkt |
| 6 Ein-/Ausgang | Ein: Projektionen von 7 bestehenden Endpunkten (Kap. 15.10). Aus: Navigation in die analytischen Sichten 01–11 mit Fokusübergabe |
| 7 Schnittstellen | neue Sicht `views/00-living/` mit `View.tsx`, `model.ts` (nach CR-ORG-01) |
| 8 Abhängigkeiten | alle LF; CR-ORG-01 |
| 9 Transformationen | Komposition; Portale zu Sichten |
| 10 Kopplungen | ← alle |
| 11 Zeitlich | alle Bänder |
| 12 Invarianten | alle Gesetze LNP-01 … 30; jede Region hat einen Portalübergang zur analytischen Sicht mit Objektkonstanz |
| 13 Manifestation | Kap. 15 |
| 14 Evaluation | Prüfstand, alle PE |
| 15 Akzeptanz | AC-18 |

<div class="pb"></div>


# 7 Interfeld-Kopplungsarchitektur

## 7.1 Kopplungsarten

| Kürzel | Art | Was fließt | Beispiel |
|---|---|---|---|
| D | Datenkopplung | Ids, Enum-Status, deklarierte Relationen (nur aus LF-01) | LF-01 → LF-05 Kopplungsgraph |
| S | Statuskopplung | Vitalitätsklasse K | LF-02 → LF-04 |
| T | Taktkopplung | Organismuszeit τ, Uhrzustand | LF-03 → LF-04 |
| A | Amplituden-/Regelkopplung | A_i, h, Dämpfung | LF-04 → LF-12 |
| Φ | Phasenkopplung | ψ_i, Resonanz-Keyframes | LF-05 → LF-04 |
| X | Raumkopplung | Lagen, Pfade, Sperrgebiete | LF-07 → LF-08 |
| M | Formkopplung | Konturen, Lückenmasken | LF-08 → LF-12 |
| Z | Zoomkopplung | Granularität je Träger | LF-10 → LF-09 |
| L | Licht-/Tiefenkopplung | Lichtgradient, Schattenvektor | LF-11 → LF-12 |
| P | Perturbation | Akte des Menschen | LF-14 → LF-05 |
| R | Regulation | Leistungsstufe, Suspend | LF-16 → LF-04 |
| C | Kalibrierparameter | δ_min, Δψ_min, A_max … | LF-17 → LF-05 |
| G | Prüfkopplung | Zustand für Linter/Assertions | alle → LF-15 |
| K | Kompositionskopplung | Bestandteile der View 00 | alle → LF-18 |
| I | Identitätsprüfung (v1.1.0) | Bestandteile der Identitätssignatur | LF-01/02/03/05/09/11 → LF-19 |
| N | Rundenkopplung (v1.1.0) | Runden, Siegelspur, Grenzsignatur | LF-20 → LF-09, LF-13, LF-18 |

## 7.2 Feldkopplungsmatrix

Zeile = Quelle, Spalte = Ziel; 20 Felder, 110 gerichtete Kopplungen (v1.1.0). Die Matrix wurde aus **einer** Kantenliste erzeugt und auf zwei Strukturgesetze geprüft (Kap. 24): LF-01 hat keine Eingänge aus Feldern, und Datenkopplung D geht nur von LF-01 aus.

<div class="matrix-wrap">
<table class='matrix'><thead><tr><th>von \ nach</th><th>01</th><th>02</th><th>03</th><th>04</th><th>05</th><th>06</th><th>07</th><th>08</th><th>09</th><th>10</th><th>11</th><th>12</th><th>13</th><th>14</th><th>15</th><th>16</th><th>17</th><th>18</th><th>19</th><th>20</th></tr></thead><tbody>
<tr><th>LF-01 Vertrag</th><td class='diag'>·</td><td class='kTrue'>D</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>D</td><td class='kTrue'>D</td><td class='kTrue'>D</td><td class='kTrue'>D</td><td class='kFalse'></td><td class='kTrue'>D</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>D</td><td class='kTrue'>D</td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kTrue'>D</td></tr>
<tr><th>LF-02 Bestimmtheit</th><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>S</td><td class='kTrue'>S</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>S</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>S</td><td class='kTrue'>S</td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kFalse'></td></tr>
<tr><th>LF-03 Takt</th><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kTrue'>T</td><td class='kTrue'>T</td><td class='kTrue'>T</td><td class='kFalse'></td><td class='kTrue'>T</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>T</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kTrue'>T</td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kFalse'></td></tr>
<tr><th>LF-04 Respiration</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kTrue'>A</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-05 Phase</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>Φ</td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>Φ</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kFalse'></td></tr>
<tr><th>LF-06 Ereignis</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kTrue'>S</td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-07 Potential</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kTrue'>X</td><td class='kTrue'>X</td><td class='kFalse'></td><td class='kTrue'>X</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-08 Membran</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>M</td><td class='kTrue'>M</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-09 Schalen</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>X</td><td class='kTrue'>X</td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>X</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kFalse'></td></tr>
<tr><th>LF-10 Zoom</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>Z</td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>Z</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>Z</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-11 Licht</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kTrue'>L</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kTrue'>I</td><td class='kFalse'></td></tr>
<tr><th>LF-12 Zeichen</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-13 Stille</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>A</td><td class='kTrue'>Φ</td><td class='kFalse'></td><td class='kTrue'>X</td><td class='kTrue'>M</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-14 Membran Mensch</th><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>P</td><td class='kTrue'>P</td><td class='kTrue'>P</td><td class='kFalse'></td><td class='kTrue'>P</td><td class='kFalse'></td><td class='kTrue'>P</td><td class='kTrue'>P</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kTrue'>P</td></tr>
<tr><th>LF-15 Integrität</th><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-16 Stoffwechsel</th><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>R</td><td class='kTrue'>R</td><td class='kTrue'>R</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>R</td><td class='kTrue'>R</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>K</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-17 Kalibrierung</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>C</td><td class='kTrue'>C</td><td class='kFalse'></td><td class='kTrue'>C</td><td class='kTrue'>C</td><td class='kTrue'>C</td><td class='kTrue'>C</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>C</td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kTrue'>C</td><td class='diag'>·</td><td class='kFalse'></td><td class='kTrue'>C</td><td class='kFalse'></td></tr>
<tr><th>LF-18 View 00</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td><td class='kFalse'></td></tr>
<tr><th>LF-19 Identität</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='diag'>·</td><td class='kFalse'></td></tr>
<tr><th>LF-20 Runden</th><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>N</td><td class='kFalse'></td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>N</td><td class='kFalse'></td><td class='kTrue'>G</td><td class='kFalse'></td><td class='kFalse'></td><td class='kTrue'>N</td><td class='kFalse'></td><td class='diag'>·</td></tr>
</tbody></table>
</div>

## 7.3 Verbotene Kopplungen

| Nr | Verboten | Begründung | Prüfung |
|---|---|---|---|
| VK-01 | jedes LF → P, Q (außer LF-14 → Q.focus, wie bestehend) | ∂P/∂O = 0; der Organismus schreibt keine Daten | TX26, Architektur-Lint |
| VK-02 | LF-04/05/07/08/09 → Werte, Brüche, Texte | atomare Zustandswahrheit (LNP-05) | L11, Bildaudit |
| VK-03 | LF-07 → ALIGN, CASCADE, SPIRAL-Zeitachse | Positionsgesetz (LNP-15) | L15 |
| VK-04 | DataOrigin → LF-02 | Herkunftsneutralität (LNP-25) | L19 |
| VK-05 | RuleResult-Valenz → LF-02 | Valenzneutralität (LNP-24) | L20 |
| VK-06 | LF-03 → Tick | Organismuszeit ≠ Datenzeit | Einheitstest |
| VK-07 | LF-13 ← LF-04/05/07/08 | Stille nimmt an keiner Dynamik teil | L12 |
| VK-08 | Umgebung B (N04) ← Spec | B bleibt informationsarm (v2.0.3 01.2a); Spec fließt nur in die neuen Felder | V3T17 (bestehend) |
| VK-09 | LF-16 → Bedeutung | Regulation dämpft, erzeugt nie Bedeutung | Einheitstest: VL-Wechsel ändert keine Klasse |

## 7.4 Strukturelle Relationen und semantische Abhängigkeiten

[F] Ohne Prüfkopplung G und Kompositionskopplung K enthält der Kopplungsgraph genau zwei Kreise der Länge 2 (rechnerisch ermittelt, Kap. 24; in v1.1.0 mit 20 Feldern erneut bestätigt). Die Identitätsprüfung LF-19 erzeugt keinen Kreis, weil sie nur prüft und nicht in die Planung zurückwirkt:

- **LF-07 ↔ LF-09.** Die Schale gibt dem Potentialfeld die Einbettung vor, das Potentialfeld liefert der Homotopie die Lagen. Aufgelöst wird das, indem LF-09 in zwei Schritte geteilt wird: LF-09a wählt die Schale, LF-09b plant die Homotopie.
- **LF-03 ↔ LF-16.** Die Uhr liefert den Laufzustand für die Messung, der Stoffwechsel suspendiert die Uhr. Dieser Kreis schließt sich nur über die Zeit, im nächsten Messfenster, nicht innerhalb eines Commits.

Nach dieser Auflösung ist der Graph azyklisch. Eine topologische Ordnung lautet:

```text
LF-17 → LF-01 → LF-02 → LF-14 → LF-10 → LF-03 → LF-20 → LF-09a → LF-06 → LF-16 → LF-13 → LF-05 → LF-07 → LF-09b → LF-04 → LF-08 → LF-11 → LF-12 → LF-19 → (LF-15, LF-18)
```

Daraus folgt die **Planungsreihenfolge bei jedem Commit**:

1. Spec auswählen.
2. Klassen nachschlagen.
3. Perturbation lesen.
4. Zoom bestimmen.
5. Uhrzustand lesen.
6. Runden und Siegelspur auswählen (v1.1.0).
7. Schale wählen.
8. Deltas klassifizieren.
9. Leistungsstufe lesen.
10. Stillmasken setzen.
11. Phasen vergeben.
12. Lagen berechnen (mit Stillsaum- und Raumtreue-Projektion).
13. Homotopie planen.
14. Amplituden setzen.
15. Membranen ziehen (Flächenbedingung).
16. Licht anwenden.
17. Zeichen binden.
18. Identitätssignatur prüfen (v1.1.0).

Kein Schritt braucht ein Ergebnis eines späteren. Innerhalb eines Commits gibt es also keine Rückkopplungsschleife. Rückkopplungen laufen nur **über die Zeit**, zum Beispiel: Mensch → Fokus → neuer Commit-Plan, oder: Messfenster → Leistungsstufe → nächster Plan.

## 7.5 Dynamische Rückkopplungen

| Schleife | Pfad | Art | Stabilität [F] |
|---|---|---|---|
| RK-1 Homöostase | LF-16 misst Frames → senkt h (LF-04) → weniger Animation → Frames sinken | negative Rückkopplung | stabil; Hysterese 2 s und sitzungsweiter Abstieg verhindern Schwingen (bestehendes Prinzip 05.6.3) |
| RK-2 Fokus | Mensch fokussiert → Resonanz (LF-05), Anziehung (LF-07), Dämpfung (LF-04) → Mensch sieht Partner → neuer Fokus | Mensch-in-der-Schleife | stabil, solange jede Antwort abgeschlossen ist, bevor der nächste Akt wirkt (Antwort ≤ 1,2 s; ein neuer Akt bricht die laufende ab) |
| RK-3 Siegel | Mensch entscheidet (AuthorizeDialog) → AuthorityRecord in P → Siegel (LF-14) → Feld ruhig an dieser Stelle | strukturelle Perturbation, irreversibel | kein Kreis im Organismus; Entscheidung ist extern |
| RK-4 Zoom | Fokus → DOI (LF-10) → Granularität → neue Fokusziele sichtbar | Mensch-in-der-Schleife | stabil (endliche Stufen) |

## 7.6 Zeitliche Synchronisation

| Synchronisierte Größe | Quelle | Empfänger | Regel |
|---|---|---|---|
| Phase Ψ(τ) | LF-03 | alle Dauerdynamiken | eine Zeitleiste; Versätze statt eigener Uhren |
| Commit-Frame | Guard (05.6.1) | LF-06, LF-01 | Übergänge starten im Frame nach Guard-Match |
| Fokuswechsel | LF-14 | LF-04, LF-05, LF-07, MOT04/MOT11 | alle im selben Frame (wie RES-01 „kein Versatz“) |
| Homotopiestufen | LF-09 | LF-04 (Dämpfung), LF-08 (Konturen neu) | Konturen werden am Ende von Stufe 3 neu gezogen, nicht während PATH |
| Tick | TickRail (N08) | LF-06 | Tick ist Ereignis, nie Takt |

## 7.7 Gemeinsame Zustandsmechanismen

[F] Der Organismus hat **keinen eigenen dauerhaften Zustand**. Sein Zustand ist eine reine Funktion

```text
O = Plan(P, Q, U_org, Env, Clock)
```

mit:

- P = verifizierte Projektionen;
- Q = URL-Sitzung;
- U_org = flüchtige Organismuswahl, also Schale, Zoom und Pause;
- Env = Sichtbarkeit, reduzierte Bewegung, Modal, Quarantäne, Leistungsstufe;
- Clock = τ.

Daraus folgt: Neu laden, Zurücknavigieren oder Wiederholen liefert denselben Organismus. Nur die Phase der Uhr kann sich unterscheiden, und die ist bedeutungslos, weil alle Bedeutung in den Versätzen liegt.

## 7.8 Mathematische Transformationsrelationen zwischen Feldern

| Relation | Formel | Felder |
|---|---|---|
| Amplitude | A_i = A_max · v(K_i) · h(τ) | LF-02, LF-04, LF-16 |
| Phase | φ_i(τ) = Ψ(τ) + ψ_{c(i)} | LF-03, LF-05 |
| Membran | θ_H(τ) = θ₀,H · (1 + a_H · sin φ_H(τ)), a_H ≤ a_max(H) | LF-04, LF-05, LF-08 |
| Lage | x_i(λ) = H(e_S(i), e_S′(i), λ) + δ_i(τ) | LF-07, LF-09 |
| Zoom | z_i = Z(DOI(i | f)) | LF-10 |
| Salienz | Sal_vit ≤ Sal_min(semantisch) (Ordnungsbedingung) | LF-04, LF-12, NV-09 |

## 7.9 Visuelle Kompositionsregeln

1. **Inhalt ruht, Halo lebt.** Jede Bewegung eines Zeichens findet auf seiner Halo- oder Membranschicht statt.
2. **Ein Herz.** Grundatem und Licht gehen vom Emblem-Anker aus. Es gibt keine zweite Lichtquelle und keinen zweiten Mastertakt.
3. **Gekoppelt atmet zusammen.** Gleichphasigkeit ist reserviert für deklarierte Kopplung.
4. **Unverbunden atmet versetzt.** Der Mindestphasenabstand ist garantiert.
5. **Stille hat Raum.** Abwesenheit behält ihren Platz und ihren Saum.
6. **Fixzeichen stehen.** Barriere, Herkunft, Quarantäne, Siegel, Gate und Naht bewegen sich nie.
7. **Ablesen in Ruhe.** Mengen werden in der ausgerichteten Schale gelesen, mit gedämpftem Atem (h ≤ 0,6 bei Fokus).
8. **Antwort sofort.** Jeder Akt des Menschen erhält im selben Frame eine sichtbare Antwort.

## 7.10 Interaktionsmechanismen

| Akt | Antwort sofort (Band 0/E) | Antwort im Verlauf (Band Φ) | Bestehendes Gegenstück |
|---|---|---|---|
| Hover | Rahmen hairline → strong (80 ms) | — | MOT13 |
| Fokus (Klick, Tastatur, Demo, URL) | Fokusrahmen, SEM-038 an Partnern (120 ms), Atemdämpfung beginnt | Phasen der Partner rasten auf den Fokus ein; Partner rücken in topologischen Schalen ≤ 8 px heran | MOT04, MOT11, MOT19 |
| Escape / Leerklick | Fokus aufgehoben | Phasen kehren zur Ruhespreizung zurück, Lagen zum Gleichgewicht | FocusScope |
| Schalenwechsel | Stufe 1 beginnt | Stufen 2 und 3 | — (neu, MOT27) |
| Zoomwechsel | Detail erscheint oder tritt zurück | — | — (neu, MOT28) |
| Pause | alle Dauerbewegung steht | — | — (neu, LNP-21) |
| Entscheidung (Dialog) | — | nach Commit: Siegel erscheint, Feld an dieser Stelle ruhig | Control-Dialoge |

## 7.11 Emergente Gesamteigenschaften

| EG | Eigenschaft | Entsteht aus | Klasse |
|---|---|---|---|
| EG-1 | **Bestimmtheitslandschaft:** Ein Blick zeigt, wo das Feld lebt (gesichert) und wo es still ist (offen) | LF-02 × LF-04 × LF-13, Ensemble-Wahrnehmung im Betrachter | [F], Wirkung [H] OH-01, OH-05 |
| EG-2 | **Körperbildung:** gekoppelte Komponenten erscheinen als Körper mit eigenem Atem | LF-05 × LF-08 | [F], Wirkung [H] OH-03 |
| EG-3 | **Aufmerksamkeitsgezeiten:** Fokus zieht Atem und Raum zusammen; Lösen gibt beides frei | LF-14 × LF-04 × LF-05 × LF-07 | [F], Wirkung [H] OH-04 |
| EG-4 | **Formkonstanz durch Wandel:** derselbe Organismus in acht Gestalten | LF-09 × LF-01 | [F], Wirkung [H] OH-07 |
| EG-5 | **Ruhige Spur des Menschen:** Siegel als unbewegte Marken im Lebendigen | LF-14 × LF-13 | [F], Wirkung [H] OH-11 |
| EG-6 | **Selbstschonung:** unter Last zieht sich das Leben zurück, die Bedeutung bleibt | LF-16 × Σ11 | [F] |

<div class="pb"></div>

# 8 Feldverträge und Schnittstellen

Die Verträge sind **Architekturskizzen** in TypeScript-ähnlicher Notation. Sie werden nicht implementiert. Sie legen fest, was über eine Feldgrenze fließen darf.

## 8.1 Grundtypen

```ts
type StableId = string;              // ^[a-z]+:[a-z0-9][a-z0-9_.:/\-]{0,190}$  (bestehend)
type VClass  = "V0" | "V1" | "V2" | "V3" | "VX";
type Band    = "NULL" | "R" | "PHI" | "E" | "ZERO";
type Shell   = "ALIGN" | "CASCADE" | "ORBIT" | "CELL" | "SPHERE" | "HYPER" | "CALYX" | "SPIRAL";
type Zoom    = "Z0" | "Z1" | "Z2";
type Level   = "VL3" | "VL2" | "VL1" | "VL0";
type ClockState = "RUNNING" | "PAUSED_USER" | "SUSPENDED_ENV" | "FROZEN_TEST" | "STATIC_REDUCED";
```

## 8.2 OrganismSpec (Ausgang LF-01)

```ts
interface OrganismSpec {
  key: { experiment: StableId; tick: number | null; view: string; echo: string };  // Transaktionsschlüssel
  entities: ReadonlyArray<{ id: StableId; sem: SemId; space?: "A" | "O" | "R"; level: "field" | "space" | "node" | "attribute" | "item" }>;
  relations: ReadonlyArray<{ id: StableId; a: StableId; b: StableId; kind: "declared" | "coupling" | "barrier"; source: string /* Feld in P */ }>;
  groups: ReadonlyArray<{ id: StableId; members: ReadonlyArray<StableId>; source: string }>;
  silences: ReadonlyArray<{ id: StableId; sem: SemId /* Abwesenheitsträger */ }>;
  deltas: ReadonlyArray<{ id: StableId; from: SemId; to: SemId }>;      // nur Status, nie Werte
  seals: ReadonlyArray<{ id: StableId; decision: "APPROVED" | "REJECTED"; record: StableId }>;
  focusables: ReadonlyArray<StableId>;
}
```

Vertragsregeln:

- `entities`, `relations` und `groups` sind nach `id` sortiert.
- `relations[].source` nennt das P-Feld, aus dem die Relation stammt (Referenzpflicht). Es sind dieselben Quellen wie in der Resolvertabelle (v2.0.3 04.4).
- Kein Feld enthält einen Domänenwert, eine Zahl aus P oder einen Vergleich.

## 8.3 Feldschnittstellen

| Feld | Schnittstelle | Eingang | Ausgang | Rein? |
|---|---|---|---|---|
| LF-02 | `determinacy(sem): VClass` | SemId | Klasse | ja (generierte Tabelle) |
| LF-03 | `OrganismClock` | Env, Pause, Testmodus | ClockState, τ | Automat |
| LF-04 | `breathPlan(spec, clock, level, focusBit)` | Spec, Klassen | `{a: Map<id, number>, h: number}` | ja |
| LF-05 | `phasePlan(spec, focus)` | Spec, Fokus | `{psi: Map<id, rad>, transient?: Keyframes}` | ja |
| LF-06 | `transitionPlan(deltas)` | Deltas | Übergangsklassen | ja |
| LF-07 | `equilibrium(spec, shell, seed)`, `focusOffset(...)` | Spec, Schale | Lagen, Keyframes | ja, deterministisch |
| LF-08 | `membrane(group, positions, a)` | Gruppe, Lagen | `{path, theta0, aMax, gaps}` | ja |
| LF-09 | `embed(spec, shell)`, `homotopy(from, to)` | Spec, Schalen | Lagen, gestufte Keyframes | ja |
| LF-10 | `zoomPlan(spec, focus, level)` | Spec, Fokus | Zoomstufe je Träger | ja |
| LF-13 | `silenceMask(spec, positions)` | Spec, Lagen | Sperrrechtecke | ja |
| LF-14 | `FocusScope` (bestehend), `OrganismControls` | Akte | Perturbationen | Komponente |
| LF-16 | Governor (bestehend, erweitert) | Frames | Level | Automat |

Alle reinen Funktionen liegen in `semiontics/organism/`. Diese Stelle darf rechnen (INV-STR-07), importiert nur `language` und bekommt alles über Argumente (Platzierungsgesetz v2.0.3 01.4).

## 8.4 Perturbationsvertrag (LF-14)

| Perturbation | Auslöser | Ziel | Schreibt | Umkehrbar |
|---|---|---|---|---|
| π_hover | Zeiger | Hover-Rahmen | U | ja |
| π_focus | Klick, Tastatur, Demo, URL | LF-04/05/07/10 | Q.focus (bestehend) | ja (Escape) |
| π_shell | OrganismControls | LF-09 | U_org (Prototyp) / Q (nach CR-ORG-02) | ja |
| π_zoom | OrganismControls, Rad mit Modifikator | LF-10 | U_org | ja |
| π_pause | Pause-Schalter, Taste | LF-03 | U_org | ja |
| π_decide | AuthorizeDialog (bestehend, POST) | Backend → P → Siegel | AuthorityRecord (extern) | **nein**, die Spur bleibt |

## 8.5 Kanalvertrag je Zeichen

[G] Für jedes SEM gibt es zwei disjunkte Kanalmengen:

```text
Ch_sem(SEM) ⊆ {shape, color, glyph, pattern, text, position_on_scale, length_on_scale}   (aus dem Register)
Ch_vit(SEM) ⊆ {halo_scale, halo_luminance, shadow_length, membrane_threshold}
Ch_sem ∩ Ch_vit = ∅                                                                     (L11)
VClass = VX ⇒ Ch_vit = ∅
```

## 8.6 Registererweiterung (Vorschlag, nicht umgesetzt)

```yaml
# cira.semiontics.yaml — Vorschlag für v1.2.0 (nur in einem künftigen Branch nach Freigabe)
tokens:
  band:            # LF-03
    resp.min_hz: 0.04
    resp.max_hz: 0.10
    phi.min_ms: 500
    phi.max_ms: 1200
    event.min_ms: 80
    event.max_ms: 200
  vital:           # LF-04, LF-12
    amp.max: 0.04          # Anteil der Trägergröße (Startwert, CAL-01)
    lum.delta: 0.03        # max. Leuchtdichteänderung der Halo-Schicht (Startwert)
    h.focus: 0.6           # wie MOT19
    h.path: 0.25           # während Homotopie PATH
    class.V1: 0.35
    class.V2: 0.70
    class.V3: 1.00
  phase:           # LF-05
    spread: golden
    min_deg: 30            # Startwert, CAL-05
    k_lock: 3.0
  potential:       # LF-07
    focus.max_px: 8
    iterations: 300
  silence:         # LF-13
    margin_px: 8
sems:
- id: SEM-004
  # … bestehende Felder unverändert …
  vitality: V3
  vital_channels: [halo_scale, halo_luminance]
- id: SEM-006
  vitality: V0
  vital_channels: []
- id: SEM-019
  vitality: VX
  vital_channels: []
```

Der Generator (`tools/gen_semiontics.py`) würde daraus `DETERMINACY`, Band- und Vitaltokens erzeugen. Er würde außerdem beweisen, dass jede Halo-Leuchtdichteänderung das Kontrastminimum hält (Erweiterung des `transitions`-Beweises). Handbearbeitung generierter Dateien bleibt verboten (E-10).

## 8.7 Kompatibilität mit bestehenden Verträgen

| Vertrag | Änderung durch diese Architektur | Klasse |
|---|---|---|
| Backend-Verträge F01–F07, 28 Schemas | keine | — |
| API (24 Operationen) | keine; View 00 nutzt bestehende Endpunkte | — |
| `ExperimentSession` / `ViewId` | View 00 braucht `ViewId.LIVING_FIELD_OVERVIEW` | F3 → CR-ORG-01 |
| `ExperimentSession` | Schale in der URL (optional) | F3 → CR-ORG-02 |
| Zeichenregister | Felder `vitality`, `vital_channels`; ein neues Entscheidungssiegel-SEM | F2 (Registererweiterung wie SEM-038) |
| Termregister | Terme für Pause, Schalen, Zoom, View 00 (EN + DE) | F2 |
| Präzision im Vertrag | optional, langfristig: Präzisionsfeld für Π(s) | F3 → CR-ORG-03 (Backend) |

<div class="pb"></div>


# 9 Formale mathematische Modelle

Alle Modelle sind [F]. Wo sie numerisch nachgerechnet wurden, steht das dabei (Protokoll Kap. 24). Jeder Abschnitt trennt am Ende **strukturelle** Parameter, die aus Gesetzen folgen, von **perzeptiven** Parametern, die der Prüfstand kalibrieren muss.

## 9.1 Das organismische Zeichen

Erweiterung des Tupels aus IN-1 09.1 um die Vitalitätsklasse und die Trennung der Kanäle:

```text
s = ⟨id, τ_type, v, e, π, ρ, t, K, ψ, x, Ch_sem, Ch_vit⟩
  id       StableId (konstant über alle Übergänge)
  τ_type   SemId
  v        Wert oder ⌀ (nur in den bestehenden Primitiven, nie im Organismus)
  e        (G, Ev, Au)
  π        Präzision; in CIRA: ⊥ (nicht im Vertrag)
  ρ        Herkunft (DataOrigin)
  t        Tick
  K        Vitalitätsklasse = determinacy(τ_type) ∈ {V0, V1, V2, V3, VX}
  ψ        Phasenversatz ∈ [0, 2π)
  x        Lage in der aktiven Schale
  Ch_sem   semantische Kanäle (Register)
  Ch_vit   Vitalkanäle, Ch_sem ∩ Ch_vit = ∅
```

**Darstellungsfunktor.** Φ_org: 𝒟 × 𝒯 → 𝒱_dyn (IN-1). Er wird hier in zwei Faktoren zerlegt:

```text
Φ_org = Φ_vit ⊗ Φ_sem
  Φ_sem : 𝒟 → 𝒱_static      (bestehende GUI, unverändert)
  Φ_vit : 𝒟 × 𝒯 → 𝒱_vital    (neu, wirkt nur auf Ch_vit)
Invariante:  π_sem ∘ Φ_org(s, τ) = Φ_sem(s)   für alle τ            (Projektion auf semantische Kanäle ist zeitkonstant)
```

**Raumtreue (v1.1.0, LNP-36, nach Gemini G-4).** Für die Raumzuordnung σ: s ↦ {A, O, R} gilt auf drei Ebenen:

```text
Zeichenebene   Ch_space(s) = Kodierung(σ(s)) für alle λ; Kodierungen paarweise verschieden, nie interpoliert
Regionenebene  Reg_A(λ) ∩ Reg_O(λ) = Reg_A(λ) ∩ Reg_R(λ) = Reg_O(λ) ∩ Reg_R(λ) = ∅   für alle λ   (nur Regionenschalen)
Slotebene      Reihenfolge A → O → R im Triplett konstant                                   (Knotenschalen)
```

**Perzeptive Kanaldisjunktheit (v1.1.0, LNP-33, nach GPT-01).** Zusätzlich zur mathematischen Disjunktheit gilt P(J | s, ν) = P(J | s) für jedes semantische Urteil J und alle zulässigen Vitalparameter ν (Kap. 21.4.1).

[F] Diese Zerlegung ist die formale Fassung von „Inhalt ruht, Halo lebt“. Sie macht LNP-11 (statische Äquivalenz) trivial: Wird Φ_vit weggelassen, bleibt Φ_sem, also die heutige GUI, unverändert erhalten.

## 9.2 Grundrespiration und Homöostase

**Grundatem.**

```text
β_i(τ) = sin(Ψ(τ) + ψ_i),     Ψ(τ) = 2π f_R τ,     f_R ∈ [0,04; 0,10] Hz
```

**Amplitude.**

```text
A_i(τ) = A_max · v(K_i) · h(τ) · m_i
  v(V0) = 0,  v(V1) = v₁,  v(V2) = v₂,  v(V3) = 1,  v(VX) ≡ 0;   0 < v₁ < v₂ < 1
  m_i ∈ {0, 1}  Stillmaske (0 im Stillsaum, LF-13)
```

**Homöostase.** h folgt dem Sollwert h* stückweise exponentiell. Das wird beim Ereignis geplant, nicht pro Frame integriert:

```text
dh/dτ = −(h − h*) / τ_h       ⇒   h(τ) = h* + (h(τ₀) − h*) · e^{−(τ−τ₀)/τ_h},   τ_h = 480 ms (decor.yield)
h* = min over active states s of h_s:
  Ruhe 1 · Fokus aktiv h_focus · Homotopie PATH h_path · Last (VL2) h_load · VL1/VL0, Pause, Quarantäne, reduzierte Bewegung 0
Quarantäne: h := 0 sofort (Band 0), ohne Übergang
```

**Kinetische Ersatzgröße und Budget.** Mit a_i als Fläche des Trägers in px²:

```text
E(τ) = Σ_i a_i · (A_i · 2π f_R)²   ≤  E_max
```

Bei Überschreitung wird h* proportional gesenkt (h* ← h* · √(E_max/E)).

**Bewegungsgröße, nachgerechnet** (Kap. 24, K6). Ein Träger von 240 px mit A = 4 % hat eine Randauslenkung von ± 4,8 px.

| Fall | Spitzengeschwindigkeit | bei 96 dpi und 600 mm Abstand |
|---|---|---|
| f_R = 0,06 Hz | 1,81 px/s | 0,046 °/s |
| f_R = 0,10 Hz | 3,02 px/s | 0,076 °/s |
| bestehendes `ambient.drift` (8 px, 36 s) | 1,40 px/s | 0,035 °/s |

[O] Diese Geschwindigkeiten liegen in einer Größenordnung, in der die Bewegungswahrnehmung stark davon abhängt, ob ein ruhender Bezug sichtbar ist (V; Schwellen wurden in dieser Sitzung nicht geprüft). Daraus folgt Konflikt KON-03 (Kap. 20.3). Bei 0,04–0,10 Hz ist der Kontrast zwischen Stille und Atem **nicht** sofort sichtbar, sondern erst über einen Teil eines Atemzyklus (Sekunden). LH-02 aus IN-1 („präattentiv verkürzte Erkennungszeit“) ist deshalb als **zeitabhängig** umzuformulieren (OH-02).

**Parameter.**

| Parameter | Art | Startwert | Herkunft |
|---|---|---|---|
| f_R | perzeptiv | 0,0714 Hz | bestehendes `brand.breath`; Band aus IN-1 |
| A_max | perzeptiv | 4 % | IN-1 LNP-01 |
| v₁, v₂ | perzeptiv | 0,35; 0,70 | Vorschlag (CAL-21) |
| h_focus | strukturell/perzeptiv | 0,6 | bestehend MOT19 (Licht 1 → 0,6) |
| h_path | perzeptiv | 0,25 | Vorschlag |
| τ_h | strukturell | 480 ms | bestehend `decor.yield` |
| E_max | perzeptiv + Leistung | offen | Prüfstand, Referenzhardware |

<figure class="plot"><img src="fig/A6_vitality.svg" alt=""><figcaption>Abbildung A6 — Amplitude je Vitalitätsklasse unter drei Homöostasezuständen (Modellrechnung mit den Startwerten). V0 bleibt bei jeder Last bei null.</figcaption></figure>

## 9.3 Synergetische Ordnungsparameter und Versklavung

[F] Das Versklavungsprinzip (Haken & Portugali, Ü) wird wörtlich umgesetzt: **Ein** langsamer Ordnungsparameter Ψ(τ) bestimmt alle schnellen Einzelphasen. Jede Einzelphase ist Ψ plus ein fester Versatz.

```text
φ_i(τ) = Ψ(τ) + ψ_{c(i)}         (ruhend)
φ_i(τ) = Ψ(τ) + ψ_i(τ)           (während eines Resonanzübergangs; ψ_i(τ) aus 9.4)
```

**Rendering-Folgerung [F].** In CSS genügt eine Animation `vital-breath` mit der Periode T_R = 1/f_R. Jeder Träger erhält `animation-delay: −(ψ_i/2π)·T_R`. Alle Träger laufen dann auf derselben Dokument-Zeitleiste. Das Einfrieren der Uhr friert alle gleichzeitig. Im Testmodus FROZEN_TEST ist τ = 0, und jeder Träger steht auf seinem Versatz. Das Bild ist deterministisch, sodass Baselines möglich bleiben.

**Makroskopische Größen, die nur im Test berechnet werden.**

```text
Kohärenz der Fokusgruppe   r_F e^{iψ_F} = (1/|F|) Σ_{i∈F} e^{iφ_i}        Ziel: r_F → 1 nach Band Φ
Spreizung der Ruhe         r_R = |(1/n) Σ_c e^{iψ_c}|                       Ziel: klein (keine globale Synchronität)
```

[G] r wird nie angezeigt (LNP-07: kein Gesamtindex; TX26: keine neue Zahl). r dient nur als Assertion im Prüfstand (L13).

**Gist im Betrachter (NR-03).** Der Ordnungsparameter des Gesamtzustands, etwa „wie viel ist gesichert, wie viel offen“, entsteht **nicht** im Programm. Er entsteht durch Ensemble-Wahrnehmung der vielen kleinen Zeichen der Grundtextur (Whitney & Yamanashi Leib 2018, Ü). Das Programm liefert die Einzelzeichen, das visuelle System die Statistik.

## 9.4 Phasenresonanz (Kuramoto)

### 9.4.1 Allgemeines Modell

```text
dθ_i/dt = ω_i + Σ_{j ∈ N_dekl(i)} K_ij · sin(θ_j − θ_i)
K_ij > 0  ⇔  (i, j) ∈ E_dekl ∧ K_i ≥ V1 ∧ K_j ≥ V1
K_ij = 0  sonst; insbesondere für jeden Träger mit Klasse V0 oder VX   (Null-Kopplungs-Invariante, IN-1)
ω_i = 2π f_R  für alle lebenden Träger (identische Eigenfrequenz)
```

### 9.4.2 Ruhezustand in geschlossener Form

[F] Mit identischen ω_i und K_ij > 0 auf einer zusammenhängenden Komponente C ist der phasenstarre Zustand θ_i = θ_j (für i, j ∈ C) ein stabiler Gleichgewichtszustand der Phasendifferenzen (V: Standardresultat für Kuramoto auf Graphen mit identischen Frequenzen). Numerisch nachgerechnet (K1b): 6 Oszillatoren auf einem Pfad, K = 3, zufällige Startphasen. Nach 6 s ist die Spreizung 0,0041 rad und r = 0,999999.

Daraus folgt: Im Ruhezustand muss **nichts integriert** werden. Jede Komponente bekommt eine Phase:

```text
c(i)    Komponente von i im Ruhegraphen G_R = (lebende Träger, E_dekl)
rank(c) Rang der Komponente nach kleinster enthaltener StableId (deterministisch)
ψ_c = 2π · { rank(c) · φ⁻¹ },   φ⁻¹ = (√5 − 1)/2   ({·} = gebrochener Anteil)
```

### 9.4.3 Mindestphasenabstand (Phasenspreizung)

[F, nachgerechnet K4] Für die Goldene-Schnitt-Folge nehmen die Abstände benachbarter Phasen auf dem Kreis höchstens drei verschiedene Werte an (Drei-Abstände-Eigenschaft, V). Das wurde für n = 2 … 20 bestätigt. Kleinster Abstand Δψ_min(n):

| n Komponenten | 2 | 3 | 4–5 | 6–8 | 9–13 | 14–20 |
|---|---|---|---|---|---|---|
| Δψ_min | 137,5° | 85,0° | 52,5° | 32,5° | 20,1° | 12,4° |

Als zeitlicher Versatz bei f_R = 0,0714 Hz (T_R = 14 s) bedeuten 32,5° etwa 1,26 s, 12,4° etwa 0,48 s. Für n ≤ 20 gilt Δψ_min · n ≥ 173° (nachgerechnet). Der kleinste Abstand fällt also wie ≈ 1/n.

### 9.4.4 Degradationsregel bei vielen Komponenten

[G] Ist Δψ_min(n) < Δψ_perc (perzeptiver Parameter, Startwert 30°), dann:

1. nehmen nur die n_φ größten Komponenten an der Spreizung teil, wobei n_φ = max{n : Δψ_min(n) ≥ Δψ_perc} gilt (bei 30° also n_φ = 8);
2. atmen alle übrigen Komponenten mit der **Grundphase des Grunds** statt mit eigener Phase, mit Amplitude v₁. Sie sind lebendig, aber nicht als Körper unterscheidbar.

So entsteht keine spuriöse Gleichphasigkeit zweier unverbundener Körper. Es entsteht nur ein gemeinsamer Grund, und der behauptet keine Kopplung.

### 9.4.5 Resonanzübergang bei Fokus (geschlossene Lösung)

Für den Fokus f und einen deklarierten Partner p ist die Differenz Δ = φ_p − φ_f. Ist der Fokus festgehalten (Treiber), gilt für den Partner dΔ/dt = −K_eff sin Δ. Im symmetrischen Zwei-Oszillator-Fall gilt K_eff = 2K:

```text
dΔ/dt = −2K sin Δ    ⇒    tan(Δ(t)/2) = tan(Δ₀/2) · e^{−2Kt}
```

[F, nachgerechnet K1] Die geschlossene Lösung stimmt mit numerischer Integration (RK45, rtol 10⁻¹¹) bis auf 4,6·10⁻¹⁰ rad überein. Für K = 3 s⁻¹ und Δ₀ = 2,5 rad wird |Δ| < 0,05 rad nach 0,80 s erreicht. Das definiert das **Phasenband Φ** (0,5–1,2 s).

**Umsetzung.** Beim Fokusakt werden für jeden Partner Keyframes von ψ_p(t) = ψ_f + Δ(t) vorausberechnet, etwa 12 Stützstellen auf der geschlossenen Kurve. Sie werden einmal an die Web-Animations-Schnittstelle übergeben. Pro Frame läuft kein Skript.

**Mehrere Partner.** Jeder Partner relaxiert unabhängig auf den Fokus (Sternkopplung, Fokus als Treiber). Das ist eine bewusste Vereinfachung des vollen Netzmodells: Die Resonanz zeigt dann genau die deklarierte Relation zum Fokus (v2.0.3, 04.4), nicht Ketten zweiter Ordnung.

**Lösen.** Nach Escape relaxiert ψ_p mit derselben Kurve zurück auf ψ_{c(p)}.

<figure class="plot"><img src="fig/A1_kuramoto.svg" alt=""><figcaption>Abbildung A1 — Einrasten der Phasendifferenz eines Partners auf den Fokus: geschlossene Lösung (gestrichelt) und numerische Integration (breit). Beide Kurven liegen aufeinander.</figcaption></figure>

**Parameter.**

| Parameter | Art | Startwert | Herkunft |
|---|---|---|---|
| K (Resonanz) | perzeptiv | 3 s⁻¹ | so gewählt, dass das Einrasten in ≈ 0,8 s endet |
| Δψ_perc | perzeptiv | 30° | Vorschlag (CAL-05) |
| Stützstellen | strukturell | 12 | Glätte vs. Datenmenge |
| Spreizungsregel | strukturell | Goldener Schnitt | Drei-Abstände-Eigenschaft |

## 9.5 Vertragsgebundenes Potentialfeld

### 9.5.1 Gleichgewicht (beim Commit)

```text
F_i = Σ_{(i,j) ∈ E_dekl} (d_ij² / k₀) · û_ij  −  Σ_{j ≠ i} (k₀² / d_ij) · û_ij  +  F_grav(x_i)
x_i ← Proj_Ω(x_i + min(|F_i|, T_k) · F̂_i),    T_k = T₀ · (1 − k/N_it)
```

- F_grav ist eine schwache Zentrierung zum Emblem-Anker.
- Proj_Ω projiziert in das zulässige Gebiet der Raumklasse. Das ist die Barriere: Ω_R-Träger nie in das Ω_A-Gebiet und umgekehrt.

**Determinismus [F].**

- Feste Iterationszahl N_it, Abkühlplan T_k, Startlagen aus der ausgerichteten Einbettung (TX33-Layout).
- Summationsreihenfolge nach StableId.
- Nur +, −, ×, ÷ und √. Diese Operationen sind nach IEEE 754 korrekt gerundet und damit über Engines bitgleich (V).
- Transzendente Funktionen (sin, exp) kommen im Layout nicht vor. Ihre Genauigkeit ist in JavaScript nicht über Engines garantiert (V).

### 9.5.2 Barriere als harte Projektion

[F] Weiche Abstoßung kann bei großen Kräften überschritten werden. Deshalb ist die Barriere keine Kraft, sondern eine Projektion: Nach jedem Schritt wird jede Lage, die im verbotenen Halbraum liegt, auf die Barrierelinie plus Abstand d_bar zurückgesetzt. Damit gilt für alle Iterationsschritte:

```text
∀k ∀i: x_i^(k) ∈ Ω_zulässig(Raum(i))       (Invariante, nicht nur Ergebnis)
```

### 9.5.3 Fokusauslenkung (kritisch gedämpft, geschlossene Form)

```text
x_p(t) = x_p* + (x_p⁰ − x_p*) · (1 + ω t) · e^{−ωt},     |x_p* − x_p⁰| ≤ δ_foc
```

[F, nachgerechnet K2]

- Die 2-%-Einschwingzeit erfüllt ω·t = 5,834, die 1-%-Einschwingzeit ω·t = 6,638.
- Für Einschwingen in 200 ms (Band E) folgt ω = 29,2 rad/s, für 120 ms ω = 48,6 rad/s.
- Kritische Dämpfung schwingt nicht über. Unterdämpfung ist verboten, weil Überschwingen eine Bewegung über das Ziel hinaus zeigt, die keine Bedeutung hat.

<figure class="plot"><img src="fig/A5_damping.svg" alt=""><figcaption>Abbildung A5 — Fokusauslenkung kritisch gedämpft (zulässig) gegenüber unterdämpft (verboten).</figcaption></figure>

**Parameter.**

| Parameter | Art | Startwert |
|---|---|---|
| k₀ | strukturell (Layout) | aus Fläche/Anzahl: k₀ = C·√(Fläche/N) |
| N_it, T₀ | strukturell | 300; 0,1·Breite |
| d_min, d_bar | perzeptiv | 2·`space.24`; `space.32` |
| δ_foc | perzeptiv | `space.8` (8 px) |
| ω | strukturell aus Band | 29,2 rad/s |

## 9.6 Reaktions-Diffusions-Membranen und Morphogenese

### 9.6.1 Warum kein Turing-System pro Frame

[F] Ein Aktivator-Inhibitor-System ∂u/∂t = D_u∇²u + f(u, v), ∂v/∂t = D_v∇²v + g(u, v) (Turing, Ü) erzeugt Muster ohne zentrale Steuerung. Gray-Scott zeigt eine große Vielfalt solcher Muster, abhängig von Zufuhr- und Abbaurate (Pearson 1993, A). Für eine Membran, die Mitgliedschaft *zeigen* soll, hat das zwei Nachteile:

1. Das Muster ist nicht an deklarierte Mitglieder gebunden. Es kann sie trennen oder Nichtmitglieder einschließen.
2. Pro Frame muss ein Raster integriert werden. Das widerspricht dem Leistungsbefund U30.

### 9.6.2 Stationäres Aktivator-Inhibitor-Analogon

Statt der Dynamik wird ihr **stationäres Prinzip** genommen: kurzreichweitige Aktivierung durch Mitglieder, Hemmung durch Nichtmitglieder.

```text
f_H(x) = Σ_{j∈H} G_σ(x − x_j)  −  λ · Σ_{k∉H, k nahe} G_σ(x − x_k),     G_σ(r) = exp(−|r|²/2σ²)
Membran(H, τ) = { x : f_H(x) = θ_H(τ) },     θ_H(τ) = θ₀ · (1 + a_H · sin φ_H(τ))
```

### 9.6.3 Membran-Invariante

[F] Sei m_H = min_{j∈H} f_H(x_j) und o_H = max_{k∉H} f_H(x_k). Gilt m_H > θ₀ > o_H, wähle

```text
a_max(H) = min( (m_H − θ₀)/θ₀ , (θ₀ − o_H)/θ₀ )      und      |a_H| ≤ a_max(H).
```

Dann gilt für alle τ: f_H(x_j) > θ_H(τ) für jedes Mitglied und f_H(x_k) < θ_H(τ) für jedes Nichtmitglied. Die Mitgliedschaft im Bild ist zu jedem Zeitpunkt der Atmung gleich der deklarierten. Die Gruppentreue GT ist für die Mittelpunkte gleich 1.

Beweis: θ_H(τ) ∈ [θ₀(1 − |a|), θ₀(1 + |a|)]. Nach Wahl von a liegt m_H oberhalb und o_H unterhalb dieses Intervalls.

[F, nachgerechnet K5] Beispiel mit 3 Mitgliedern, 3 Nichtmitgliedern, σ = 0,75, λ = 1,1: m_H = 1,354, o_H = −0,796, θ₀ = 0,279, a_max = 3,85. Eine Atmung mit |a| = 0,3 hat großen Spielraum.

<figure class="plot"><img src="fig/A3_membrane.svg" alt=""><figcaption>Abbildung A3 — Membran als Niveaulinie des Aktivator-Inhibitor-Analogons bei drei Atemphasen. Die Mitgliedschaft aller sechs Punkte bleibt in jeder Phase gleich.</figcaption></figure>

**Flächenbedingung (v1.1.0, LNP-37, nach GPT-05).** Die Invariante oben gilt für Mittelpunkte. Für ganze Zeichenflächen mit Halbdiagonale r_j (einschließlich Halo-Spalt und gegebenenfalls Stillsaum) verschärft sie sich mit der Lipschitz-Schranke L_H = (|H| + λ|N_H|)/(σ√e) zu m_H − L_H·r_max > θ₀(1 + |a|) und o_H + L_H·r_max < θ₀(1 − |a|). Im Beispiel ergibt das r_max = 0,195. Eine Abtastung bestätigt die Bedingung dort und zeigt, dass sie erst ab 0,531 bricht (Kap. 21.4.5, nachgerechnet C1).

**Ist die Bedingung m_H > o_H verletzt** (ein Nichtmitglied liegt zwischen Mitgliedern), dann gilt der Reihe nach:

1. λ erhöhen (stärkere Hemmung);
2. σ verkleinern;
3. die Gruppe zeichnet keine organische Membran, sondern einen Rahmen in der ausgerichteten Schale.

Eine Membran, die die Mitgliedschaft nicht beweisbar zeigt, wird nicht gezeichnet [G].

### 9.6.4 Offenheit der Membran

[G] Für jedes Mitglied j mit K_j ≤ V1 (Hypothese, offen) bekommt die Kontur im Winkelsektor [φ_j − α, φ_j + α] um den Schwerpunkt eine Lücke, mit α als perzeptivem Parameter (Startwert 18°). Die Membran ist also offen, solange ein Mitglied offen ist. Das ist die organische Form der unterbrochenen Kontur aus IN-2 (H02).

### 9.6.5 Morphogenetische Grundtextur

Für den Grund von View 00 (Gewebe, Ebene Z0) darf eine Gray-Scott-Textur **einmalig** erzeugt werden: beim Build, aus festem Seed, als statisches Bild. Sie trägt keine Daten (Dekor, DEC-Erweiterung). Zur Laufzeit bewegt sie sich nur mit dem Grundatem (Transform), nie durch Simulation.

## 9.7 Geometrische Homotopien und topologische Transformationen

### 9.7.1 Gestufte Homotopie (allgemein)

```text
H : X × [0,1] → ℝ²,   H(·, 0) = e_S,   H(·, 1) = e_S′
Stufe 1  λ ∈ [0; 0,25]   Entkoppeln: Anker der Quellschale lösen, Membranen auf Rahmen reduzieren, Atem auf h_path
Stufe 2  λ ∈ [0,25; 0,75] Pfad: kollisionsfreie Bewegung, ≤ k_mov Bedeutungsträger gleichzeitig, Rest in Wellen
Stufe 3  λ ∈ [0,75; 1]    Einrasten: Zielachsen, Skalen, Membranen neu, Atem zurück
∀λ:  id, K, ρ, v, n/d konstant;   min_{i≠j} |H(i,λ) − H(j,λ)| ≥ d_min
```

Easing je Stufe: slow-in/slow-out (`easing.settle`; Dragicevic et al. 2011, A).

### 9.7.2 Biegung: ausgerichtet ↔ orbital

Ein Streifen mit Koordinaten (u, v) wird durch die Krümmung c ∈ [0, c₁] gebogen:

```text
x(u, v; c) = (1/c + v) · sin(c·u),     y(u, v; c) = 1/c − (1/c + v) · cos(c·u)
lim_{c→0} (x, y) = (u, −v)             (glatter Übergang aus der Geraden)
c₁ = 2π / L   ⇒  der Streifen der Länge L schließt sich zum Ring
```

[F] Für jedes c > 0 ist die Abbildung injektiv auf dem Streifen, solange 1/c + v > 0 (Radius positiv) und c·L ≤ 2π (der Ring überlappt sich nicht). Die Reihenfolge entlang u bleibt erhalten. Ordnung (Kaskade, Pipeline) bleibt deshalb lesbar, Abstände auf einer Skala nicht. Folge: In der orbitalen Schale werden Ordnung und Zugehörigkeit gezeigt, keine Mengen.

### 9.7.3 Eine Familie für Sphäre, Ebene und Hyperbel

[F] Ein Strukturabstand s zum Fokus wird mit dem Krümmungsparameter κ auf einen Bildradius abgebildet:

```text
ρ_κ(s) = (2/√κ)  · tan (√κ · s / 2)     κ > 0   (stereographische Projektion einer Sphäre mit Radius 1/√κ)
ρ_κ(s) = s                               κ = 0   (euklidisch)
ρ_κ(s) = (2/√−κ) · tanh(√−κ · s / 2)     κ < 0   (Poincaré-Scheibe, Rand bei 2/√−κ)
Reihe:   ρ_κ(s) = s + κ·s³/12 + O(κ²)    für beide Vorzeichen   ⇒ ρ ist glatt in κ bei 0
```

[F, nachgerechnet K3] Die Reihenabweichung bei s = 0,8 und |κ| ≤ 10⁻² ist ≤ 2,7·10⁻⁷. Für κ = −4 ist ρ monoton und durch 1 beschränkt. Damit ist **eine** stetige Homotopie in κ möglich:

- sphärisch (κ > 0): Fokus im Zentrum, Peripherie wächst nach außen, zentrumsfreie Gleichrangigkeit bei Rotation;
- euklidisch (κ = 0);
- hyperbolisch (κ < 0): Kontext komprimiert sich zum Rand, Fokusexpansion (Lamping et al. 1995, A).

<figure class="plot"><img src="fig/A2_curvature.svg" alt=""><figcaption>Abbildung A2 — Krümmungsfamilie ρ_κ(s). Alle Kurven berühren bei s = 0 die Diagonale (gleiche Steigung 1) und gehen bei κ → 0 in die euklidische Gerade über.</figcaption></figure>

### 9.7.4 Fokuswechsel in der hyperbolischen Schale

In der Poincaré-Scheibe (komplexe Koordinate z, |z| < 1) verschiebt die Möbius-Transformation

```text
T_a(z) = (z − a) / (1 − ā z),    |a| < 1
```

den Punkt a ins Zentrum. Sie ist eine Isometrie der hyperbolischen Ebene (V). Der Übergang wird als Pfad a(λ) = λ·a_Ziel geführt. Dabei bleiben alle hyperbolischen Abstände erhalten, und der Kontext verzerrt sich glatt.

### 9.7.5 Zelluläre Schale (Gewebe)

Zellen sind die Voronoi-Regionen der Lagen x_i, gewichtet als Power-Diagramm mit Gewicht w_i aus der Strukturebene, nie aus Werten. Bewegen sich die Lagen stetig, ändern sich die Regionen stetig. Ein Übergang ALIGN → CELL lässt sich deshalb als Bewegung der Lagen führen, die Zellen folgen.

[F] **Topologische Invariante:** Die Nachbarschaft der Zellen (Delaunay-Graph) darf sich während Stufe 2 ändern. Am Ende von Stufe 3 muss jede deklarierte Gruppe eine zusammenhängende Zellregion bilden. Wenn nicht, wird die Gruppe als Membran (9.6) statt als Zellverbund gezeigt.

## 9.8 Semantischer Zoom

```text
DOI(i | f) = API(i) − D(i, f)        (Furnas 1986, A)
API(i)     = Rang der Strukturebene: Feld 3 · Raum 2 · Knoten 1 · Attribut 0
D(i, f)    = kürzester Weg im deklarierten Graphen (Kanten Gewicht 1), ∞ wenn nicht verbunden
Zoom(i)    = Z2 wenn DOI ≥ ζ₂ ;  Z1 wenn ζ₁ ≤ DOI < ζ₂ ;  Z0 sonst
```

[G] DOI hängt nie von v, n/d oder Zählern ab. ζ₁ und ζ₂ sind perzeptive Parameter.

## 9.9 Salienz ohne Präzision

IN-1 LNP-08 fordert Sal(s) = f(Π(s)·ε(s)). [R] CIRA liefert kein π. Damit gilt Π(s) = ⊥, und der präzisionsgewichtete Teil ist für CIRA **nicht anwendbar**. Diese Architektur ersetzt ihn durch eine Ordnungsbedingung:

```text
Sal ist eine totale Vorordnung auf Zeichenklassen (bestehend NV-09):
  Quarantäne > Barriere > Fokus > Verletzung/Abweichung > Werte > Offenheit > Chrome > Dekor
Organismische Bedingung:  Sal_vit(max) < Sal(Offenheit),   Sal_res(Fokuspartner) < Sal(Fokus)
```

- Die erste Ungleichung bedeutet: Kein Atem darf auffälliger sein als das schwächste semantische Zeichen.
- Die zweite bedeutet: Die Resonanzwelle der Partner bleibt unter dem Fokus selbst.

Beide Bedingungen sind [H] und werden im Prüfstand gemessen (PE-06). Der Linter kann nur Ersatzgrößen prüfen (Amplitude, Fläche, Kontrast).

[O] Will CIRA langfristig präzisionsgewichtete Salienz, braucht der Vertrag ein Präzisionsfeld mit kalibrierter Herkunft. Das ist eine Backend-Änderung (CR-ORG-03), keine GUI-Frage (CAL-08, CAL-14).

## 9.10 Kontinuierliche und diskrete Zustandsdynamik (hybrider Automat)

Jeder Träger ist ein hybrider Automat: diskrete Modi mit je eigenem kontinuierlichem Fluss.

| Modus | Fluss (kontinuierlich) | Eintritt (diskret) | Austritt |
|---|---|---|---|
| ABSENT | keiner (kein Zeichen, z. B. nicht anwendbar ohne Platz) | Spec ohne Träger | Spec mit Träger |
| SILENT | A = 0, ψ irrelevant | K = V0 | Delta auf K ≥ V1 (Übergang „einatmen“) |
| TENTATIVE | Atem mit v₁, offene Kontur | K = V1 | Delta |
| VITAL | Atem mit v₂ oder 1 | K ∈ {V2, V3} | Delta, Fokus |
| FOCUSED | Atem mit h_focus; Fokusrahmen | π_focus auf i | Escape, anderer Fokus |
| RESONANT | ψ relaxiert auf Fokusphase (9.4.5) | π_focus auf Partner | Fokus endet |
| SEALED | A = 0, unbewegt | AuthorityRecord in P | nie (Spur bleibt) |
| FROZEN | alles steht | Quarantäne, Pause, VL0, reduzierte Bewegung | Ende des Grundes |

<figure class="diagram">
<svg viewBox="0 0 760 250" xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, DejaVu Sans" font-size="10.5">
<defs><marker id="a2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L8 4L0 8z" fill="#33475A"/></marker></defs>
<rect width="760" height="250" fill="#FAFBFC"/>
<g stroke="#33475A" fill="#FFF">
<rect x="20" y="95" width="92" height="40" rx="20" stroke-dasharray="4 3"/>
<rect x="150" y="95" width="100" height="40" rx="20" stroke-dasharray="5 3"/>
<rect x="290" y="95" width="104" height="40" rx="20" stroke="#159C8C" stroke-width="1.6"/>
<rect x="440" y="30" width="104" height="40" rx="20" stroke-width="2"/>
<rect x="440" y="160" width="104" height="40" rx="20" stroke="#7C5CD6"/>
<rect x="600" y="95" width="104" height="40" rx="2" stroke-width="1.6"/>
<rect x="290" y="200" width="104" height="36" rx="2" fill="#F3F1F1" stroke="#C8324F"/>
</g>
<g fill="#1C2833" text-anchor="middle">
<text x="66" y="113" font-weight="600">SILENT</text><text x="66" y="126" font-size="9">V0 · A = 0</text>
<text x="200" y="113" font-weight="600">TENTATIVE</text><text x="200" y="126" font-size="9">V1 · offen</text>
<text x="342" y="113" font-weight="600">VITAL</text><text x="342" y="126" font-size="9">V2/V3</text>
<text x="492" y="48" font-weight="600">FOCUSED</text><text x="492" y="61" font-size="9">h_focus</text>
<text x="492" y="178" font-weight="600">RESONANT</text><text x="492" y="191" font-size="9">Band Φ</text>
<text x="652" y="113" font-weight="600">SEALED</text><text x="652" y="126" font-size="9">unbewegt, Spur</text>
<text x="342" y="216" font-weight="600">FROZEN</text><text x="342" y="229" font-size="9">Quarantäne · Pause · VL0</text>
</g>
<g stroke="#33475A" fill="none" marker-end="url(#a2)">
<path d="M112 108 L150 108"/><path d="M250 108 L290 108"/><path d="M150 124 L112 124"/><path d="M290 124 L250 124"/>
<path d="M394 100 Q420 60 440 52"/><path d="M440 62 Q415 80 394 108"/>
<path d="M394 128 Q420 170 440 178"/><path d="M440 186 Q410 170 394 132"/>
<path d="M544 50 Q590 70 600 100"/><path d="M394 116 L600 116"/>
<path d="M342 135 L342 200"/>
</g>
<g fill="#33475A" font-size="9">
<text x="114" y="102">Delta</text><text x="254" y="102">Delta</text><text x="402" y="70">π_focus</text><text x="418" y="150">Partner</text>
<text x="560" y="64">Record</text><text x="470" y="111">AuthorityRecord in P</text><text x="348" y="170">Guard / Pause / VL0</text>
</g>
</svg>
<figcaption>Abbildung D3 — Hybrider Automat eines Trägers. Die diskreten Übergänge kommen nur aus verifizierten Deltas, aus Fokusakten oder aus Records in P. Der kontinuierliche Fluss je Modus ist in der Tabelle angegeben. FROZEN ist von jedem Modus erreichbar.</figcaption></figure>

## 9.11 Biologische Rhythmik

[F] Der Organismus hat genau zwei endogene Rhythmen:

1. **Atem** (Band R): Periode 10–25 s.
2. **Resonanz** (Band Φ): einmalig 0,5–1,2 s nach einem Akt.

Alle anderen Zeitgestalten sind Ereignisse (Band E) oder Stillstand (Band ∅, Band 0). Es gibt keinen Herzschlag, kein Flackern, keine Welle ohne Anlass.

[O] Ob ein Atem nahe der menschlichen Ruheatmung (etwa 0,2–0,3 Hz) als beruhigend oder als störend erlebt wird, und ob er die Atmung des Menschen mitzieht, ist nicht geprüft (V). Das Band 0,04–0,10 Hz liegt bewusst deutlich darunter. Ob die Wahl stimmt, entscheidet der Prüfstand (OH-12).

<figure class="plot"><img src="fig/A4_bands.svg" alt=""><figcaption>Abbildung A4 — Frequenzbänder des Organismus mit den bestehenden Motion-Tokens. Das Respirationsband R enthält bereits <code>brand.breath</code>; <code>ambient.drift</code> liegt darunter, <code>network.pulse</code> knapp darüber (CAL-16).</figcaption></figure>

## 9.12 Nichtlineare Kopplung und Sättigung

[F] Alle Kopplungen sind begrenzt:

- Phasenkopplung über sin, beschränkt auf [−K, K].
- Fokusauslenkung durch δ_foc.
- Amplitude durch A_max · h.
- Energie durch E_max.

Es gibt keine Kopplung, die sich selbst verstärkt. Daraus folgt: Kein Zustand des Organismus kann sich ohne äußeren Akt aufschaukeln. Jede Dynamik konvergiert gegen den Plan des letzten Commits.

## 9.13 Übersicht strukturell vs. perzeptiv

| Strukturelle Parameter (aus Gesetzen, nicht zu kalibrieren) | Perzeptive Parameter (Prüfstand kalibriert sie) |
|---|---|
| Bänder E 80–200 ms, Band 0 = 0 ms (bestehend); τ_h = 480 ms; Spreizung nach Goldenem Schnitt; kritische Dämpfung ζ = 1; Stufenanteile 25/50/25 %; Kontrastminima 4,5/3,0; Null-Kopplung für V0/VX; Membran-Invariante | f_R; A_max; v₁, v₂; h_focus, h_path; K; Δψ_perc; δ_foc; d_min; α (Membranlücke); s_q (Stillsaum); ζ₁, ζ₂; k_mov; E_max; Dauer der Homotopie |

<div class="pb"></div>


# 10 Organismische Bewegungsarchitektur

## 10.1 Sechs Bewegungsdimensionen

Der Auftrag (§08) nennt sechs Dimensionen. Jede bekommt genau ein Band, eine Bedeutung und erlaubte Träger.

| Dimension | Bedeutung | Band | Träger | Feld | Verboten |
|---|---|---|---|---|---|
| Autonome Eigendynamik | „Dieser Zustand ist gesichert vorhanden“ | R | Halo lebender Zeichen, Membranen | LF-04, LF-12 | Inhalt, Text, Werte, Abwesenheit, Fixzeichen |
| Relationale Felddynamik | „Diese Teile gehören zu einer deklarierten Kopplung“ | R (gleiche Phase) | Komponenten mit K ≥ V1 | LF-05, LF-08 | Gleichphasigkeit ohne Kopplung |
| Ereignisgebundene Zustandsdynamik | „Hier hat sich gerade etwas geändert“ | E | geänderte Träger nach Guard-Match | LF-06 | Zwischenwerte, Ausbreitung entlang Relationen |
| Interaktionsinduzierte Dynamik | „Das antwortet auf deinen Akt“ | 0/E sofort, Φ im Verlauf | Fokus, Partner, Hover, Schale, Zoom | LF-14, LF-05, LF-07, LF-09 | Latenz vor Antwortbeginn |
| Semantisch bedeutungstragende Bewegung | Übergang zwischen Bestimmtheitsklassen (einatmen, ausatmen) | E | Träger mit Statuswechsel | LF-06 | Wertanimation |
| Atmosphärische Bewegung | keine (Dekor) | R und darunter | Grund, Emblem, Netz, Licht (DEC) | N04, LF-11 | jede Datenabhängigkeit über das R11-Bit hinaus |

[G] **Eindeutigkeit der Bewegungsform (LNP-26).** Jede Bewegungsform hat genau eine Bedeutung:

- zyklisch langsam = Präsenz;
- gleichphasig = Kopplung;
- einmalig kurz = Änderung;
- einmalig mittel nach Akt = Antwort;
- Stillstand = Abwesenheit oder angehaltene Uhr, unterschieden durch die statische Form (Kap. 10.5).

Zwei Bedeutungen dürfen sich keine Bewegungsform teilen.

## 10.2 Bänder und bestehende Tokens

| Band | Bereich | Bestehende Tokens [R] | Vorschlag |
|---|---|---|---|
| ∅ | 0 Hz | Abwesenheitsträger, Fixzeichen | unverändert |
| R | 0,04–0,10 Hz (10–25 s) | `brand.breath` 14 s | Mastertakt = 14 s (f_R = 0,0714 Hz) |
| unter R | < 0,04 Hz | `ambient.drift` 36 s | bleibt als atmosphärische Drift (Dekor, keine Bedeutung); CAL-16 |
| über R | 0,10–0,2 Hz | `network.pulse` 9 s | auf 14 s oder 28 s harmonisieren, damit kein zweiter Rhythmus neben dem Atem steht; CAL-16 |
| Φ | 0,5–1,2 s einmalig | — | neu: Resonanz einrasten/lösen; Atem-Dämpfung `decor.yield` 480 ms liegt an der Untergrenze |
| E | 80–200 ms | hover 80 · focus 120 · scrub 140 · drawer/carry 160 · tick 180 · stage 200 | unverändert |
| 0 | 0 ms | quarantine 0 | unverändert |

[G] Keine periodische Leuchtdichteänderung ≥ 3 pro Sekunde (Blitzgrenze, V). Mit dem schnellsten zyklischen Band bei 0,10 Hz ist das mit großem Abstand erfüllt.

## 10.3 Neue Motion-Klassen (MOT20–MOT29)

Format wie v2.0.3 05.7. Kanal V = vital (neu), Φ = Phase (neu).

| MOT | Kanal | Auslöser | Eigenschaften | Dauer / Easing | Ende | Reduzierte Bewegung |
|---|---|---|---|---|---|---|
| 20 Zeichenatem | V | Träger mit K ≥ V1 sichtbar, Uhr RUNNING | Halo `transform: scale(1 ± A)`, Halo-Leuchtdichte ± ΔL | T_R = 14 s, sine | Pause, Quarantäne, VL ≤ 1 | keine (statisch) |
| 21 Gemeinsamer Atem | V | Ruhegraph | wie 20, Versatz ψ_c | T_R | Fokus (→ 23) | keine |
| 22 Membranatem | V | Gruppe mit gültiger Invariante | Schwelle θ(τ) über vorberechnete Radialpfade oder Skalierung um den Schwerpunkt | T_R | wie 20 | Kontur statisch bei θ₀ |
| 23 Resonanz einrasten | Φ | π_focus | ψ_p(t) nach geschlossener Lösung; 12 Stützstellen | ≈ 0,8 s, Kurve aus 9.4.5 | Escape, neuer Fokus | keine (SEM-038 trägt allein) |
| 24 Resonanz lösen | Φ | Fokus endet | Rückkehr auf ψ_c | ≈ 0,8 s | — | keine |
| 25 Fokusanziehung | I | π_focus in topologischer Schale | Partner `translate` ≤ 8 px zum Fokus, kritisch gedämpft | 200 ms | Fokus endet (Rückweg 200 ms) | keine |
| 26 Statusübergang | S | Delta K_a → K_b nach Guard | Amplitude A_a → A_b; Kontur offen ↔ geschlossen; Einatmen aus der Stille | Kontur 180 ms, Amplitude 480 ms | — | Kontur sofort |
| 27 Schalenwechsel | I | π_shell | gestufte Homotopie (9.7) | 600–900 ms in drei Stufen, settle | neuer Wechsel bricht ab und rastet ein | sofortiger Wechsel |
| 28 Semantischer Zoom | I | π_zoom | Detail erscheint (Rahmen-Bestätigung, keine Textdeckkraft) | 160 ms | — | sofort |
| 29 Siegel setzen | S | AuthorityRecord in P | Siegel erscheint ohne Bewegung; Träger wechselt nach SEALED (A = 0) | 0 ms für das Siegel, 480 ms Ausatmen des Trägers | nie | sofort |

Weiter verboten (aus v2.0.3, unverändert):

- animierte Textdeckkraft;
- animierte Farbe zwischen nicht bewiesenen Paaren;
- animierte Zahlen;
- Schleifenleuchten auf Zeichen;
- jede Bewegung auf Abwesenheitsträgern, OriginBadge, Barriere, Gate und Naht.

Neu verboten:

- Skalierung oder Translation von Text oder Glyphen durch MOT20–22;
- Bewegung entlang von Linien (RES-05 bleibt);
- Unterdämpfung.

## 10.4 Bewegungslandkarte

| Ort | MOT20/21 | MOT22 | MOT23/24 | MOT25 | MOT26 | MOT27 | Dekor (MOT01/02/19) |
|---|---|---|---|---|---|---|---|
| Zonen A, B, D (Chrome) | — | — | — | — | — | — | — |
| Zone C Grund (L0) | — | — | — | — | — | — | ja |
| Panels L3, Inhalt (Text, Werte, Glyphen) | — | — | — | — | — | Lage ja, Inhalt nie | — |
| Panels L3, Halo | ja | — | ja | — | ja | ja | — |
| Membranen (L4) | — | ja | ja | — | ja | ja | — |
| Linien, Pfeile (L4) | — | — | — (nur Strichstärke +0,5 px bei Resonanz, bestehend) | — | — | Lage ja | — |
| Abwesenheitsträger, Stillsaum | — | — | — | — | nur als Ziel/Quelle eines Statusübergangs | Lage ja | — |
| Fixzeichen (VX) | — | — | — | — | — | Lage ja | — |
| Knoten in topologischen Schalen | ja | ja | ja | ja | ja | ja | — |
| Knoten in Skalenschalen (ALIGN, CASCADE, SPIRAL) | ja | Rahmen statt Membran | ja | — | ja | ja | — |

## 10.5 Epistemische Stille, weiterentwickelt

**Stille als Gegenform.** IN-1 hat Stille als bewegungslose Insel im atmenden Feld begründet (LNP-02, RS-03). In dieser Architektur ist Stille die Gegenform des Vitalitätszeichens. Beide bilden ein Paar über dieselbe Frage: Ist hier Wissen gesichert?

**Drei Stärken.**

| Stärke | Merkmale | Abwesenheitsart (CIRA) |
|---|---|---|
| S1 still | keine Vitalbewegung | (alle) |
| S2 still + offen | S1 und offene oder gestrichelte Kontur, Schraffur | UNKNOWN, UNDETERMINED, UNEVALUABLE, UNDEFINED, offene Lücke |
| S3 still + offen + reserviert | S2 und reservierter Raum in voller Gewichtsgröße | Slots im Attributfeld (View 00), Zellen im Zustandsraster (03) |
| — kein Platz | kein Zeichen, kein Raum, Nachbarn rücken nicht heran, wo Position zählt | NOT_APPLICABLE (gilt nicht) |

**Zeitliche Natur der Stille [F].** Bei f_R = 0,0714 Hz braucht eine Viertelperiode 3,5 s. Bis dahin hat ein lebender Nachbar eine merkliche Strecke zurückgelegt. Davor ist der Unterschied zwischen „still“ und „gerade im Umkehrpunkt“ nicht sichtbar. Stille wird deshalb **zuerst über die statische Form** erkannt (Schraffur, offene Kontur, Glyphe, Wort). Die Bewegungsstille verstärkt diese Lesart erst über Sekunden. So steht es im Gesetz LNP-27, mit der Hypothese OH-02.

**Stillsaum.** Ohne Saum würden die atmenden Halos der Nachbarn in die Insel hineinreichen, und die Insel sähe mitbewegt aus. Der Saum s_q (Startwert 8 px) ist eine Sperrfläche für alle Vitalkanäle.

**Unterscheidung der vier Arten von Stillstand.**

| Stillstand | Ursache | Wie er sich unterscheidet |
|---|---|---|
| Lokale Stille | Abwesenheit von Wissen | Insel in bewegtem Feld; statische Form S1–S3 |
| Erstarrung | Quarantäne (Guard-Fehler) | ganzes Feld steht in 0 ms; Warnrahmen SEM-028 maskiert die Daten |
| Pause | Mensch hat angehalten | ganzes Feld steht; Pause-Schalter zeigt „angehalten“ (Term) |
| Statische Äquivalenz | reduzierte Bewegung oder VL0 | ganzes Feld steht dauerhaft; Stille allein über Form und Wort |

In den drei globalen Fällen fällt der Bewegungskontrast weg. Weil lokale Stille immer auch statisch kodiert ist, geht dabei keine Information verloren (Σ11, LNP-11).

**Übergang aus der Stille.** Wird ein Attribut bestimmt (UNDETERMINED → DETERMINED), atmet es ein (MOT26):

- die Kontur schließt sich in 180 ms;
- die Amplitude steigt in 480 ms von 0 auf v(K);
- die Phase übernimmt den Versatz seiner Komponente.

Das ist die einzige Stelle, an der der Organismus einen Erkenntnisgewinn als Bewegung zeigt.

## 10.6 Grundrespiration und Ereignisdynamik: Kopplung ohne Überlagerung

[G] **Ereignisvorrang (LNP-28).** Auf einem Träger laufen nie zwei Bewegungsdimensionen gleichzeitig auf demselben Kanal. Während ein Ereignis (Band E) auf einem Träger läuft, wird seine Vitalamplitude für die Dauer des Ereignisses ausgeblendet:

```text
A_i(τ) ← A_i(τ) · (1 − w_E,i(τ)),    w_E,i = 1 während des Ereignisfensters von i, sonst 0 (mit 80-ms-Rampen)
```

Begründung [F]: Ein Ereignis soll als Ereignis gelesen werden. Überlagert mit dem Atem würde die Bestätigungsbewegung je nach Atemphase größer oder kleiner wirken. Damit würde eine bedeutungslose Größe (die Phase) eine bedeutungstragende (die Änderung) verändern.

**Resonanz und Atem.** Resonanz (Band Φ) verändert nur die Phase, nicht die Amplitude. Beide laufen auf demselben Träger, ohne sich zu stören. Das ist die einzige zulässige Überlagerung: Die Phase eines Atems verschiebt sich, aber der Atem selbst bleibt gleich groß.

## 10.7 Statische Äquivalenz und Pause

| Dynamik | Information | Statische Äquivalenz |
|---|---|---|
| Zeichenatem | Bestimmtheit | Form, Glyphe, Wort, Kontur (bestehend) |
| Gemeinsamer Atem | deklarierte Kopplungskomponente | SEM-038 bei Fokus (bestehend); in Topologie die Linien; in View 00 die Membran (statisch bei θ₀) |
| Membranatem | Gruppe | Membran statisch |
| Resonanz | Partner des Fokus | SEM-038 (bestehend) |
| Fokusanziehung | Partner des Fokus | SEM-038 |
| Statusübergang | Änderung | DeltaMark SEM-023 (bestehend) |
| Schalenwechsel | Objektkonstanz | Fokus und Id bleiben gleich; Schale springt |
| Siegel | Entscheidung | Siegel (statisch ohnehin) |

[G] **LNP-21 Pause.** Zone A erhält einen Schalter „Bewegung anhalten / fortsetzen“ (Terme EN/DE). Er friert alle Dauerbewegungen (MOT01, 02, 20, 21, 22) in einem Frame ein. Ereignis- und Antwortbewegungen bleiben, weil sie kürzer als 5 s sind und durch Akte ausgelöst werden. Das erfüllt WCAG 2.2.2 für den Organismus, nach der Empfehlung eines einzigen Mechanismus für alle bewegten Elemente (Q-N09).

## 10.8 Vorgeschlagene Revision des Kanalgesetzes v2.0.3 05.14

[O] Das bestehende Gesetz kennt drei Kanäle (D Dekor, I Interaktion, S Zustand). Diese Architektur braucht zwei weitere. Vorschlag für ADR-0009:

| Kanal | Was bewegt sich | Wo | Tempo | Form | Nie |
|---|---|---|---|---|---|
| D Dekor | Netz, Emblem-Atem, Licht | L0/L1 | ≥ 9 s | zyklisch | in Panels, nahe Zeichen, in Datenfarben |
| **V Vital** (neu) | Halo und Membran gesicherter Zeichen | L3-Halo, L4-Membran | Band R | zyklisch, gemeinsam je Komponente | auf Inhalt, Text, Werten, Abwesenheit, Fixzeichen |
| **Φ Phase** (neu) | Phasenversatz der Partner | wie V | Band Φ, einmalig | Einrasten/Lösen | ohne Fokusakt |
| I Interaktion | Hover, Fokus, Resonanzrahmen, Schublade, Ring, Anziehung, Schale, Zoom | Chrome und Fokusbereich | 80–200 ms (Schale 600–900 ms) | einmalig, umkehrbar | auf Abwesenheit, Herkunft, Barriere |
| S Zustand | Sichteintritt, Tick-Commit, Statusübergang, Ladelinie, Quarantäne, Siegel | geänderte Blöcke | 0–200 ms | einmalig nach Commit | vor Guard-Match, auf Werten selbst |

Die bestehende Aussage „ein Betrachter unterscheidet die Kanäle nach Tempo, Ort und Form“ bleibt gültig und erweitert sich um V und Φ. Ob das stimmt, prüft PE-06.

<div class="pb"></div>

# 11 SYNTX-LVML und dynamische Grammatik

## 11.1 Das LVML-8-Tupel, instanziiert für CIRA

IN-1 definiert 𝒱_living = ⟨Carrier, Morphology, Syntax, Semantics, EpistemicAxis3, VitalityProfile, ResonanceRule, Provenance⟩.

| Komponente | CIRA-Instanz | Quelle |
|---|---|---|
| Carrier | 24 Primitive in `semiontics/primitives/` + Halo-Schicht + Membranen + Grund | R + LF-12 |
| Morphology | Formen aus dem Register (Rechteck scharf Ω_A, gefast Ω_O, Achteck Ω_R, Raute, Kapsel, Siegel, Slot) | R |
| Syntax | Operatoren 11.5, Grammatik 11.6 | neu |
| Semantics | Funktor Φ_org = Φ_vit ⊗ Φ_sem (9.1) | neu |
| EpistemicAxis3 | (G, Ev, Au) je Zeichen, LF-02 | R + neu |
| VitalityProfile | Klasse V0–V3/VX und Vitalkanäle je SEM | neu |
| ResonanceRule | Resolver je Sicht (bestehend) + Phasenregel 9.4 | R + neu |
| Provenance | OriginBadge (VX), `source_refs`, Herkunftsecho MOT16 | R |

## 11.2 Lexikon: zehn Primitive in CIRA

| LVML-Primitiv (IN-1) | CIRA-Träger | Klasse | Vitalkanäle |
|---|---|---|---|
| Marke | SpaceCell (Wert), ValueText, RuleDiamond, RationalMetric-Rahmen, Knoten | V1–V3 nach Status | Halo-Skalierung, Halo-Leuchtdichte |
| Slot | SpaceCell (Abwesenheit), UndefinedSlot, GapMark (offen) | V0 | — |
| Faden | RelationEdgePath (SEM-037), Topologielinien | Linie VX; Endpunkte nach Kopplung | — (Linie unbewegt) |
| Membran | **neu** (LF-08), in Skalenschalen als Rahmen | nach Mitgliedern | Membranschwelle |
| Strom | Übergänge MOT26/27 | — | — |
| Siegel | TerminationSeal (SEM-029); **neu:** Entscheidungssiegel | VX | — |
| Barriere | BarrierLine (SEM-019), RecoveryGateLine | VX | — |
| Grund | AmbientField (DEC), neu: Gewebe-Grund in View 00 | Dekor | Dekor-Atem |
| Resonanzfeld | FocusFrame, ResonanceMark (SEM-038) | — | Phase (Φ) |
| Belegungsplan | **neu:** Kanal- und Frequenzplan (LC-07) in Zone E | VX | — |

## 11.3 Das Kernzeichenpaar: Vitalität und Stille

[F] Das Vitalitätszeichen ist eine Bewegung, die mit einer Eigenschaft des Trägers kovariiert, nämlich seiner Bestimmtheit. Es ist also eher ein **Index** als ein Symbol: Es zeigt auf die gesicherte Gegenwart des Zustands, so wie Atem auf Leben zeigt (Peirce'sche Klassifikation, V). Die Stille ist der indexikalische Gegenpol. Weil beide redundant zur symbolischen Kodierung (Form, Wort) sind, bleibt die Aussage auch ohne sie vollständig.

**Exklusionen (wie im Register).**

- Vitalität ist nie Wertgröße: lauter atmen heißt nicht größer.
- Vitalität ist nie Valenz: erfüllt atmet wie verletzt.
- Vitalität ist nie Live-Verbindung: FIXTURE atmet wie ENGINE.
- Vitalität ist nie Wichtigkeit: Wichtigkeit trägt die Salienzordnung.

## 11.4 Register: alle 38 SEM mit Vitalitätsprofil

| SEM | Name | Klasse | Vitalkanäle | Resonanzregel |
|---|---|---|---|---|
| 001–003 | Raumanker A/O/R | V3 | Halo-Leuchtdichte | Anker nehmen nicht an Kopplung teil (Chrome-ähnlich); kein Atem in Zone B |
| 004 | Observed value | V3 | Halo-Skalierung, -Leuchtdichte | Komponente der Quelle (View 04) |
| 005 | Observed delayed | V2 | wie 004 | wie 004 |
| 006 | Not observed | V0 | — | nie |
| 007 | Not determined | V0 | — | nie |
| 008 | Not applicable | V0 | — | nie |
| 009 | No reconstruction at tick | V0 | — | nie |
| 010 | Satisfied | V3 | Halo | Regel ↔ gelesene Attribute (View 03, D08) |
| 011 | Violated | V3 | Halo | wie 010 (Valenzneutralität) |
| 012 | Not evaluable | V0 | — | nie |
| 013–017 | Origin (Fixture, synthetisch, Engine, importiert, illustrativ) | VX | — | nie |
| 018 | Epistemic class | nach Klasse (Hypothese V1, Ableitung V2, Quelle V3, offene Referenz V0) | Halo des Wirtszeichens, nicht der Kapsel | — |
| 019 | Information barrier | VX | — | nie; Barriere ist Projektion im Potentialfeld |
| 020 | Recovery loop | VX | — | nie |
| 021 | Rational metric | V3 | Rahmen-Halo, nie Bruch oder Balken | Komplement M01 ↔ M11, gleicher Referenzraum (View 09) |
| 022 | Undefined metric | V0 | — | nie |
| 023 | State change | — (Ereigniszeichen) | — | — |
| 024 | Open structural gap | V0 | — | Lücke ↔ Fall (View 07) nur als SEM-038, nicht als Atem |
| 025 | Closed structural gap | V2 | Halo | wie 024 |
| 026 | Merge conflict | V1 | Halo | — |
| 027 | Engine datum | VX | — | — |
| 028 | Quarantine | VX | — | friert alles |
| 029 | Termination seal | VX | — | — |
| 030 | Continuity band | V3 (Band), Lücken V0 | Halo des Bandes, nie die Lücken | — |
| 031 | Outside observation window | V0 | — | nie |
| 032 | Execution status | VX | — | — |
| 033 | Narration card | VX | — | — |
| 034 | Focus ring | — (Interaktion) | — | — |
| 035 | Deviation seam | VX | — | — |
| 036 | Presentation frame | VX | — | — |
| 037 | Coupling line | Linie VX; Endpunkte EFFECTIVE V2 · POSSIBLE V1 · UNKNOWN_OPEN V0 | — (Linie) | Endpunkte koppeln nur bei EFFECTIVE und POSSIBLE |
| 038 | Linked to selection | — (Interaktion) | — | Träger der Resonanz |

**Neue Registerkandidaten (F2, wie SEM-038):**

| Kandidat | Name | Bedeutung | Bindung | Exklusion |
|---|---|---|---|---|
| SEM-039 | Gemeinsamer Atem / Co-respiration | „gehört zu einer deklarierten Kopplungskomponente“ | Phasengleichheit in Ruhe | nie Ähnlichkeit, nie Wertgleichheit; nur Komponenten des Ruhegraphen |
| SEM-040 | Entscheidungssiegel | „ein Mensch hat zugestimmt / abgelehnt“ | `AuthorityRecord.decision` (Decision2) | nie ohne Record; nie bewegt; nie farbig (achromatisch) |
| DEC-09 | Morphogenetischer Grund | keine (Dekor) | Gray-Scott-Textur aus festem Seed, einmalig erzeugt | trägt nie Daten |

## 11.5 Operatoren

| Operator | Name | Art | Bedeutung | Bedingung |
|---|---|---|---|---|
| a ⊕ b | Nachbarschaft | statisch (IN-2) | keine Behauptung | Layout darf keine Relation nahelegen |
| a ⟶ b | Verkettung | statisch (IN-2) | Folge oder Abhängigkeit | deklariert |
| a ⊂ H | Einschluss | statisch (IN-2) | Mitglied der Gruppe | deklariert; Membran-Invariante |
| a ⇝ a′ | Übergang | dynamisch (IN-2) | gleiche Id, neuer Zustand | Delta in P |
| a ∥ b | Kopplung | statisch (IN-2) | gemeinsame Ursache deklariert | Relation in Spec |
| ⌀(τ, r) | Reservierung | statisch (IN-2) | Slot vom Typ τ mit Grund r | Abwesenheit in Spec |
| **a ≋ b** | gemeinsamer Atem | dynamisch, neu | a und b in einer Kopplungskomponente | a ∥ b (transitiv im Ruhegraphen), K ≥ V1 |
| **◌ a** | Stille | dynamisch (Nullform), neu | a ist Abwesenheit | K(a) = V0 |
| **f ⊙ P** | Fokusanziehung | dynamisch, neu | P sind deklarierte Partner von f | Fokusakt; topologische Schale |
| **⊣ a** | Siegel | statisch, irreversibel, neu | über a wurde entschieden | AuthorityRecord |
| **S ⟲ S′** | Schalenwechsel | dynamisch, neu | gleiche Struktur, neue Gestalt | Übergangsgraph 12.3 |
| **⇲_z** | Zoom | dynamisch, neu | Granularität z | DOI |
| **↯** | Erstarrung | global, neu | Daten nicht verifiziert | Quarantäne |

## 11.6 Grammatik

```ebnf
field        = shell , { body } , { seal } , [ freeze ] ;
body         = component | membrane | island ;
component    = mark , { "≋" , mark } ;                       (* ≥ 2 Marken nur, wenn alle paarweise im Ruhegraphen verbunden *)
membrane     = "⊂" , group-id , "{" , mark , { mark } , "}" , [ opening ] ;
opening      = "◠" , mark-id , { mark-id } ;                  (* Lücken für Mitglieder mit K ≤ V1 *)
island       = "◌" , slot ;
mark         = sem-id , ":" , id , [ "@" , phase ] ;
slot         = "⌀" , "(" , sem-id , "," , reason , ")" ;
seal         = "⊣" , id ;
freeze       = "↯" ;
interaction  = "⊙" , id , "{" , id , { id } , "}" | shell , "⟲" , shell | "⇲" , zoom ;
```

**Wohlgeformtheitsregeln (statisch prüfbar, LF-15).**

| W | Regel |
|---|---|
| W1 | Jede Marke in einer `component` hat K ≥ V1 |
| W2 | Kein `island` erscheint in einer `component`, einer `membrane`-Kopplung oder einer `interaction` als Partner |
| W3 | `membrane` nur, wenn die Invariante 9.6.3 für die Gruppe gilt; sonst Rahmen |
| W4 | `⊙` nur in topologischen Schalen |
| W5 | `seal` nur mit Record in P |
| W6 | `freeze` überschreibt alles; im eingefrorenen Feld steht keine Dynamik |
| W7 | Zwei `component`s haben verschiedene Phasen, Abstand ≥ Δψ_perc, oder die kleinere ist nach 9.4.4 degradiert |

## 11.7 Semantik der dynamischen Operatoren

```text
⟦a ≋ b⟧       = "a und b sind über deklarierte Relationen verbunden" (keine Aussage über Ursache, Stärke oder Werte)
⟦◌ a⟧         = "über a liegt kein Wissen vor" (Grund steht im Slot)
⟦f ⊙ P⟧       = "P sind die dokumentierten Relationen von f" (= Bedeutung von SEM-038)
⟦⊣ a⟧         = "ein Mensch hat über a entschieden" (Entscheidung steht im Record)
⟦S ⟲ S′⟧      = "dieselbe Struktur" (keine Aussage)
⟦↯⟧           = "diese Daten sind nicht verifiziert"
```

[G] Kein dynamischer Operator sagt etwas über Kausalität, Stärke, Wahrscheinlichkeit oder Wert. Das ist die formale Antwort auf das Kausalitätsrisiko (Q-N08, H08).

## 11.8 Pragmatik

| Zeichen | Was der Mensch tun kann |
|---|---|
| lebende Marke | fokussieren, Herkunft öffnen (Zone E), Sicht wechseln mit Fokusübergabe |
| Stille-Insel | fokussieren; Grund lesen; Herkunft öffnen; nicht „anstoßen“ (sie reagiert nicht mit Atem) |
| Membran | Gruppe fokussieren (alle Mitglieder als Partner) |
| Siegel | Record öffnen; nicht ändern (irreversibel) |
| Barriere | nichts; kein Durchgriff, kein Hover-Effekt (bestehend) |
| Grund | nichts |

## 11.9 Bewegungs-, Raum- und Tiefensemantik

| Dimension | Form | Bedeutung |
|---|---|---|
| Bewegung | zyklisch langsam | Präsenz gesicherten Zustands |
| | gleichphasig | deklarierte Kopplung |
| | einmalig, kurz | Änderung |
| | einmalig, mittel, nach Akt | Antwort |
| | Stillstand mit offener Form | Abwesenheit |
| Raum | Zentrum (Emblem) | Identität des Arbeitsplatzes, keine Daten (DEC) |
| | innerer Ring | Systemfelder F01–F07 (Ordnung) |
| | Lappen | Zustandsräume A, O, R |
| | Peripherie | Entscheidungen, Siegel, Abbruch |
| | Wand | Informationsbarriere |
| Tiefe | L0–L10 | Rolle (Grund, Inhalt, Relation, Fokus, Kontext, Quarantäne), nie Datum |

## 11.10 Bedeutungsemergenz

[F] Auf vier Ebenen entstehen Lesarten, die kein Einzelzeichen trägt (Kompositionsebenen aus IN-1, Ü):

| Ebene | Emergente Lesart | Bedingung |
|---|---|---|
| Zeichen | „gesichert / offen“ | Klasse |
| Relation | „gehört zusammen“ | ≋, ⊂ |
| Komposition | „dieser Körper ist überwiegend gesichert, hat aber eine Öffnung“ | Membran mit Lücke |
| Feld | „das Experiment lebt hier, ist still dort“ | Ensemble im Betrachter (NR-03) |

Das Risiko liegt auf der Feldebene: Eine Lesart wie „überwiegend gesichert“ kann vom Einzelbefund abweichen. Deshalb ist die Feldebene nie die Ebene der Entscheidung. Entschieden wird in den analytischen Sichten mit exakten Werten.

## 11.11 Visuelle Identität des CIRA-Organismus

| Element | Festlegung | Herkunft |
|---|---|---|
| Herz | das Kelch-Emblem (Geweih-Kreis) am deterministischen Bühnenanker; ohne Wortmarke | R, OB-Entscheidung ADR-0007 |
| Atem | ein Takt, 14 s, vom Herz ausgehend (Licht-Atem MOT02 ist sein sichtbarer Ursprung) | R + LF-03 |
| Raumgestalt | Ω_A scharfkantig, Ω_O gefast, Ω_R achteckig; Farben `space.actual`, `.observed`, `.reconstructed` unverändert | R |
| Haut | Membranen in `ink.secondary`. Haben alle Mitglieder denselben Raum, erhält die Haut zusätzlich dessen Tint als Füllung (`*.tint`, ohne neue Farbbedeutung) | neu, aus R |
| Stille | Schraffur `open.hatch`, offene Kontur, Leere, Saum | R + LF-13 |
| Fixpunkte | Barriere als rote Doppelwand, Siegel achromatisch und scharfkantig | R + neu |
| Licht | eine Quelle, radial vom Herz, Schatten nach außen | R |
| Ton | dunkel (`surface.void` → `surface.field`), ruhig, kein Glanz auf Zeichen | R |

**Leitsatz der Identität:** *Ein Herz, ein Atem, ehrliche Stille.*

<div class="pb"></div>

# 12 Geometrische Manifestationsarchitektur

## 12.1 Acht Schalen

| Schale | Gestalt | Wofür | CIRA-Material | Position trägt | Potentiale | Mengen ablesen | Status |
|---|---|---|---|---|---|---|---|
| ALIGN ausgerichtet | Reihen, Spalten, gemeinsame Skalen | Vergleich, Ablesen | Zustandsraster (03), Metriken (09), Vergleich (10) | Skala | nein | **ja** | [E] (Cleveland & McGill, Ü) |
| CASCADE Kaskade/Strom | Kette mit Stufen | Folge, Abhängigkeit, Rundenkaskade | Feldkette F01 → F07, Pipeline-Stufen, Rekonstruktionsrunden | Ordnung | nein | nein | [F]; passt zur Vorliebe für Ketten und Kaskaden |
| ORBIT orbital | Ringe | Zyklen, Zugehörigkeit, Zentrum–Peripherie | Recovery-Schleife (SEM-020), Feldring | Ordnung im Umlauf | in Topologie ja | nein | [H] H09 (Ü) |
| CELL zellulär | Gewebe aus Zellen | Ganzheit, Ensemble, Gist | Attributslots aller Knoten | nein | ja | nein | [H] OH-05 |
| SPHERE sphärisch | stereographische Kugel | Gleichrangigkeit ohne Zentrum | Szenariovergleich gleichrangiger Experimente | nein | ja | nein | [H], keine Evidenz (KP6) |
| HYPER hyperbolisch | Poincaré-Scheibe | Fokus + Kontext tiefer Strukturen | Topologie, Herkunftsketten | nein | ja | nein | [E] (Lamping et al., A) |
| CALYX Kelch | Lappen um ein Herz | Gesamtgestalt des Experiments | View 00 | Rolle (Raum, Feld) | Peripherie ja | nein | [F], neu |
| SPIRAL Spirale | Archimedische Spirale | Zeit und Runden zugleich | Ticks und Runden (Mensch-in-der-Schleife) | Zeit | nein | nein | [F], neu; [H] OH-13 |

## 12.2 Gesamtkonzepte

**ALIGN.** Bleibt die Lese-Schale. Alle elf bestehenden Sichten sind heute ALIGN oder CASCADE. Leben gibt es hier nur auf Halos und als gemeinsamen Atem. Positionen stehen still, weil sie Skalen tragen.

**CASCADE.** Die Kette ist die Primärform des Organismus für Folgen. Die Feldkette F01 → F07 (View 01) mit der Barriere ist schon eine Kaskade. In View 00 wird sie zum **Strom**, der vom Herz nach außen läuft. Jede Rekonstruktionsrunde ist eine Stufe (LC-05, Ü). Die Barriere schneidet den Strom an der Stelle F05.

**ORBIT.** Ringe zeigen Zyklen. Die Recovery-Schleife (SEM-020) ist ein echter Zyklus. Die Feldkette bildet in View 00 einen inneren Ring, die Pipeline-Stufen einen äußeren. Ordnung bleibt erhalten (Biegungshomotopie 9.7.2), Abstände tragen nichts.

**CELL.** Das Gewebe ist die Gist-Schale. Jedes Attribut jedes Knotens ist eine Zelle, bei 10 Knoten mit je mehreren Attributen also einige Dutzend Zellen. Die Zelle trägt Raumfarbe als Tint und Bestimmtheit als Atem oder Stille. Aus der Ferne sieht der Mensch eine Bestimmtheitslandschaft. Nahe am Fokus brechen die Zellen in Slots mit Werten auf (Zoom Z1).

**SPHERE.** Für gleichrangige Gegenstände ohne Zentrum, etwa zwei verglichene Experimente als Hemisphären. Evidenz fehlt; die Schale ist experimentell und nur in View 00 und im Prüfstand verfügbar.

**HYPER.** Für die Topologie in View 00: Der fokussierte Knoten liegt im Zentrum, seine Nachbarn nahe, ferne Knoten am Rand. Fokuswechsel per Möbius-Transformation, glatt und ohne Sprung.

**CALYX.** Die eigene Gestalt der View 00 (Kap. 15). Das Herz in der Mitte, drei Lappen für die Räume Ω_A, Ω_O, Ω_R, die Barriere als Wand zwischen Ω_A und Ω_R, der Strom der Felder als Ring, Siegel am Rand. Der Kelch hängt die Bildsprache am Emblem auf, nicht an einem Graphen.

**SPIRAL.** Ticks liegen auf einer Spirale um das Herz, und jeder Umlauf ist eine Runde der Mensch-in-der-Schleife-Rekonstruktion. So stehen Zeit und Runden in einer Gestalt. Ein Abbruch (Grenzsignatur, IN-2 NP-13) beendet die Spirale mit einem Siegel.

## 12.3 Übergangsgraph

<figure class="diagram">
<svg viewBox="0 0 760 270" xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, DejaVu Sans" font-size="11">
<rect width="760" height="270" fill="#FAFBFC"/>
<g stroke="#33475A" stroke-width="1.2" fill="none">
<line x1="380" y1="135" x2="160" y2="60"/><line x1="380" y1="135" x2="600" y2="60"/><line x1="380" y1="135" x2="160" y2="210"/><line x1="380" y1="135" x2="600" y2="210"/>
<line x1="380" y1="135" x2="380" y2="40"/><line x1="380" y1="135" x2="380" y2="235"/>
<line x1="160" y1="60" x2="600" y2="60" stroke-dasharray="4 3"/>
<line x1="160" y1="210" x2="600" y2="210" stroke-dasharray="4 3"/>
<line x1="600" y1="60" x2="700" y2="135"/><line x1="600" y1="210" x2="700" y2="135"/>
<line x1="160" y1="60" x2="60" y2="135"/><line x1="160" y1="210" x2="60" y2="135"/>
</g>
<g fill="#FFF" stroke="#33475A">
<rect x="320" y="115" width="120" height="40" rx="2" stroke-width="2"/>
<rect x="110" y="42" width="100" height="36" rx="18"/><rect x="550" y="42" width="100" height="36" rx="18"/>
<rect x="110" y="192" width="100" height="36" rx="18"/><rect x="550" y="192" width="100" height="36" rx="18"/>
<rect x="330" y="22" width="100" height="36" rx="18"/><rect x="330" y="217" width="100" height="36" rx="18"/>
<rect x="650" y="117" width="100" height="36" rx="18"/><rect x="10" y="117" width="100" height="36" rx="18"/>
</g>
<g fill="#1C2833" text-anchor="middle" font-weight="600">
<text x="380" y="139">ALIGN</text><text x="380" y="151" font-size="8.5" font-weight="400">Lese-Schale (Mengen)</text>
<text x="160" y="64">CASCADE</text><text x="600" y="64">ORBIT</text><text x="160" y="214">CELL</text><text x="600" y="214">HYPER</text>
<text x="380" y="44">CALYX</text><text x="380" y="239">SPIRAL</text><text x="700" y="139">SPHERE</text><text x="60" y="139">(Rückkehr)</text>
</g>
<g fill="#33475A" font-size="8.5">
<text x="270" y="88">Strom ↔ Reihe</text><text x="460" y="88">Biegung c</text><text x="245" y="185">Lagen → Voronoi</text><text x="470" y="185">Krümmung κ &lt; 0</text>
<text x="650" y="96">κ</text><text x="650" y="182">κ</text><text x="384" y="84">Kelch ↔ Reihe</text><text x="384" y="196">Zeitachse ↔ Spirale</text>
<text x="380" y="72" text-anchor="middle">Biegung (Ring der Kette)</text>
</g>
</svg>
<figcaption>Abbildung D6 — Übergangsgraph der acht Schalen. Jede Schale hat einen direkten Übergang zur Lese-Schale ALIGN. SPHERE und HYPER sind über die Krümmungsfamilie κ verbunden. Gestrichelte Kanten sind zulässig, aber nur über eine Zwischenstufe geführt.</figcaption></figure>

[G] **LNP-10 bleibt Leitregel.**

- Jede Schale hat einen direkten Weg nach ALIGN.
- Will der Mensch Mengen vergleichen, führt der Weg immer nach ALIGN.
- Direkte Übergänge zwischen zwei gekrümmten Schalen gibt es nur auf derselben Homotopiefamilie: Biegung c, Krümmung κ, Möbius.

## 12.4 Reorganisation unter Interaktion

| Akt | ALIGN | CASCADE | ORBIT | CELL | HYPER | CALYX |
|---|---|---|---|---|---|---|
| Fokus | Rahmen + Resonanz, keine Lageänderung | Stufe des Fokus hebt sich (Tiefe L5), Kette bleibt | Fokus rückt nicht, Partner ≤ 8 px | Zellen der Partner ≤ 8 px heran, Membran der Gruppe atmet synchron | Möbius: Fokus ins Zentrum | Partner in der Peripherie heran; Lappen bleiben |
| Lösen | zurück | zurück | zurück | zurück | Fokus bleibt Zentrum bis zum nächsten Fokus | zurück |
| Zoom Z0 → Z1 | Detailzeilen | Stufen öffnen | — | Zelle → Slot mit Wert | Knoten → Triplett A/O/R | Lappen → Gewebe |
| Schale | Homotopie | Homotopie | Homotopie | Homotopie | Homotopie | Homotopie |

## 12.5 Gemeinsame Transformationsarchitektur

[F] Alle Schalen teilen sich einen gemeinsamen Kern:

1. dieselbe Spec (LF-01);
2. dieselbe Identität je Träger;
3. dieselbe Klasse je Träger;
4. eine Einbettung e_S;
5. eine Homotopiefamilie je Kante des Übergangsgraphen;
6. dieselben Invarianten ∀λ (9.7.1).

Eine neue Schale ist zulässig, wenn sie drei Dinge mitbringt: eine Einbettung, eine Homotopie zu ALIGN und eine Aussage, welche Kanäle Position in ihr trägt. Daraus folgt automatisch, ob Potentiale wirken dürfen (Positionsgesetz).

<div class="pb"></div>

# 13 Neurovisuelle Kompositionsarchitektur

## 13.1 Schichten, erweitert

| Schicht | Name | z (bestehend) | Neu enthalten | Bewegung |
|---|---|---|---|---|
| L0 | Ambient | 0 | Gewebe-Grund DEC-09 (nur View 00) | Dekor (D) |
| L1 | Brand | 0 | — | Dekor-Atem |
| L2 | Chrome | 20 | Pause-Schalter, Schalen- und Zoomsteuerung | nie (Feedback ja) |
| L3 | Primärinformation | 20 | Halo-Schicht je Zeichen (unter dem Inhalt, im selben Stapel) | V auf Halo |
| L4 | Relational | 25 | Membranen (unter Linien, über Panels) | V, Φ |
| L5 | Fokus | 30 | — | I |
| L6 | Kontext | 35 | Belegungsplan (LC-07) in Zone E oder als Legende | nie |
| L7–L8 | Inspektion, Herkunft | — | — | nie |
| L9a/b | Overlays, Quarantäne | 40/50, 60 | — | 0 ms |
| L10 | Präsentation | 35 | — | — |

[G] Die Halo-Schicht liegt im selben Stapelkontext wie ihr Zeichen und darunter. Eine Halo deckt nie fremde Inhalte. Halos benachbarter Zeichen dürfen sich überlappen, aber nie den Stillsaum.

## 13.2 Salienzhaushalt

[F] Bewegung ist ein starker Aufmerksamkeitskanal (Q-N05). Deshalb bekommt jede Sicht ein Salienzbudget. Ersatzgrößen für den Linter (L16) sind:

```text
S_vit(Sicht) = Σ_i a_i · A_i · v(K_i)   (Fläche × Amplitude × Klasse)
Bedingung:   S_vit(Sicht) ≤ σ · Fläche(Zone C)        σ perzeptiv (Startwert 0,01)
Lokal:       A_i ≤ A_max · min(1, a_ref / a_i)          große Träger atmen relativ schwächer
```

Die Rangfolge NV-09 wird um zwei Stufen ergänzt:

```text
Quarantäne > Barriere > Fokus > Verletzung/Abweichung > Werte > Resonanz (Φ) > Offenheit (statisch) > Vitalität (V) > Chrome > Dekor
```

[O] Dass die Vitalität **unter** der statischen Offenheit liegt, ist Absicht. Die Stille-Form soll auffälliger sein als das Atmen der gesicherten Zeichen. Ob das bei der gewählten Amplitude gelingt, ist OH-06.

## 13.3 Figur und Grund

| Ebene | Figur | Grund |
|---|---|---|
| Feld | lebende Körper und Stille-Inseln | atmender Grund, Emblem |
| Komposition | Membranen | Panels |
| Zeichen | Inhalt (ruhig) | Halo (lebt) |

[F] Auf der Zeichenebene kehrt sich die übliche Lebendigkeit um: Der Inhalt, also die Figur, ist ruhig, der Halo, also der Grund des Zeichens, lebt. Text bleibt dadurch scharf, und das Leben liegt dort, wo es nichts verfälscht.

## 13.4 Lesewege

| Weg | Reihenfolge | Getragen von |
|---|---|---|
| Überblick | Herz → Lappen → Stille-Inseln → Siegel | Licht, Ensemble, Salienzordnung |
| Analyse | Fokus → Partner → Portal in analytische Sicht → Werte | Fokus, Resonanz, Objektkonstanz |
| Entscheidung | offene Hypothese → Herkunft (Zone E) → Dialog → Siegel | Pragmatik, LF-14 |

## 13.5 Dichte

[G] In jeder Zoomstufe gilt ein Fokusbudget k ≈ 4 gleichzeitig hervorgehobener Gegenstände (IN-2 NP-09, Ü). Dazu kommt das Bewegungsbudget k_mov ≈ 4 gleichzeitig bewegter Bedeutungsträger während einer Homotopiestufe (Pylyshyn & Storm 1988, A). Bei mehr Trägern laufen sie in Wellen zu je k_mov.

## 13.6 Kontrast entlang der Dynamik

[G] Für jedes animierte Paar (Halo-Leuchtdichte vor Grund, Membran vor Panel, Fokus vor Abschwächung) beweist der Generator das Pfadminimum des Kontrasts. Das ist der bestehende Mechanismus `transitions`, erweitert um Vitalpfade: Text ≥ 4,5 : 1, Grafik ≥ 3,0 : 1 und Projektorkante ≥ 3,0 : 1 (`decor_rules.projector_edge_min`, R).

<div class="pb"></div>


# 14 Repository-Integrationsarchitektur

Alle Vorschläge dieses Kapitels sind Architektur. Sie werden erst nach Kalibrierung, Freeze und ausdrücklicher Freigabe in einem neuen Branch umgesetzt, und zwar Einheit für Einheit nach dem CIRA Execution Contract (Test zuerst, `make sync` → `make impact` → `make verify`, Aufzeichnung, Commit).

## 14.1 Wiederverwendbare Komponenten

| Bestehend [R] | Ort | Rolle im Organismus |
|---|---|---|
| Resonanz-Resolver je Sicht | `views/*/model.ts` | Relationsquelle für LF-01 (deklarierter Kopplungsgraph) |
| `FocusScope`, `useFocusItem`, `FocusMarks`, `useFocusHandle` | `semiontics/focus/FocusScope.tsx` | Fokus-Perturbation LF-14; `data-focus-id` als Trägeradresse |
| `ResonanceMark` (SEM-038), `FocusFrame` | `semiontics/primitives/` | statische Äquivalenz der Resonanz |
| `MotionBoundary`, `motionPhase`, `useReducedMotion` | `semiontics/motion/MotionBoundary.tsx` | Ereignisdynamik LF-06; Reduced-Motion-Quelle für LF-03 |
| `AmbientField` mit Governor (p95 > 33,3 ms über 120 Frames → `static`; Suspend bei Quarantäne, Modal, verborgenem Tab) | `shell/AmbientField.tsx` | Grundlage für LF-16 und die Trägerschicht ΩL-1 |
| `stageAnchor`, `compositionFit`, `presentationScale` | `shell/stageAnchor.ts` | Herz und Lichtquelle (LF-11), Kelch-Mitte in View 00 |
| Belegungsmaske (`occupied()`) | `shell/AmbientField.tsx` | Muster für die Stillmaske LF-13 |
| Generator mit Kontrastbeweis für animierte Paare (`transitions:`) | `tools/gen_semiontics.py` | Kontrastbeweis für Vitalpfade (LF-11) |
| Deterministisches Layout (TX33) | `views/02-topology/layout.ts` | Startlagen für das Potentialfeld LF-07 |
| Guard und Render-Transaktion (`Verified<T>`) | `access/` | Commit-Zeitpunkt für alle Pläne |
| Bild- und Bewegungsaudits, Perf-Inspektion, Perzeptions-Kit V2T24 | `frontend/test/browser`, `test/inspection`, `docs/gui/perception` | Prüfstand-Kern (LF-15, Kap. 17) |
| Demo (8 Schritte × 10 s), Präsentationsmodus | `demo/` | Erzählkopplung; Organismus läuft im Demo weiter |

## 14.2 Notwendige Erweiterungen bestehender Teile

| Teil | Erweiterung | Klasse |
|---|---|---|
| `cira.semiontics.yaml` | Abschnitte `band`, `vital`, `phase`, `potential`, `silence`, `perception_profile`; je SEM `vitality`, `vital_channels`; SEM-039, SEM-040, DEC-09 | F2 |
| `cira.terms.yaml` | Terme: Pause/Fortsetzen, Schalennamen, Zoomstufen, View-00-Titel, Siegel, gemeinsamer Atem (EN + DE) | F2 |
| `tools/gen_semiontics.py` | erzeugt `DETERMINACY`, Band-/Vitaltokens, Beweis für Halo-Leuchtdichtepfade | F2 |
| Primitive (24) | Halo-Schicht und CSS-Variablen `--vit-a`, `--vit-phase`; keine Änderung am Inhalt | F2 |
| `AmbientField` Governor | Stufen VL3 … VL0 mit Hysterese; Uhrzustand an LF-03 | F2 |
| Motion-Phasenmaschine | Übergangsart `data-transition`; Ereignisvorrang LNP-28 | F2 |
| `scripts/lint-arch.mjs`, Registertest, Browser-Audits | Regeln L11–L20 | F2 |
| Architektur v2.0.3 05.14 (Kanalgesetz) | Kanäle V und Φ (ADR-0009) | Gesetzesrevision, Vier-System-Entscheidung |
| `ViewId`, `ExperimentSession`, `session/params.ts`, `VIEW_IDS` | View 00 | **F3** → CR-ORG-01 |
| `ExperimentSession` | Parameter `shell` (optional) | **F3** → CR-ORG-02 |

## 14.3 Neue Komponenten

| Komponente | Verantwortung | Feld | Ort |
|---|---|---|---|
| `organism/spec.ts` | Typ OrganismSpec, Prüfhelfer | LF-01 | `semiontics/organism/` |
| `organism/clock.ts` | Uhrautomat, Bänder, Testmodus | LF-03 | `semiontics/organism/` (Logik) + Provider in `shell/` |
| `organism/breath.ts` | Amplituden, Homöostase-Plan | LF-04 | `semiontics/organism/` |
| `organism/phase.ts` | Komponenten, Spreizung, Resonanz-Keyframes | LF-05 | `semiontics/organism/` |
| `organism/potential.ts` | deterministisches Gleichgewicht, Barriere-Projektion, Fokusversatz | LF-07 | `semiontics/organism/` |
| `organism/membrane.ts` | implizite Funktion, Invariante, Radialkontur, Lücken | LF-08 | `semiontics/organism/` |
| `organism/shell.ts` | Einbettungen, Homotopien (Biegung, κ, Möbius, Voronoi) | LF-09 | `semiontics/organism/` |
| `organism/zoom.ts` | DOI, Zoomplan | LF-10 | `semiontics/organism/` |
| `organism/silence.ts` | Stillmaske, Saum (v1.1.0: auch Projektionszone) | LF-13 | `semiontics/organism/` |
| `organism/identity.ts` | Identitätssignatur, Invarianzprüfung (v1.1.0) | LF-19 | `semiontics/organism/` |
| `organism/rounds.ts` | Runden, Siegelspur, Grenzsignatur, R1–R4-Assertions (v1.1.0) | LF-20 | `semiontics/organism/` |
| `primitives/Membrane.tsx` | SVG-Membran mit Atem | LF-08 | `semiontics/primitives/` |
| `primitives/DecisionSeal.tsx` | SEM-040 | LF-14 | `semiontics/primitives/` |
| `shell/OrganismControls.tsx` | Pause, Schale, Zoom (Zone A) | LF-14 | `shell/` |
| `shell/OrganismProvider.tsx` | Uhr, Stufe, Umgebungssignale an `semiontics`-Kontext | LF-03, LF-16 | `shell/` |
| `views/00-living/*` | View 00 | LF-18 | `views/` (nach CR-ORG-01) |
| `frontend/test/organism/*` | L11–L20, Assertions, Determinismus | LF-15 | `frontend/test/` |

## 14.4 Vorgeschlagene Modulstruktur

```text
frontend/
  semiontics/
    cira.semiontics.yaml        (+ band, vital, phase, potential, silence, perception_profile; SEM-039/040; DEC-09)
    cira.terms.yaml             (+ Terme EN/DE)
  src/
    semiontics/
      organism/                 NEU — reine Funktionen, Layout-Arithmetik erlaubt (INV-STR-07), importiert nur language
        spec.ts  clock.ts  breath.ts  phase.ts  potential.ts  membrane.ts  shell.ts  zoom.ts  silence.ts
        identity.ts  rounds.ts  index.ts                                          (v1.1.0)
      primitives/               (+ Halo-Schicht; + Membrane.tsx, DecisionSeal.tsx)
      motion/                   (+ data-transition, Ereignisvorrang)
      focus/                    (unverändert in der API; Perturbation liest Fokus)
    shell/                      (+ OrganismProvider.tsx, OrganismControls.tsx; Governor-Stufen)
    views/
      00-living/                NEU nach CR-ORG-01 — View.tsx, model.ts (Selektor), Parts
      01 … 11/model.ts          (+ organism(vm): OrganismSpec — reine Auswahl)
  test/
    organism/                   NEU — lint-, Register-, Laufzeit- und Determinismustests
tools/gen_semiontics.py         (+ Generierung DETERMINACY, Vitaltokens, Vitalpfad-Kontrastbeweis)
```

[F] **Importmatrix bleibt unverändert.**

- `semiontics/organism/` liegt im Teilfeld F07.4 und importiert nur `language`.
- Views importieren `semiontics` schon heute.
- `shell/` darf alles außer Views.

Damit entsteht keine neue Kante in G03.3, TX25 bleibt grün und es braucht keinen Ignore-Eintrag (E-16).

## 14.5 Schnittstellen zu bestehenden GUI-Feldern

| N-Feld | Schnittstelle zum Organismus | Richtung |
|---|---|---|
| N01 Tokens | neue Tokengruppen, generiert | N01 → LF |
| N02 Geometrie | `stageAnchor` → Herz, Kelchmitte, Licht | N02 → LF-09/11/18 |
| N03 Tiefe | Halo unter Inhalt; Membran L4 | N03 ↔ LF-12/08 |
| N04 Umgebung | Governor → LF-16; Umgebung bleibt informationsarm (VK-08) | N04 → LF-16 |
| N05 Zeichen | Halo-Schicht, Vitalprofile | LF-12 → N05 |
| N06 Fokus | Resolver → LF-01; Fokus → LF-14 | N06 → LF |
| N07 Motion | MOT20–29 neben MOT01–19 | LF-06 ↔ N07 |
| N08 Zeit | Tick als Ereignis; nie als Takt | N08 → LF-06 |
| N09 Mathematik | unverändert; RationalMetric/RationalBar bewegen sich nie | — |
| N10 Komposition | ViewFrame bekommt `data-shell`, `data-zoom` | LF-09/10 → N10 |
| N11 Präsentation | Organismus im Präsentationsmodus mit `presentationScale` | N11 → LF |
| N12 Prüfung | Erweiterung um L11–L20 und Prüfstand | LF-15 → N12 |

## 14.6 Datenflussarchitektur

<figure class="diagram">
<svg viewBox="0 0 760 300" xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, DejaVu Sans" font-size="10.5">
<defs><marker id="a3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L8 4L0 8z" fill="#33475A"/></marker></defs>
<rect width="760" height="300" fill="#FAFBFC"/>
<g fill="#FFF" stroke="#33475A">
<rect x="10" y="40" width="110" height="56"/><rect x="150" y="40" width="120" height="56"/><rect x="300" y="40" width="130" height="56"/>
<rect x="460" y="20" width="140" height="96" stroke="#7C5CD6" stroke-width="1.6"/><rect x="630" y="40" width="120" height="56"/>
<rect x="300" y="170" width="130" height="50"/><rect x="460" y="170" width="140" height="50"/><rect x="630" y="170" width="120" height="50"/>
<rect x="10" y="170" width="110" height="50"/><rect x="150" y="170" width="120" height="50"/>
</g>
<g fill="#1C2833">
<text x="18" y="60" font-weight="600">Backend (F01–F07)</text><text x="18" y="76" font-size="9">24 Operationen,</text><text x="18" y="88" font-size="9">unverändert</text>
<text x="158" y="60" font-weight="600">access/ Guard</text><text x="158" y="76" font-size="9">Verified&lt;T&gt; READY</text><text x="158" y="88" font-size="9">Header-Match</text>
<text x="308" y="60" font-weight="600">views/n/model.ts</text><text x="308" y="76" font-size="9">organism(vm): Spec</text><text x="308" y="88" font-size="9">nur Auswahl (TX26)</text>
<text x="468" y="38" font-weight="600" fill="#7C5CD6">semiontics/organism</text><text x="468" y="54" font-size="9">Klassen · Phasen · Lagen</text><text x="468" y="66" font-size="9">Membranen · Homotopie</text><text x="468" y="78" font-size="9">Zoom · Stille</text><text x="468" y="94" font-size="9">Pläne einmal je Commit</text><text x="468" y="106" font-size="9">reine Funktionen</text>
<text x="638" y="60" font-weight="600">Kompositor</text><text x="638" y="76" font-size="9">CSS/WAAPI: transform,</text><text x="638" y="88" font-size="9">opacity (Halo/Grund)</text>
<text x="308" y="190" font-weight="600">Q Sitzung</text><text x="308" y="206" font-size="9">focus (bestehend)</text>
<text x="468" y="190" font-weight="600">OrganismProvider</text><text x="468" y="206" font-size="9">Uhr · Stufe · Env</text>
<text x="638" y="190" font-weight="600">OrganismControls</text><text x="638" y="206" font-size="9">Pause · Schale · Zoom</text>
<text x="18" y="190" font-weight="600">Register (yaml)</text><text x="18" y="206" font-size="9">→ Generator</text>
<text x="158" y="190" font-weight="600">generierte Tokens</text><text x="158" y="206" font-size="9">DETERMINACY, band.*</text>
</g>
<g stroke="#33475A" fill="none" marker-end="url(#a3)">
<line x1="120" y1="68" x2="150" y2="68"/><line x1="270" y1="68" x2="300" y2="68"/><line x1="430" y1="68" x2="460" y2="68"/><line x1="600" y1="68" x2="630" y2="68"/>
<line x1="365" y1="170" x2="365" y2="96"/><line x1="530" y1="170" x2="530" y2="116"/><line x1="690" y1="170" x2="600" y2="110"/>
<line x1="120" y1="195" x2="150" y2="195"/><path d="M270 195 Q440 140 470 116"/>
</g>
<text x="20" y="260" font-size="10" fill="#1C2833">Kein Pfeil führt zurück nach links. Der Organismus schreibt nur <tspan font-weight="600">Q.focus</tspan> (bestehend) und U_org (Schale, Zoom, Pause).</text>
<text x="20" y="278" font-size="10" fill="#1C2833">Pro Frame läuft kein Skript: Pläne entstehen beim Commit oder Akt, der Kompositor spielt sie ab (Versklavung, Kap. 9.3).</text>
</svg>
<figcaption>Abbildung D2 — Datenfluss. Die einzige neue Rechenstelle ist <code>semiontics/organism</code>; sie liegt dort, wo Layout-Arithmetik erlaubt ist.</figcaption></figure>

## 14.7 Zustandsmanagement

| Komponente | Bestehend/Neu | Inhalt | Eigentümer | Gesetz |
|---|---|---|---|---|
| Q | bestehend | URL-Sitzung inkl. `focus` | `session/` | einzige Sitzungsquelle (INV-STR-01) |
| P | bestehend | verifizierte Projektionen | `access/` | ∂P/∂O = 0 |
| S | bestehend + erweitert | Register, Vitalprofile | Generator | E-10 |
| U | bestehend | Hover, Schublade, Dialog | React-lokal | nie Daten |
| U_org | **neu** | Schale, Zoom, Pause | `shell/OrganismControls` | flüchtig; Schale in Q erst nach CR-ORG-02 |
| F | bestehend | Fokus, Resonanz | FocusScope | rein aus (Q, P) |
| M | bestehend | Motion-Phase | MotionBoundary | nie Daten |
| B | bestehend | Umgebung | AmbientField | ein Bit, unverändert |
| O | **neu** | Organismusplan | `semiontics/organism` | O = Plan(P, Q, U_org, Env, Clock); kein eigener Dauerzustand |
| Clock | **neu** | Uhrzustand, τ | OrganismProvider | einfrierbar, ∂Tick/∂τ = 0 |

## 14.8 Rendering-Architektur

| Ebene | Technik | Begründung |
|---|---|---|
| Inhalt der Zeichen | DOM/CSS wie heute | unverändert, Text scharf |
| Halo | CSS-Pseudoelement oder SVG-Duplikat des Rahmens; Animation `transform`/`opacity` | kompositorfähig |
| Membran | SVG-Pfad; Atem über vorberechnete Radialpfade (gleiche Struktur, CSS `d`-Animation) oder `transform: scale` um den Schwerpunkt | keine Neuberechnung pro Frame |
| Phasen | negative `animation-delay` auf gemeinsamer Zeitleiste | Versklavung |
| Resonanz, Fokusversatz, Homotopie | Web Animations API mit vorberechneten Keyframes | einmal je Akt geplant |
| Grund (View 00) | statisches Bild (Gray-Scott, Build-Zeit) + Transform-Atem | keine Simulation zur Laufzeit |
| Große Strukturen (> N_svg Träger) | Canvas 2D mit identischem Plan; deterministisch bei FROZEN_TEST | nur falls Prüfstand es verlangt; Option, nicht Grundlage |

[G] Kein Rendering-Pfad liest Werte. Für die Grafik sind Werte unsichtbar; sie stehen nur in den bestehenden Primitiven.

## 14.9 Bewegungsarchitektur

| Klasse | Implementierungsort | Abhängigkeit |
|---|---|---|
| MOT01/02/19 (Dekor) | `shell/AmbientField` (bestehend) | Uhr LF-03 statt eigener Zustände; Harmonisierung CAL-16 |
| MOT03–18 (bestehend) | unverändert | — |
| MOT20–22 (Atem) | CSS-Keyframes `vital-breath`, `membrane-breath` in `app.css`, Werte aus Tokens | LF-03/04/05 |
| MOT23/24 (Resonanz) | WAAPI aus `phase.ts` | LF-05 |
| MOT25 (Anziehung) | WAAPI aus `potential.ts` | LF-07 |
| MOT26 (Statusübergang) | MotionBoundary + CSS | LF-06 |
| MOT27 (Schale) | WAAPI aus `shell.ts`, Wellen zu k_mov | LF-09 |
| MOT28 (Zoom) | CSS | LF-10 |
| MOT29 (Siegel) | keine Animation (0 ms) + Ausatmen des Trägers | LF-14 |

## 14.10 Ressourcen- und Leistungsarchitektur

| Budget | Wert | Herkunft | Prüfung |
|---|---|---|---|
| Frame-Intervall | Median ≈ 16,7 ms, p95 < 33,3 ms auf Referenzhardware | v2.0.3 05.13 (R) | `inspect:perf` erweitert, Referenzhardware (DEP-V3-05) |
| Software-Renderer | automatischer Abstieg auf VL1 nach 120 Frames; keine Information verloren | U30-Befund (R) | Test mit CPU-Drosselung |
| Long Tasks | 0 > 50 ms durch den Organismus | 05.13 (R) | PerformanceObserver |
| Planungszeit je Commit | ≤ 8 ms für die Fixture-Größe (10 Knoten, 9 Relationen) | Vorschlag | Mikrobenchmark im Test |
| Dauerhaft animierte Schichten | N_anim ≤ 96 (Startwert) | Vorschlag; Fixture-Größe × Faktor | DOM-Zählung |
| Zusätzliche Asset-Größe | < 120 KiB komprimiert (Gewebe-Grund) | Vorschlag | Build-Diff wie V2T15 |
| Verborgener Tab | 0 Animationsframes | 05.13 (R) | bestehend |

**Determinismus in Tests.**

- FROZEN_TEST setzt τ = 0. Alle Phasen stehen dann auf ihrem Versatz, alle Resonanzen auf dem Endwert, alle Homotopien auf λ = 1. Die 33 bestehenden Baselines bleiben bitgleich, weil sich Φ_sem nicht ändert und Φ_vit bei τ = 0 eine feste Halo-Lage hat.
- Wo diese feste Lage sichtbar von heute abweicht, also wenn die Halo-Skalierung bei Phase ψ nicht 1 ist, ist das eine gewollte Änderung. Sie braucht Sichtprüfung mit Protokoll (ADR-0005 Nr. 10).
- Vorschlag: Halos stehen im Testmodus auf Skalierung 1. Dann ist keine Baseline betroffen. Die Vitalität wird in eigenen Bildaudits geprüft (Phasen 0, π/2, π, 3π/2).

## 14.11 Semantische Integritätsbedingungen

| SI | Bedingung | Prüfung |
|---|---|---|
| SI-01 | Projektion auf semantische Kanäle ist zeitkonstant: π_sem ∘ Φ_org(s, τ) = Φ_sem(s) | Bildaudit: Inhaltspixel konstant über Phasen |
| SI-02 | Kein Zwischenbild zeigt einen Wert, der nicht in P steht | Frame-Audit |
| SI-03 | Gleichphasigkeit ⇒ deklarierte Kopplung | L13 |
| SI-04 | Mitgliedschaft im Bild = deklarierte Mitgliedschaft, für alle Atemphasen | Membran-Invariante, L4 |
| SI-05 | Abwesenheit bewegt sich nie; Stillsaum frei | L12 |
| SI-06 | Fixzeichen bewegen sich nie | L12 |
| SI-07 | Barriere wird zu keinem Zeitpunkt räumlich überschritten | Assertion LF-07 |
| SI-08 | Vitalität unabhängig von Herkunft und Valenz | L19, L20 |
| SI-09 | Kein neuer Zahlwert im Bild; kein Gesamtindex; r nie sichtbar | TX26, Bildaudit |
| SI-10 | Statische Äquivalenz ohne Informationsverlust | V2T-Erweiterung: Aufgabenparität mit/ohne Bewegung |
| SI-11 | Pause friert alle Dauerbewegung | L18 |
| SI-12 | Kontrast ≥ 4,5/3,0 auf jedem Pfad | L17 |

## 14.12 Kompatibilität, Change-Requests, ADR

| ID | Gegenstand | Klasse | Begründung | Ohne Freigabe umsetzbar? |
|---|---|---|---|---|
| ADR-0009 (Kandidat) | Organismische Lebendigkeit: Kanäle V und Φ, LNP-13–30, Registererweiterung | Gesetzesrevision (F2-Umfang, aber Freeze-Gesetz v2.0.3 05.14 berührt) | Kap. 10.8 | nein — Vier-System-Entscheidung |
| CR-ORG-01 | `ViewId.LIVING_FIELD_OVERVIEW`, Sitzung, Rail-Nummer 00, Terme | F3 | neue Sicht im Vertrag | nein |
| CR-ORG-02 | Parameter `shell` in `ExperimentSession` | F3 | Schale reproduzierbar teilen (URL) | nein; Prototyp mit U_org möglich |
| CR-ORG-03 | Präzisionsfeld π im Datenvertrag (Backend, Engine) | F3 | präzisionsgewichtete Salienz | nein; langfristig, DEP-02 |

**Was ohne Vertragsänderung möglich ist (nach ADR-0009):** Vitalität, Stille, gemeinsamer Atem, Resonanz und Membranen in den Sichten 01–11, die Pause, die Leistungsstufen sowie die Schalen ALIGN und CASCADE (bestehend) und ORBIT, HYPER, CELL als lokale Ansicht innerhalb von View 02 mit U_org.

## 14.13 Umsetzungsweg nach Freigabe (Architektur, nicht ausgeführt)

| Phase | Einheiten (je: Test zuerst → umsetzen → sync → impact → verify → aufzeichnen → Commit) | Checkpoint |
|---|---|---|
| O-A Register & Uhr | O01 Register `vitality` + Generator + Registertest · O02 Uhr, Pause, FROZEN_TEST · O03 Linter L11, L12, L18 | CP-O1 |
| O-B Atem | O04 Halo-Schicht in 24 Primitiven · O05 Amplitude/Homöostase · O06 Ereignisvorrang · O07 Leistungsstufen | CP-O2 |
| O-C Kopplung | O08 Spec-Selektoren 01–11 · O09 Phasenspreizung + L13 · O10 Resonanz MOT23/24 | CP-O3 |
| O-D Raum | O11 Potential deterministisch + Barriere · O12 Membran + Invariante · O13 Schalen ORBIT/HYPER/CELL in View 02 · O14 Zoom | CP-O4 |
| O-E View 00 | nach CR-ORG-01: O15 Kelch-Komposition · O16 Portale · O17 Spirale/Runden · O18 Prüfstand-Kit | CP-O5 |
| O-F Gate | Prüfstand-Durchführung (Menschen, OD-04), Kalibrierung der Parameter, Gate | Gate 06 |

Abbruchregel und Befundklassen gelten unverändert (E-07, drei rote Durchläufe → `docs/blocked/`).

<div class="pb"></div>

# 15 Vollständige View-00-Referenzarchitektur

## 15.1 Zweck und Status

View 00 „Living Field Overview“ ist das experimentelle Wahrnehmungsfeld der ganzen Architektur. Alle Felder wirken hier gleichzeitig, und alle Hypothesen lassen sich hier prüfen. Sie ersetzt keine analytische Sicht. Sie ist ein **Eingang**: ein Blick auf das ganze Experiment, aus dem jede Region in die zuständige analytische Sicht führt.

Status: nur architektiert. Voraussetzung im Vertrag: CR-ORG-01.

## 15.2 Gesamträumliche Komposition

<figure class="diagram wide"><img src="fig/D4_view00_M1.svg" alt=""><figcaption>Abbildung D4 — Referenzmanifestation M1 „Kelch-Strom“ in Zoomstufe Z0, mit Evaluationsbrücke (v1.1.0) über dem Ende der Barrierewand (schematisch, mit synthetischen Platzhaltern; keine CIRA-Daten).</figcaption></figure>

| Region | Inhalt | Quelle (bestehende Endpunkte) | Schale |
|---|---|---|---|
| Herz (Mitte) | Kelch-Emblem, Lichtquelle, Mastertakt | Bühne (`stageAnchor`) | CALYX |
| Innerer Ring | Systemfelder F01–F07 als Kette auf einem Ring; Barriere schneidet zwischen F03 und F05 | `/fields` (Manifeste) | ORBIT |
| Lappen Ω_A | Attribute der Referenz als Zellgewebe | `/experiments/{id}/states` (A) | CELL |
| Lappen Ω_O | Beobachtungen als Zellgewebe, Stille für UNKNOWN | `/experiments/{id}/observations` | CELL |
| Lappen Ω_R | Rekonstruktion als Zellgewebe; Hypothesen offen; Lücken still | `/experiments/{id}/states` (R), `/results` | CELL |
| Wand | Informationsbarriere zwischen Ω_A und Ω_R | Feldmanifeste/Kopplungsmatrix (statisch) | — |
| Evaluationsbrücke (v1.1.0) | drei getrennte Bänder M01 · M05 · M11 außerhalb des Wandendes; Abweichungsnähte an A/R-Zellen | `/experiments/{id}/metrics`, Server-Flag hinter SEM-035 | ALIGN |
| Strom | Ω_A → Ω_O → Ω_R als ruhige Pfeile (Rolle, nicht Datum) | statisch | CASCADE |
| Äußerer Bogen | Pipeline-Stufen DEFINITIONS … EXPORT mit Status | `/experiments/{id}` (`stage_status`) | ORBIT |
| Peripherie unten rechts | Entscheidungssiegel, Abbruchsiegel | AuthorityRecords (über bestehende Projektion von View 08), `TerminationReason` | — |
| Rand (optional) | Spirale der Ticks und Runden | `/experiments/{id}` (Ticks), `/events` | SPIRAL |

## 15.3 Organismische Grundform

[F] Der Kelch ist aus dem Emblem abgeleitet: ein Kreis mit Geweih (R, ADR-0007). Die drei Räume sitzen wie Blätter um das Herz. Diese Grundform hat drei Eigenschaften, die keine Graphen-Grundform hat:

1. Sie ist für jedes Experiment **gleich**. Die Gestalt hängt nicht von der Datenmenge ab, nur ihr Inhalt.
2. Die Bildsprache hängt am Zeichen, nicht an einem Netz.
3. Die drei Räume stehen immer an denselben Orten (Ω_A links, Ω_O unten, Ω_R rechts). Das setzt die feste Spaltenpolarität A → O → R der bestehenden Sichten im Kreis fort (NV-06, R).

## 15.4 Zentrum und Peripherie

| Zone | Bedeutung | Regel |
|---|---|---|
| Zentrum | Identität (Dekor) und Takt | trägt keine Daten (DEC) |
| Innerer Ring | Struktur des Systems | Ordnung, kein Wert |
| Lappen | Zustand des Wissens | Zellen tragen Bestimmtheit |
| Äußerer Bogen | Prozess | Stufenstatus (bestehendes ExecPill-Vokabular) |
| Peripherie | Handlungen von Menschen und Abschluss | Siegel, unbewegt |

[F] Die Bewegung nimmt von innen nach außen ab. Das Zentrum atmet (Dekor), die Lappen leben je nach Bestimmtheit, die Peripherie steht (Siegel). Die Raumsemantik folgt damit der Bewegungssemantik: Was außen steht, ist entschieden.

## 15.5 Dynamische Feldgeometrie

- Die Lagen in den Lappen entstehen aus dem Potentialfeld (LF-07) mit Startlagen in Ringsegmenten.
- Die Barriere ist eine Projektion: kein Ω_R-Träger im Ω_A-Lappen.
- Die Lappengröße folgt der Zahl der Attribute. Das ist eine Layoutgröße, keine Domänenrechnung im View, weil sie in `semiontics/organism` aus der Länge der Spec berechnet wird.

## 15.6 Atmung und Pulsation

| Träger | Atem |
|---|---|
| Herz | Licht-Atem MOT02, 14 s (bestehend) |
| Zellen V3 (beobachtet, quellbelegt) | volle Amplitude |
| Zellen V2 (abgeleitet, verzögert) | 0,7 |
| Zellen V1 (Hypothese) | 0,35, offene Kontur |
| Zellen V0 | still, schraffiert, Saum |
| Lappenmembran | Membranatem mit a ≤ a_max |
| Feldring | atmet nicht (Struktur, VX-artig) |
| Stufenbogen | atmet nicht; Statuswechsel als Ereignis (MOT10) |
| Siegel | still |

Pulsation im Sinn eines zweiten Rhythmus gibt es nicht. Die einzige pulsartige Bewegung ist die einmalige Resonanz nach einem Fokusakt.

## 15.7 Anziehung und Abstoßung

| Akt | Wirkung |
|---|---|
| Fokus auf eine Zelle (Attribut) | Zellen desselben Attributs in den anderen Lappen (A/O/R-Triplett) werden Partner: SEM-038, Phase rastet ein. Zellen innerhalb des Lappens rücken ≤ 8 px zu den Partnern, die Barriere bleibt |
| Fokus auf ein Feld im Ring | Zellen des Raums, den das Feld erzeugt, werden Partner |
| Fokus auf eine Stufe | Felder der Stufe werden Partner (Resolver View 01, bestehend) |
| Ruhe | Gleichgewicht; Unverbundene halten d_min |

[F] Das A/O/R-Triplett eines Attributs ist eine deklarierte Relation: gleiche `attribute_ref` in drei Räumen. Die Auswahl ist Gleichheit von Ids, keine Rechnung. Das bestehende Resolver-Muster von View 03 deckt das ab.

## 15.8 Relationale Resonanz

- Ruhe: Jeder Lappen ist eine Komponente und atmet mit eigener Phase (Golden-Spreizung über drei Komponenten: 85° Abstand).
- Fokus: Partner in anderen Lappen rasten in ≈ 0,8 s auf die Phase des Fokus ein. Zwischen den Lappen entsteht so für die Dauer des Fokus ein gemeinsamer Atem, und **nur** zwischen den deklarierten Partnern.

## 15.9 Membranbildung

- Jeder Lappen hat eine Membran, die alle Zellen seines Raums umschließt. In Ω_R hat sie Lücken an den Sektoren mit Hypothesen.
- In Zoomstufe Z1 bilden sich Untermembranen je Knoten. Eine Gruppe ist hier deklariert als die Attribute eines Knotens, aus der Topologie.
- Kann die Invariante nicht bewiesen werden, wird statt der Untermembran ein Rahmen gezeichnet.

## 15.10 Licht, Schatten, Tiefe

- Das Licht geht vom Herz aus und wird bei Fokus gedämpft (MOT19, bestehend).
- Schatten der Lappen fallen radial nach außen (R12-Prinzip).
- Tiefe: Herz L0/L1, Lappen L3, Membranen L4, Fokus L5, Siegel L3 (unbewegt).

## 15.11 Interaktive Reorganisation

| Akt | Antwort |
|---|---|
| Klick auf Zelle | Fokus, Resonanz, Anziehung; Zone E zeigt Herkunft |
| Doppelklick oder Enter auf Zelle | Portal: Homotopie in die analytische Sicht mit Fokusübergabe (15.14) |
| Klick auf Feld im Ring | Fokus auf Feld; Portal zu View 01 |
| Schale wechseln (Zone A) | CALYX ↔ CELL (alle Zellen als ein Gewebe) ↔ HYPER (Topologie mit Fokus im Zentrum) ↔ SPIRAL (Zeit) |
| Zoom | Z0 Gewebe · Z1 Slots mit Werten und Untermembranen · Z2 Relationsfeld (Topologie-Linien über dem Gewebe) |
| Escape | alles zurück zur Ruhe |
| Pause | alles steht |

## 15.12 Semantischer Zoom

| Stufe | Was zu sehen ist | Werte? |
|---|---|---|
| Z0 Gewebe | Zellen, Membranen, Ring, Bogen, Siegel | nein (Gist) |
| Z1 Slots | Zellen öffnen sich zu Slots mit Wertsymbolen (ValueText), Glyphen, Gründen | ja, exakt aus P |
| Z2 Relationen | Topologie-Linien (bestehende Liniengrammatik) über dem Gewebe | wie Z1 |

[G] Der Wechsel zwischen den Stufen ändert die Bedeutung keines Kanals (DK-08).

## 15.13 Geometrietransformation

| Von → nach | Homotopie | Was bleibt |
|---|---|---|
| CALYX → CELL | Lappen lösen sich aus den Ringsegmenten (Stufe 1), Zellen gleiten in ein Gesamtgewebe (Stufe 2), Gewebe rastet ein (Stufe 3) | Raumfarbe je Zelle, Bestimmtheit, Id |
| CALYX → HYPER | Zellen ziehen sich auf ihre Knoten zusammen (Z1 → Knotentriplett), Knoten legen sich auf die Poincaré-Scheibe mit Fokus im Zentrum | Knoten-Id, Triplett |
| CALYX → SPIRAL | Zellen treten zurück, Ticks entrollen sich vom Herz aus | Tick, Runde |
| jede → ALIGN | Portal in die analytische Sicht | Fokus |

## 15.14 Übergänge zu den analytischen Sichten

| Region in View 00 | Ziel | Fokusübergabe (StableId) | Homotopie |
|---|---|---|---|
| Zelle (Attribut) | 03 Zustandsraster | `attr:…` | Zelle → Zeile im Raster (CELL → ALIGN) |
| Zelle Ω_O | 04 Beobachtung | Beobachtungs-/Quellen-Id | CELL → ALIGN |
| Zelle Ω_R mit Hypothese | 05/06 Rekonstruktion | Ausgabe-Id | CELL → ALIGN |
| stille Zelle (Lücke) | 07 Lücken | `gap:…` | CELL → ALIGN |
| Feld im Ring | 01 Systemüberblick | `field:f0n` | ORBIT → CASCADE |
| Stufe im Bogen | 01 (Pipeline) | `stage:…` | ORBIT → ALIGN |
| Siegel | 08 Abschluss & Recovery | Record-Id | — → ALIGN |
| Lappen als Ganzes | 09 Metriken (Raum als Referenz) | `metric:…` | CALYX → ALIGN |
| Spirale | 11 Ereignis-Zeitleiste | Tick | SPIRAL → ALIGN |
| HYPER-Topologie | 02 Topologie | `node:…` | HYPER → ALIGN (Schichtlayout TX33) |

[G] Jedes Portal trägt die Objektkonstanz: Der fokussierte Träger behält Id, Rahmen und Position im Bild, bis er in der Zielsicht eingerastet ist. Danach übernimmt MOT14 (Fokus-Carry, bestehend).

## 15.15 Datenbedarf

View 00 nutzt nur bestehende Endpunkte (keine neue Operation, V2T01-Inventar um eine Zeile erweitert):

| Endpunkt | Wofür |
|---|---|
| `/experiments/{id}` | Status, `stage_status`, Ticks, Herkunft |
| `/fields` | Manifeste F01–F07 |
| `/experiments/{id}/topology` | Knoten, Attribute, Relationen |
| `/experiments/{id}/states` | Zustände A und R zum Tick |
| `/experiments/{id}/observations` | Beobachtungen zum Tick |
| `/experiments/{id}/results` | Rekonstruktion, Lücken, epistemische Klassen |
| `/experiments/{id}/events` | Ereignisse für die Spirale (optional) |
| `/experiments/{id}/metrics` | Evaluationsbrücke M01, M05, M11 (v1.1.0) |

[O] Acht Projektionen (v1.1.0, mit Metriken) in einer Sicht sind mehr als in jeder bestehenden Sicht. `GuardedAll` maskiert die ganze Sicht, bis alle verifiziert sind (05.6.1). Ob die Ladezeit akzeptabel ist, prüft PE-13 (CAL-24).

## 15.16 Weitere Manifestationen

<figure class="diagram wide"><img src="fig/D5_view00_M2_M5.svg" alt=""><figcaption>Abbildung D5 — Manifestationen M2–M5 (schematisch, synthetische Platzhalter).</figcaption></figure>

| Manifestation | Grundform | Stärke | Schwäche | Hypothese |
|---|---|---|---|---|
| M1 Kelch-Strom (Referenz) | Herz, drei Lappen, Ring, Bogen | Identität, feste Orte, Gesamtgestalt | Lappenfläche begrenzt bei vielen Attributen | OH-14 |
| M2 Strom | die Feldkette als Fluss, Räume als Becken am Fluss, Barriere als Wehr | Folge und Barriere sehr klar; nahe an View 01 | wenig Platz für Gewebe | OH-15 |
| M3 Zellgewebe | ein Gewebe aller Attribute, Raum als Farbe, Bestimmtheit als Atem | Gist am stärksten | keine Systemstruktur sichtbar | OH-05 |
| M4 Hyperbolischer Fokusraum | Topologie auf der Poincaré-Scheibe, Triplett je Knoten | Fokus und Kontext in großen Strukturen | Mengen nicht ablesbar; Lernaufwand | OH-16 |
| M5 Gezeiten-Spirale | Ticks und Runden als Spirale vom Herz | Zeit und Mensch-in-der-Schleife in einer Gestalt; Abbruch als Siegel am Ende | Zustand eines Ticks nur im Zoom | OH-13 |

[F] Alle fünf teilen Spec, Klassen, Phasen und Gesetze. Sie unterscheiden sich nur in Einbettung und Schale. Deshalb sind sie gegeneinander austauschbar und im Prüfstand mit gleichem Material vergleichbar (PE-14).

## 15.17 Die ersten zehn Sekunden (Ablaufentwurf)

| t | Ereignis | Band |
|---|---|---|
| 0 | Sicht lädt; Ladelinie (MOT06); Herz und Ring sichtbar (Dekor) | E |
| ≈ Verify | Commit aller sieben Projektionen; Sichteintritt (MOT03, 4 px) | E |
| +0 | Plan: Spec, Klassen, Lagen, Phasen, Membranen | — |
| +0,2 s | Gewebe steht; stille Zellen sofort als Schraffur erkennbar | — |
| +0 … 14 s | Atem läuft; gesicherte Zellen und Membranen atmen in drei versetzten Phasen | R |
| beliebig | Fokus → Resonanz ≈ 0,8 s; Anziehung 200 ms | Φ, E |

## 15.18 Barrierefreiheit

| Thema | Regel |
|---|---|
| Bewegung | Pause in Zone A (LNP-21); `prefers-reduced-motion` → statisch (VL0) |
| Screenreader | Jede Zelle ist ein fokussierbares Element mit Term für Raum, Status und Id. Die Lappen sind Gruppen (`role="group"`) mit Namen. Vitalität wird nicht angesagt, weil sie redundant ist |
| Tastatur | Pfeiltasten innerhalb eines Lappens, Tab zwischen Lappen, Enter für das Portal, Escape für Ruhe |
| Farbe | Raum zusätzlich über Lappenposition und Form; Status über Form und Wort |
| Kontrast | wie Kap. 13.6 |

## 15.19 Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Schönheit erzeugt Überverlass (Fluenz) | Hypothesen offen und schwächer belebt; Entscheidung nur in analytischen Sichten |
| Gist weicht vom Einzelbefund ab | Gist ist nie Entscheidungsebene; Portale zu exakten Werten |
| Lebendigkeit wird als Live-Engine gelesen | OriginBadge im Kopf der Sicht; OH-09 |
| Zu viele Zellen | Keine Zusammenfassung zu Mischzellen (das wäre Zählung, TX26). Stattdessen Schale CELL mit Scrollen oder Manifestation M2/M4 |
| Ladezeit | GuardedAll; PE-13 |

## 15.20 Evaluationsbrücke (v1.1.0)

Herkunft: Gemini G-1, abgewandelt (Kap. 21.3.1).

| Element | Festlegung |
|---|---|
| Ort | außerhalb des äußeren Endes der Barrierewand, auf Höhe der Stufe EVALUATION; sie überspannt die Wand von außen, nicht durch sie hindurch |
| Bänder | M01 Reconstruction Distance (Ziel 0) · M05 Reconstruction Coverage (Ziel 1) · M11 Reconstruction Accuracy (Ziel 1); je RationalMetric mit n/d, Zielmarke, Richtungshinweis; gleiche Ausrichtung, keine gemeinsame Skala, keine verbindende Linie, keine Fläche |
| Gemeinsamer Nenner | Klammer zwischen M01 und M11 (beide W(D_det)); M05 hat einen anderen Nenner (W(D_ref)) und steht abgesetzt |
| Abweichung | Abweichungsnaht SEM-035 an den A- und R-Zellen jedes Attributs mit Server-Flag; bei Fokus SEM-038 von der Naht zur Brücke |
| Undefiniert | SEM-022 mit Grund, still |
| Lebendigkeit | Bandrahmen V3 mit Spalt g; Brüche und Balken nie bewegt; Nähte VX |
| Runden | aktuelle Runde; frühere Runden nur in der Spirale (KR-08) |
| Portal | Brücke → View 09; Naht → View 03 |
| Verboten | Dreieck, Radar, Flächenkodierung, Summen- oder Mittelwert, clientseitiges Δ (LNP-40, L28) |

## 15.21 Akzeptanz der View 00

AC-18 (Kap. 19):

- alle Gesetze LNP-01–30 grün;
- alle Portale mit Objektkonstanz;
- keine neue API-Operation;
- statische Äquivalenz mit Aufgabenparität;
- Prüfstand PE-01 … PE-14 vorbereitet, Durchführung extern.

<div class="pb"></div>

# 16 Auswirkungen auf bestehende GUI-Sichten

## 16.1 Je Sicht

| Sicht | Schale heute [R] | Was lebt | Was still bleibt | Resonanz-/Kopplungsquelle (Resolver, R) | Neue Schalenoption | Risiken | Betroffene Tests |
|---|---|---|---|---|---|---|---|
| 01 Systemüberblick | CASCADE (Feldkette, Pipeline) | Halos der Feldkarten; Kette als Komponente (atmet gemeinsam bis zur Barriere) | Barriere, ExecPill, OriginBadge | Feld ↔ Stufen | ORBIT (Ring) | Kette ist Ordnung: keine Anziehung | TX29 (Halo im Test = 1), V2T18 |
| 02 Topologie | ALIGN (Schichtlayout TX33) | Knoten-Halos; Komponenten des Relationsgraphen atmen je eigene Phase | Linien (nur +0,5 px bei Resonanz), Barriere | 1-Hop-Nachbarn | HYPER, CELL, ORBIT (U_org) | Kräfte nur in HYPER/CELL; Schichtlayout bleibt Standard | TX33 (unverändert im Standard), neue Determinismustests |
| 03 Zustandsraster | ALIGN | Halos bestimmter Zellen; Zeilen gleicher Regel atmen gemeinsam (D08) | alle Abwesenheitszellen, Ribbon-Zähler | Regel ↔ Attribute | — | Zeilen tragen Position: keine Anziehung | V2T18 erweitert |
| 04 Beobachtung | ALIGN | Halos beobachteter Werte; Beobachtungen einer Quelle gemeinsam | UNKNOWN, außerhalb Fenster, Kontinuitätslücken | Quelle ↔ Beobachtungen | — | Kontinuitätsband: Band lebt, Lücken still | — |
| 05 Vorwärtsrekonstruktion | ALIGN/CASCADE (Trace) | Schritte und Ausgaben gemeinsam; Hypothesen schwächer, offen | Siegel, UNDETERMINED | Schritt ↔ Ausgaben | CASCADE als Rundenkaskade | Trace ist Folge: keine Anziehung | — |
| 06 Zielrekonstruktion | wie 05 | Ziele und Schritte | Ziele UNDETERMINED | Ziel ↔ Schritte | wie 05 | — | — |
| 07 Lücken | ALIGN | geschlossene Lücken (V2) | offene Lücken (V0); Verdikte TP/FN/FP sind ausgewertet und atmen deshalb (V3, valenzneutral) | Fall ↔ Lücke | — | Paarung nur als SEM-038, nicht als Atem (offene Lücke still) | — |
| 08 Abschluss & Recovery | ALIGN | Vorschläge (V2) | Recovery-Gate, Siegel | Vorschlag ↔ Lücken | — | Siegel SEM-040 neu | Registertest |
| 09 Metriken | ALIGN | Rahmen der Metrikkarten (V3) | Bruch, Balken, UNDEFINED-Slots | M01 ↔ M11, gleicher Referenzraum | — | Balken nie bewegt (MOT09 strikt) | V2T-Metriktests unverändert |
| 10 Vergleich | ALIGN | Regel-Einträge, gleiche Regel in beiden Buckets gemeinsam | — | (rule_id, scope) | SPHERE (zwei Hemisphären, nur experimentell) | Gleichphasigkeit zwischen Experimenten nur bei gleicher Regel-Id | — |
| 11 Zeitleiste | ALIGN | Ereignisse eines Ticks gemeinsam | — | gleicher Tick | SPIRAL | Tick ist Ereignis, nicht Takt | T09 |

## 16.2 Querschnittliche Auswirkungen

| Bereich | Auswirkung | Maßnahme |
|---|---|---|
| Visuelle Baselines (33) | keine, wenn Halos im FROZEN_TEST auf Skalierung 1 stehen | Vorschlag 14.10 |
| Bewegungs-Audits (MOT03–18) | unverändert | — |
| V2T18 (Ort und Form der Kanäle) | Gesetz ändert sich (V, Φ) | Test nach ADR-0009 erweitert, nicht gelockert (E-09) |
| V3T17 (Umgebung ein Bit) | unverändert; die neuen Felder sind nicht B | VK-08 |
| TX26 | unverändert; Organismusrechnung in `semiontics/organism` | Lint deckt `views/` ab |
| TX25 | unverändert (keine neue Importkante) | — |
| TX22/TX23 | erweitert um Vitalprofile und Vitalpfade | Registertest |
| Leistung | neue Last durch Halos | Stufen LF-16; Perf-Inspektion |
| Demo (80 s) | Organismus läuft mit; Fokus-Schritte lösen Resonanz aus | TX31 unverändert; Demo bleibt 80 s |
| Präsentationsmodus | Amplituden in px skalieren mit `presentationScale` | Token-Gesetz |
| Projektorprofil | Halo-Leuchtdichte ggf. höher (Kantenkontrast) | Profil `projector` |

<div class="pb"></div>


# 17 Experimentelle Wahrnehmungsarchitektur

## 17.1 Rahmen des Perception Test Bench

| Element | Festlegung |
|---|---|
| Ebenenmodell | geschachtelt nach Munzner 2009 (Ü). Jede Studie nennt ihre Ebene (Domäne, Abstraktion, Kodierung, Algorithmus) und die offenen Bedrohungen darüber |
| Trennung | Wahrnehmungsstudien (Lesbarkeit, Erkennen) getrennt von Urteilsstudien (Verlass, Entscheidung) (IN-1, IN-2, Ü) |
| Reize | aus der Spec erzeugt; synthetische Felder mit bekannter Wahrheit; dazu die bestehenden Fixture-Experimente (Baseline, Sparse) aus dem V2T24-Kit (R) |
| Bedingungen | Organismus AUS (heutige GUI) · VL1 (nur Ereignis/Phase) · VL3 (voll) · Parameterstufen je Studie |
| Vorab-Festlegung | Hypothese, Schwellen, Ausschluss, Analyse vor der Erhebung |
| Analyse | Bayessche Mehrebenenmodelle mit Personeneffekten (Davis et al. 2022, Ü); Wahrnehmungsprofile je Person und Anzeige |
| Ethik | Einwilligung; Ausschluss bei bekannter Photosensibilität und vestibulären Beschwerden; jederzeitiger Abbruch; keine Bewegungsstimuli über Band R hinaus |
| Rohdaten | außerhalb des Repositorys (wie V2T24-Kit); Ergebnisse gehen nur als Parameter mit Herkunft in LF-17 ein |
| Status | NOT_EXECUTED — es liegen keine Ergebnisse vor (E-02) |

## 17.2 Hypothesen

Übernommen werden LH-01 … LH-08 aus IN-1 und H01 … H16 aus IN-2 (Zuordnung in Kap. 18.3). Neu (v1.0.0; die Hypothesen OH-17–22 und Experimente PE-16–21 aus v1.1.0 stehen in Kap. 21.7):

| ID | Hypothese [H] | Falsifier | Experiment |
|---|---|---|---|
| OH-01 | Vitalität als redundantes drittes Zeichen der Bestimmtheit verkürzt die Unterscheidung „gesichert / offen“ bei Expositionen ≥ 4 s gegenüber statischer Darstellung, ohne die Fehlerrate zu erhöhen | kein Zeitgewinn oder höhere Fehlerrate | PE-02 |
| OH-02 | Der Erkennungsvorteil der Stille wächst mit der Expositionszeit. Bei < 1 s gibt es keinen Vorteil gegenüber statisch, ab ≥ ¼ Atemperiode einen messbaren | Vorteil schon bei < 1 s (dann ist die Stille präattentiv, IN-1 LH-02 bestätigt) oder auch bei ≥ ¼ Periode keiner | PE-02 |
| OH-03 | Gemeinsamer Atem lässt deklarierte Kopplungskomponenten auch ohne Linien als zusammengehörig erkennen | Erkennen nicht besser als Zufall | PE-03 |
| OH-04 | Fokusresonanz (Phase rastet ein) zusätzlich zu SEM-038 verkürzt das Finden der Partner gegenüber SEM-038 allein (Replikation des Befunds von Ware & Bobrow im CIRA-Kontext) | kein Vorteil | PE-03 |
| OH-05 | Ein lebendes Gewebe (CELL, Z0) erlaubt eine treffendere Kurzzeit-Schätzung der Bestimmtheitslage eines Raums als dasselbe Gewebe statisch | Schätzung nicht besser | PE-08 |
| OH-06 | Vitalität bei A ≤ A_max verschlechtert weder die Entdeckung von Verletzungen und offenen Zellen noch die Primäraufgabe in einer Doppelaufgabe | Leistungsabfall oder erhöhte Ablenkungsbewertung gegenüber AUS | PE-06 |
| OH-07 | Gestufte Homotopie zwischen Schalen erhält die Objektverfolgung besser als ein harter Wechsel (entspricht LH-07) | höhere Verlustrate oder längere Reorientierung | PE-07 |
| OH-08 | Atmende Membranen mit gültiger Invariante werden ebenso treu gruppiert wie statische Rahmen (GT nicht schlechter) | GT sinkt | PE-05 |
| OH-09 | Vitalität wird **nicht** als „Live-Verbindung zu einer Engine“ gelesen, wenn das OriginBadge sichtbar ist | Mehrheit schreibt FIXTURE-Daten Live-Charakter zu | PE-15 |
| OH-10 | Vitalität wird **nicht** als Valenz („gut“) gelesen; verletzte Regeln werden nicht als weniger schlimm beurteilt, weil sie atmen | Valenzverschiebung im Urteil | PE-15 |
| OH-11 | Unbewegte, achromatische Siegel im lebenden Feld senken Überverlass in wiederholten Freigaberunden gegenüber organisch eingebetteten Bestätigungen (entspricht LH-08) | kein Unterschied in ÜV | PE-11 |
| OH-12 | Ein Atem bei 0,07 Hz und A ≤ 4 % erzeugt über 20 min keine höhere Ermüdung und keine vestibulären Beschwerden gegenüber AUS | höhere Belastung oder Beschwerden | PE-12 |
| OH-13 | Die Spirale macht die Zuordnung „Tick ↔ Runde“ schneller lesbar als die Zeitleiste allein | kein Vorteil | PE-14 |
| OH-14 | Die feste Lage der Räume im Kelch beschleunigt die Orientierung (Raum finden) gegenüber einer Graph-Übersicht | kein Vorteil | PE-09 |
| OH-15 | Die Strom-Manifestation (M2) macht die Informationsbarriere verständlicher als der Kelch | kein Unterschied | PE-14 |
| OH-16 | Die hyperbolische Schale verbessert Fokus-plus-Kontext-Aufgaben in der Topologie gegenüber dem Schichtlayout, verschlechtert aber Mengenaufgaben | Muster fehlt oder ist umgekehrt | PE-14 |

## 17.3 Experimente

| ID | Frage | Design | Aufgabe | Messgrößen | Kalibriert / prüft |
|---|---|---|---|---|---|
| PE-00 | **Bedeutungserhaltung:** Bleiben alle bestehenden Aufgaben gleich lösbar? | innerhalb Personen; AUS vs. VL3 | V2T24 P1–P6 unverändert | Treffer, Zeit, Zeichenverwechslung | SI-10; Annahme: keine Verschlechterung |
| PE-01 | Ab welcher Amplitude wird Atem gesehen, ab welcher stört er? | Konstanzmethode; A ∈ {0,5; 1; 2; 4; 6} %; f ∈ {0,05; 0,07; 0,10} Hz | „Bewegt sich etwas?“ und Störbewertung | Detektionsschwelle, Störskala | A_max, f_R (CAL-01) |
| PE-02 | Wann wird Stille erkannt? | Exposition 0,2 / 1 / 4 / 8 s; AUS vs. VL3 | stille Zellen markieren | Trefferquote, Zeit, Verwechslung mit FALSE | OH-01, OH-02, LH-02 |
| PE-03 | Wird Kopplung im Atem erkannt? | gemeinsamer Atem an/aus; Linien an/aus; Fokusresonanz an/aus | zusammengehörige Teile benennen, Partner finden | Treffer, Zeit | OH-03, OH-04, LH-03 |
| PE-04 | Ab welcher Phasendifferenz entsteht keine Kausalitätszuschreibung? | Δψ ∈ {0°, 15°, 30°, 60°} zwischen unverbundenen Körpern | „Hängen diese zusammen?“ und Ursachenfrage | Zuschreibungsrate | Δψ_perc (CAL-05); H08 |
| PE-05 | Gruppieren Menschen wie deklariert? | Membran atmend / statisch / Rahmen | freie Gruppierung | GT, Spuriös, Verborgen | OH-08, IN-2 E05 |
| PE-06 | Lenkt Vitalität ab? | Doppelaufgabe; AUS / VL3 bei 2 Amplituden | Primär: Verletzung finden; Sekundär: Peripherieereignis | Leistung, Ablenkung, NASA-TLX | OH-06, A_max, σ |
| PE-07 | Bleibt Objektverfolgung über Schalenwechsel erhalten? | harter Wechsel vs. Homotopie; Dauer 400/700/1000 ms; k_mov 2/4/8 | markierte Objekte verfolgen | Verlustrate, Reorientierung | OH-07, Dauer, k_mov |
| PE-08 | Trägt der Gist? | Gewebe lebend / statisch / Tabelle; 2 s Betrachtung | Bestimmtheitslage schätzen | Schätzfehler | OH-05 |
| PE-09 | Orientierung in View 00 | Kelch vs. Graph-Übersicht | Raum, Feld, Siegel finden; Portal nehmen | Zeit, Fehlschritte | OH-14 |
| PE-10 | Interaktionskohärenz | Antwortlatenz 0 / 150 / 400 ms; Resonanzdauer 0,4 / 0,8 / 1,2 s | „Hat das auf mich reagiert?“, Partner nennen | Zuschreibung, Treffer | LNP-22, Band Φ |
| PE-11 | Siegel gegen Automationsbias | konstruierte Szenarien mit bekannter Wahrheit; Siegeldesigns | Hypothesen freigeben/ablehnen | AV, ÜV, UV (IN-2 09.9) | OH-11, LH-08 |
| PE-12 | Langzeitkomfort | 20 min Arbeit; AUS / VL3 | gemischte Aufgaben | NASA-TLX, Sehermüdung, vestibulärer Fragebogen; optional Atemfrequenz mit Sensor | OH-12 |
| PE-13 | Ladezeit View 00 | Referenzhardware | Sicht öffnen | Zeit bis READY, Abbruch | CAL-24 |
| PE-14 | Manifestationen und Schalen | M1–M5; ALIGN/HYPER | Aufgabenbatterie | Zeit, Fehler, Präferenz | OH-13, OH-15, OH-16 |
| PE-15 | Fehllesungen | Organismus an; Herkunft FIXTURE/ENGINE (ILLUSTRATIVE-Szenario) | Fragen zu Live-Charakter und Valenz | Zuschreibungen | OH-09, OH-10 |

## 17.4 Abdeckung der geforderten Untersuchungsdimensionen

| Dimension (Auftrag §12) | Experimente |
|---|---|
| Wahrnehmung organismischer Lebendigkeit | PE-01, PE-12 |
| Visuelle Orientierung | PE-09, PE-14 |
| Relationale Erkennbarkeit | PE-03, PE-04 |
| Semantische Bedeutungserhaltung | PE-00, PE-15 |
| Gruppentreue | PE-05 |
| Wahrnehmung epistemischer Stille | PE-02 |
| Kognitive Belastung | PE-06, PE-12 |
| Interaktionskohärenz | PE-10 |
| Objektkonstanz bei Transformation | PE-07 |
| Visuelle und semantische Konsistenz | PE-00, PE-14 |
| Individuelle Wahrnehmungsprofile | alle (Personeneffekte); PE-01 liefert Schwellen je Person |
| Perzeptive Kanaldisjunktheit (v1.1.0) | PE-16, PE-17 |
| Semantische Kontinuität, Identität (v1.1.0) | PE-18, PE-19 |
| Rekursive Symbiose (v1.1.0) | PE-20 |
| Evaluationsbrücke (v1.1.0) | PE-21 |

## 17.5 Annahmekriterien (vorab festzulegen)

| Kriterium | Regel |
|---|---|
| Nicht-Verschlechterung | PE-00: Kein kritischer Auftrag (P1, P2, P4) wird schlechter als AUS. Die Schranke wird vor der Erhebung als Äquivalenzgrenze festgelegt |
| Störfreiheit | PE-06: Die Primärleistung bei A_max liegt in der Äquivalenzgrenze zu AUS |
| Kausalitätsfreiheit | PE-04: Bei Δψ_perc ist die Zuschreibungsrate nicht höher als bei unverbundenen statischen Körpern |
| Gruppentreue | PE-05: GT(atmend) nicht schlechter als GT(Rahmen) |
| Komfort | PE-12: keine Zunahme vestibulärer Beschwerden; NASA-TLX in Äquivalenzgrenze |
| Kein Live-/Valenzfehler | PE-15: keine Mehrheit für Fehllesung |
| Parameterrückschrieb | Jeder kalibrierte Parameter geht mit Studienkennung als Herkunft in LF-17 (AC-17) |

[O] Zahlenwerte der Äquivalenzgrenzen sind Sache der Vier-System-Kalibrierung und der Vorab-Festlegung, nicht dieses Dokuments (CAL-25).

## 17.6 Prüfstand als Werkzeug (Architektur)

```text
FieldSpec / OrganismSpec ──► Reizgenerator (Schale, Klassen, Parameter, Seed)
                              │
                              ▼
                         Aufgabenspieler (Browser, FROZEN_TEST für Standbilder, RUNNING für Dynamik)
                              │
                              ▼
                         Erfassung (Antwort, Zeit, Blick optional) ──► Rohdaten außerhalb des Repos
                              │
                              ▼
                         Analyse (Bayes, Personeneffekte) ──► Parameter mit Herkunft ──► LF-17 (ADR)
```

Der Reizgenerator nutzt dieselben reinen Funktionen wie die GUI (`semiontics/organism`). Reiz und Produkt können deshalb nicht auseinanderlaufen.

<div class="pb"></div>

# 18 Architekturdiagramme und Kopplungsmatrizen

## 18.1 Verzeichnis

| Nr | Inhalt | Kapitel |
|---|---|---|
| D1 | Fünf Strata, 18 Felder | 5.1 |
| Matrix 7.2 | Feldkopplungsmatrix 18 × 18 mit Kopplungsarten | 7.2 |
| D2 | Datenfluss P → Spec → Organismus → Kompositor | 14.6 |
| D3 | Hybrider Automat eines Trägers | 9.10 |
| D4 | View 00, Referenzmanifestation M1 | 15.2 |
| D5 | View 00, Manifestationen M2–M5 | 15.16 |
| D6 | Übergangsgraph der Schalen | 12.3 |
| A1 | Kuramoto-Einrasten, geschlossen vs. numerisch | 9.4.5 |
| A2 | Krümmungsfamilie ρ_κ | 9.7.3 |
| A3 | Membran-Invariante | 9.6.3 |
| A4 | Frequenzbänder mit bestehenden Tokens | 9.11 |
| A5 | Kritische Dämpfung | 9.5.3 |
| A6 | Amplitude je Klasse | 9.2 |

## 18.2 Gesetz × Feld

| Gesetz | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LNP-01 Zwei-Regime | | | ● | ● | | ● | | | | | | ● | | | ○ | ● |
| LNP-02 Stille | | ● | | ● | ● | | ● | ● | | | | | ● | | ○ | |
| LNP-03 Vertragsgebunden | ● | | | | ● | | ● | ● | | | | | | | ○ | |
| LNP-05 Atomare Wahrheit | | | | | | ● | | | ● | | | ● | | | ○ | |
| LNP-10 Gestufte Homotopie | | | | | | | | | ● | | | | | | ○ | |
| LNP-11 Statische Äquivalenz | | | ● | ● | | | | | | | | ● | ● | | ○ | ● |
| LNP-12 Quarantäne/Siegel | | | ● | ● | | | | | | | | | | ● | ○ | |
| LNP-13 Vitalität als Zeichen | | ● | | ● | | | | | | | | ● | | | ○ | |
| LNP-15 Positionsgesetz | | | | | | | ● | ● | ● | | | | | | ○ | |
| LNP-18 Phasenspreizung | | | | | ● | | | | | | | | | | ○ | |
| LNP-19 Membran-Invariante | | | | | | | | ● | | | | | | | ○ | |
| LNP-21 Pause | | | ● | | | | | | | | | | | ● | ○ | |
| LNP-24/25 Neutralität | | ● | | | | | | | | | | | | | ○ | |
| LNP-28 Ereignisvorrang | | | | ● | | ● | | | | | | ● | | | ○ | |
| LNP-29/30 Determinismus, Planung | ● | | ● | ● | ● | ● | ● | ● | ● | ● | | | | | ○ | |

● trägt das Gesetz · ○ prüft das Gesetz

## 18.3 Hypothese × Experiment (inkl. übernommener)

| Experiment | Neue Hypothesen | Übernommen aus IN-1 | Übernommen aus IN-2 |
|---|---|---|---|
| PE-00 | — | — | — (V2T24 P1–P6) |
| PE-01 | OH-12 (teilweise) | LH-01 | — |
| PE-02 | OH-01, OH-02 | LH-02 | H03, H14 |
| PE-03 | OH-03, OH-04 | LH-03 | H06 |
| PE-04 | — | LH-03 | H07, H08 |
| PE-05 | OH-08 | — | H06 |
| PE-06 | OH-06 | LH-04, LH-06 | H04 |
| PE-07 | OH-07 | LH-07 | — |
| PE-08 | OH-05 | — | H10 |
| PE-09 | OH-14 | — | — |
| PE-10 | — | — | — |
| PE-11 | OH-11 | LH-08, LH-05 | H05, H13 |
| PE-12 | OH-12 | LH-01 | — |
| PE-13 | — | — | — |
| PE-14 | OH-13, OH-15, OH-16 | — | H09 |
| PE-15 | OH-09, OH-10 | — | — |

## 18.4 Bewegungsform × Bedeutung (Eindeutigkeitsprüfung LNP-26)

| Bewegungsform | Präsenz | Kopplung | Änderung | Antwort | Abwesenheit | Dekor |
|---|---|---|---|---|---|---|
| zyklisch, Band R, eigener Versatz | ● | | | | | |
| zyklisch, Band R, gleicher Versatz in Komponente | | ● | | | | |
| zyklisch ≤ 0,04 Hz, Grund | | | | | | ● |
| einmalig, Band E, nach Commit | | | ● | | | |
| einmalig, Band E/Φ, nach Akt | | | | ● | | |
| Stillstand mit offener Form | | | | | ● | |

[F] Jede Zeile hat genau einen Eintrag: Die Abbildung von Bewegungsform auf Bedeutung ist eine Funktion. Jede Spalte hat genau einen Eintrag: Die Abbildung ist injektiv. Die Form „Stillstand ohne offene Form“ ist keine Bedeutung. Sie tritt nur global auf (Pause, Erstarrung, statische Äquivalenz) und ist dann durch Chrome bzw. Quarantäne bezeichnet.

<div class="pb"></div>

# 19 Architektonische Akzeptanzkriterien

## 19.1 Gesetze LNP-13 … LNP-40

| Gesetz | Regel [G] | Prüfung |
|---|---|---|
| LNP-13 Vitalität als Zeichen | Dauerbewegung auf Zeichen bedeutet nur „Bestimmtheit vorhanden“; Amplitude = Funktion der Klasse | L11, Registertest |
| LNP-14 Inhalt ruht | Text, Glyphen, Zahlen, Balken, Brüche werden nie durch Vitalkanäle bewegt, skaliert oder in der Deckkraft verändert | L11, Bildaudit SI-01 |
| LNP-15 Positionsgesetz | Potentiale nur in Schalen ohne Skalenposition | L15 |
| LNP-16 Barriere als Projektion | Kein Träger überschreitet die Barriere, zu keinem Iterations- oder Animationszeitpunkt | Assertion |
| LNP-17 Ablesen in Ruhe | Mengenvergleich nur in ALIGN; dort keine Anziehung, Atem gedämpft bei Fokus | L15, Test |
| LNP-18 Phasenspreizung | Gleichphasigkeit nur in einer Komponente; sonst Δψ ≥ Δψ_perc oder Degradation | L13 |
| LNP-19 Membran-Invariante | Keine Membran ohne bewiesene Mitgliedschaft über alle Phasen | Assertion, L4 |
| LNP-20 Kontrast auf Pfaden | Text ≥ 4,5, Grafik ≥ 3,0 auf jedem animierten Pfad | L17 (Generator) |
| LNP-21 Pause | Ein Mechanismus friert alle Dauerbewegung | L18 |
| LNP-22 Sofortige Antwort | Antwortbeginn im selben Frame wie der Akt | Browser-Test |
| LNP-23 Bewegungsbudget | ≤ k_mov gleichzeitig bewegte Bedeutungsträger je Homotopiestufe | Frame-Audit |
| LNP-24 Valenzneutralität | Klasse unabhängig von TRUE/FALSE, MET/NOT_MET, TP/FN/FP | L20 |
| LNP-25 Herkunftsneutralität | Klasse unabhängig von DataOrigin | L19 |
| LNP-26 Eindeutige Bewegungsform | Bewegungsform → Bedeutung ist injektive Funktion (18.4) | Review, L16 |
| LNP-27 Stille statisch zuerst | Jede Stille ist auch statisch kodiert (Form, Glyphe, Wort, Schraffur) | Registertest |
| LNP-28 Ereignisvorrang | Ereignis blendet Vitalamplitude des Trägers aus | Frame-Audit |
| LNP-29 Organismuszeit | Eigene, einfrierbare Uhr; ∂Tick/∂τ = 0; FROZEN_TEST deterministisch | L14 |
| LNP-30 Planung statt Simulation | Kein Organismus-Skript pro Frame; Pläne je Commit oder Akt | Perf-Trace (keine rAF-Callbacks des Organismus) |
| LNP-31 Typografische Invarianz (v1.1.0) | Glyphenlauf, Umbruch, Zeilenhöhe und Breite jedes Texts sind unabhängig von Phase, Homotopie, Leistungsstufe und Betriebssystem; Schriftgröße ändert sich nur diskret (Token, Präsentationsskala); gebündelte Schriften mit metrik-angeglichener Ersatzschrift | L21 |
| LNP-32 Audit-Isolation (v1.1.0) | Jede automatisierte Prüfung schreibt worker-isoliert und liest Build-Artefakte nur lesend | L22 |
| LNP-33 Perzeptive Kanaldisjunktheit (v1.1.0) | Vitalität verändert kein semantisches Urteil; R-X1–R-X4 vorbeugend, Garner-Nachweis | L24, L26, PE-16/17 |
| LNP-34 Semantische Kontinuität (v1.1.0) | K1–K7 für jede Homotopie und jeden Zoomwechsel | L27 |
| LNP-35 Identitätserhaltung (v1.1.0) | ID(O) invariant über Schalen und Manifestationen; keine Rückstellung von Ψ | L25 |
| LNP-36 Raumtreue (v1.1.0) | Zeichen-, Regionen- und Slotebene (9.1) | L25 |
| LNP-37 Flächen-Membranzugehörigkeit (v1.1.0) | Membran nur bei gültiger Flächenbedingung | L23 |
| LNP-38 Stillsaum als harte Zone (v1.1.0) | Abstand lebender Träger zu Stille-Inseln ≥ s_q als Projektion | L23 |
| LNP-39 Rekursionsneutralität (v1.1.0) | Gedächtnislosigkeit, Symmetrie der Entscheidung, sichtbare Spur, sichtbares Ende (R1–R4) | Laufzeit-Assertion LF-20, PE-20 |
| LNP-40 Evaluationsbrücke (v1.1.0) | Abweichung nur als Server-Aussage, außerhalb der Barriere, getrennte Bänder ohne gemeinsame Fläche | L28 |

## 19.2 Linterregeln L11 … L28

| Regel | Prüft | Art | Gegenprobe (Fixture) |
|---|---|---|---|
| L11 | Ch_vit ∩ Ch_sem = ∅ je SEM; keine Vital-Animation auf Text- oder Inhaltsselektoren | Register + CSS-AST | Halo-Animation auf `.value` |
| L12 | keine Animation auf Abwesenheitsträgern, Fixzeichen, Stillsaum | CSS-AST + Laufzeit | Animation auf SEM-006 |
| L13 | gleicher Versatz ⇒ gleiche Komponente; Δψ-Abstand | Laufzeit (Testmodus) | zwei unverbundene Körper mit gleicher Phase |
| L14 | FROZEN_TEST bitgleich über zwei Läufe | Browser | Zeitabhängiger Wert im Testmodus |
| L15 | keine Potentialwirkung in ALIGN/CASCADE/SPIRAL | AST/Laufzeit | Fokusversatz in View 03 |
| L16 | Salienzbudget S_vit ≤ σ·Fläche; Bewegungsformtabelle vollständig | Laufzeit | übergroße Amplitude |
| L17 | Kontrastminimum auf Vitalpfaden | Generator | Halo-Leuchtdichte, die Text unter 4,5 drückt |
| L18 | Pause-Mechanismus vorhanden und wirksam | Browser | Animation, die Pause ignoriert |
| L19 | `determinacy` ohne Abhängigkeit von DataOrigin | Register/AST | Klasse aus Herkunft |
| L20 | `determinacy` valenzneutral | Register | TRUE V3, FALSE V2 |
| L21 | Text in Vital-, Homotopie- und Zoompfaden unskaliert und aufrecht; Ersatzschrift metrik-angeglichen; Messungen nach `document.fonts.ready` | CSS-AST + Browser | `transform: scale` auf Textträger |
| L22 | Prüfungen schreiben nur in eigene Artefaktpfade | Harness | zwei Worker, ein Pfad |
| L23 | Flächenbedingung je Membran; Stillsaum-Projektion | Laufzeit | Nichtmitglied-Fläche in Kontur; Träger im Saum |
| L24 | Halo achromatisch, Spalt g ≥ g_min, zentrische Atmung | Register + CSS | Halo in Raumfarbe |
| L25 | ID(O) vor/nach Wechsel gleich; Raumtreue je Keyframe | Laufzeit | Ψ-Rückstellung; Träger in fremder Region |
| L26 | keine monotone Phasenfolge über ≥ 3 Nachbarn entlang einer Sicht-Achse | Laufzeit | Laufwelle |
| L27 | K1–K7 im Frame-Audit | Browser | rotierter Wert in ORBIT |
| L28 | Evaluationsbrücke ohne Dreieck, Fläche, Summe, Client-Δ | AST + Bildaudit | Radar aus M01/M05/M11 |

## 19.3 Akzeptanzkriterien je Feld

| AC | Feld | Kriterium |
|---|---|---|
| AC-01 | LF-01 | TX26 grün; Relationsmenge je Sicht = Resolver-Menge; kein Zahlwert aus P in der Spec; Determinismus über alle Projektions-Snapshots |
| AC-02 | LF-02 | Tabelle vollständig über 38 SEM (+ Kandidaten), monoton, valenz- und herkunftsneutral |
| AC-03 | LF-03 | Pause ≤ 1 Frame; Baselines unverändert unter FROZEN_TEST; kein Token außerhalb seines Bandes |
| AC-04 | LF-04 | A = 0 für V0/VX; Amplitudenbudget; Quarantäne friert in 0 ms |
| AC-05 | LF-05 | L13 grün; Mindestabstand oder dokumentierte Degradation |
| AC-06 | LF-06 | alle bestehenden Motion-Audits grün; Statusübergang ohne Zwischenwert |
| AC-07 | LF-07 | bitgleiche Lagen über Engines; Barriere nie verletzt; L15 |
| AC-08 | LF-08 | Invariante je gerenderter Membran bewiesen |
| AC-09 | LF-09 | Invarianten ∀λ im Frame-Audit; k_mov |
| AC-10 | LF-10 | DOI wertfrei; Kanalbedeutung konstant |
| AC-11 | LF-11 | Kontrastbeweise für alle neuen Paare |
| AC-12 | LF-12 | L11; Inhaltsbereich bitgleich über vier Phasen |
| AC-13 | LF-13 | L12; statische Kodierung unverändert |
| AC-14 | LF-14 | Antwort ≤ 1 Frame; Siegel nur aus P |
| AC-15 | LF-15 | jede Regel mit Fixture-Gegenprobe |
| AC-16 | LF-16 | Budget auf Referenzhardware; Abstieg im Software-Renderer ohne Informationsverlust |
| AC-17 | LF-17 | jeder Parameter mit Herkunft und Status |
| AC-18 | LF-18 | LNP-01–40; Portale mit Objektkonstanz; keine neue API-Operation; statische Äquivalenz mit Aufgabenparität; Evaluationsbrücke nach LNP-40 |
| AC-19 | LF-19 | ID(O) invariant über alle Wechsel im Test; L25 grün |
| AC-20 | LF-20 | R1–R4 als Assertion grün; Grenzsignatur bei Abbruch gesetzt; Siegel symmetrisch |

## 19.4 Gesamtabnahme der Architektur (vor Implementierung)

| Kriterium | Erfüllt in diesem Dokument? |
|---|---|
| Jedes Feld mit 15 Punkten | ja (Kap. 6) |
| Kopplungsmatrix vollständig, Kreise aufgelöst | ja (Kap. 7) |
| Mathematik mit Parametertrennung | ja (Kap. 9) |
| Jede Bewegung mit Bedeutung, Band, statischer Äquivalenz | ja (Kap. 10) |
| Abbildung auf das Repository ohne neue Importkante | ja (Kap. 14) |
| Vertragsänderungen nur als F3-Kandidaten | ja (CR-ORG-01–03) |
| Prüfstand mit falsifizierbaren Hypothesen | ja (Kap. 17) |
| Wirkungen gemessen | **nein**, NOT_EXECUTED |

<div class="pb"></div>


# 20 Offene Kalibrierungsrelationen

## 20.1 Gemeinsame Architekturprinzipien

| Prinzip | IN-1 | IN-2 | Repository | Diese Architektur |
|---|---|---|---|---|
| Wert und Wissensstatus getrennt | LNP-06 | NP-01 | Register (Enums je Raum) | LF-02 |
| Abwesenheit hat Platz und Grund | LNP-02 | NP-02, NP-13 | SEM-006/007/008/009/012/022/024/031 | LF-13 |
| Kein Gesamtindex, Brüche sichtbar | LNP-07 | NP-04 | SEM-021, RationalMetric | unverändert |
| Bewegung braucht Rechtfertigung | LNP-01 | NP-07, DK-02 | 05.14 | LNP-13, LNP-26 |
| Kopplung nur deklariert | LNP-03 | DK-04 | Resolver (04.4), SEM-038 | LF-05, LNP-18 |
| Statische Äquivalenz | LNP-11 | — | Reduced Motion global | Φ_org = Φ_vit ⊗ Φ_sem |
| Quarantäne sofort | LNP-12 | — | MOT07 | unverändert |
| Kontrast garantiert | LNP-04 | — | Generator-Beweis | LNP-20 |

## 20.2 Komplementäre Prinzipien

| Prinzip | Stammt aus | Ergänzt |
|---|---|---|
| Vitalität als Zeichen (nicht nur Träger) | diese Architektur | IN-1 Zwei-Regime-Vitalität (Atem nur auf ΩL-1) |
| Gist im Betrachter | diese Architektur (aus TX26 und Ensemble-Wahrnehmung) | IN-1 LK-03 (Ordnungsparameter im System) |
| Membran-Invariante | diese Architektur | IN-1 Turing-Hülle (weiche Grenze ohne Garantie) |
| Positionsgesetz | diese Architektur (aus Cleveland & McGill) | IN-1 Kraftfelder |
| Organismuszeit, FROZEN_TEST | diese Architektur | Repository-Baselines |
| Pause als Pflicht | WCAG 2.2.2 | IN-1 LNP-11 |
| Eine Krümmungsfamilie | diese Architektur | IN-1 fünf getrennte Schalen |

**Umformulierung LK-03 (IN-1) [F].** IN-1 sagt, das visuelle System lese die Feldtextur als Ordnungsparameter, etwa als Anteil offener gegenüber bestimmten Zuständen. Hier wird daraus: Das System erzeugt die Einzelzeichen, und der Ordnungsparameter entsteht durch Ensemble-Wahrnehmung im Betrachter. Kein Programm rechnet ihn aus, kein Programm zeigt ihn als Zahl.

## 20.3 Formale Architekturkonflikte und eigene Lösungen

| KON | Konflikt | Seiten | Lösung dieser Architektur | Status |
|---|---|---|---|---|
| KON-01 | Kontinuierliches Leben vs. „Bewegung nur bei Änderung“ (NP-07) | IN-1 vs. IN-2 | NP-07 verallgemeinert: **jede** Bewegung bedeutet etwas. Atem bedeutet Präsenz gesicherten Zustands (LNP-13, LNP-26) | Vorschlag, DQ-01 |
| KON-02 | Organische Morphogenese vs. Gruppentreue | IN-1 | Membran-Invariante mit Beweis (9.6.3); Positionsgesetz | [F] gelöst; Wirkung OH-08 |
| KON-03 | Leben in Zeichen (IN-5) vs. keine Bewegung nahe Zeichen (v2.0.3 05.14) | IN-5 vs. R | Inhalt ruht, Halo lebt; Kanäle V, Φ (ADR-0009) | DQ-02 |
| KON-04 | „Deutlich wahrnehmbar in Ruhe“ (IN-5) vs. „sub-attentiv“ (IN-1) vs. „präattentive Stille“ (LH-02) | IN-5 vs. IN-1 | Amplitude so, dass Atem **gesehen**, aber nicht störend ist (PE-01, PE-06); Stille zuerst statisch, dynamisch erst über Sekunden (LNP-27, OH-02) | [O] Kalibrierung |
| KON-05 | Kuramoto aus Datenrelationen vs. Umgebung mit einem Bit | IN-1 vs. R 01.2a | Kopplung in neuen Feldern LF-05/08; B bleibt unverändert (VK-08) | [F] gelöst |
| KON-06 | Gist-Ordnungsparameter vs. Rechenverbot TX26 | IN-1 vs. R | Gist im Betrachter (NR-03) | [F] gelöst; Wirkung OH-05 |
| KON-07 | Lebendigkeit vs. FIXTURE-Herkunft (Live-Anmutung) | neu | Herkunftsneutralität, OriginBadge, OH-09 | [O] PE-15 |
| KON-08 | Präzisionsgewichtete Salienz vs. kein π im Vertrag | IN-1 vs. R | Ordnungsbedingung statt Π·ε (9.9); CR-ORG-03 langfristig | [F] Ersatz; [O] Vertrag |
| KON-09 | Kraftlayouts vs. deterministisches Layout TX33 | IN-1 vs. R | Gleichgewicht deterministisch mit IEEE-exakten Operationen; Standardlayout bleibt | [F] gelöst |
| KON-10 | Dauerbewegung vs. Baselines (TX29) | IN-5 vs. R | FROZEN_TEST, Halo = 1 im Test; Vitalität in eigenen Bildaudits | DQ-09 |
| KON-11 | Dauerbewegung vs. WCAG 2.2.2 | IN-5 vs. Norm | Pause (LNP-21) | [G] |
| KON-12 | Atemwelle vom Herz (radial) vs. Phasenspreizung | diese Architektur | Welle nur auf Dekor-Grund; Körper mit Golden-Spreizung | [F] entschieden (unten) |
| KON-13 | 60-Hz-Budget vs. gemessene p95 66,6 ms im Software-Renderer | IN-1 vs. R (U30) | Stufen VL3–VL0, Abstieg ohne Informationsverlust | [F]; [O] Referenzhardware |
| KON-14 | View 00 vs. elf ViewIds im Vertrag | IN-5 vs. R | CR-ORG-01 (F3) | DQ-04 |
| KON-15 | Schalenwechsel als Zustand vs. URL als einzige Sitzungsquelle | IN-5 vs. R | U_org im Prototyp; CR-ORG-02 | DQ-05 |
| KON-16 | Animation in der Analyse ist langsamer und fehleranfälliger (Q-N03) vs. lebender Organismus | E vs. IN-5 | Ablesen in Ruhe (LNP-17); Analyse in ALIGN | [F] |
| KON-17 | 120-ms-Resonanzwelle (IN-1 LC-03) vs. Phaseneinrasten ≈ 0,8 s | IN-1 vs. 9.4 | beides: SEM-038 sofort (120 ms) + Phase im Band Φ | [F] |
| KON-18 | „Alle Abwesenheitsklassen schraffiert“ (IN-1 LNP-02) vs. Register (N/A gepunktet leer, kein Muster; „keine Rekonstruktion zum Tick“ gepunktete Lücke) | IN-1 vs. R | Register bleibt maßgeblich. LNP-02 gilt für Stillstand universell, für Schraffur nur, wo das Register sie vorsieht | [F] |
| KON-19 | Kontinuierliche Unsicherheitsdämpfung (IN-1 LNP-09) vs. kategorialer Wissensstatus in CIRA | IN-1 vs. R | Klassenbasiert: V1 für Hypothese, V2 für Ableitung; keine stetige Größe | [F] |

**Entscheidung zu KON-12 (eigenständig).**

- Eine vom Herz ausgehende Atemwelle (Phase proportional zum Abstand vom Emblem) wäre ästhetisch stark. Sie würde aber zwei unverbundene Körper in gleichem Abstand gleichphasig machen. Das wäre spuriöse Kopplung.
- Die Welle gilt deshalb nur für den Dekor-Grund (DEC-04/08/09). Er trägt keine Aussage, also auch keine falsche.
- Die Körper atmen mit Golden-Spreizung. Der Mensch sieht damit beides: das Herz, von dem der Atem ausgeht, und Körper, deren Gleichtakt Kopplung bedeutet.

## 20.4 Eigenständige Lösungsvorschläge (Übersicht)

1. **Vitalität als redundantes drittes Zeichen der Bestimmtheit** (LF-02, LF-12, LNP-13).
2. **Zerlegung Φ_org = Φ_vit ⊗ Φ_sem** mit zeitkonstanter semantischer Projektion (9.1).
3. **Versklavung als Rendering:** ein Mastertakt, Versätze als negative Verzögerung, Pläne statt Simulation (9.3, LNP-30).
4. **Geschlossene Kuramoto-Lösung** für den Resonanzübergang, numerisch bestätigt (9.4.5).
5. **Golden-Spreizung mit Degradationsregel** für unverbundene Körper (9.4.3/9.4.4).
6. **Membran-Invariante** mit Beweis und Rückfall auf Rahmen (9.6.3).
7. **Krümmungsfamilie ρ_κ** für Sphäre, Ebene und Hyperbel in einer Homotopie (9.7.3).
8. **Positionsgesetz** und **Barriere als Projektion** (9.5).
9. **Ereignisvorrang** statt Überlagerung (LNP-28).
10. **Stillsaum** und die Unterscheidung von vier Arten des Stillstands (10.5).
11. **Gist im Betrachter** statt gerechneter Ordnungsparameter (NR-03).
12. **Herkunfts- und Valenzneutralität** (LNP-24/25).
13. **Kelch-Strom** als View-00-Grundform am Emblem statt am Graphen (Kap. 15).
14. **Spirale** für Zeit und Runden der Mensch-in-der-Schleife-Rekonstruktion (12.2).

## 20.5 Neu entstandene Architekturfelder

| IN-1 Feld | Hier | Erweiterung |
|---|---|---|
| EF-01 Bio-semiotische Homöostase | LF-04 | Regler mit τ_h, Energiebudget, Ereignisvorrang |
| EF-02 Homotopische Geometrie-Transformation | LF-09 | acht Schalen, Krümmungsfamilie, Biegung, Möbius, Voronoi |
| EF-03 Phasengekoppelte Resonanz | LF-05, LF-07 | geschlossene Form, Spreizung, Positionsgesetz |
| EF-04 Epistemische Stille | LF-13 | Saum, vier Arten des Stillstands, zeitliche Natur |
| EF-05 Synergetische Gist-Ordnungsparameter | LF-10 + NR-03 | Gist im Betrachter, DOI-Zoom |
| EF-06 Autopoietische Mensch-Feld-Membran | LF-14 | Perturbationsvertrag, Siegel aus AuthorityRecord |
| — | LF-01, LF-02, LF-03, LF-06, LF-08, LF-11, LF-12, LF-15, LF-16, LF-17, LF-18 | **neu:** Vertrag, Bestimmtheit, Uhr, Ereignis, beweisbare Membran, Licht, lebende Zeichen, Integrität, Stoffwechsel, Kalibrierung, View 00 |

## 20.6 Offene Forschungsdimensionen

| Nr | Dimension | Warum offen |
|---|---|---|
| OF-01 | Mitnahme der Atmung (Entrainment) des Menschen durch den Atem des Feldes | nicht geprüft (V); ethisch relevant |
| OF-02 | Individuelle Bewegungsempfindlichkeit, vestibuläre Reaktionen | Profile nötig; PE-12 |
| OF-03 | Kulturelle Lesart von Atem, Stille, Membran | nur Annahme |
| OF-04 | Multisensorik (Ton, Haptik) als Kanal für Präsenz | W2 (IN-2); Kapazitätsgrenze modalitätsübergreifend |
| OF-05 | Screenreader-Semantik eines lebenden Feldes | Vitalität redundant, aber Membran- und Kopplungsaussagen brauchen Text |
| OF-06 | Große Strukturen (> 1000 Träger) | Canvas/WebGL, Determinismus, Budget |
| OF-07 | Kalibrierung der Quellpräzision (Engine) | DEP-02, CR-ORG-03 |
| OF-08 | Lernkurve: Wird die Vitalitätssprache nach Tagen anders gelesen als in der ersten Minute? | Längsschnitt nötig |
| OF-09 | Gemeinsamer Fokus mehrerer Menschen (kollaborativ) | außerhalb des Vertrags |
| OF-10 | Projektor und große Räume: Schwellen bei Präsentation | Projektorprofil (R) + PE-01 im Raum |

## 20.7 Noch zu kalibrierende Parameter

| Parameter | Startwert | Herkunft des Startwerts | Experiment | Art |
|---|---|---|---|---|
| f_R | 0,0714 Hz (14 s) | `brand.breath` (R) | PE-01, PE-12 | perzeptiv |
| A_max | 4 % | IN-1 | PE-01, PE-06 | perzeptiv |
| v₁, v₂ | 0,35; 0,70 | Vorschlag | PE-02, PE-11 | perzeptiv |
| h_focus | 0,6 | MOT19 (R) | PE-03 | perzeptiv |
| h_path | 0,25 | Vorschlag | PE-07 | perzeptiv |
| K (Resonanz) | 3 s⁻¹ (≈ 0,8 s) | nachgerechnet | PE-10 | perzeptiv |
| Δψ_perc | 30° | Vorschlag | PE-04 | perzeptiv |
| δ_foc | 8 px | `space` (R) | PE-03 | perzeptiv |
| d_min | 48 px | Vorschlag | PE-05 | perzeptiv |
| α (Membranlücke) | 18° | Vorschlag | PE-05 | perzeptiv |
| s_q (Stillsaum) | 8 px | Vorschlag | PE-02 | perzeptiv |
| ζ₁, ζ₂ (Zoom) | offen | — | PE-09 | perzeptiv |
| k_mov | 4 | Pylyshyn & Storm (A) | PE-07 | perzeptiv |
| Homotopiedauer | 700 ms | Vorschlag | PE-07 | perzeptiv |
| σ (Salienzbudget) | 0,01 | Vorschlag | PE-06 | perzeptiv |
| E_max, N_anim | offen / 96 | Referenzhardware | Perf | Leistung |
| τ_h | 480 ms | `decor.yield` (R) | — | strukturell |
| Bänder E, 0 | 80–200 ms, 0 ms | R | — | strukturell |
| Spreizung, Dämpfung, Stufen | Golden, ζ = 1, 25/50/25 | [F] | — | strukturell |

## 20.8 Bearbeitung der Kalibrierpunkte CAL-01 … CAL-08 (IN-1)

| CAL | Frage (IN-1) | Position dieser Architektur |
|---|---|---|
| CAL-01 | Grundrespiration als nicht-semantische Trägerschicht? | **Abweichend:** Die Grundrespiration auf Zeichen ist semantisch (Präsenz gesicherten Zustands) und redundant. Auf dem Dekor-Grund bleibt sie nicht-semantisch. Startwerte 14 s und 4 %, PE-01 |
| CAL-02 | Verstärkt 0-Hz-Stille die Abwesenheitserkennung? | wahrscheinlich nur zeitabhängig (OH-02); Stille ist zuerst statisch kodiert |
| CAL-03 | Drei Achsen auf CIRA-Verträge | erledigt in LF-02 (Tabelle). Befund: Für CIRA sind die Achsen getrennte Enums je Raum. Evidenz Ev hat in R eine Feinstruktur über EpistemicClass |
| CAL-04 | Reichen Linter-Abstandsregeln oder ist E05 vor Release zwingend? | Für Membranen reicht der Beweis (Invariante) für die **Mittelpunkte**. Für wahrgenommene Gruppen (Konturen, Nähe) bleibt PE-05 nötig. Vorschlag: vor Freigabe von View 00 durchführen, für Sichten 01–11 nicht zwingend |
| CAL-05 | Minimale Phasendifferenz gegen spuriöse Synchronität | Startwert 30°, Golden-Spreizung bis 8 Körper, Degradation darüber; PE-04 |
| CAL-06 | Welche Schalenpaare nützen CIRA? | ALIGN ↔ CASCADE (bestehend), ALIGN ↔ HYPER (Topologie), CALYX ↔ CELL (View 00), ALIGN ↔ SPIRAL (Zeit); SPHERE nur experimentell |
| CAL-07 | Barrierefreiheit, Multisensorik | Pause, statische Äquivalenz, Tastatur, Screenreader-Gruppen (15.18); Multisensorik offen (OF-04) |
| CAL-08 | Mindestprotokoll gegen unkalibrierte Salienz | In CIRA gibt es kein π. Salienz folgt der Ordnungsbedingung (9.9). Ein künftiges π bräuchte Herkunft und Kalibrierungsnachweis im Vertrag (CR-ORG-03) |

## 20.9 Neue Kalibrierpunkte aus der Kopplung mit dem Repository

| CAL | Gegenstand | Vorschlag |
|---|---|---|
| CAL-09 | Kanäle V und Φ als Revision von v2.0.3 05.14 | ADR-0009 annehmen |
| CAL-10 | Baselines unter FROZEN_TEST | Halo = 1 im Testmodus |
| CAL-11 | Leistungsstufen und Standard bei unbekannter Hardware | Start in VL3, Abstieg nach 120 Frames (bestehendes Muster) |
| CAL-12 | View 00 im Vertrag | CR-ORG-01 |
| CAL-13 | Schale in der URL | erst Prototyp mit U_org, dann CR-ORG-02 bei Bedarf |
| CAL-14 | Präzision | keine GUI-Simulation von π; CR-ORG-03 nur mit Engine-Kalibrierung |
| CAL-15 | Gist im Betrachter | annehmen; OH-05 prüft |
| CAL-16 | `network.pulse` 9 s über Band R; `ambient.drift` 36 s darunter | Puls auf 14 s (gleicher Takt) oder 28 s; Drift bleibt atmosphärisch |
| CAL-17 | Pause-Schalter | Zone A, Terme EN/DE, eine Taste |
| CAL-18 | zeitabhängige Stille | LH-02 umformulieren (OH-02) |
| CAL-19 | Atemwelle vom Herz | nur Dekor-Grund (KON-12) |
| CAL-20 | Herkunft und Valenz | Neutralität als Gesetz; PE-15 |
| CAL-21 | v₁ für Hypothese | 0,35 und offene Kontur; Alternative: V0 (still) für Hypothesen — DQ-11 |
| CAL-22 | SEM-039 nötig oder Kanal von SEM-038? | Vorschlag: eigenes SEM, weil „gehört zu einer Kopplungskomponente“ ohne Fokus eine eigene Aussage ist (TX22-Logik wie bei SEM-038) |
| CAL-23 | Membranfarbe | `ink.secondary` + Raum-Tint nur bei raumreinen Gruppen |
| CAL-24 | Ladezeit View 00 (sieben Projektionen) | PE-13; sonst M3/M4 mit weniger Projektionen |
| CAL-25 | Äquivalenzgrenzen der Annahmekriterien | Vorab-Festlegung vor dem Prüfstand |
| CAL-26 | Referenzmanifestation | M1 Kelch-Strom; M2 als Alternative für Barriere-Verständnis (OH-15) |

## 20.10 Entscheidungsfragen für die Vier-System-Kalibrierung

| DQ | Frage | Optionen | Empfehlung dieser Architektur | Stand v1.2.0 |
|---|---|---|---|---|
| DQ-01 | Ist Vitalität ein Zeichen der Bestimmtheit (LNP-13)? | (a) ja, redundantes Zeichen · (b) nein, nur Trägerschicht (IN-1) | (a) | **beschlossen** (Freeze v1.2.0) |
| DQ-02 | ADR-0009: Kanäle V und Φ als Revision des Freeze-Gesetzes 05.14? | (a) annehmen · (b) ablehnen → nur Dekor-Atem | (a) | **beschlossen** (Freeze v1.2.0) |
| DQ-03 | Mastertakt 14 s? | (a) 14 s (bestehend) · (b) 10 s · (c) 20 s | (a), PE-01 | **beschlossen** (Freeze v1.2.0) |
| DQ-04 | CR-ORG-01 (View 00 im Vertrag) eröffnen? | (a) ja · (b) View 00 nur als Prüfstandsseite außerhalb der App | (a) nach Prüfstand-Vorlauf | **beschlossen** (Freeze v1.2.0) |
| DQ-05 | Schale in der URL (CR-ORG-02)? | (a) ja · (b) flüchtig | (b) im ersten Schritt | **beschlossen** (Freeze v1.2.0) |
| DQ-06 | Referenzmanifestation | M1 · M2 · M3 | M1 | **beschlossen** (Freeze v1.2.0) |
| DQ-07 | Harmonisierung `network.pulse` | 14 s · 28 s · entfernen | 14 s | **beschlossen** (Freeze v1.2.0) |
| DQ-08 | Reihenfolge | (a) Prüfstand vor Umsetzung · (b) Umsetzung VL1 (nur Ereignis/Phase) zuerst, VL3 nach Prüfstand | (b) | **beschlossen** (Freeze v1.2.0) |
| DQ-09 | Halo im Testmodus | 1 (keine Baseline betroffen) · Phase 0 | 1 | **beschlossen** (Freeze v1.2.0) |
| DQ-10 | SEM-039 und SEM-040 aufnehmen | ja · nein | ja | **beschlossen** (Freeze v1.2.0) |
| DQ-11 | Hypothesen lebendig (V1) oder still (V0)? | V1 · V0 | V1 mit offener Kontur; PE-11 entscheidet | **beschlossen** (Freeze v1.2.0) |
| DQ-12 | Gewebe-Grund DEC-09 (Gray-Scott, Build-Zeit) | ja · nein | ja, nur View 00 | **beschlossen** (Freeze v1.2.0) |


DQ-13 bis DQ-19 aus der ersten Kalibrierungsrunde stehen in Kap. 21.9. Alle 19 Beschlüsse sind im Beschlussregister 22.2 zusammengefasst.

<div class="pb"></div>



# 21 Konsolidierung der Vier-System-Kalibrierung (v1.1.0)

Dieses Kapitel nimmt die Kalibrierungsrückgaben von Gemini (IN-6) und GPT (IN-7) auf. Es prüft jeden Punkt gegen das Repository und gegen die Gesetze von v1.0.0, entwickelt die Architektur daraus weiter und trägt die Ergebnisse in die Kapitel 5–20 ein (Änderungsprotokoll 00.6).

## 21.1 Eingang

| Quelle | Inhalt | Form |
|---|---|---|
| IN-6 Gemini | Gesamtbewertung; Votum zu DQ-01 bis DQ-12; vier Schärfungen G-1 bis G-4 | Rückgabetext, vollständig gelesen |
| IN-7 GPT | Zustimmung zur Grundarchitektur; Votum zu DQ-01 bis DQ-12 „grundsätzlich wie Gemini“; fünf neue Relationen GPT-01 bis GPT-05 | Kurzfassung in der Nachricht des Systemarchitekten; eine ausführliche GPT-Rückgabe lag nicht vor |

Die GPT-Relationen lagen zunächst nur als Überschriften vor. Ihre Ausarbeitung in 21.4 ist Claudes Lesart. GPT hat sie in der Freeze-Runde vollständig bestätigt (DQ-13).

## 21.2 Beschlusslage DQ-01 bis DQ-12

| DQ | Gegenstand | Claude v1.0.0 | Gemini | GPT | Stand v1.1.0 |
|---|---|---|---|---|---|
| DQ-01 | Vitalität als Zeichen | (a) | (a) | wie Gemini | **übereinstimmend (a)** |
| DQ-02 | ADR-0009, Kanäle V und Φ | (a) | (a) | wie Gemini | **übereinstimmend (a)** |
| DQ-03 | Mastertakt 14 s | (a) | (a) | wie Gemini | **übereinstimmend 14 s** |
| DQ-04 | CR-ORG-01 View 00 | (a) nach Prüfstand-Vorlauf | (a) nach Prüfstand auf Experimentier-Branch | wie Gemini | **übereinstimmend**, Präzisierung 21.6 |
| DQ-05 | Schale in der URL | (b) | (b) | wie Gemini | **übereinstimmend (b)** |
| DQ-06 | Referenzmanifestation | M1 | M1 | wie Gemini | **übereinstimmend M1** |
| DQ-07 | `network.pulse` | 14 s | 14 s | wie Gemini | **übereinstimmend 14 s** |
| DQ-08 | Reihenfolge | (b) VL1 zuerst | (b) | wie Gemini | **übereinstimmend (b)** |
| DQ-09 | Halo im Testmodus | 1 | 1 | wie Gemini | **übereinstimmend 1** |
| DQ-10 | SEM-039, SEM-040 | ja | ja | wie Gemini | **übereinstimmend ja** |
| DQ-11 | Hypothesen V1 | V1 | V1 (0,35) | wie Gemini | **übereinstimmend V1** |
| DQ-12 | DEC-09 Gewebe-Grund | ja | ja, < 120 KiB | wie Gemini | **übereinstimmend ja** |

Drei Systeme stimmten in v1.1.0 in allen zwölf Fragen überein. Mit dem Freeze hat der Systemarchitekt sie bestätigt; sie sind **beschlossen** (Beschlussregister 22.2).

## 21.3 Gemini-Schärfungen: Prüfung und Integration

### 21.3.1 G-1 Δ-Differenzraum in View 00 → **Evaluationsbrücke**

**Vorschlag (IN-6).** Die strukturelle Abweichung zwischen Ω_A und Ω_R soll in View 00 eine eigene geometrische Spannungszone bekommen: Abweichungsnaht SEM-035 und ein Metrikband M01–M11 in ALIGN. Das „Spannungsdreieck“ Distance (M01), Coverage (M05), Accuracy (M11) soll ohne Gesamtscore lesbar bleiben.

**Prüfung gegen das Repository [R].**

| Befund | Quelle |
|---|---|
| M01 „Reconstruction Distance“, Ziel 0, Nenner W(D_det) | `backend/app/metrics/definitions.py` |
| M05 „Reconstruction Coverage“, Ziel 1, Bruch W(D_det)/W(D_ref) | ebenda |
| M11 „Reconstruction Accuracy“, Ziel 1, Nenner W(D_det) | ebenda |
| SEM-035 bindet das Server-Flag `AttributeMembership.delta`; Ausschluss „never computed on the client“ | `cira.semiontics.yaml` |
| SEM-021: nie ohne n/d, nie Gesamtindex | ebenda |
| Die Barriere trennt F03 von F05. Die Bewertung F06 liest dagegen A und R; das ist erlaubt (verbotene Kopplungen nur F03/F06/F07 → F05) | `contracts/coupling_matrix.json` |

**Bewertung.** Der Kern ist richtig und schließt eine Lücke von v1.0.0: Die Abweichung zwischen Ist und Rekonstruktion ist **die** Ergebnisaussage von CIRA, und M1 zeigte sie nur bei Fokus. Zwei Teile übernehme ich nicht wörtlich:

1. **Kein Dreieck als Geometrie.** Ein Dreieck, dessen Ecken drei Metriken tragen, hat eine Fläche. Die Fläche wird als Gesamtgröße gelesen, und das ist ein impliziter Gesamtindex (LNP-07, SEM-021). Dazu haben die drei Metriken verschiedene Zielrichtungen (M01 → 0, M05 und M11 → 1). Ein Dreieck würde sie still normalisieren (IN-2 H15). Die drei Metriken stehen deshalb als **drei getrennte, gleich ausgerichtete Bänder** mit eigener Zielmarke, ohne verbindende Linie und ohne Fläche.
2. **Kein Δ aus dem Client.** Abweichungen werden nur dort gezeigt, wo der Server sie liefert: das Flag hinter SEM-035 je Attribut und die Metrikbrüche aus F06.

**Integration: Evaluationsbrücke (neu in Kap. 15.20).**

- **Ort.** Ein Band **außerhalb** des äußeren Endes der Barrierewand, also über der Wand zwischen den Lappen Ω_A und Ω_R und in Höhe der Stufe EVALUATION. Die Lage ist selbst eine Aussage: Nur die Bewertung sieht beide Seiten, und sie tut es von außen, nicht durch die Wand hindurch.
- **Inhalt.**
  - drei RationalMetric-Bänder M01, M05, M11 in ALIGN, mit sichtbarem Bruch n/d und Zielrichtung;
  - die gemeinsame Basis von M01 und M11 (Nenner W(D_det)) als Klammer zwischen diesen beiden Bändern (IN-2 CM4);
  - für jedes Attribut mit Server-Flag eine Abweichungsnaht SEM-035 an den A- und R-Zellen;
  - im Fokus zusätzlich SEM-038 von der Naht zur Brücke.
- **Undefiniert.** Ist eine Metrik UNDEFINED, steht dort SEM-022 mit Grund, still.
- **Lebendigkeit.** Die Bandrahmen atmen (V3). Brüche und Balken bewegen sich nie (MOT09 bleibt strikt). Nähte sind Fixzeichen (VX).
- **Portal.** Die Brücke führt nach View 09 (Metriken), eine Naht nach View 03 (Zustandsraster).

[G] **LNP-40 Evaluationsbrücke.** Abweichung erscheint nur als Server-Aussage (SEM-035, F06-Brüche), außerhalb der Barriere, in getrennten Bändern ohne gemeinsame Fläche, Linie oder Skalierung. Prüfung: L28.

### 21.3.2 G-2 Stillsaum als harte Zone im Potentialfeld

**Vorschlag (IN-6).** Der Stillsaum s_q soll in LF-07 als harte Abstoßungszone gelten, damit lebende Nachbarn Stille-Inseln nicht einschnüren.

**Bewertung.** Richtig, und eine echte Lücke in v1.0.0: Der Saum sperrte dort nur Vitalkanäle, nicht Lagen. Ich setze ihn aber nicht als Abstoßungs**kraft**, sondern wie die Barriere als **Projektion** (9.5.2). Eine Kraft kann bei großen Gegenkräften überschritten werden, eine Projektion nicht.

[G] **LNP-38 Stillsaum als harte Zone.** In jeder Schale mit Potentialen gilt für alle Iterations- und Animationsschritte: Der Abstand jedes lebenden Trägers zur Kontur einer Stille-Insel ist mindestens s_q. Nach jedem Schritt wird projiziert. Zusätzlich behält die Insel ihre reservierte Fläche (Stärke S3) unabhängig von Nachbarkräften. Prüfung: L23.

### 21.3.3 G-3 Typografische Invarianz und Audit-Isolation

**Vorschlag (IN-6).** LNP-31: Webfonts (IBM Plex Sans / IBM Plex Mono) metrik-gelockt mit `font-display: block` und kalibrierten Fallback-Metriken. LNP-32: Prüfungen schreiben in worker-isolierte Artefaktpfade. Begründung: „jüngste Gate-Befunde GAP-01 und GAP-02“.

**Prüfung [R].**

| Punkt | Befund |
|---|---|
| Schriften | CIRA nutzt **IBM Plex Sans** (400, 600) und **DejaVu Mono**, nicht IBM Plex Mono. Beide werden lokal gebündelt (`@fontsource`, Import in `frontend/src/main.tsx`), ohne Netzwerkabruf |
| `font-display` | Die gebündelten Schriftdefinitionen setzen `swap` (`@fontsource/ibm-plex-sans/index.css`) |
| GAP-01/GAP-02 | Im Repository bezeichnen DS-GAP-01 und DS-GAP-02 die Operator-/Σ-Divergenz und den Phasengate-Modus (Paket v1.0.2, G30/G31), keine Schrift- oder Prüfbefunde. Die von Gemini genannten Befunde sind hier nicht auffindbar |

**Bewertung.** Beide Gesetze sind in der Sache richtig und übernommen. Die Begründung über GAP-01/02 kann ich nicht nachvollziehen; ihre Quelle ist zu benennen (DQ-14).

- **LNP-31 nehme ich mit einer Änderung auf.** `font-display: block` macht Text bis zum Laden unsichtbar. Für eine Anwendung, die Zustände zeigt, ist unsichtbarer Text schlechter als ein kurzer Wechsel der Schrift. Weil die Schriften lokal gebündelt sind, ist die Wechselphase sehr kurz. Ich lege die Invarianz deshalb anders fest:
  - App: `swap` bleibt, aber mit einer **metrik-angeglichenen Ersatzschrift** (`size-adjust`, `ascent-override`, `descent-override`, `line-gap-override` auf einer lokalen Ersatzfläche). Ein Wechsel ändert dann weder Zeilenumbruch noch Höhe.
  - Prüfungen: Messung und Bildvergleich erst nach `document.fonts.ready`.
- **LNP-31 wird außerdem erweitert** um die typografische Invarianz aus GPT-05 (21.4.5): über Phasen, Schalen, Zoom und Präsentationsskala.
- **LNP-32 gehört zum Integritätsfeld LF-15.** Es ist ein Gesetz der Prüfinfrastruktur, nicht der Oberfläche; ich übernehme es unverändert.

[G] **LNP-31 Typografische Invarianz.** Siehe 21.4.5. Prüfung: L21.

[G] **LNP-32 Audit-Isolation.** Jede automatisierte Wahrnehmungs-, Bewegungs-, Leistungs- und Browserprüfung schreibt in einen eigenen, worker-isolierten Artefaktpfad und liest Build-Artefakte nur lesend. Parallele Prüfungen können ihre Eingaben nicht verändern. Prüfung: L22.

### 21.3.4 G-4 Paarweise Disjunktheit der Zustandsräume → **Raumtreue**

**Vorschlag (IN-6).** Φ(Ω_A) ∩ Φ(Ω_O) = Φ(Ω_A) ∩ Φ(Ω_R) = Φ(Ω_O) ∩ Φ(Ω_R) = ∅ über alle Homotopiestufen.

**Bewertung.** Die Absicht ist richtig: Die drei Räume dürfen nie verschmelzen. Als **Flächen**-Disjunktheit gilt die Formel aber nicht in allen Schalen. In der Topologie (View 02, HYPER) trägt **jeder Knoten** ein Triplett aus A-, O- und R-Slot (NodeTriplet). Dort liegen die drei Räume auf engstem Raum zusammen, und das ist gewollt. Ich zerlege die Forderung deshalb in drei Ebenen:

| Ebene | Forderung | Gilt in |
|---|---|---|
| Zeichenebene | Jedes Zeichen gehört genau einem Raum. Die Raumkodierung (Farbe `space.*`, Silhouette scharf/gefast/achteckig) wird nie geteilt und nie interpoliert, auch nicht während einer Homotopie | allen Schalen, ∀λ |
| Regionenebene | Die Regionen der Räume sind paarweise disjunkt und durch eine stetig bewegte Trennlinie geschieden | Schalen, in denen ein Raum eine Region ist: CALYX, M2, Spalten in ALIGN, CELL (raumweise) |
| Slotebene | Die Reihenfolge A → O → R innerhalb eines Tripletts ist fest (Polarität NV-06) | Knotenschalen: Topologie, HYPER, Z1 in View 00 |

[F] **Konstruktion für die Regionenebene.**

- Seien h_AO, h_OR, h_AR die Trennlinien in Quell- und Zielschale.
- Während der Homotopie werden sie stetig interpoliert (Winkel und Abstand linear in λ).
- Jede Lage wird nach jedem Keyframe in das Halbebenen-Gebiet ihres Raums projiziert.
- Weil die Projektion in jeder Stufe gilt, ist die Disjunktheit für alle λ eine Invariante, nicht nur ein Endzustand.

[G] **LNP-36 Raumtreue.** Zeichenebene immer; Regionenebene in Regionenschalen für alle λ (Projektion); Slotebene in Knotenschalen. Prüfung: L25.

## 21.4 GPT-Relationen, ausgearbeitet

### 21.4.1 GPT-01 Perzeptive Kanaldisjunktheit

**Problem [F].** v1.0.0 sichert Ch_sem ∩ Ch_vit = ∅ mathematisch. Wahrnehmung ist aber nicht kanalweise getrennt. Vier Übersprechwege sind bekannt (V) und für den lebenden Halo einschlägig:

| Übersprechen | Mechanismus (V) | Risiko für CIRA |
|---|---|---|
| X1 Größe | Ein atmender Halo kann den Inhalt größer oder kleiner wirken lassen | Größe trägt in CIRA Gewicht (Slots, View 00) |
| X2 Helligkeit/Farbe | Simultankontrast: Leuchtdichteänderung des Umfelds verschiebt wahrgenommene Helligkeit und Farbe des Inhalts | Raumfarben, `eval.violation` |
| X3 Induzierte Bewegung | Ein bewegter Rahmen lässt einen ruhenden Inhalt bewegt erscheinen | Inhalt soll ruhen (LNP-14) |
| X4 Scheinbewegung zwischen Nachbarn | Phasenversetzte Nachbarn können als Welle mit Richtung gelesen werden | Richtung ist in CIRA reserviert (Pfeile, SEM-037) |

**Formale Fassung [F].** Für eine semantische Urteilsgröße J (z. B. Raum, Status, Wertvergleich) und den Vektor ν der Vitalparameter (Phase, Amplitude, Leuchtdichte) heißt ein Zeichen **perzeptiv disjunkt**, wenn das Urteil von ν bedingt unabhängig ist:

```text
P(J | s, ν) = P(J | s)    für alle ν im zulässigen Bereich 𝒩
Messung (Garner-Logik, IN-2 E04): Interferenz I_J = RT(J | ν variiert) − RT(J | ν fest);  Fehlerrate analog
Forderung: I_J und ΔFehler liegen innerhalb einer vorab festgelegten Äquivalenzgrenze
```

**Konstruktionsregeln (vorbeugend, vor jeder Messung) [G].**

| Regel | Gegen | Festlegung |
|---|---|---|
| R-X1 Abstand | X1, X3 | Zwischen Inhaltskante und Halo liegt ein ruhiger Spalt g ≥ g_min (Startwert 3 px). Die Halo-Skalierung wirkt nur außerhalb dieses Spalts |
| R-X2 Neutraler Halo | X2 | Halos sind achromatisch (`ink.secondary` bzw. `brand.core` auf Grund), nie in Raum- oder Bewertungsfarbe. Ihre Leuchtdichteänderung bleibt unter ΔL_vit; der Generator beweist, dass das Kontrastpaar Inhalt/Grund dabei konstant bleibt |
| R-X3 Mittige Atmung | X3 | Die Atmung ist zentrisch. Der Schwerpunkt des Halos bewegt sich nicht; es gibt keine Translation |
| R-X4 Keine Wellen | X4 | Entlang keiner räumlichen Linie bilden drei oder mehr benachbarte Körper eine monoton steigende oder fallende Phasenfolge, denn das wäre eine Laufwelle mit Richtung. Die Golden-Spreizung vergibt Ränge nach Id, nicht nach Lage. L26 prüft die Lage zusätzlich; bei einem Befund werden zwei Komponentenränge getauscht (KR-07) |

[G] **LNP-33 Perzeptive Kanaldisjunktheit.** Vitalität darf kein semantisches Urteil verändern. Vorbeugend gelten R-X1 bis R-X4, nachweisend PE-16 und PE-17. Prüfung: L24, L26.

### 21.4.2 GPT-02 Vollständige semantische Kontinuität bei Transformationen

**Problem [F].** LF-09 sichert, dass Werte, Status und Id über die Homotopie konstant **sind**. GPT-02 verlangt, dass sie auch **lesbar** bleiben: Ein Wert, der während einer Biegung rotiert, gestaucht oder verdeckt wird, ist für den Moment semantisch unterbrochen.

**Formale Fassung [F].** Für jeden Träger s, jede semantische Kanalausprägung c ∈ Ch_sem und jedes λ ∈ [0, 1]:

```text
(K1) Konstanz      φ_c(s, λ) = φ_c(s)                          für c ≠ Position
(K2) Aufrechtheit  Textwinkel(s, λ) = 0                          (Gegenrotation in ORBIT, SPIRAL, CALYX)
(K3) Größe         Schriftgröße(s, λ) = konstant, aus Token      (keine Skalierung von Text während der Homotopie)
(K4) Sichtbarkeit  Sichtanteil(s, λ) ≥ v_min                    (Verdeckung durch andere Träger begrenzt)
(K5) Bindung       Endpunkte deklarierter Linien folgen ihren Trägern stetig (keine losen Linien)
(K6) Geschwindigkeit |dx_s/dt| ≤ v_read  in Stufe 2 für Träger mit sichtbarem Text
(K7) Lesefenster   Stufe 3 endet, bevor die Atmung wieder einsetzt (h_path → 1 erst nach dem Einrasten)
```

[F, nachgerechnet C3] **Biegung ALIGN → ORBIT.**

- Beispiel: 12 Träger im Abstand 60 px auf einem Streifen der Länge 720 px.
- Der kleinste Nachbarabstand fällt über λ monoton von 60,0 px auf die Sehne 59,32 px des Rings (Radius 114,6 px).
- Er unterschreitet damit nie die Sehne. Die Kollisionsfreiheit gilt deshalb für alle λ, wenn die Sehne d_min erfüllt.
- Für d_min = 48 px und n = 12 braucht der Ring mindestens den Radius 92,7 px (R ≥ d_min / (2 sin(π/n))).

[G] **LNP-34 Semantische Kontinuität.** K1–K7 gelten für jede Homotopie und jeden Zoomwechsel. Prüfung: L27 im Frame-Audit.

### 21.4.3 GPT-03 Erhaltung der organismischen Gesamtidentität

**Problem [F].** Acht Schalen und fünf Manifestationen sind acht Gestalten desselben Organismus. Wird er in jeder Gestalt als **derselbe** erkannt? Das verlangt eine Identität, die formal festliegt und in jeder Gestalt sichtbar bleibt.

**Identitätssignatur [F].**

```text
ID(O) = ⟨ Herz, Ψ, Palette, Silhouetten, Klassenabbildung K, Kopplungsgraph G_R (bis auf Isomorphie), Komponentenphasen ψ_c, Siegelmenge, Barriere ⟩
Invariante:   ID(O_S) = ID(O_S′)   für alle Schalen S, S′ und alle Manifestationen M1–M5
```

| Bestandteil | Warum invariant | Sichtbar als |
|---|---|---|
| Herz | `stageAnchor` hängt nur von der Bühne ab (R) | Emblem am selben Ort in jeder Gestalt |
| Ψ | eine Uhr; ein Schalenwechsel setzt sie **nicht** zurück | Atem läuft ohne Sprung durch jeden Übergang |
| Palette, Silhouetten | Register | gleiche Raumfarben und -formen |
| K | Tabelle, schalenunabhängig | gleiche Lebendigkeit je Zeichen |
| G_R, ψ_c | Ränge nach Id, nicht nach Lage | dieselben Körper atmen in jeder Gestalt gemeinsam |
| Siegel, Barriere | Fixzeichen | dieselben ruhigen Marken |

[F] Kategorial: Die Einbettungen e_S sind Funktoren derselben Strukturkategorie 𝒟 in die Wahrnehmungskategorie. Die Homotopie H zwischen e_S und e_S′ ist eine **natürliche Transformation**, deren Komponenten nur die Lage ändern. ID ist das, was jede solche natürliche Transformation festlässt.

[G] **LNP-35 Identitätserhaltung.** Kein Schalen- oder Manifestationswechsel ändert ID(O). Die Uhr läuft durch, und die Phasen bleiben. Prüfung: L25 (Identitätsvergleich vor/nach jedem Wechsel im Test).

**Neues Feld LF-19 Identitätsfeld** (Kap. 5.2): berechnet ID(O) beim Commit und prüft sie vor und nach jedem Wechsel. Es erzeugt nichts Sichtbares.

### 21.4.4 GPT-04 Rekursive neurovisuelle Mensch-System-Symbiose

**Problem [F].** Mensch und Organismus bilden über die Runden der Rekonstruktion eine Schleife:

```text
P_{n+1} = Engine(P_n, D_n)                 (extern, Backend; Entscheidungen D_n als AuthorityRecords)
O_n     = Plan(P_n, Q_n, U_org, Env, τ)    (Organismus)
A_n     = Aufmerksamkeit/Urteil des Menschen unter O_n   (nicht modelliert, nicht gemessen im Betrieb)
D_n     = Entscheidung(A_n)
```

Eine rekursive Schleife kann sich verstärken. Wenn die Darstellung freigegebene Hypothesen von Runde zu Runde auffälliger macht, wächst Überverlass (Automationsbias, Ü). Die Symbiose muss deshalb so gebaut sein, dass der Organismus die Schleife **nicht verstärkt** und trotzdem die Geschichte sichtbar hält.

**Vier Rekursionsgesetze [G] (zusammen LNP-39).**

| Gesetz | Inhalt | Wirkung |
|---|---|---|
| R1 Gedächtnislosigkeit der Darstellung | Lebendigkeit, Salienz und Lage eines Zeichens hängen nur von seinem aktuellen Status ab, nie davon, wie oft ähnliche Hypothesen früher freigegeben wurden | kein Verstärkungspfad über die Darstellung |
| R2 Symmetrie der Entscheidung | Zustimmung und Ablehnung erzeugen gleich auffällige Siegel; keine Option ist vorhervorgehoben | kein Anstoßen (Nudging) |
| R3 Sichtbare Spur | Jede Runde bleibt als Stufe der Spirale (SPIRAL) bzw. Kaskade lesbar, mit ihren Siegeln | Geschichte ohne Verstärkung |
| R4 Sichtbares Ende | Endet die Rekonstruktion, weil nichts mehr rekonstruierbar ist, setzt das Feld die Grenzsignatur (IN-2 NP-13); kein stilles Aufhören | „wir halluzinieren nicht“ wird sichtbar |

**Was die Symbiose bewusst nicht tut [G].**

- Sie liest keine Blickdaten und keine Verweildauer.
- Sie lernt nicht aus dem Verhalten des Menschen.
- Sie passt sich nur an **deklarierte** Perturbationen an (LF-14).

Eine Oberfläche, die aus der Aufmerksamkeit des Menschen lernt, wo sie ihn hinlenkt, wäre Lenkung ohne Vertrag.

[O] Eine sichtbare „Lesespur“ (schon geöffnete Zeichen) würde die Arbeit über Runden erleichtern, kann aber Anker setzen (IN-2 H13). Sie bleibt Forschungsfrage (DQ-15, PE-20).

**Neues Feld LF-20 Rundenfeld** (Kap. 5.2): führt Runden, Siegelspur und Grenzsignatur aus P zusammen (nur Auswahl); speist SPIRAL und Kaskade; prüft R1/R2 als Laufzeit-Assertion.

### 21.4.5 GPT-05 Mathematische Präzisierungen

**(a) Phasenrelationen.** Phasen leben auf dem Kreis S¹. Abstand und Zeitversatz sind:

```text
d_S¹(ψ₁, ψ₂) = min(|ψ₁ − ψ₂| mod 2π, 2π − |ψ₁ − ψ₂| mod 2π)        Zeitversatz Δt = d_S¹ / (2π f_R)
gleichphasig  ⇔ d_S¹ < ε_lock      (ε_lock = 0,05 rad ⇔ 111 ms bei f_R = 1/14 Hz; nachgerechnet C2)
gespreizt     ⇔ d_S¹ ≥ Δψ_perc     (30° ⇔ 1,17 s; nachgerechnet C2)
verboten      ⇔ ε_lock ≤ d_S¹ < Δψ_perc  zwischen zwei Körpern im Ruhezustand  (Zwischenzone: weder klar gekoppelt noch klar getrennt)
```

Die **Zwischenzone** ist neu. In Ruhe darf kein Körperpaar dort liegen. Während eines Resonanzübergangs (Band Φ) wird sie durchlaufen, und das ist dort zulässig.

**(b) Membranzugehörigkeit vollständiger Zeichenflächen.** v1.0.0 bewies Mitgliedschaft nur für die **Mittelpunkte**. Ein Zeichen ist aber eine Fläche. Mit der Lipschitz-Schranke der impliziten Funktion

```text
|∇G_σ| ≤ 1/(σ√e)     ⇒    |∇f_H| ≤ L_H = (|H| + λ·|N_H|) / (σ√e)      (N_H: berücksichtigte Nichtmitglieder)
r_j  = Halbdiagonale des Zeichens j (inkl. Halo-Spalt)
Flächenbedingung:   m_H − L_H·r_max > θ₀(1 + |a|)   und   o_H + L_H·r_max < θ₀(1 − |a|)
```

gilt dann die Mitgliedschaft für **jeden Punkt** jedes Zeichens in jeder Atemphase.

[F, nachgerechnet C1] Für die Beispielkonfiguration aus 9.6.3 mit |a| = 0,3:

- L_H = 5,09, zulässige Halbdiagonale r_max = 0,195 Einheiten.
- Eine Stichprobe (41 × 41 Punkte je Fläche) bestätigt die Bedingung bei r_max.
- Erst ab r = 0,531 wird sie in der Stichprobe verletzt.

Die Schranke ist also gültig und um den Faktor 2,7 vorsichtig. Für die Umsetzung heißt das: erst die Schranke, und nur wenn sie nicht hält, die Abtastung als genauerer Beweis.

[G] **LNP-37 Flächen-Membranzugehörigkeit.** Eine Membran wird nur gezeichnet, wenn die Flächenbedingung gilt (Schranke oder Abtastbeweis); sonst Rahmen. Prüfung: L23.

**(c) Typografische Invarianz (vereint mit G-3).** Für jedes Textelement t gilt:

```text
Glyphenlauf(t) invariant über   τ (Phase) · λ (Homotopie) · Zoomstufe innerhalb einer Stufe · Leistungsstufe · Betriebssystem
Zeilenumbruch(t), Zeilenhöhe(t), Breite(t) hängen nur ab von  (Text, Schrifttoken, Containerbreite aus Layout-Tokens, Präsentationsskala)
Schriftquelle: gebündelt (@fontsource), Ersatzschrift metrik-angeglichen; Messen erst nach document.fonts.ready
```

Präsentationsskala und Zoomstufe sind erlaubte, **diskrete** Änderungen der Schriftgröße (Tokens, bestehendes Clamp-Gesetz G3-48). Stetige Textskalierung gibt es nie.

**(d) Wahrnehmungstreue.** Treue gibt es auf zwei Ebenen. Mathematische Treue (GT = 1 für deklarierte Gruppen, Raumtreue, Phasenlegitimität) wird bewiesen. **Wahrnehmungstreue** wird gemessen:

```text
GT_perz = 1 − (|Wahrg_Mensch \ Dekl| + |Dekl \ Wahrg_Mensch|) / |Wahrg_Mensch ∪ Dekl|        (freie Gruppierung, PE-05)
Treueabstand   Δ_T = GT_math − GT_perz ≥ 0
Forderung:     Δ_T ≤ δ_T  (vorab festgelegt)
```

Δ_T ist die messbare Größe dessen, was IN-2 das „Defizit der Volltreue“ nannte: Strukturen, die das Bild zeigt und der Mensch zusätzlich sieht, oder umgekehrt.

## 21.5 Rekursiv entstehende Relationen

Die neun Punkte von Gemini und GPT hängen miteinander zusammen. Die Zusammenhänge erzeugen neue Folgerungen:

| Nr | Relation | Folgerung | Klasse |
|---|---|---|---|
| KR-01 | GPT-01 × G-1 | Die Evaluationsbrücke darf nicht atmen wie die Lappen. Sonst überträgt sich der Atem perzeptiv auf die Brüche (X1/X3). Nur die Bandrahmen atmen, mit Spalt g | [F] |
| KR-02 | GPT-02 × G-4 | Semantische Kontinuität braucht in Regionenschalen die Raumtreue in **jeder** Stufe: Ein Träger, der kurz in einer fremden Region liegt, ist für diesen Moment falsch kodiert. Die Projektion je Keyframe (21.3.4) ist deshalb Voraussetzung von K1 | [F] |
| KR-03 | GPT-03 × LF-03 | Identität verlangt eine durchlaufende Uhr. Eine Pause friert die Uhr ein, ändert aber ID nicht. Eine Rückstellung von Ψ wäre ein Identitätsbruch und ist deshalb verboten | [G] |
| KR-04 | GPT-04 × LNP-24 | Valenzneutralität (FALSE atmet wie TRUE) ist eine Voraussetzung von R1/R2. Sonst würde die Darstellung Zustimmung belohnen | [F] |
| KR-05 | GPT-05(b) × G-2 | Der Stillsaum zählt zur Fläche einer Stille-Insel. Für Membranen, die eine Insel als Mitglied haben, geht s_q in r_j ein | [F] |
| KR-06 | GPT-05(c) × GPT-02(K3) | Zoom ändert Schriftgröße nur stufenweise. Der Zoom-Übergang (MOT28) ist deshalb ein Wechsel mit Rahmenbestätigung, keine stetige Vergrößerung | [G] |
| KR-07 | GPT-01(X4) × LF-05 | Die Golden-Spreizung nach Id-Rang verhindert Laufwellen nicht garantiert. Es braucht eine zusätzliche Lageprüfung (L26) und als Rückfall einen Rangtausch zweier Komponenten | [F] |
| KR-08 | GPT-04 × G-1 | Die Brücke zeigt die Metriken der **aktuellen** Runde. Frühere Runden stehen in der Spirale, nicht als Verlauf in der Brücke (keine Trendanimation, Robertson et al. 2008) | [G] |
| KR-09 | GPT-03 × M1–M5 | Wenn die Identität invariant ist, sind M1–M5 **Modi** eines Organismus und keine fünf Entwürfe. Der Wechsel zwischen ihnen ist eine Homotopie (Gemini nannte sie „homotope Modi“) | [F] |
| KR-10 | G-3 (LNP-32) × Prüfstand | Reiz und Produkt nutzen dieselben Funktionen (17.6). Audit-Isolation muss deshalb auch für Prüfstandsreize gelten | [G] |

## 21.6 Präzisierung DQ-04: Weg der View 00 vor der Vertragsänderung

Gemini schlägt vor, View 00 zuerst auf einem Experimentier-Branch mit Prüfstand zu validieren. Zwei Bedingungen ergänzen das, damit die bestehende App unberührt bleibt:

1. **Experimentier-Branch, kein Merge.** View 00 lebt dort als Prüfstandsseite außerhalb der Sitzungsverträge: eigene Route im Prüfstand, nicht in `VIEW_IDS`, nicht im ViewRail. Die App auf `main` und `feature/semiontic-gui-v2` ändert sich nicht.
2. **Vertragsänderung erst nach Prüfstand.** CR-ORG-01 wird mit den Ergebnissen von PE-09, PE-13 und PE-14 eröffnet und nach E-07 als F3 behandelt (Einheit pausiert, ADR).

## 21.7 Neue und geänderte Gesetze, Linterregeln, Hypothesen, Experimente

**Gesetze LNP-31 … LNP-40.** Sie stehen vollständig in Kap. 19.1.

**Linterregeln L21 … L28.** Sie stehen vollständig in Kap. 19.2.

**Hypothesen.**

| ID | Hypothese [H] | Falsifier | Experiment |
|---|---|---|---|
| OH-17 | Unter R-X1 bis R-X4 erzeugt Vitalität keine Garner-Interferenz bei Raum-, Status- und Wertvergleichsurteilen | Interferenz außerhalb der Äquivalenzgrenze | PE-16 |
| OH-18 | Mit Spalt g ≥ 3 px und zentrischer Atmung wird der ruhende Inhalt nicht als bewegt wahrgenommen (keine induzierte Bewegung); phasenversetzte Nachbarn werden nicht als Welle mit Richtung gelesen | Mehrheit berichtet Inhaltsbewegung oder Richtung | PE-17 |
| OH-19 | Unter K1–K7 bleiben Werte während einer Homotopie lesbar: Ablesefehler unmittelbar nach dem Einrasten nicht höher als ohne Homotopie | höherer Fehler | PE-18 |
| OH-20 | Der Organismus wird über Schalen und Manifestationen hinweg als derselbe erkannt (Wiedererkennen eines markierten Körpers, Zuordnung der Räume) | Zuordnung nicht besser als Zufall nach Wechsel | PE-19 |
| OH-21 | Unter R1–R4 steigt der Überverlass über fünf Runden nicht an; mit einer verstärkenden Darstellung (Kontrollbedingung) steigt er | kein Unterschied oder Anstieg auch unter R1–R4 | PE-20 |
| OH-22 | Die Evaluationsbrücke mit drei getrennten Bändern wird ohne Gesamturteil gelesen; ein Dreieck (Kontrolle) erzeugt Gesamturteile | kein Unterschied | PE-21 |

**Experimente.**

| ID | Design | Messung | Kalibriert |
|---|---|---|---|
| PE-16 | Garner-Paradigma: Urteil über Raum/Status/Wert; Vitalparameter fest vs. variiert | RT-Interferenz, Fehler | g_min, ΔL_vit, A_max |
| PE-17 | Inhalt ruhend, Halo atmend bei 3 Spaltbreiten; Nachbarreihen mit Phasenfolgen | Bericht über Bewegung/Richtung | g_min, Phasenregel R-X4 |
| PE-18 | Homotopie mit/ohne K2/K3; Ablesen direkt danach | Fehler, Zeit | v_read, Homotopiedauer |
| PE-19 | Wechsel M1 → M3 → M4; markierten Körper wiederfinden | Treffer, Zeit | — |
| PE-20 | Fünf Freigaberunden mit konstruierter Wahrheit; R1–R4 vs. verstärkende Darstellung | AV, ÜV, UV je Runde | — |
| PE-21 | Brücke vs. Dreieck; Fragen zu Einzelmetriken und „Gesamtgüte“ | Rate unbegründeter Gesamturteile | Form der Brücke |

## 21.8 Neue Felder

| Feld | Stratum | Verantwortung | Ort | Kopplung |
|---|---|---|---|---|
| LF-19 Identitätsfeld | V | berechnet ID(O) beim Commit, prüft Invarianz vor/nach Schalen- und Manifestationswechsel; erzeugt nichts Sichtbares | `semiontics/organism/identity.ts` | ← LF-01/02/03/05/09/11 (Kopplungsart I); → LF-15 (G). Die Bedingungen an LF-03 (keine Rückstellung von Ψ) und LF-09 (Phasen bleiben) sind statisch und keine Planungskopplung |
| LF-20 Rundenfeld | V | Runden, Siegelspur, Grenzsignatur aus P (nur Auswahl); Rekursionsgesetze R1–R4 als Assertion | `semiontics/organism/rounds.ts` + Selektor in `model.ts` | ← LF-01, LF-14; → LF-09 (SPIRAL), LF-13 (Grenzsignatur), LF-18 (N) |

Die Kopplungsmatrix (Kap. 7.2) ist auf 20 Felder erweitert und erneut geprüft (Kap. 24).

## 21.9 Entscheidungen der zweiten Runde

| DQ | Frage | Vorschlag | Beschluss (Freeze v1.2.0) |
|---|---|---|---|
| DQ-13 | Trifft die Ausarbeitung von GPT-01 bis GPT-05 (21.4) GPTs Absicht? | GPT legt Abweichungen vor | **von GPT vollständig bestätigt** |
| DQ-14 | Quelle der von Gemini genannten Befunde „GAP-01/GAP-02“ (Schrift, parallele Prüfungen) | Gemini oder Systemarchitekt benennt die Quelle; die Gesetze gelten unabhängig davon | **nicht entscheidungsrelevant; Gesetze gelten aus eigenem Grund** |
| DQ-15 | Lesespur über Runden: ja, nein, optional? | Forschung (PE-20-Erweiterung), vorerst nein | **nein; Forschungsfrage** |
| DQ-16 | `font-display`: `swap` mit metrik-angeglichener Ersatzschrift (Claude) oder `block` (Gemini)? | `swap` + Angleichung | **`swap` + Angleichung** |
| DQ-17 | Evaluationsbrücke als drei Bänder statt Dreieck | annehmen (LNP-40) | **angenommen** |
| DQ-18 | Raumtreue in drei Ebenen statt globaler Flächen-Disjunktheit | annehmen (LNP-36) | **angenommen** |
| DQ-19 | Architecture Freeze auf Stand v1.1.0 oder nach einer weiteren Runde? | Freeze nach Rückmeldung zu DQ-13 bis DQ-18 | **Freeze auf v1.2.0** |

<div class="pb"></div>


# 22 Architecture Freeze v1.2.0

## 22.1 Freeze-Erklärung

| Feld | Wert |
|---|---|
| Gegenstand | SYNTX CIRA — Living Neurovisual Semiontic GUI Field Architecture, Version **v1.2.0** |
| Status | **FROZEN** |
| Grundlage | v1.1.0 (konsolidiert nach Gemini- und GPT-Kalibrierung) mit den Beschlüssen DQ-01 bis DQ-19 |
| Bestätigung | GPT (DQ-13 bestätigt, DQ-01 bis DQ-19 zugestimmt) · Gemini (gemeinsame Architektur bestätigt) · Systemarchitekt (OWNER GO — ARCHITECTURE FREEZE) · Claude (Verfasser) |
| Datum | 28.11.2026 |
| Implementierung | **nicht freigegeben.** IMPLEMENTATION GO IS NOT GRANTED. Die Umsetzung beginnt erst nach einer gesonderten, ausdrücklichen Freigabe durch den Systemarchitekten |
| Repository | unverändert: `feature/semiontic-gui-v2` @ `4e08ec7`, `main` unberührt; keine Datei, kein Branch, kein Commit |

Mit dem Freeze werden alle Kapitel 1–21 in der hier vorliegenden Fassung normativ. Ausnahmen stehen in 22.4. Wo frühere Kapitel „Vorschlag“, „Empfehlung“ oder „Kandidat“ sagen, gilt der Beschluss aus 22.2.

## 22.2 Beschlussregister

| DQ | Gegenstand | Beschluss | Folge im Dokument |
|---|---|---|---|
| DQ-01 | Vitalität als Zeichen der Bestimmtheit | **angenommen:** redundantes indexikalisches Zeichen (LNP-13) | LF-02, LF-12, Kap. 10, 11 |
| DQ-02 | ADR-0009, Kanäle V und Φ | **angenommen:** Revision von v2.0.3 05.14 nach Kap. 10.8 | wird bei Implementierung als ADR-0009 im Repository angelegt |
| DQ-03 | Mastertakt | **14 s** (f_R = 1/14 Hz, `brand.breath`) | LF-03, LF-04 |
| DQ-04 | View 00 im Vertrag | **angenommen mit Weg 21.6:** erst Prüfstandsseite auf einem Experimentier-Branch, danach CR-ORG-01 als F3 | LF-18, Kap. 15 |
| DQ-05 | Schale in der URL | **flüchtig (U_org)** im ersten Schritt; CR-ORG-02 erst nach Bewährung (PE-14) | 14.7 |
| DQ-06 | Referenzmanifestation | **M1 Kelch-Strom**; M2–M5 als homotope Modi | Kap. 15 |
| DQ-07 | `network.pulse` | **14 s** (Gleichtakt mit dem Mastertakt) | CAL-16 |
| DQ-08 | Reihenfolge | **gestuft:** VL1 (Ereignis, Phase) zuerst, VL3 (Dauer-Respiration) nach Kalibrierung von A_max und f_R | 14.13, 22.7 |
| DQ-09 | Halo im Testmodus | **Skalierung 1**; Vitalität in eigenen Vier-Phasen-Audits | 14.10 |
| DQ-10 | SEM-039, SEM-040 | **aufgenommen** (F2-Registererweiterung bei Implementierung) | 11.4 |
| DQ-11 | Hypothesen | **V1** (0,35) mit offener Kontur | LF-02 |
| DQ-12 | DEC-09 Gewebe-Grund | **ja**, statisches Build-Asset, nur View 00, < 120 KiB | 9.6.5 |
| DQ-13 | Ausarbeitung GPT-01 bis GPT-05 | **von GPT vollständig bestätigt** | 21.4 |
| DQ-14 | Quelle „GAP-01/GAP-02“ | **nicht entscheidungsrelevant:** LNP-31 und LNP-32 gelten aus eigenem Grund. Die Kürzel bezeichnen im Repository andere Gegenstände (R18) und werden in diesem Dokument nicht als Beleg verwendet | 21.3.3 |
| DQ-15 | Lesespur über Runden | **nein** im Frozen-Stand; bleibt Forschungsfrage (OF-, PE-20-Erweiterung) | 21.4.4 |
| DQ-16 | `font-display` | **`swap` mit metrik-angeglichener Ersatzschrift**; Messungen nach `document.fonts.ready` | LNP-31 |
| DQ-17 | Evaluationsbrücke | **drei getrennte Bänder**, kein Dreieck (LNP-40) | 15.20 |
| DQ-18 | Raumtreue | **drei Ebenen** (Zeichen, Region, Slot) (LNP-36) | 9.1, 21.3.4 |
| DQ-19 | Zeitpunkt des Freeze | **Freeze auf v1.2.0** (dieser Stand) | dieses Kapitel |

## 22.3 Normativer Bestand

| Bereich | Eingefroren | Ort |
|---|---|---|
| Felder | LF-01 bis LF-20 mit je 15 Punkten (LF-19/20 in 21.8) | Kap. 5, 6, 21.8 |
| Kopplung | Matrix 20 × 20 (110 Kopplungen), verbotene Kopplungen VK-01–VK-09, Planungsordnung | Kap. 7 |
| Verträge | OrganismSpec, Feldschnittstellen, Perturbations- und Kanalvertrag, Registererweiterung | Kap. 8 |
| Mathematik | Modelle 9.1–9.13 einschließlich Flächenbedingung, Raumtreue, Phasenmetrik, Kontinuitätsbedingungen K1–K7, Identitätssignatur | Kap. 9, 21.4 |
| Bewegung | Bänder, MOT20–MOT29, Bewegungslandkarte, Ereignisvorrang, Pause | Kap. 10 |
| Sprache | LVML-Tupel, Lexikon, Register mit Vitalitätsprofilen, Operatoren, Grammatik W1–W7 | Kap. 11 |
| Geometrie | acht Schalen, Übergangsgraph, Homotopiefamilien | Kap. 12 |
| Komposition | Schichten, Salienzhaushalt, Kontrast auf Pfaden | Kap. 13 |
| Integration | Modulstruktur, Zustandsmanagement, Rendering, Leistung, SI-01–SI-12 | Kap. 14 |
| View 00 | M1 Kelch-Strom mit Evaluationsbrücke, Portale, Datenbedarf (8 bestehende Endpunkte) | Kap. 15 |
| Gesetze | LNP-01–12 (IN-1) und LNP-13–40 | Kap. 19.1 |
| Linter | L1–L10 (IN-1, IN-2) und L11–L28 | Kap. 19.2 |
| Akzeptanz | AC-01–AC-20 | Kap. 19.3 |
| Prüfstand | Rahmen, Hypothesen OH-01–22, Experimente PE-00–21, Annahmekriterien (Form) | Kap. 17, 21.7 |

## 22.4 Ausdrücklich nicht eingefroren

| Gegenstand | Warum nicht | Wie er sich ändern darf |
|---|---|---|
| Perzeptive Parameter (f_R innerhalb Band R, A_max, v₁, v₂, h_focus, h_path, K, Δψ_perc, δ_foc, d_min, α, s_q, g_min, ΔL_vit, ζ₁, ζ₂, k_mov, Homotopiedauer, σ, v_read, v_min) | Startwerte; Kalibrierung durch den Prüfstand ist Teil der Architektur | Studienergebnis → Parameter mit Herkunft in LF-17 → ADR; keine Architekturrevision, solange der Wert im festgelegten Band bleibt |
| Leistungsbudgets E_max, N_anim, Planungszeit | hängen von Referenzhardware ab (DEP-V3-05) | Messung auf Referenzhardware → ADR |
| Zahlenwerte der Äquivalenzgrenzen (CAL-25) | werden vor jeder Studie festgelegt | Vorab-Festlegung des Prüfstands |
| Forschungsfragen OF-01–OF-10, DQ-15 (Lesespur) | offen | nur über eine neue Architekturversion mit Vier-System-Kalibrierung |

**Feste Bänder, in denen Parameter bleiben müssen.**

- Band R 0,04–0,10 Hz.
- Band Φ 0,5–1,2 s.
- Band E 80–200 ms.
- A_max ≤ 4 %, solange PE-01 nichts anderes belegt.
- Kontrast Text ≥ 4,5 : 1, Grafik ≥ 3,0 : 1.

Ein Parameter außerhalb seines Bandes ist eine Architekturänderung.

## 22.5 Erhaltungsgarantie für die bestehende CIRA-Anwendung

[G] Der Freeze bestätigt die Grenzen aus 00.3. Sie gelten für jede spätere Umsetzung:

1. **Unverändert bleiben:**
   - Backend-Verträge F01–F07, 28 Schemas, 24 API-Operationen;
   - Metriken M01–M11 und ihre Berechnung;
   - Zustandsräume und Enum-Werte;
   - eingefrorene Regressionsbündel, Produktfilm, `main`.
2. **Die elf Sichten** behalten ihre Funktion, ihre Daten, ihre Aussagen und ihre Bedienung. Hinzu kommen Vitalität, Resonanz, Membranen und Schalenoptionen. Ohne Vitalität (VL0, Pause, reduzierte Bewegung) ist jede Sicht funktional identisch mit dem heutigen Stand (SI-10, PE-00).
3. **Bestehende Prüfungen** werden erweitert, nie gelockert, übersprungen oder entfernt (E-09):
   - 1027 Tests im letzten Gate;
   - TX22–TX33, V2T-/V3T-Prüfungen;
   - 33 Baselines.
4. **Vertragsänderungen** (CR-ORG-01, CR-ORG-02, CR-ORG-03) sind beschlossen als Bedarf, aber nicht als Änderung. Sie werden bei der Umsetzung als F3 eröffnet, mit Einheit-Pause, ADR und eigener Freigabe.

## 22.6 Änderungskontrolle nach dem Freeze

| Klasse (E-07) | Beispiel | Weg |
|---|---|---|
| F1 Fehler im Text, Verweis, Tippfehler | falsche Kapitelnummer | sofort korrigieren; Vermerk in einem Erratum v1.2.x |
| F2 Präzisierung ohne Gesetzesänderung | Parameter innerhalb des Bandes nach Studie; zusätzliche Linter-Fixture | `docs/corrections.md` + kleine ADR bei der Umsetzung |
| F3 Änderung eines Gesetzes, Feldes, Vertrags oder Bandes | neue Bewegungsform, neue Schale, Vertragsfeld | **keine eigenmächtige Umsetzung:** Change Request → Vier-System-Kalibrierung → neue Version (v1.3.0) |
| F4 Externe Abhängigkeit | Referenzhardware, Wahrnehmungsstudie mit Menschen | Stub bzw. BLOCKED_DEP, Vermerk |

## 22.7 Eintrittsbedingungen für die Implementierung

Die Implementierung beginnt erst, wenn alle Bedingungen erfüllt sind:

1. Ausdrückliches **IMPLEMENTATION GO** des Systemarchitekten.
2. **Neuer Branch:** von `feature/semiontic-gui-v2` (Gate 05 bestanden) oder vom dann gültigen Integrationsstand. Die Wahl trifft der Systemarchitekt. `main` bleibt unberührt.
3. Als **erste Einheit** werden die Freeze-Unterlagen ins Repository übernommen:
   - `docs/architecture/living-nsfe/…v1.2.0.md`;
   - ein Freeze-Vermerk analog `ARCHITECTURE_FREEZE_v1.0.2.md`;
   - ADR-0009.

   Davor liegt nichts davon im Repository.
4. **Reihenfolge nach DQ-08:**

   | Schritt | Inhalt |
   |---|---|
   | O-A | Register, Uhr, Pause, Linter L11/L12/L18/L21/L22 |
   | O-B | Halo und Ereignisvorrang auf VL1 |
   | O-C | Spec-Selektoren, Phasenspreizung, Resonanz |
   | O-D | Potentiale, Membranen mit Flächenbedingung, Schalen in View 02, Zoom |
   | O-E | View 00 als Prüfstandsseite auf dem Experimentier-Branch |
   | Prüfstand | Durchführung mit Menschen (extern) |
   | O-B′ | VL3-Respiration mit kalibrierten Parametern |
   | CR-ORG-01 | View 00 im Vertrag |
   | O-F | Gate |

5. Jede Einheit folgt dem CIRA Execution Contract:
   - Test zuerst;
   - `make sync`, `make impact`, `make verify` mit 0 Fehlern und 0 Skips;
   - Aufzeichnung;
   - Commit-Checkpoint.

## 22.8 Integrität

Die SHA-256-Prüfsummen der PDF-Fassung und der Markdown-Quelle stehen in `SHA256SUMS.txt` im Lieferpaket. Maßgeblich ist die Markdown-Quelle im Projekt EDTH (`claude/SYNTX_CIRA_Living_Neurovisual_Semiontic_GUI_Field_Architecture_v1.2.0_FROZEN.md`).

<div class="pb"></div>


# 23 Vollständige Quellenreferenzen

## 23.1 Repository (gelesen, Stand `4e08ec7`)

| Kürzel | Datei | Gelesen |
|---|---|---|
| R01 | `CLAUDE.md` | vollständig (Execution Contract) |
| R02 | `docs/architecture/gui-v2/SYNTX_CIRA_Claude_Neurovisual_Dynamic_Semiontic_GUI_System_Field_Implementation_Architecture_v2.0.3.md` | Gliederung; Kap. 01.1–01.5, 02.2, 02.6–02.10, 04.1, 04.4, 05.5–05.7, 05.13–05.14 |
| R03 | `docs/architecture/SYNTX_CIRA_Consolidated_Architecture_Package_v1.0.2.md` | Fundstellen TX26, INV-STR-07, AK-GUI-11 |
| R04 | `frontend/semiontics/cira.semiontics.yaml` | Tokens, Dekor, Enums, alle 38 SEM (Name, Bindung, Kanäle, Sichten, Exklusion) |
| R05 | `frontend/src/shell/AmbientField.tsx`, `NeuralField.tsx` | vollständig |
| R06 | `backend/app/contracts/common.py`, `f01.py`, `f05.py`, `f06.py`, `f07.py` | Enums, Header, Sitzung, Lücken, Metrikstatus |
| R07 | `backend/app/api/projections.py` | Kopf (Projektor, Header) |
| R08 | `contracts/coupling_matrix.json` | verbotene Kopplungen |
| R09 | `contracts/schemas/authority_record.schema.json` | vollständig |
| R10 | `frontend/src/views/01-overview/View.tsx`, `views/02-topology/layout.ts` | vollständig bzw. Layoutfunktion |
| R11 | `frontend/test/arch/arch.test.ts` | TX26-Teil |
| R12 | `docs/gui/review/README.md`, `docs/gui/perception/README.md` | vollständig |
| R13 | `synthetic_fixtures/f01_topology/fx_04_11.json` | Strukturzählung (10 Knoten, 9 Relationen) |
| R14 | Dateiliste `frontend/src` (153), `backend/app` (82 Module), `contracts/schemas` (28), `docs/adr` (8) | Inventar |
| R15 | `backend/app/metrics/definitions.py` (v1.1.0) | Namen, Formeln und Zielrichtungen M01, M05, M11 |
| R16 | `frontend/src/main.tsx`, `@fontsource/ibm-plex-sans/index.css` (v1.1.0) | Schriftimporte, `font-display: swap` |
| R17 | `cira.semiontics.yaml` SEM-021/023/035 (v1.1.0) | Bindung und Ausschluss der Abweichungsnaht |
| R18 | Fundstellen DS-GAP-01/02 im Paket v1.0.2 (v1.1.0) | Bedeutung im Repository (G30/G31) |

## 23.2 Eingangsdokumente

| Kürzel | Dokument |
|---|---|
| IN-1 | SYNTX — Living Neurovisual Semiontic Field Engineering, Consolidated Scientific and Organismic Reference Architecture v1.0.0 (PDF, 18 S.) |
| IN-2 | SYNTX — NSFE Forschungs- und Referenzarchitektur v0.1 (Projekt EDTH, `claude/SYNTX_NSFE_Forschungs-und_Referenzarchitektur_v0.1.md`) |
| IN-5 | Auftrag „SYNTX CIRA — Living Neurovisual Semiontic GUI Field Architecture“ |
| IN-6 | Kalibrierungsrückgabe Gemini zu Architektur v1.0.0 (Text, 37 Zeilen) |
| IN-7 | Kalibrierungsposition GPT zu Architektur v1.0.0 (Kurzfassung in der Nachricht des Systemarchitekten) |
| IN-8 | Freeze-Bestätigung: GPT bestätigt DQ-13 und stimmt DQ-01–DQ-19 zu; Gemini und Systemarchitekt bestätigen; OWNER GO — ARCHITECTURE FREEZE |

## 23.3 In dieser Sitzung geprüfte Literatur (Belegart A)

| Kürzel | Quelle |
|---|---|
| Q-N01 | Ware, C., Bobrow, R. (2004). Motion to support rapid interactive queries on node–link diagrams. ACM Transactions on Applied Perception 1(1), 3–18. https://scholars.unh.edu/ccom/1006 |
| Q-N02 | Ware, C., Bobrow, R. (2005). Supporting visual queries on medium-sized node–link diagrams. Information Visualization. doi:10.1057/palgrave.ivs.9500090. https://scholars.unh.edu/ccom/1014 |
| Q-N03 | Robertson, G., Fernandez, R., Fisher, D., Lee, B., Stasko, J. (2008). Effectiveness of Animation in Trend Visualization. IEEE TVCG 14(6), 1325–1332. doi:10.1109/TVCG.2008.125. https://faculty.cc.gatech.edu/~stasko/papers/infovis08-anim.pdf |
| Q-N04 | Tversky, B., Morrison, J. B., Betrancourt, M. (2002). Animation: can it facilitate? International Journal of Human-Computer Studies 57(4), 247–262. https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf |
| Q-N05 | Bartram, L., Ware, C., Calvert, T. (2003). Moticons: detection, distraction and task. International Journal of Human-Computer Studies 58, 515–545. https://www.interruptions.net/literature/Bartram-IJHCS03-BW.pdf |
| Q-N06 | Dragicevic, P., Bezerianos, A., Javed, W., Elmqvist, N., Fekete, J.-D. (2011). Temporal distortion for animated transitions. CHI 2011, 2009–2018. doi:10.1145/1978942.1979233. https://hal.archives-ouvertes.fr/inria-00556177v2 |
| Q-N07 | Pylyshyn, Z. W., Storm, R. W. (1988). Tracking multiple independent targets: Evidence for a parallel tracking mechanism. Spatial Vision 3(3), 179–197. https://ruccs.rutgers.edu/images/personal-zenon-pylyshyn/docs/storm88.pdf |
| Q-N08 | Scholl, B. J., Tremoulet, P. D. (2000). Perceptual causality and animacy. Trends in Cognitive Sciences 4(8), 299–309. doi:10.1016/S1364-6613(00)01506-0. https://perception.yale.edu/Brian/demos/Causality-Basics.html |
| Q-N09 | W3C. Understanding WCAG 2.2, Success Criterion 2.2.2 Pause, Stop, Hide (Level A). https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide |
| Q-N10 | Strogatz, S. H. (2000). From Kuramoto to Crawford: exploring the onset of synchronization in populations of coupled oscillators. Physica D 143, 1–20. doi:10.1016/S0167-2789(00)00094-4. https://ui.adsabs.harvard.edu/abs/2000PhyD..143....1S/abstract |
| Q-N11 | Pearson, J. E. (1993). Complex patterns in a simple system. Science 261(5118), 189–192. doi:10.1126/science.261.5118.189. https://arxiv.org/abs/patt-sol/9304003 |
| Q-N12 | Furnas, G. W. (1986). Generalized fisheye views. CHI '86, 16–23. https://cspages.ucalgary.ca/~saul/581/exer.eps/4furnas86.pdf |
| Q-N13 | Lamping, J., Rao, R., Pirolli, P. (1995). A focus+context technique based on hyperbolic geometry for visualizing large hierarchies. CHI '95, 401–408. https://www.chi1995.chistatic.hosting.acm.org/proceedings/papers/jl_bdy.htm |

## 23.4 Aus IN-1 übernommen (Belegart Ü)

Turing 1952 · Kuramoto 1975 · Acebrón et al. 2005 · Friston, Levin, Sengupta, Pezzulo 2015 · Parr, Pezzulo, Friston 2022 · Maturana & Varela 1980 · Maturana 2002 · Haken & Portugali 2016, 2021 · Fruchterman & Reingold 1991 · Johansson 1973 · Lappe 2012 · Heer & Robertson 2007 · Chalbi et al. 2020 · Wolfe 2021 · Cowan 2010 · Wagemans et al. 2012 · Goguen 1999 · Fong & Spivak 2019 · Cleveland & McGill 1984 · Reber, Schwarz, Winkielman 2004 · Correll, Moritz, Heer 2018 · Whitney & Yamanashi Leib 2018 · Romeo & Conti 2025 · Munzner 2009 · Davis et al. 2022. Vollständige Angaben im Register von IN-1, Kap. 17.

## 23.5 Aus IN-2 übernommen (Belegart Ü)

S06, S08, S13, S14, S15, S21, S22, S24, S25, S26, S28, S30, S31, S34, S36, S37, S38, S39, S40, S41 (vollständige Angaben im Quellenregister von IN-2, Anhang A).

## 23.6 Vorwissen, in dieser Sitzung nicht geprüft (Belegart V)

Drei-Abstände-Satz (Steinhaus-Vermutung, Sós/Świerczkowski) · v1.1.0: Simultankontrast, induzierte Bewegung, Scheinbewegung (Wahrnehmungsphänomene, nur als Risiken verwendet) · Garner-Paradigma (integrale/separable Dimensionen) · Lipschitz-Schranke des Gauß-Kerns · Korrekte Rundung von +, −, ×, ÷, √ nach IEEE 754 und fehlende Garantie für transzendente Funktionen in JavaScript · Möbius-Transformationen als Isometrien der Poincaré-Scheibe · stereographische Projektion · Peirce'sche Zeichenklassen (Index) · kritisch gedämpfte lineare Systeme · hybride Automaten · WCAG 2.3.1 (Drei-Blitze-Grenze) · Stabilität des phasenstarren Zustands im Kuramoto-Modell mit identischen Frequenzen auf zusammenhängenden Graphen (zusätzlich numerisch für einen Fall bestätigt, K1b) · Bewegungsschwellen der menschlichen Wahrnehmung (nur als offene Frage verwendet) · Ruheatemfrequenz des Menschen.

<div class="pb"></div>

# 24 Dokumentation der tatsächlich ausgeführten analytischen Operationen

## 24.1 Lesen

| Operation | Umfang |
|---|---|
| Auftrag | Anhang vollständig (401 Zeilen) |
| IN-1 | PDF mit `pdftotext` extrahiert, 838 Zeilen vollständig gelesen |
| IN-2 | Projekt-Dokument vollständig gelesen |
| Repository | Dateien R01–R14 (23.1); Inventar per Dateiliste |
| Memory | Projektdateien zu CIRA und Lieferpräferenzen |

## 24.2 Websuche

v1.0.0: zwölf Suchen (Standardmodus); v1.1.0: keine neuen Suchen. Suchen v1.0.0: Ware & Bobrow · Robertson et al. · Lamping et al. · Pearson/Gray-Scott · Bartram et al. · WCAG 2.2.2 · Pylyshyn & Storm · Scholl & Tremoulet · Strogatz · Tversky et al. · Dragicevic et al. · Furnas. Gelesen wurden Bibliografie, Abstract und Auszüge aus den Suchergebnissen; Volltexte nicht.

## 24.3 Berechnungen (außerhalb des Repositorys, `/home/claude/lnsfe/calc/`)

| Nr | Prüfung | Ergebnis |
|---|---|---|
| K1 | Kuramoto, zwei Oszillatoren: geschlossene Lösung vs. RK45 (rtol 10⁻¹¹), K = 3, Δ₀ = 2,5 rad | max. Abweichung 4,6·10⁻¹⁰ rad; \|Δ\| < 0,05 rad nach 0,798 s |
| K1b | Kuramoto, 6 Oszillatoren auf einem Pfad, zufällige Startphasen, 6 s | Spreizung 0,0041 rad, r = 0,999999 |
| K2 | kritische Dämpfung: (1 + u)e^{−u} = 0,02 bzw. 0,01 | u = 5,834 bzw. 6,638; ω = 29,17 rad/s (200 ms), 48,62 rad/s (120 ms) |
| K3 | Krümmungsfamilie: Reihe s + κs³/12 für \|κ\| ≤ 10⁻², s = 0,8; Monotonie bei κ = −4 | Abweichung ≤ 2,7·10⁻⁷; monoton; Rand 1,0 |
| K4 | Golden-Spreizung n = 2 … 20 | kleinster Abstand 137,5° … 12,4°; höchstens 3 verschiedene Abstände; Δψ_min·n ≥ 173° |
| K5 | Membran-Invariante, Beispielkonfiguration | m_H = 1,354; o_H = −0,796; θ₀ = 0,279; a_max = 3,85 |
| K6 | Spitzengeschwindigkeit des Atems (Annahmen: 96 dpi, 600 mm) | 1,81 px/s (0,046 °/s) bei 4,8 px und 0,06 Hz; 3,02 px/s bei 0,10 Hz |
| K7 | Bestehende Tokens als Frequenzen | brand.breath 0,0714 Hz; ambient.drift 0,0278 Hz; network.pulse 0,1111 Hz |
| M1 | Kopplungsmatrix aus einer Kantenliste; Strukturprüfungen | 95 gerichtete Kopplungen; LF-01 ohne Eingänge; D nur aus LF-01; genau zwei 2-Kreise (LF-03 ↔ LF-16, LF-07 ↔ LF-09); topologische Ordnung nach Teilung von LF-09 |
| F | Abbildungen A1–A6 mit matplotlib aus denselben Formeln; D4/D5 als schematische SVG mit synthetischen Platzhaltern | keine CIRA-Daten verwendet |
| C1 (v1.1.0) | Membranzugehörigkeit ganzer Flächen: Lipschitz-Schranke vs. Abtastung (41 × 41 je Fläche, alle Atemgrenzen) | L_H = 5,09; r_max = 0,195 (Schranke), bestätigt; Bruch erst bei 0,531 (Faktor 2,7) |
| C2 (v1.1.0) | Phasenmetrik auf S¹ und Zeitversätze bei f_R = 1/14 Hz | d_S¹(350°, 20°) = 30°; 30° ⇔ 1,17 s; 0,05 rad ⇔ 111 ms |
| C3 (v1.1.0) | Biegung Streifen → Ring, 12 Träger à 60 px, 201 λ-Stufen | kleinster Nachbarabstand fällt monoton von 60,0 auf 59,32 px (= Sehne); R_min für d_min = 48 px: 92,7 px |
| M2 (v1.1.0) | Kopplungsmatrix mit 20 Feldern | 110 Kopplungen; LF-01 ohne Eingänge; D nur aus LF-01; weiterhin genau zwei 2-Kreise; Identitätsprüfung ohne Kreis; neue Planungsordnung |
| Z (v1.2.0) | Freeze: Beschlüsse DQ-01–DQ-19 eingetragen, Statusmarken auf „beschlossen“, Freeze-Kapitel 22; keine neuen Berechnungen, keine neuen Suchen | Repository erneut geprüft: unverändert |
| P (v1.1.0) | Prüfung der Gemini-/GPT-Punkte gegen das Repository | Metriknamen und Zielrichtungen; SEM-035 serverseitig; Schriften DejaVu Mono + Plex Sans, `swap`; GAP-01/02 im Repo andere Bedeutung |

## 24.4 Nicht ausgeführt

- Keine Implementierung, kein Code im Repository, keine Datei im Repository geändert, kein Branch, kein Commit, keine Installation.
- Keine Wahrnehmungsstudie, keine Leistungsmessung, keine Engine-Ausführung. Alle Wirkungen sind [H] NOT_EXECUTED.
- Keine Volltextlektüre der Literatur.
- Keine Lektüre der übrigen Kapitel von R02/R03 außerhalb der genannten Stellen.
- Keine eigene Rücksprache mit GPT oder Gemini; deren Positionen liegen nur als Rückgabetexte vor (IN-6, IN-7). Eine ausführliche GPT-Rückgabe lag nicht vor.

## 24.5 Zustand des Repositorys

| Zeitpunkt | `git status --porcelain` | Branch / Kopf |
|---|---|---|
| Sitzungsbeginn | leer | `feature/semiontic-gui-v2` @ `4e08ec7` |
| Nach Abschluss | leer (Branch feature/semiontic-gui-v2 @ 4e08ec7, 0 Änderungen) | unverändert |

Die Schriften (IBM Plex Sans, DejaVu Mono) und das Emblem für das PDF wurden aus dem Repository **gelesen und nach außen kopiert**. Im Repository wurde nichts erzeugt.

<div class="end">Ende der Architektur SYNTX CIRA — Living Neurovisual Semiontic GUI Field Architecture v1.2.0 FROZEN. Eingefroren am 28.11.2026 nach Bestätigung durch GPT, Gemini und den Systemarchitekten (OWNER GO — ARCHITECTURE FREEZE). IMPLEMENTATION GO IS NOT GRANTED.</div>