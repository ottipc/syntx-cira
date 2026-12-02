# S₁.1 · Konsolidierung vor der Gesamtabnahme · Bericht und Prüfpaket

Stand 2026-12-02 · Branch `s1/p6-consolidation` (auf `s1/p6-acceptance` @ 2dcf68b) · Auftrag: Durchsicht der gesamten
S₁.1-Implementierung, Befunde beheben ohne neue Funktionen, Systemverträge und Messinvarianten erhalten, `main`
unverändert (42f352f) · Präzisierungen ADR-S1-09

## Ergebnis

| Bereich | Ergebnis |
|---|---|
| `make verify` | grün: Backend 376 bestanden + 1 übersprungen (manueller OpenAI-Test), Frontend 483, mypy 143 Dateien, 28 Importverträge, Schemas/Snapshots/Importlinter in sync |
| Abnahme S1T-ACC-01…03, lokales Staging (`--local`) | 3 / 3 PASS — Commit d877841, 2026-12-02 14:28; ACC-03 Kundenlauf: Status PARTIAL (11.1: local stages COMPLETED, every model slot BLOCKED), Modell-Slots FORWARD/t0 BLOCKED, INVERSE/t0 BLOCKED, lokale Slots EMULATION COMPLETED, EVALUATION PARTIAL, OBSERVATION COMPLETED, versendet 0 |
| Abnahme S1T-ACC-01…03 gegen Docker-Compose-Container | 3 / 3 PASS (Commit d877841, Image aus unverändertem Dockerfile, S₁-Override, Owner-Token im Container) |
| Neustart Container | Owner-Token, Tresor und Credential bleiben; Readiness R2 READY nach Neustart |
| S₀-Invarianten | `git diff 42f352f HEAD` leer für `backend/app/metrics/m*.py`, `observation/`, `emulator/`, `core/canonical_json.py`, `docker-compose.yml`; Regressionsbündel und 426 Snapshots in sync |
| Architektur ↔ Code | 14.2: alle 59 Routen vorhanden, 2 dokumentierte Ergänzungen; Testregister ↔ Tests: 108 IDs, keine fehlt, keine überzählig; 19.1: alle 11 Variablen gelesen; kein TODO/FIXME; keine Geheimnisse in Logs |

## Befunde und was damit passiert ist

