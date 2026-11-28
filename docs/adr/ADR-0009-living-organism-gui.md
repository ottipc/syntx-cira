# ADR-0009 — Organismische GUI (Living NSFE v1.2.0)

Status: ACCEPTED (Rahmen) · Einträge je Einheit L0–L9
Datum: 2026-11-28 · Branch `feature/living-nsfe` ab `4e08ec7` · Klasse F2 (Gestaltung ohne Semantikwirkung, E-07) mit einer
Gesetzesrevision der GUI-Architektur v2.0.3 (05.14), beschlossen im Architecture Freeze (DQ-02)
Grundlage: `docs/architecture/living-nsfe/…_v1.2.0_FROZEN.md`, Freeze-Vermerk `ARCHITECTURE_FREEZE_LNSFE_v1.2.0.md`.

## Entscheidung
- Vitalität ist ein redundantes Zeichen der Bestimmtheit (LNP-13). Sie wirkt nur auf Vitalkanälen (Halo, Membran),
  nie auf Inhalt, Text, Werte, Abwesenheit oder Fixzeichen (LNP-14).
- Kanalgesetz v2.0.3 05.14 wird um zwei Kanäle erweitert: **V** (Vital, Band R 0,04–0,10 Hz, zyklisch, je Komponente
  gemeinsam) und **Φ** (Phase, Band 0,5–1,2 s, einmalig nach Fokusakt). D, I, S bleiben unverändert.
- Mastertakt 14 s (`brand.breath`); `network.pulse` auf 14 s harmonisiert (DQ-07).
- Leistungsstufen VL0–VL3; Standard VL1, VL3 experimentell (SK-01).

## Rahmen
- Keine Änderung an Backend, Verträgen, Schemas, Endpunkten, Metriken, eingefrorenen Bündeln, `demo.steps.json`,
  Produktfilm oder `main`. Sichtbarer Text nur aus `cira.terms.yaml`.
- Generierte Dateien nur über Generatoren (E-10), keine Ignore-Einträge (E-16), keine gelockerten Tests (E-09).
- Vertragsänderungen (CR-ORG-01 View 00, CR-ORG-02 Schale in der URL, CR-ORG-03 Präzision) sind F3 und nicht Teil
  dieses ADR; View 00 entsteht zunächst als Prüfstandsseite außerhalb von `VIEW_IDS` (DQ-04).
- Bestehende Baselines bleiben bitgleich: Organismuszeit im Testmodus eingefroren, Halo-Skalierung 1 (DQ-09).

