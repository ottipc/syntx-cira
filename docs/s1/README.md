# S₁.1 — Dynamic AI, Data and Experiment Configuration

Normative basis: `SYNTX_CIRA_S1_1_IMPLEMENTATION_ARCHITECTURE_v1.1.md` (this folder). S₀ (v1.0.2) stays frozen;
S₁ changes S₀ only additively (enum values) and where the architecture names an S₀ fix (FB-…/COR-09/OD-06).

| Path | Content |
|---|---|
| `adr/ADR-S1-nn-*.md` | S₁ decisions and implementation precisions (separate namespace, not part of the S₀ ADR register) |
| `reports/Pn.md` | phase report: changes, deviations, test results |
| `TEST_REGISTER.md` | S₁ test IDs (`@pytest.mark.s1t`) and their phase |
| `WP_FRONTEND_TESTABILITY.md` | work package „Frontend-Testbarkeit“ (planned for S₁.2/S₁.3) |

Phases (v1.1 18): I0 ✔ · P0 ✔ · P1 AI ✔ · P2 Data ✔ · P3 LIVE (fake) ✔ · P4 Experiments ✔ · P5 real provider ✔ (OpenAI, first fully valid live run 2026-12-02, P5.1–P5.4) · P6 acceptance ✔ (S1T-ACC-01…03 on local staging and in compose containers) · consolidation ✔ (ADR-S1-09, `reports/S1_1_CONSOLIDATION.md`; release OB).
