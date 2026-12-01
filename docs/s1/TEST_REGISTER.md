# S₁ test register

Marker: `@pytest.mark.s1t("S1T-…")`. Phase = phase that introduced the test.

| ID | Phase | Test |
|---|---|---|
| S1T-ARCH-01 | P0 | F08–F10 manifests, packages, TX01 parametrised, S₀ matrix unchanged |
| S1T-ARCH-02 | P0 | S₁ contract modules import only allowed contracts; f05 imports no S₁ module |
| S1T-ARCH-03 | P0 | .importlinter generated from both matrices, lint-imports 0 broken |
| S1T-ARCH-04 | P0 | capabilities cover all types, S₁ never writes S₀ types, 38 carriers / 11 prohibitions |
| S1T-LEG-01 | P0 | metric kernel files blob-identical to main 42f352f |
| S1T-LEG-02 | P0 | S₀ registry/versions unchanged; regression bundle byte-identical with S₁ activity in the store |
| S1T-LEG-03 | P0 | S₀ export carries only S₀ types; export of S₁ experiments ⇒ 422 |
| S1T-LEG-04 | P0 | S₀ stage events identical in S₁ mode; v2 events invisible to S₀ readers |
| S1T-CAN-01 | P0 | duplicate keys / NaN rejected |
| S1T-CAN-02 | P0 | NFC key collision rejected |
| S1T-CAN-03 | P0 | domain_hash separation; S₀ content_hash unchanged |
| S1T-ST-01 | P0 | aggregate_terminal table |
| S1T-ST-02 | P0 | subject status never COMPLETED with open slots; S₁ run COMPLETED over full plan |
| S1T-ST-03 | P0 | resweep tick check 422; `[]` is a no-op |
| S1T-ST-04 | P0 | cancelled counts; S₁ manual repetitions start at attempt 2 |
| S1T-MS-01 | P0 | metric provenance = selected slots; S₀ unchanged |
| S1T-MS-02 | P0 | expected_missing; origin from selection only |
| S1T-AUTH-01 | P0 | owner token hash-only, 0600, rotation, admin tool |
| S1T-AUTH-02 | P0 | no token: S₀ open, /s1 closed |
| S1T-AUTH-03 | P0 | token: writes need it, reads open, CORS allows Authorization |
| S1T-AUTH-04 | P0 | recovery decision explicit (OD-06) |
| S1T-STORE-01 | P0 | transactions all-or-nothing for readers (crash, abort) |
| S1T-STORE-02 | P0 | experiment-free artifacts indexed and revisioned |
| S1T-JOB-01 | P0 | job lifecycle events; missing handler fails visibly |
| S1T-JOB-02 | P0 | restart ⇒ INTERRUPTED; resume explicit |
| S1T-JOB-03 | P0 | cancel queued and running jobs |
| S1T-FB-20 | P0 | merge without capability rejects the direction (FAILED, no merge) |
| S1T-FB-10 | P0 | experiment locks released |
| S1T-FB-22 | P0 | PRESERVED_ENGINE reads through the F05 reader |
