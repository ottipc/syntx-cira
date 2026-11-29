# ADR-0010 — Organismische Bewegungsgrammatik (Living NSFE Addendum v1.3)

Status: ACCEPTED · Owner Architecture Evolution GO + Full Implementation GO, 2026-11-28; GPT bestätigt
Branch: `review/lnsfe-organism` (ab `lnsfe-visual-cp7`; CP7 bleibt erhalten). Freeze v1.2.0, Addendum v1.2.1, `main`,
Deployment und System unverändert.

## Kontext
CP7 blieb in der Wahrnehmung des Owners hinter der DLL-Referenz zurück. Die DLL-Videoanalyse (2026-11-28) zeigte:
Lebendigkeit entsteht aus einer Frequenzhierarchie mit Kern-Dominanz, sichtbaren Impulsen, Rotation, mehrschichtigen
Leuchthäuten und zentripetaler Hover-Resonanz. Der Owner hat die Weiterentwicklung der visuellen Gesetze freigegeben,
bei Erhalt der Daten- und Zustandssemantik.

## Entscheidung
Addendum v1.3 (`docs/architecture/living-nsfe/ADDENDUM_v1.3_Bewegungsgrammatik.md`): Bewegungsgrammatik G1–G13, alle
Perioden Harmonische von 14 s, jede Form genau eine Bedeutung, Prozesssignale aus dem tatsächlichen Zustand.

## Folgen
- L11 (Checker) erlaubt Grammatikträger `.og-*`; Text bleibt ausgeschlossen (neue Gegenprobe).
- P3 (Browser): Bandplan statt einer Periode, Budget ≤ 160 Schichten, Eigenschaften opacity/transform/stroke-dashoffset.
- Leistung: Keine SVG-Filter auf der Bühne (bei Dauerbewegung wird die Bühne je Frame neu gerastert); DEC-09-Textur
  entfällt. Der Frame-Budget-Governor (05.6.3) bleibt unverändert und kann auf schwacher Hardware auf VL1 begrenzen;
  Herz, Puls, Rotation, Impulse und Glyphen laufen auch dort.

| Zeile | Datum | Inhalt |
|---|---|---|
| O1 | 2026-11-28 | G1–G13 in View 00 umgesetzt: Doppelschlag, Pulswelle (endet an der Barriere), Vorwärts-/Invers-Orbits nach Stufenstatus, Impulse auf deklarierten Bahnen (Anzahl aus lebenden Zeichen), Bewertungsbahnen Ω_A/Ω_R → Brücke, Absorption und stehende Welle an der Wand, undulierende Auren (rotierende Ellipsen, organspezifische Takte), Lichtlauf in den Organen, Zellatem nach Bestimmtheit, Atem der Leere (V0), Interferenz (SEM-011), Funktions-Glyphen F01–F07 nach Stufenstatus, Resonanz (Hover/Fokus → Herz → Partner), Tiefen-Orbits; Lupe v1.3 (sechs Intensitäten 0–2,5); Demo-Kopplungen (Schritt 7 Herz hält, Schritt 8 Orbits ruhen), Sprechtext v1.3; G13-Halo-Aufladung in allen Sichten (VL3). Tests `grammar.test.ts` (8), L11-Gegenproben, P3 angepasst |
| O1-Gate | 2026-11-28 | Gate (Phase-05-Umfang) auf `d8a8d0a` bestanden: 1176 Tests, 0/0, `docs/test-reports/lnsfe-organism-gate-o1.json` (`sha256:e7bbe5d4…`). Tag `lnsfe-organism-cp8` |
| O2 | 2026-11-28 | Addendum v1.3.1 (CP9): ein Phasenfeld (Feldkörper/Bahnimpulse aus der Ankunft der Pulswelle, Satelliten auf Feldwinkeln), Leuchthäute +6/+12/+20 px mit Verlaufsfüllung, Sinus-Easing und weicher Doppelschlag, Kometen-Impulse, Hover ohne Tempowechsel und ≤ 15 % Dämpfung (Resonanzkorona im halben Takt), Randlicht und Tiefenstaffelung, Tick-Ereignis, Kuramoto-Kohärenzring (r im Inspektor), Presets Studio · Leinwand · Ruhig, G14 Zeitstrom (eine Masteruhr, acht Knoten, Sprung per Klick/Pfeiltasten). Tests `grammar.test.ts` (15) |
| O2b | 2026-11-28 | H9 Lesbarkeit (Owner-Wunsch für die Präsentation): „Achte auf“-Zeile je Demo-Schritt (EN/DE), Legende „Bewegung lesen“, Dekor-Partikel aus. Test `grammar.test.ts` (16) |
| O2-Gate | 2026-11-28 | Gate (Phase-05-Umfang) auf `1599a03` bestanden: 1184 Tests, 0/0, `docs/test-reports/lnsfe-organism-gate-o2.json` (`sha256:be3de058…`). Tag `lnsfe-organism-cp9` |
| O3 | 2026-11-29 | Addendum v1.3.2 (CP10): Glow-Ränder ohne Rotation, Pulsstärke aus Organvitalität × Auren-Regler; Rücksprung „Living organism“ in Zone A (Experiment, Tick, Sprache erhalten); Demo-Regie `src/demo/Director.tsx` über beide GUIs mit Masteruhr im Sitzungsspeicher, G15 Demo-Zeiger, Overlay mit Zeitstrom, Kurztext und Watch-Zeile; lokale View-00-Demo entfällt (Button startet die Regie). Tests `grammar.test.ts` (19) |
| O3-Fix | 2026-11-29 | IC-32: Rücksprung-Pille kompakt, DE „Organismus“; TX29-Baselines (33) nach Sichtprüfung ersetzt, Differenz ausschließlich Zone A. |
| O3-Gate | 2026-11-29 | Gate `lnsfe-organism-gate-o3.json`: 1187 Tests, 0 fehlgeschlagen, 0 übersprungen, Commit `69d22a9`, sha256:ae35beed…; Tag `lnsfe-organism-cp10`. |
| O4 | 2026-11-29 | Addendum v1.3.3 (M1–M9, G16): Bewegungsebenen, Phasenkaskade der Organe (Zellphasen L5 unverändert), ruhige Bahnen mit 28-s-Drift und Ereignisverstärkung, Herz in vier Schichten (Tiefenwelle, Leuchtatmung, Korona, Schockwelle + Organ-Aufflammen), dreischichtige Membran ohne Rotation, Feldraum als Compositor-Ebene, Tiefenpunkte entfallen; Beschriftungshierarchie (Funktion im Feldkörper), Statuszeile, Demo-Bühne. Ebenen 71 (CP10: 73). IC-33: Budgetfenster nach Aufwärmphase. |
| O4-Gate | 2026-11-29 | Gate `lnsfe-organism-gate-o4.json`: 1195 Tests, 0 fehlgeschlagen, 0 übersprungen, Commit `8cc73b2`, sha256:629401c3…; Tag `lnsfe-organism-cp11`. |
