# S₁.2 Studios — visueller Feinschliff · Bericht

Stand 2026-12-02 · Branch `s1/ui` · Auftrag: die Studios visuell stärker als CIRA-Raum, semiotisch klarer codiert,
ohne neue Funktion, ohne Änderung an Interaktionslogik, Backend-Verträgen oder S₀-Ansichten.

## Leitidee

Farbe behält in den Studios genau die Bedeutung, die sie in S₀ hat. Raumfarben bezeichnen einen Gegenstand,
Bewertungsfarben einen Zustand, Abwesenheit bleibt leer und farblos. Neue Bedeutungen kommen nicht dazu. Die Studios
stehen auf demselben Feld wie die Analyse: Emblem, Netz, Panels, Pillenformen.

## Was sich geändert hat (rein visuell)

| Bereich | vorher | jetzt | warum |
|---|---|---|---|
| Hintergrund | glatte Fläche | dasselbe Umgebungsfeld wie S₀ (Emblem, Ringe, Netz; nur im freien Raum, unter Text gedämpft) | ein zusammenhängender CIRA-Raum |
| Kopfzeile | Textlinks | „◀ Analyse“ und die Kette 1 Daten — 2 KI — 3 Lauf & Reihe; aktive Station als Pille | die drei Studios lesen sich als ein Ablauf |
| Studio-Zeichen | – | Daten: Quadrat in `space.actual` (die definierte Welt) · KI: Quadrat mit Kern in `space.reconstructed` (die Rekonstruktion) · Lauf: Ring im Markenlicht (der ganze Kreislauf) | S₀-Silhouetten: Ω_A □, Ω_R ⊡; Herkunft der Akzentfarbe ist semantisch, nicht dekorativ |
| Titel | Zweckzeile | Studioname als Ansichtstitel (wie S₀) mit Zweckzeile | Orientierung wie in der Analyse |
| Panels | neutral | S₀-Panel mit Akzentkante in der Studiofarbe | Zugehörigkeit ohne Flächenfarbe |
| Betriebsband | Punkt + Text | Pillen im S₀-Exec-Format: Dienst, Bereit/Nicht bereit, Tresor, Unterbrechungen | gleiche Form für Zustände wie in S₀ |
| Laufzustand (SEM-048) | Punkt + Wort | Pille; Punktfarbe aus der Bewertung: abgeschlossen `eval.coherent`, teilweise geteilt coherent/partial, fehlgeschlagen/blockiert `eval.violation`, aktiv im Markenlicht, „gesendet? unbekannt“ gestrichelt in `space.observed`, unterbrochen hohl, abgebrochen gedimmt | Status auf einen Blick, Rhythmen unverändert |
| Bereitschaft R0–R4 | Liste | Kaskade: eine Linie, ein Knoten je Stufe; bereit gefüllt `eval.coherent`, nicht bereit `eval.violation`, nicht ausgewertet hohl | ein Weg, kein Raster |
| Reifegrad (SEM-042) | Rahmen | Kontur härtet: Entwurf gestrichelt → gültig durchgezogen mit Bewertungspunkt → eingefroren doppelt mit Kristallraute im Markenlicht; zurückgezogen durchgestrichen | „Frozen“ ist sofort erkennbar |
| Herkunft (SEM-043) | Rahmen | S₀-Herkunftssprache: synthetisch mit schraffiertem Feld (wie die Testvorlage in S₀), Kundendaten doppelt umrandet | gleiche Sprache wie das S₀-Herkunftsabzeichen |
| Vorschau (SEM-044) | gepunkteter Rahmen | gepunkteter Rahmen, Kopfleiste mit der S₀-Schraffur für offene Information | eine Vorschau liest sich nie wie ein Ergebnis |
| Nicht auswertbar (SEM-045) | Text | leerer Platz auf Void, gestrichelt, regungslos | Abwesenheit wie in S₀, nie eine Null |
| Eigentümerentscheidung (SEM-047) | Text | Flagge im Markenlicht | Entscheidungen des Eigentümers heben sich ab |
| Fehler | rote Kante | rote Kante mit leichter Tönung, Code in `eval.violation` | klarer, ohne Alarmfläche |
| Primäraktion | Rahmen | Pille im Akzentlicht (wie „Living organism“ in S₀); übrige Aktionen ruhig | der nächste Schritt ist sichtbar |
| Formulare | Standard | Void-Mulden, Fokus in der Studiofarbe, Beschriftungen im Mikro-Register | ruhiger, lesbarer |
| Vergleich | halbe Breite | volle Breite; nur Abweichungen (nicht vergleichbar, nicht auswertbar) in `eval.partial`, Übereinstimmung neutral | keine Rangfolge, aber Auffälliges sichtbar |
| Monitor | Raster | Slots als Zeilen mit Pille, Zellen-Detail mit Akzentkante | lesbar bei vielen Slots |

## Was gleich geblieben ist

- Funktion und Interaktion: dieselben Aufrufe, Felder, Schalter, URL-Zustände und Datenattribute; alle Studio-Tests
  und der Browserlauf durch alle drei Studios laufen unverändert.
- Markup: nur Layout-Hüllen (Umgebungsfeld, Titelkopf, Vergleich unterhalb der zwei Spalten) und dekorative Spans
  (`aria-hidden`) für Kettenglieder und Studiozeichen.
- Backend, Verträge, Semiontik-Register und Begriffe unverändert. Alle Farben, Abstände und Linien kommen aus den
  Tokens; keine Rohfarben, keine px-Werte. Reduzierte Bewegung: kein Puls.
- S₀: unverändert. Die neuen Regeln wirken nur unter `.s1-shell`; die 33 S₀-Referenzbilder sind unverändert (Stand
  der Einstiegsabnahme), der Bildvergleich TX29 ist grün.

## Screenshots

`cira_final_daten.png`, `cira_final_ki.png`, `cira_final_lauf.png`, `cira_final_vergleich.png` (1440 × 900, Chrome
gegen echtes Backend, aus dem Browserlauf).

## Prüfung

`make verify` grün: Backend 377 bestanden + 1 übersprungen (manueller OpenAI-Test), Frontend 962 / 962 inklusive der
33 S₀-Referenzbilder, des Browserlaufs durch alle drei Studios und der Rollen-, Kontrast- und Architekturprüfungen
(lint-arch 180 Dateien, 0 Befunde). Ein Gesamtlauf davor hatte einen roten S₀-Bewegungstest (Hover-Echo, Timing
unter Volllast); einzeln wiederholt und im nächsten Gesamtlauf grün, S₀-Code unverändert.