| # | Befund | Behandlung |
|---|---|---|
| 1 | Blockierter Kundenlauf zeigt PARTIAL statt BLOCKED | **Vertragskonform, keine Änderung.** 11.1 aggregiert alle geplanten Slots; Emulation und Beobachtung laufen lokal (COMPLETED), nur die Modell-Slots sind BLOCKED ⇒ PARTIAL. Die Abnahme prüft und berichtet jetzt jeden Slot: alle Modell-Slots BLOCKED mit `CUSTOMER_DATA_NOT_ALLOWED`, 0 versendet. Die frühere Einschätzung „BLOCKED wäre richtiger“ ist zurückgenommen |
| 2 | `tools/cira_admin.py` fehlte im Image — im Docker-Betrieb kein Owner-Token möglich, alle S₁-Owner-Routen verschlossen | **behoben:** eine COPY-Zeile im Dockerfile |
| 3 | Compose ohne S₁-Teile (19.2: Tresor-Secret, Egress-Allowlist, Limits) | **behoben:** `docker-compose.s1.yml` als Override; S₀-Datei unverändert |
| 4 | Compose-Pfad war „extern“ | **getestet** in echten Containern (siehe Ergebnis). Basisimage `python:3.13-slim` lokal ersetzt (Docker Hub aus der Bauumgebung gesperrt): Python 3.13 dieser Maschine mit genau den `pyproject.toml`-Abhängigkeiten. Frontend-Container (Node-Basis) nicht gebaut |
| 5 | T-5: Laufzeit der Θ-Vorschau nie gemessen; mit 5000 Knoten × 200 Ticks liefe eine synchrone Vorschau stundenlang | **gemessen:** Aufwand ≈ Knoten × Ticks², 95 % in der S₀-Byte-Abrechnung des Beobachtungsbündels. Standardgrenzen jetzt **1000 Knoten × 50 Ticks** (≈ 11 s), per Umgebung anhebbar. S₀-Kern nicht angefasst |
| 6 | `/readiness` (#59) meldete „ready“ allein aus dem Store; Tresor und Worker ignoriert | **behoben** nach 14.2: ready ⇔ Store ∧ Tresor ∧ Worker. Reines S₀-Compose meldet daher ehrlich 503 (kein Tresor); `/health` und der Compose-Healthcheck unverändert |
| 7 | Aufwand der S₀-Beobachtung auch in echten Läufen großer Topologien | dokumentiert, nicht geändert (S₀ eingefroren, messrelevante Bytes) → Owner-Entscheidung |

Messwerte T-5 (synthetische Kettentopologien, derselbe S₀-Codepfad, Median):

| Knoten × Ticks | 1000×20 | 200×50 | 500×50 | 1000×50 | 2000×50 | 5000×6 | 5000×20 | 200×200 |
|---|---|---|---|---|---|---|---|---|
| Sekunden | 1,9 | 1,7 | 4,2 | 11,2 | 26,6 | 9,2 | 36,7 | 29,5 |

## Gesammelte Owner-Entscheidungen (OB)

| # | Entscheidung | Vorschlag / Stand |
|---|---|---|
| O-1 | Freigabe S₁.1 (P0–P6 + Konsolidierung) und Merge-Weg nach `main` | Branches liegen getrennt und sind gepusht; `main` unberührt |
| O-2 | Vorschaugrenzen-Standard 1000 Knoten × 50 Ticks (T-5) | bestätigen oder per `CIRA_PREVIEW_MAX_NODES` / `_TICKS` anders setzen |
| O-3 | S₀-Optimierung der Beobachtungs-Byte-Abrechnung (byte-identisch) für große Läufe | offen; außerhalb S₁, berührt eingefrorenen S₀-Kern |
| O-4 | T-7 rechtliche Freigabe vor `customer_data_allowed` an `api.openai.com` | offen; Preset steht auf aus |
| O-5 | Durchgang ACC-01 über die Oberfläche | sobald die S₁-UI (Gemini-Paket) vorliegt |
| O-6 | `attests_dated_snapshots` für OpenAI (Modellbeleg PINNED_ATTESTED) | Standard aus (ADR-S1-07 #5) |
| O-7 | Übergang ins Produktivsystem | eigene Freigabe; hier nichts verändert |
| O-8 | Netzwerkseitige Egress-Regel (19.2 „Netzwerkregel im Compose“) | App-seitige Sperre aktiv (leere Allowlist = kein Versand); eine Netzwerkregel braucht Infrastruktur (Egress-Proxy/Firewall) |

## Prüfpaket für die unabhängige Gegenprüfung

**Stand und Herkunft**

| Branch | Commit | Inhalt |
|---|---|---|
| `main` | 42f352f | unverändert (S₀ v1.0.2) |
| `s1/p0-foundation` … `s1/p4-experiments` | 754c758 · 793bef2 · e595649 · b6ea191 · 0083896 | Phasen P0–P4 |
| `s1/p5-provider` | 9d0365b | P5 inkl. P5.1–P5.4 und Abschluss |
| `s1/p6-acceptance` | 2dcf68b | P6 Abnahme |
| `s1/p6-consolidation` | Code d877841, Bericht = Spitze des Branches | Konsolidierung, ADR-S1-09 |

Geänderte Dateien in der Konsolidierung: `backend/Dockerfile`, `backend/app/api/routers_s1.py` (#59),
`backend/app/config.py` (Vorschaugrenzen), `docker-compose.s1.yml` (neu), `tools/cira_acceptance.py` (Slot-Prüfung),
`backend/tests/s1/test_p6_acceptance.py` (4 neue Tests), Doku.

**Nachprüfen — Befehle**

```bash
git log --oneline 42f352f..s1/p6-consolidation           # 16 Commits S₁.1 (P0 … Konsolidierung)
git diff --stat 42f352f s1/p6-consolidation -- 'backend/app/metrics/m[0-9]*.py' backend/app/observation \
  backend/app/emulator backend/app/core/canonical_json.py docker-compose.yml       # leer = S₀-Kern unverändert
make verify                                                # 376 + 1 / 483
python3 tools/cira_acceptance.py --local                   # S1T-ACC-01…03 gegen frischen Backend-Prozess
python3 tools/cira_admin.py vault-key ~/.cira/vault.key    # einmalig
docker compose -f docker-compose.yml -f docker-compose.s1.yml up --build --wait backend
docker compose -f docker-compose.yml -f docker-compose.s1.yml exec backend python /cira/tools/cira_admin.py init
python3 tools/cira_acceptance.py --api http://127.0.0.1:8000 --token <token>
```

**Kritisch anzusehen** (wo Fehler am ehesten stecken würden)

1. Statusaggregation 11.1 vs. Erwartung „BLOCKED“ (`contracts/status.py:aggregate_terminal`, `project_subject_status`).
2. Ausgabevertrag P5.4 (`syntx_adapter/compiler.py`) gegen Transducer, Schema und Evidenzprüfung — Abgleichstest
   `test_output_contract_matches_every_check` (33 Verstoßfälle).
3. Aufrufprotokoll und Absturzmatrix 13.5 (`execution/service.py`, `execution/calls.py`), Abgleich
   MARK_NOT_SENT / AUTHORIZE_RESEND / ABANDON.
4. Sendeschranken 08.3 (Egress, Kundendaten, Kontext, Limits) — `execution/service.py:_guards`.
5. Job-Ergebnis nach 202 im Hintergrundbetrieb (`api/routers_s1_exec.py:job_result`, In-Memory, max. 1000).
6. `/readiness`-Semantik (#59) und ihre Wirkung auf Betrieb (kein Verbraucher außer Mensch/Monitoring).
7. Vorschaugrenzen (T-5) gegen den erwarteten Kundenumfang.

**Bekannte Grenzen**

- Echte Modellläufe nur gegen OpenAI `gpt-4o-mini-2024-07-18` (P5, vier Läufe, letzter vollständig gültig); andere
  Anbieter sind Konfiguration der Familie `openai_compatible`, aber nicht live geprüft.
- Inhaltliche Rekonstruktionsabweichungen (P5 Lauf 4: n05 Stand t0, `goal:n03_healthy` NOT_MET) sind Messgegenstand,
  kein Fehler.
- Frontend-Container und S₁-Oberfläche nicht Teil dieser Prüfung.
- Job-Ergebnisse überleben keinen Prozessneustart (die gespeicherten Artefakte schon).

## Review GPT (2026-12-02) und festgehaltene Integrationspunkte

GPT hat Bericht, ADR-S1-09, Architektur v1.1 und den Konsolidierungs-Diff unabhängig gelesen (Testsuite nicht selbst
ausgeführt). Ergebnis: Statusaggregation 11.1 bleibt; Compose, Readiness und Vorschaugrenzen nachvollziehbar.
Festgehalten für die abschließende Integration:

| # | Punkt | Stand / Vorgabe |
|---|---|---|
| I-1 | Docker-Abnahme mit dem regulären Basisimage `python:3.13-slim` | offen; hier nur mit lokal nachgebautem Basisimage geprüft (Docker Hub gesperrt). Ablauf: Prüfpaket-Befehle oben auf einer Maschine mit Registry-Zugang, danach `tools/cira_acceptance.py --api …` |
| I-2 | Netzwerkseitige Egress-Beschränkung beim Deployment | offen (= O-8); app-seitig: leere Allowlist ⇒ kein Versand (08.3 (5)). Beim Deployment zusätzlich Firewall/Egress-Proxy, nur die freigegebenen Provider-Hosts |
| I-3 | Job-Ergebnis-Recovery als Integrationspunkt für die UI (Gemini) | belegt 2026-12-02: `GET /s1/exec/jobs/{id}/result` liefert das Ergebnis eines beendeten Jobs; nach einem Prozessneustart 404, die Job-Ereignisse (`GET /s1/exec/jobs/{id}`) bleiben mit Endzustand erhalten. Recovery-Weg der UI: Validierung → `GET /s1/data/definitions/{kind}/{id}` (Bericht, Status); Intake → `GET /s1/data/intakes/{id}`; Snapshot → denselben `POST /s1/data/snapshots` erneut senden: gleicher Inhalt ⇒ gleicher `snapshot_hash` (deterministisch, geprüft), danach `GET /s1/data/snapshots/{hash}` |
| I-4 | Sichtbare Ladezustände für die Θ-Vorschau (UI) | Vorgabe an die UI: `POST /s1/data/theta-preview` antwortet synchron, an den Grenzen (1000 Knoten × 50 Ticks) ≈ 11 s auf der Referenzmaschine, auf schwächerer Hardware länger; Ladezustand anzeigen, `PREVIEW_LIMIT_EXCEEDED` als verständliche Meldung mit den Grenzen |

Vorschläge GPT zu den Owner-Entscheidungen (Entscheidung bleibt bei OB):

| # | Vorschlag GPT |
|---|---|
| O-1 | Merge nach `main` erst nach der UI-Integration |
| O-2 | Vorschaugrenzen 1000 × 50 beibehalten |
| O-3 | S₀-Optimierung zurückstellen |
| O-4 | Kundendatenfreigabe an `api.openai.com` deaktiviert lassen (bis T-7) |
| O-5 | UI-Abnahme (ACC-01 über die Oberfläche) nach Gemini |
| O-6 | Modellbeleg unverändert (`attests_dated_snapshots` aus) |
| O-7 | Produktivfreigabe nach der Gesamtabnahme |
| O-8 | Egress-Regel beim Deployment (= I-2) |

Produktumfang unverändert: generische Datenauswahl, generische KI-Auswahl, Rekonstruktion und Auswertung; keine
neuen Funktionen.

## Einspielen (OB, ein Befehl)

```bash
cd ~/Entwicklung/syntx-circa
./cira-import.sh syntx-cira_s1_consolidation.bundle --acceptance
```
