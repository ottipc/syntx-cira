# Living NSFE v1.2.1 — Kalibrier-Addendum (zu v1.2.0 FROZEN)

Status: BESCHLOSSEN 2026-11-28 (Vier-System-Kalibrierung: OB, GPT, Gemini, Claude). Gilt auf `review/lnsfe-visual`.
Der Freeze v1.2.0 bleibt unverändert; dieses Addendum präzisiert ihn. Alle Gesetze LNP-01…40, L11…L28 bleiben in Kraft.
Ziel: vollständige Manifestation M1 (Kelch-Strom) in View 00 nach dem Zielbild vom 2026-11-28.

| Nr. | Gegenstand | Beschluss | Bezug |
|---|---|---|---|
| D1 | Membranschwelle, Nachweis | θ₀ = (m_H + o_H)/2, sofern θ₀ > 0 und gültig; sonst Mitte von [max(o_H, 0)/(1−\|a\|), m_H/(1+\|a\|)] — der Hintergrund (f → 0) zählt als Nichtmitglied. Leeres Intervall ⇒ keine Membran, Rahmen. Flächenbedingung wird durch zertifizierte adaptive Abtastung bewiesen: Raster je Zeichenfläche ab 5×5, Verfeinerung bis höchstens 41×41, je Rasterzelle lokale Lipschitz-Restschranke; die globale Schranke L_H entfällt als Pflichtnachweis. K5/C1 unverändert. | 9.6.3, 21.4.5 b, LNP-37, L23 |
| D2 | Membranmaßstab | Feldeinheit = Zellabstand des Lappens; σ = 0,75, λ = 1,1 | 9.6.2 |
| D3 | Wahrnehmungsprofile | Profil *analytisch* = Startwerte v1.2.0 (Sichten 01–11). Profil *manifest* (View 00): Ring-Deckkraft 0,35–0,45, Helligkeitshub ±8 %, A_max 6–8 %, Ring 1–2 px, Takt 10–14 s (Band R). Endwerte aus der Kalibrier-Lupe, als Kalibrierpunkte festgehalten (LF-17) | 9.2, 20.7, 22.4 |
| D4 | Spannungsfeld | Statische Salienzform von SEM-011 (verletzte Regel): rotes Radialfeld um betroffene Zellen, unbewegt (VX-Verhalten), nur bei Ergebnis FALSE aus der Governance-Projektion | 11.4, TX23 |
| D5 | Dekor | DEC-10 Bahnen und Partikel in `brand.core`, statisch oder im Band R; DEC-09 als deterministische statische Textur (fester Seed, keine Laufzeitsimulation). Jedes Dekor ist durch die Belegungskarte von Text und Zeichen ausgeschlossen | DEC-09, R10, 9.6.5 |
| D6 | Organhaut | Membran mit Raum-Tint und weichem Leuchten in der Raumfarbe als Teil des Membranträgers (kein Dekor); Kontrastminimum für Text auf der Haut im Generator geprüft | 11.11, L17 |
| D7 | Ω-Typografie | Ω mit echtem Tiefstand (A, O, R) in IBM Plex Sans über ein Primitiv; Notation `Ω_A` bleibt intern. Gilt zunächst nur für View 00 | 11.11, TX24 |
| D8 | Ort der View 00 | Prüfstandsroute `/bench/living/<id>` außerhalb `VIEW_IDS`; Portale als Navigation mit Fokusübergabe über die URL; CR-ORG-01 unverändert offen (F3) | 21.6 |
| D9 | Umfang | M1 vollständig. M2–M5 sowie Z2 nicht Teil dieses Ziels | 15.16 |

Änderungskontrolle: Endwerte aus D3 und Abweichungen bei der Umsetzung werden als Zeilen in ADR-0009 geführt.
