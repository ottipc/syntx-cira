# Living NSFE — Addendum v1.3 · Organismische Bewegungsgrammatik

Status: **beschlossen** (Owner Architecture Evolution GO + Full Implementation GO, 2026-11-28; GPT bestätigt). Gilt für
View 00 (M1) auf `review/lnsfe-organism`. Baut auf v1.2.0 FROZEN und Addendum v1.2.1 auf; CP7 (`lnsfe-visual-cp7`) bleibt
als eigener Stand erhalten. Referenz: DLL-Videoanalyse vom 2026-11-28 (Frequenzhierarchie, Kern-Dominanz,
zentripetale Hover-Resonanz).

## Grundsatz

Bewegung ist die Sprache des Organismus. **Alles lebt, und jede Bewegungsform hat genau eine Bedeutung** (10.1 bleibt:
zwei Bedeutungen teilen nie eine Form). Ein Herz gibt den Takt; alle Perioden sind Harmonische des Mastertakts
T = 14 s (28 · 14 · 7 · 3,5 · 1,75 s; Rotation 56 / 112 s). Dadurch bleibt alles phasengekoppelt.

## Bewegungsgrammatik G1–G13

| # | Form | Bedeutung | Träger | Takt | Zustand, aus dem sie folgt |
|---|---|---|---|---|---|
| G1 | Doppelschlag (lub-dub) | Systemzeit, Leben von CIRA | Herz, Korona | 7 s | immer (Uhr RUNNING) |
| G2 | Pulswelle, vom Herz nach außen | Takt erreicht die Teile; Laufzeit = topologische Distanz | Ring über dem beleuchteten Sektor | 7 s | immer; endet an der Barriere |
| G3 | Rotation im Uhrzeigersinn | Vorwärtsrekonstruktion | Forward-Orbit | 56 s (läuft: 28 s) | Stufe FORWARD COMPLETED/RUNNING, sonst still |
| G4 | Gegenrotation | Inverse (zielgeführte) Rekonstruktion | Inverse-Orbit | 56 s (läuft: 28 s) | Stufe INVERSE COMPLETED/RUNNING, sonst still |
| G5 | Lichtimpuls entlang einer Bahn | Informationsfluss in Flussrichtung | Kelch-Bahnen F03→Ω_A→F04→Ω_O→F05→Ω_R, Bewertungsbahnen Ω_A/Ω_R→Brücke | 3,5 s | Impulszahl je Bahn aus der Zahl belegter Zeichen im Zielorgan |
| G6 | Absorption an der Wand | Barriere: nichts kreuzt, außer durch F04 | Aufleuchten an den Wänden, wenn G2 eintrifft | 7 s | immer |
| G7 | Stehende Welle | Barriere als Potentialwand | Wandschimmer | 7 s | immer |
| G8 | Undulierende Aura (rotierende Ellipsen) | Organleben | drei Auraschichten je Organ | Ω_A 14 s · Ω_O 7 s · Ω_R 3,5 s | immer |
| G9 | Zellatem nach Bestimmtheit | V3 kräftig, V2 verzögert, V1 suchend | Halos | 7 s | Epistemik/Status der Zelle |
| G10 | Atem der Leere | ehrliche Abwesenheit (V0) | dunkler Indigo-Halo, zieht sich zusammen, nie heller als der Grund | 28 s | V0 (nicht beobachtet, nicht bestimmt …) |
| G11 | Interferenz | verletzte Regel (SEM-011) | zwei gegenphasige Ringe | 3,5 s | Regel FALSE |
| G12 | Funktions-Glyph je Feld | Funktion der Schicht; Rhythmus = Stufenstatus | F01 Graph · F02 Rauten · F03 Emulatorkreis · F04 Blende · F05 Gegenringe · F06 Waage · F07 Raster | COMPLETED 14 s ruhig · RUNNING 3,5 s · FAILED/BLOCKED stockend · sonst still | `stage_status` |
| G13 | Resonanz (Hover/Fokus) | Ansprache: Aufladung, Rückkopplung zum Zentrum | Element lädt sich auf, übrige gedimmt; Impuls Element → Herz → Partner | 1,75 s | Hover oder Fokus |

Tiefe: drei Partikel-Orbits mit Parallaxe (hinten 112 s, Mitte 56 s gegenläufig, vorne 28 s), Dekor ohne Bedeutung
(DEC-10-Familie). Licht nur vom Herz.

## Weiterentwickelte Gesetze

| Gesetz (v1.2.x) | v1.3 |
|---|---|
| 10.3 „Bewegung entlang von Linien verboten (RES-05)“ | Impulse (G5) **nur** entlang deklarierter Relationen, Richtung = Fluss; nie über die Barriere außer durch F04 |
| keine Rotation | Rotation nur als G3/G4 (Vorwärts/Invers) und als Dekor-Parallaxe |
| Bänder: R 10–25 s, keine zweite Rhythmik | nur Harmonische von 14 s; schnellste Periode 1,75 s (0,57 Hz, Blitzgrenze < 3 Hz bleibt) |
| A_max 4–8 %, Hub ±8 % (D3) | Herz ≤ 8 % Skalierung, +45 % Leuchtdichte; Auren ≤ 12 %; Zellen ≤ 6 % — je × Intensitätsregler 0–2,5 |
| V0: keine Bewegung | V0 hat eine eigene Form (G10), dunkel, langsam, nie heller als der Grund |
| L11: Vitalanimation nur an Halo/Membran | Vitalanimation nur an Grammatikträgern (`.og-*`, Halo, Membran, Bahnimpuls); nie an Text |

**Unverändert:** Werte, Zahlen und Text bewegen sich nie; keine erfundenen Daten; Zustandssemantik und Raumtreue;
Rot nur für Verletzung/Barriere; Pause, Escape, reduzierte Bewegung (alles statisch), Quarantäne friert alles;
jede Prozessbewegung folgt dem tatsächlichen Zustand (G3, G4, G5, G12).

## Kalibrierung

Lupe v1.3: sechs Intensitätsregler 0–2,5 (Herz, Auren, Impulse, Rotation, Zellen, Tiefe) zusätzlich zu den vier
D3-Reglern; Live-Werte, Export als JSON. Endwerte als ADR-Zeile.

Änderungskontrolle: ADR-0010.
