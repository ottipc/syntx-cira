# S₁.3 — Register-Synchronisation der Studios · Bericht zur Abnahme

Stand 2026-12-02 · Branch `s1/ui` · Freigabe: GPT, Gemini, Owner (Plan in Nachtrag v1.0.4 der S₁.2/S₁.3-Architektur).
Auftrag: Serverwerte über Begriffe und Zeichen, Hashes reduzieren, Vergleich semiontisch, Register und Erscheinung
synchron. Keine neue Funktion, keine Vertragsänderung, S₀ unverändert.

## 1 · Serverwerte über Begriffe und Zeichen

- **77 Begriffe** `s1.e.<gruppe>.<wert>` (EN/DE) für 20 Gruppen: Bereitschaft, kontrolliert, Identität,
  Zustandsvergleich, Zahlvergleich, Identitätsobergrenze, Ausführung, Gültigkeit, Kontext, Zugangsdaten,
  Aufrufzustand, Übernahme, Zuordnung, Achse, Definitionsart, Herkunftsweg, REF/VAL, Festlegung, Textpolitik.
- **S₀-Begriffe wiederverwendet** für Stufe, Richtung, Aggregation, Kennzahl, Relation und Fallmenge: M01 heißt
  „Rekonstruktionsdistanz“, A_R heißt „Referenz × rekonstruiert“.
- Ein Wert ohne Begriff bleibt als Code sichtbar (`s1-raw`). Es wird nie geraten.
- Ein Test prüft, dass jede Zuordnung einen Begriff hat und dass die Vergleichs-Enums aus
  `contracts/schemas_s1/series_comparison_report.schema.json` vollständig abgedeckt sind.

## 2 · Urteilszeichen und die vier Arten „keine Antwort“

| Zeichen | Bedeutung | Form | Farbe | Beispiele |
|---|---|---|---|---|
| SEM-049 | trifft zu | gefüllte Scheibe | `eval.coherent` | bereit, kontrolliert, vergleichbar, auswertbar, gültig, aktiv |
| SEM-050 | trifft teilweise zu | halb gefüllte Scheibe | `eval.partial` | nur gemeldet, nur beschreibend, Kontext unvollständig |
| SEM-051 | trifft nicht zu · nicht vergleichbar | Scheibe im Doppelring (wie die verletzte Regel in S₀) | `eval.violation` | nicht bereit, abweichend, nicht vergleichbar, ungültig |
| SEM-052 | unbekannt · ungeprüft | Ring mit offener Schraffur (S₀ `open.hatch`), V0 | `open.epistemic` | unbekannt, ungeprüft, nicht ausgewertet |
| SEM-045 | nicht auswertbar | leerer Platz ∅, gestrichelt, auf Void | `open.absent` | Nenner 0, Eingabe fehlt, Differenz nicht auswertbar |
| SEM-056 | nicht zutreffend | leeres gepunktetes Quadrat (kompakte Form von S₀ SEM-008), V0 | `open.absent` | kein Zielbild, nicht geplant |
| SEM-041 | gesendet? unbekannt | Pille mit gestricheltem Doppelring | `space.observed` | Aufruf ohne Gewissheit |

Unbekannt, nicht auswertbar, nicht vergleichbar und nicht zutreffend teilen nie ein Zeichen; die Form allein trennt
sie, die Farbe wiederholt es. Werte ohne Urteil (Art, Achse, Herkunftsweg) bleiben Wörter.

## 3 · Studio-Gegenstand und Markenlicht

- SEM-053 Daten (□ `space.actual`), SEM-054 KI (⊡ `space.reconstructed`), SEM-055 Lauf (○ Tinte): in der Kette
  oben und im Studiotitel.
- DEC-10 Studio-Akzent (Kanten, Fokus, Primäraktion) und DEC-11 Studio-Kette sind als Dekoration ohne eigene
  Bedeutung registriert.
- **Korrektur:** Das Markenlicht trägt keinen Zustand mehr (TX22). FROZEN ist jetzt ein Doppelrand mit Raute in
  Tinte, die Eigentümerflagge Tinte, RUNNING ein Tintenpuls.
- SEM-041…048 beschreiben im Register jetzt genau, was gezeichnet wird: Konturstufen des Reifegrads,
  Schraffur-Feld und Doppelrand der Herkunft, Schraffurleiste der Vorschau, Knotenfarben des Laufrhythmus.

## 4 · Vergleich

- Blöcke je Kennzahl („M02 · Relationale Kohärenz“). Je Paar: Relation mit S₀-Raumsilhouette, Fallmenge,
  Aggregation und Serienschlüssel. Vorher sahen Zeilen mit gleicher Aggregation, aber anderer Relation gleich aus,
  das war ein Informationsverlust.
- Das Paar über seine Koordinate auf der Achse („r0 — r1“); der Zellschlüssel ist der Tooltip.
- Urteilskette kontrolliert → Identität → Zustand → Zahl als vier kompakte Zeichen. Jedes Zeichen hat Name
  (`aria-label`) und Tooltip. Aufklappen zeigt alle vier Begriffe, den Messschlüssel (geplante Ticks,
  Hypothesenpolitik, Auswahlregel) und `reasons[]` im Klartext.
- Werte links und rechts exakt als Bruch; fehlt einer, steht die Art der Abwesenheit da. Wiederholungsnachweis
  kompakt (✓). Differenz als Vorzeichen und Bruch, sonst der Zahlvergleich als Zeichen mit Wort.
- Legende „Die Zeichen lesen“ über dem Vergleich. Keine Rangfolge; die Reihenfolge ist die des Servers.

## 5 · Referenzen

Inhalts-Hashes als Fingerabdruck `#a54b39…7efb`. Ein Klick zeigt die volle Referenz (markierbar), ein zweiter kürzt
wieder. URL, Datenattribute und Tooltip tragen den vollen Wert. Auswahllisten und Achsenwerte nutzen dieselbe Kurzform.

## Ergebnis

- `make verify` grün: Backend 377 bestanden + 1 übersprungen (manueller OpenAI-Test), Frontend 964 / 964 (39
  Dateien), lint-arch 181 Dateien 0 Befunde, depcruise 0 Verstöße, Semiontik-Register synchron (TX22: Kanäle
  eindeutig, keine Dekorfarbe an einem Zeichen, Absenz = V0).
- Browserlauf durch alle drei Studios gegen echtes Backend: grün, keine Konsolenfehler, kein Fremdverkehr.
- S₀: 33 Referenzbilder unverändert seit der Einstiegsabnahme, Messkern, Emulator, Beobachtung und canonical_json
  unverändert, Backend unverändert.
- Screenshots: `cira_freeze_daten.png`, `cira_freeze_ki.png`, `cira_freeze_lauf.png`, `cira_freeze_vergleich.png`,
  `cira_freeze_vergleich_luecken.png` (aufgeklappte Urteilskette bei M08, Nenner 0).
