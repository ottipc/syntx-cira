# Arbeitspaket „Frontend-Testbarkeit“ (WP-FT)

Status: GEPLANT · Ausführung im Rahmen von S₁.2 und S₁.3 (Entscheidung OB, 2026-12-01)
Herkunft: Gegenprüfung von P0 auf dem Rechner von OB (2026-12-01)
Bindung: Die bestehenden Pixel-Tests (TX29) und Referenzbilder (`frontend/test/visual/baseline/`) bleiben bis zur
Ausführung dieses Pakets **unverändert**.

## 1 Befund

### 1.1 Umgebungen

| | Referenzumgebung (Baselines, Agent-Sandbox) | Rechner OB (ThinkPad T470p) |
|---|---|---|
| Browser | Google Chrome for Testing 158.0.8127.88 | Google Chrome 158.0.8127.88 |
| Node | 22 | 20.19 → 22 über nvm |
| Python | 3.13 | 3.10.12 |
| Schrift | IBM Plex Sans / DejaVu Mono aus `@fontsource` (gebündelt) | dieselbe |

### 1.2 Ergebnis

| Lauf | Frontend-Tests |
|---|---|
| Referenzumgebung, `main` und P0 | 483/483 bestanden |
| OB, P0-Branch | 471/483 – 11 × TX29 (Pixelvergleich), 1 × T09 |
| OB, `main` (ohne P0) | dieselben 11 × TX29 rot; T09 in diesem Lauf grün |
| OB, P0-Branch, T09 dreimal einzeln | grün · grün · rot |

### 1.3 TX29 – Pixelvergleich

Abweichungsanteil je Sicht (Toleranz 0,1 %): SYSTEM_FIELD_OVERVIEW 2,93 % · TOPOLOGY_GRAPH 1,28 % ·
TEMPORAL_STATE_EXPLORER 2,68 % · OBSERVATION_INSPECTOR 2,05 % · FORWARD_SWEEP_INSPECTOR 4,33 % ·
INVERSE_SWEEP_INSPECTOR 5,35 % · STRUCTURAL_GAP_INSPECTOR 2,76 % · ARCHITECTURAL_CLOSURE_INSPECTOR 2,12 % ·
STRUCTURAL_METRICS 5,76 % · SCENARIO_COMPARISON 1,62 % · EVENT_TIMELINE 2,79 %.

Untersuchung an STRUCTURAL_METRICS und TOPOLOGY_GRAPH (Screenshot OB gegen Baseline, 1440 × 900):
- Die Diff-Bilder markieren ausschließlich Schriftzeichen und einzelne Kanten; keine Fläche, kein Block ist versetzt.
- Dieselbe Schrift wird auf dem Rechner von OB um wenige Prozent schmaler gerastert. Ursache ist die Schriftglättung
  des Systems (Hinting/Subpixel-Einstellungen von fontconfig), die Chrome unter Linux übernimmt.
- Folge: In einzelnen Karten ändert sich der Zeilenumbruch (Beispiel M02-Karte: „· target 1“ steht in der Baseline in
  der zweiten Zeile, bei OB in der ersten). Darunter verschieben sich Linien um 1 px (Zeilen 143/144, 251/252, …).
- Beste globale Verschiebung zwischen beiden Bildern: (dx, dy) = (0, −1); kein seitlicher Versatz.
- Kein Inhalt abgeschnitten, keine Überlappung, keine fehlende Zahl.

Bewertung als Zustandsdifferenz: Die Pixel-Tests sind an Renderer und Schriftglättung der erzeugenden Umgebung
gebunden. Sie erkennen jede Layoutänderung in dieser Umgebung, prüfen aber keine Browser-Kompatibilität und schlagen
in jeder anderen Umgebung an.

### 1.4 T09 – Lade-Maske nach Tick-Wechsel

`frontend/test/access/guard.test.tsx` · „[T09] stepping the tick masks every timed block immediately …“ prüft
unmittelbar nach dem Tastendruck `ArrowRight` (innerhalb `act`) einen Block mit `data-state="LOADING"`. Das Ergebnis
hängt vom Zeitverhalten ab (grün/grün/rot auf demselben Code). Vermuteter Mechanismus, im Paket zu belegen: Liefert der
Test-Server die Antwort noch innerhalb des `act`-Flushs, ist die Maske bei der Prüfung schon wieder entfernt.

## 2 Verfahren

### 2.1 Pixel-Tests in einer festgelegten Render-Umgebung (Verfahren A)

- Container mit Chrome for Testing in fester Version, festen Schriftpaketen und fester fontconfig
  (Hinting, Antialiasing, Subpixel-Rendering), festen Gerätepixeln und deaktivierter GPU.
- `make visual` startet die TX29-Suite ausschließlich in diesem Container; lokal und in CI dieselben Bilder.
- Referenzbilder werden nur in diesem Container erzeugt und weiterhin nur nach Sichtprüfung ersetzt (ADR-0005 Nr. 10).
- Abnahme: identische Ergebnisse auf zwei verschiedenen Hostsystemen (u. a. Rechner OB).

### 2.2 Regelbasierte Kompatibilitätstests über Browser-Engines (Verfahren B)

- Playwright mit Chromium, Firefox und WebKit; Viewports mindestens 1440 × 900, 1280 × 800, 1920 × 1080; Sprachen EN/DE.
- Geprüft werden Regeln statt Pixel, je Sicht der elf S₀-Sichten und später der S₁-Konfigurationsoberflächen:
  - kein Element mit Inhalt außerhalb seines Containers (`scrollWidth ≤ clientWidth` bzw. Clipping-Prüfung),
  - keine Überlappung von Text-Elementen,
  - alle Pflichtelemente sichtbar (Kennzahlen, Status, Herkunftsmarken TEST FIXTURE/CUSTOMER),
  - Tastaturbedienung und Fokusreihenfolge,
  - axe-core ohne kritische Befunde,
  - keine Konsolenfehler, keine fehlgeschlagenen Requests.
- Zeilenumbrüche sind ausdrücklich erlaubt.

### 2.3 T09 stabilisieren (Verfahren C)

- Antwortzeit des Test-Servers für diesen Test kontrollieren (verzögerte Auslieferung bis zur Prüfung) oder die Maske
  über einen ausgelösten Zustandswechsel prüfen statt über einen Zeitpunkt.
- Abnahme: 50 Wiederholungen ohne Fehler in Referenzumgebung und auf dem Rechner von OB.

## 3 Einordnung

| Punkt | Wert |
|---|---|
| Ausführung | S₁.2 (Verfahren A und C) und S₁.3 (Verfahren B, inklusive S₁-Oberflächen) |
| Abhängigkeit | keine zu S₁.1-Backend-Phasen P1–P6 |
| Unverändert bis dahin | TX29-Tests, Referenzbilder, Toleranz 0,1 %, T09 |
| Verantwortlich | Frontend (Gemini) mit Claude; Freigabe OB |
