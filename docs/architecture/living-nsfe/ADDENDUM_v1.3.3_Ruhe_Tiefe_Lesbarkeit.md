# Living NSFE — Addendum v1.3.3 · Ruhe, Tiefe, Lesbarkeit (CP11)

Status: **beschlossen** (Owner + GPT + Gemini, Architecture Evolution GO und Full Implementation GO CP11, 2026-11-29;
Kalibrierung A = B = C = D = ja). Ergänzt v1.3 / v1.3.1 / v1.3.2; CP10 (`lnsfe-organism-cp10`) bleibt als eigener Stand erhalten.
Freeze v1.2.0 unverändert: Werte bewegen sich nie, Text bewegt sich nie, nur deklarierte Bahnen tragen Licht, keine SVG-Filter auf der Bühne.

| # | Regel |
|---|---|
| M1 | **Bewegungsebenen.** Primär (Herz, aktive Organe, Fokus): 7/14 s, hohe Amplitude. Sekundär (Organ-Membranen, Impulse, Resonanzantworten, Glyphen): 7/14 s, mittlere Amplitude. Tertiär (Linien, Bahnen, Raum): 28/56/112 s, Licht ±10 %. Jede Periode bleibt eine Harmonische von 14 s. |
| M2 | **Phasenkaskade.** Alle drei Organe atmen in 14 s; das Herz zuerst, Ω_A folgt um 120°, Ω_O um 240°, Ω_R schließt den Kreis (360° = mit dem nächsten Herzschlag). Membranen und Lichtwelle ihrer Bahnen folgen der Organphase. Die semantischen Eigenrhythmen (Ω_A ruhig, Ω_R arbeitet) bleiben als Oberton im innersten Lauf (28 / 14 / 7 s). Die Ruhephasen der Zellen (L5, MOT23) bleiben unverändert. |
| M3 | **Ruhige Linien.** Bahnen halb so stark, Grundhelligkeit ≈ 35 %. Grunddynamik: ein feines Punktmuster driftet in 28 s in Flussrichtung. Impulse 7 s statt 3,5 s, Anzahl weiter aus dem Zustand (G5). **Ereignisverstärkung:** Zeitschritt oder Fokus schickt einmalig (1,75 s) einen hellen Impuls über jede deklarierte Bahn. |
| M4 | **Herz in vier Schichten.** (1) Tiefenwelle: drei Lichtringe laufen im Kern nach außen, versetzt um 14/3 s. (2) Leuchtatmung: Kernlicht atmet in 14 s. (3) Korona: weiche Strahlen ziehen in 112 s. (4) Schockwelle je Zeitschritt; erreicht sie ein Organ, flammt dessen Membran auf (Ereignis). Beim Betreten der Bühne eine Willkommensblüte (Ereignis). Die Tiefenumläufe G4 entfallen; die Tiefe trägt der Feldraum (M6). |
| M5 | **Membran in drei Schichten, ohne Rotation.** Innere Leuchthaut auf dem Organkörper, Saum (+6 px), äußerer Lichthof (Verlauf, kein Filter). Peristaltik: innen zuerst, Saum 0,4 s, Hof 0,8 s später. Hub und Helligkeit = Vitalität 0–10 × Auren-Regler. Spannung (verletzte Regel im Organ) färbt den Hof rot. |
| M6 | **Feldraum.** Hinter der Bühne eine eigene Ebene: Vignette um das Herz, drei Raumnebel hinter ihren Organen, Herzlicht, zwei Sternenschichten mit Parallaxe, wenige funkelnde Sterne. Nur `transform`/`opacity`, 28–112 s, Compositor-Ebenen. Dekor ohne Daten (DEC). Der Tiefen-Regler steuert seine Stärke. |
| M7 | **Beschriftungshierarchie.** Feldkörper: Nummer klein, Funktion groß im Körper (STRUCTURE, RULES, SIMULATE, OBSERVE, RECONSTRUCT, EVALUATE, INTERFACE), Funktionszeile auf dem Bogen. Titel ≥ 12, Unterzeilen ≥ 11 Einheiten, Organtitel 16; alle Bühnentexte mit dunklem Kontrastsaum (paint-order, kein Filter); die dunkelste Tinte entfällt auf der Bühne. Nur Begriffe aus `cira.terms.yaml` (EN/DE). |
| M8 | **Statuszeile** unter dem Herz: Zeitschritt, verletzte Regeln, offene Entscheidungen — gezählt aus den vorhandenen Projektionen, keine neue Rechnung. |
| M9 | **Demo-Bühne.** Während der Demo dimmen die Seitenpanels (die Entscheidungsphase hebt das linke Panel), die Bühne füllt die Höhe über dem flacheren Overlay; je Phase treten nicht beteiligte Zonen auf 55–70 % zurück. Analytische GUI: aktiver Menüpunkt und Fokusrahmen deutlicher, nur während der Demo. Zeitplan, Aktionen und Sprechtext unverändert. |
| G16 | **Ereignisverstärkung** (M3) ist ein Ereignis (`event-*`), kein Rhythmus: einmal pro Zeitschritt oder Fokuswechsel. |

Leistung: Die Zahl der dauernd animierten Ebenen darf nicht steigen (≤ 160, P3); die Tiefenpunkte (12 Ebenen) und die
Weichzeichner-Haut entfallen, der Feldraum läuft auf Compositor-Ebenen außerhalb der SVG-Bühne.

Falsifier: eine Periode außerhalb der 14-s-Harmonischen · eine rotierende Membran · ein Wert oder Text in Bewegung ·
ein SVG-Filter auf der Bühne · eine Bühnenbeschriftung unter 11 Einheiten in den neuen Klassen · ein Feldtitel, der
seinen Körper verlässt · mehr animierte Ebenen als in CP10.