## Einträge
| Einheit | Datum | Inhalt |
|---|---|---|
| L0 | 2026-11-28 | Architektur v1.2.0 FROZEN, Freeze-Vermerk und dieses ADR ins Repository; keine Codeänderung |
| L1 | 2026-11-28 | Register v1.2.0: Vitalitätsklassen und Vitalkanäle je SEM (11.4), SEM-039 Mitatmung, SEM-040 Entscheidungssiegel, DEC-09, Tokengruppen band/vital/phase/potential/silence/membrane/homotopy, `perception_origin`; `network.pulse` 9 s → 14 s (DQ-03); Generator prüft L1/L11/L12/L17/L19/L20, LNP-01, 22.4, AC-17; Korrektur IC-25 |
| L2 | 2026-11-28 | Orakel vor dem Kern: `semiontics/organism/math.ts` (Kreismetrik, goldene Spreizung und Kapazität, geschlossene Kuramoto-Lösung, kritische Dämpfung, ρ_κ, Biegung, Membranfunktion mit Invariante und Flächenbedingung); `test/organism/oracle.test.ts` reproduziert K1, K2, K3, K4, K5, C1, C2, C3 aus Kap. 24 |
| L3 | 2026-11-28 | Uhr und Stufen: `organism/clock.ts` (Uhrautomat mit Vorrang FROZEN_TEST > STATIC_REDUCED > PAUSED_USER > SUSPENDED_ENV > RUNNING, Bänder, gemeinsame Zeitleiste, Stufen VL0–VL3 mit Budgetdecke, Homöostase-Sollwert), Kontext `useOrganism`, `shell/OrganismProvider` (`data-organism-clock`, `data-organism-level` am Shell-Wurzelelement; Budgetfenster und Modal/Quarantäne-Beobachter nur bei Dauerbewegung), `shell/OrganismControls` (Pause und Stufenwahl im Steuerungspanel der Zone A, damit Ruhebild und Baselines unverändert bleiben; VL3 als experimentell markiert). Pause friert auch MOT01/02 (LNP-21). Testmodus über `window.__ciraOrganismTest` aus dem Harness |
| L4 | 2026-11-28 | Halo (SK-04): `semAttrs` setzt `data-vit` (Klasse) genau auf lebenden Trägern (SEM-018 je epistemischer Klasse); `organism/vital.ts` (Klasse, Faktor v(K), Ausdehnung e = min(A_max·v·h·min(w,h)/2, Abstand/2 − g_min − Ring), Nachbarabstand); Halo als Haarlinienring **außerhalb der Border-Box** (`box-shadow` am Pseudoelement, Inset = Rahmenbreiten), daher Inhalt über alle Phasen bitgleich (AC-12); SVG-Träger der Topologie mit eigenem `vit-halo`-Element; `shell/useVitalSync` plant je Änderung, richtet alle Halo-Animationen über `startTime` auf Ψ(τ) aus, Ereignisvorrang (LNP-28) faltet den Ring per individueller `scale` in 80 ms ein, MOT26 atmet nach Klassenwechsel neu ein (nicht auf exempten Trägern). Präzisierungen (F2): Halo nur in VL3 sichtbar und montiert — bei Skalierung 1 ist er per Konstruktion unsichtbar, VL1 entspricht damit exakt der heutigen GUI; MOT26 nur bei Attributwechsel desselben Elements; Halofarbe über die Rollenvariable `--ink-2` (V3T04) |
| L5 | 2026-11-28 | Kopplung und Phasen: `organism/phase.ts` — Fokusgraph G_F genau gleich der Resolver-Menge der Sicht (AC-01), Ruhegraph G_R nur aus deklarierten Kopplungen (Sicht 02: Relationen mit Kopplungsstatus EFFECTIVE), Komponenten per Union-Find, goldene Spreizung mit Grundphase auf Platz 0 und Degradation (n_φ = 7 bei 30°, Rest atmet mit dem Grund bei v₁), Fokusphasen (Sternkopplung), Einrastplan MOT23/24 (12 Stützstellen auf der geschlossenen Kurve, höchstens Band Φ). FocusScope bildet die Spec generisch für alle 11 Sichten aus Ids, Sichtmodell und Resolver und setzt `data-vit-psi`/`data-vit-ground` nur in VL3; `useVitalSync` richtet Halos nach Elementphase aus und plant das Einrasten zeitgesteuert, nicht je Frame. Präzisierung (F2): der je Sicht vorgesehene Selektor `organism(vm)` ist der vorhandene Resolver; FocusScope setzt ihn zusammen, damit keine zweite Relationsquelle entsteht |
| L6 | 2026-11-28 | Raumfunktionen (rein, in `semiontics/organism/`): `potential.ts` (Gleichgewicht nur mit + − × ÷ √, Summation nach Id, Barriere und Stillsaum als Projektion nach jedem Schritt, Fokusanziehung ≤ δ_foc kritisch gedämpft, keine Wirkung in ALIGN/CASCADE/SPIRAL), `membrane.ts` (Zeichnen nur mit Invariante und Flächenbedingung, Radialkontur, Lücken offener Mitglieder), `zoom.ts` (DOI aus Strukturebene und Graphabstand; ζ-Startwerte), `shell.ts` (Orbit-Biegung, Poincaré-Radius, Möbius, Power-Zellen, gestufte Homotopie in Wellen ≤ k_mov), `identity.ts` (ID(O) ohne Lagen; R2–R4). Linter L11, L12, L13, L16, L21, L24, L26 mit Gegenproben in `test/organism/laws.test.ts`; L15, L23, L25 in `space.test.ts`; L17, L19, L20 im Generator; L18 im Browser. Offen für L8/L9: L14 (FROZEN_TEST über zwei Läufe), L27 (Frame-Audit K1–K7), L28 (Evaluationsbrücke) |
| L7 | 2026-11-28 | Topologie-Schalen in Sicht 02: `shellLayout` (ALIGN = heutiges Layout; ORBIT Ring mit Sehnenabstand ≥ Diagonale + d_min; HYPER Fokus im Zentrum, Ringe nach Strukturabstand über ρ_κ; CELL Power-Zellen über den heutigen Lagen), alle Lagen, Eckpunkte und Kantenpfade in `semiontics` (INV-STR-08, TX26); MOT27 als eine WAAPI-Animation je Knoten mit vorberechneten Keyframes der gestuften Homotopie (absolute Lage, weil die CSS-Transformation das SVG-Attribut ersetzt); Kanten treten während der Bewegung zurück; U_org `shell` mit Wahl im Steuerungspanel. Fläche wächst, statt Text zu skalieren (L21). Erweiterte Erwartung im L3-Steuerungstest um die Schalengruppe |
