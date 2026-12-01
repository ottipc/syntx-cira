# ADR-S1-02 — P0 implementation precisions

Status: ACCEPTED
Date: 2026-12-01

Precisions taken while implementing P0. Each keeps the architecture's intent; none changes an S₀ byte.

| # | v1.1 says | Implemented | Reason |
|---|---|---|---|
| 1 | `coupling_matrix.json` △ with 38 carriers | separate `contracts/coupling_matrix_s1.json` (F08–F10, T19–T38, 8 new prohibitions, S₁ capabilities, S₁ import rules); `capabilities()` and the import-linter generator merge both | `/fields` and the eleven S₀ views read the S₀ matrix; adding fields there would change the GUI and 426 snapshots |
| 2 | all POST need the owner token | `/s1/**` always needs the owner; S₀ writes need it **as soon as an owner token is configured** (`tools/cira_admin.py init`); without a token S₀ behaves as before | keeps the local demo, the frontend and all S₀ tests unchanged; production enables the token once |
| 3 | `ExecTime = datetime` | contracts carry UTC ISO strings with `x-cira-time-domain`; the clock is read only in `app/execution/clock.py` | TX08 forbids clock imports in contracts |
| 4 | `core/status.py` | `contracts/status.py` | import rule: `app.core` must not import `app.contracts` |
| 5 | shared S₁ types in `contracts/common.py` | `contracts/s1_common.py`; `common.py` only gets the enum values | S₀ module diff stays enum-only |
| 6 | contracts for 27 types in P0 | registry mechanism in P0 with `job_event`; each phase registers its types, capabilities grow with them | a type is registered when its writer exists (TX01/TX04 check writer = code) |
| 7 | `contracts.execution` forbids `contracts.f03/f04_record/f06` imports | not as import rule for `app.execution` | rules are transitive and `app.store` reaches all S₀ contracts through the registry; the content barrier is the capability layer (L3) |
| 8 | Idempotency-Key in AUTH tests | follows in P1 with the first `/s1` write routes; CORS already allows `Authorization`/`Idempotency-Key` | no `/s1` write route exists in P0 |
| 9 | FB-07 asynchronous resweep | job path exists (`JobQueue`, task `RESWEEP`); S₀ route `POST …/sweeps` keeps its synchronous response form | v1.1 14.4: S₀ route path and form unchanged |
| 10 | status over the slot plan (FB-19) | for S₁ runs (`create_from(…, s1=True)`); S₀ `status()` unchanged | S₀ frozen; S₁ runs carry the plan |
| 11 | `ticks = []` ⇒ NOT_APPLICABLE | S₀ route returns `{"sweep_ids": []}` without events; ticks outside the plan ⇒ 422 | FB-26 |
| 12 | S₁ runs need a stability tick fixed in advance | `create_from(s1=True)` rejects `stability.enabled` without tick (`PLAN_INVALID`) | OD-19; slot plan must be complete before execution |
