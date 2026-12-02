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
| S1T-AI-01 | P1 | plugin registry, unknown family ⇒ PLUGIN_UNKNOWN, no double registration |
| S1T-AI-02 | P1 | revisions immutable; identical content creates none; public APIs need https |
| S1T-AI-03 | P1 | schema validation per family; unset parameters stay absent |
| S1T-AI-04 | P1 | binding hash deterministic, bound to revisions; compiler view without endpoint/secret; combination checks |
| S1T-AI-05 | P1 | credential rotation: hash unchanged, old version revoked and wiped, readiness R2 follows |
| S1T-AI-06 | P1 | vault PENDING/COMMIT/cleanup, ciphertext only; unavailable key ⇒ 424, readiness shows it |
| S1T-AI-07 | P1 | readiness cascade R0–R4, R3 NOT_EVALUATED, never a permit |
| S1T-AI-08 | P1 | probe: metadata only, no request without credential, 401 ⇒ credential rejected, fake without network |
| S1T-SEC-01 | P1 | secret nowhere outside the vault (files, responses) |
| S1T-SEC-02 | P1 | error texts never contain secrets |
| S1T-SEC-03 | P1 | egress allowlist: exact host/port, no wildcard, empty list allows nothing |
| S1T-UI-01 | P1 | schema index complete; every form field annotated (INV-24) |
| S1T-UI-02 | P1 | annotations valid (widget, ref_kind, unique order); secret widget |
| S1T-UI-03 | P1 | form bounds = server validation |
| S1T-IDEM-01 | P1 | Idempotency-Key required, replayed, conflict 409; /s1 reads need the owner |
| S1T-MAP-01 | P2 | mapping deterministic; same source + mapping ⇒ same definition hashes; no duplicate revision |
| S1T-MAP-02 | P2 | transforms individually (enum_map, id_compose, tick_map, unit_scale, rename, constant, pseudonymize without vault) |
| S1T-MAP-03 | P2 | null policies REJECT / not required / EXPLICIT_UNKNOWN / NOT_APPLICABLE_IF_DECLARED |
| S1T-MAP-04 | P2 | unmapped REPORT/REJECT, AMBIGUOUS duplicate keys, invalid specs rejected |
| S1T-MAP-05 | P2 | pseudonyms stable; reverse table encrypted in the vault |
| S1T-MAP-06 | P2 | preview not persisted, sample limit |
| S1T-DATA-01 | P2 | parser limits and input canon (duplicate keys, UTF-8, depth, base64) |
| S1T-DATA-02 | P2 | intake chain → FROM_MAPPING, CUSTOMER, validated; failing intake |
| S1T-DATA-03 | P2 | data rules DR-01…DR-07 |
| S1T-DATA-04 | P2 | origin inheritance along REF; authored needs origin |
| S1T-DATA-05 | P2 | weight validation (sparse, zero mass, unknown/duplicate attributes) |
| S1T-DEF-01 | P2 | freeze rules (DRAFT, REVIEW note, FROZEN not re-validated, new revision) |
| S1T-DEF-02 | P2 | snapshot only CLOSED + FROZEN; deterministic hash; use view |
| S1T-DEF-03 | P2 | REF/VAL dependencies incl. Θ → topology + governance |
| S1T-DEF-04 | P2 | retired base ⇒ STALE_BASE, snapshot refused, use view not ok, dependents |
| S1T-DEF-05 | P2 | native writers F01/F02/F03/F04/F06, F10 cannot write native types |
| S1T-DEF-06 | P2 | fixture and revision derivation |
| S1T-TH-01 | P2 | Θ preview equals S₀ observation (bundles, budget usage); writes nothing |
| S1T-TH-02 | P2 | target validity, preview limits (413) |
| S1T-EIP-01 | P3 | EIP/1 typed whitelist: key sets, F04 order, no reduction, target goals only, unknown predicate rejected |
| S1T-EIP-02 | P3 | model request and wire body/headers free of ids, hashes, approval, credential, secret; data only as DATA_JSON |
| S1T-EIP-03 | P3 | text policy: labels/descriptions only with FULL; different request hash; part of the binding hash |
| S1T-L5-01 | P3 | Ω_A change at an unobserved attribute ⇒ equal public bundles ⇒ equal request hash in both directions |
| S1T-L6-01 | P3 | forward and inverse are separate requests (target only inverse), two calls per tick |
| S1T-L6-02 | P3 | compiler/adapter stateless: order and repetition independent |
| S1T-F05-01 | P3 | DirectionResultDocument strict (extra keys, coercion, missing step_id, direction rules) |
| S1T-F05-02 | P3 | evidence validation (references, observed values, observability, goals, termination, trace refs) |
| S1T-F05-03 | P3 | transducer without repair (NO_JSON, MULTIPLE_JSON, malformed, duplicate keys, fenced located unchanged) |
| S1T-F05-04 | P3 | merge guard LIVE: without capability FAILED/REJECTED_CAPABILITY, with capability engine-merged |
| S1T-F05-05 | P3 | ModelEvidence per attempt (PINNED_ATTESTED, CLAIM_REPORTED, NOT_REPORTED); one live_sweep_record per direction and attempt; no wall clock |
| S1T-F05-06 | P3 | FAILED branch for rejected output (OUTPUT_INVALID, EVIDENCE_INVALID, MODEL_REFUSED), raw kept, no result; S₀ adapters BLOCKED unchanged |
| S1T-EXEC-01 | P3 | approval binds subject, plan, binding, credential version; revoke, reject, rotation; FIXTURE without; LIVE never at S₀ |
| S1T-EXEC-02 | P3 | CUSTOMER snapshot only to released endpoint with customer approval; blocked before send |
| S1T-EXEC-03 | P3 | call and token limits, also under concurrency (never more reservations than the limit) |
| S1T-EXEC-04 | P3 | no automatic retry of uncertain sends; retries only when nothing was sent or the provider says "not processed" |
| S1T-EXEC-05 | P3 | error mapping onto SweepRun (08.5 table); errors never become results or UNDETERMINED |
| S1T-EXEC-06 | P3 | call event sequence, revision = seq, idempotency and conflicts, terminal states |
| S1T-EXEC-07 | P3 | crash matrix on restart, INTERRUPTED, owner resume, captured response translated without resend |
| S1T-EXEC-08 | P3 | reconciliation MARK_NOT_SENT / AUTHORIZE_RESEND / ABANDON, re-execution, conflicts |
| S1T-EXEC-09 | P3 | context check before every send (no bound, window exceeded, output bound unknown, no local tokenizer) |
| S1T-EXEC-10 | P3 | rate limiting per (endpoint, credential): token buckets, wait bound, RATE_LIMITED before send |
| S1T-SEC-01 | P3 | LIVE path: secret only in the vault; raw responses without authorization headers |
| S1T-EXP-01 | P4 | configurations, series and starts only from CLOSED snapshots of FROZEN definitions |
| S1T-EXP-02 | P4 | groups per axis and fixed other coordinates; every cell in one group per axis; ≤ 8 cells per group |
| S1T-EXP-03 | P4 | axis rules (MODEL, PROFILE, THETA, REPLICATE), LIVE base, Θ override checks, axis claims readable |
| S1T-EXP-04 | P4 | cell plan hash deterministic, new revision ⇒ new plan, cell keys from coordinates |
| S1T-EXP-05 | P4 | one approval per plan, new revision needs a new approval, limits shared across the series, cell events, cell id on calls |
| S1T-EXP-06 | P4 | preflight: groups, identity bound, target validity per Θ, structural eligibility, estimate (calls, tokens), not persisted |
| S1T-CMP-01 | P4 | incomplete or missing manifests ⇒ UNVERIFIED |
| S1T-CMP-02 | P4 | MATCH / MISMATCH from fixed paths and realisation; difference = right − left only for EVALUABLE |
| S1T-CMP-03 | P4 | identity SUFFICIENT / REPORTED_ONLY / MISMATCH / UNKNOWN; ALIAS ⇒ DESCRIPTIVE_ONLY |
| S1T-CMP-04 | P4 | ZERO_DENOMINATOR ≠ INPUT_MISSING, never 0; ABSENT; only ELIGIBLE points contrast |
| S1T-CMP-05 | P4 | no transitivity: every pair judged on its own; no rank, no overall index |
| S1T-STAT-01 | P4 | exact mean and sample variance |
| S1T-STAT-02 | P4 | status per statistic (no evaluable replicates, insufficient replicates) |
| S1T-STAT-03 | P4 | failed replicates counted, never imputed |
| S1T-M10-01 | P4 | M10 eligibility per adapter (FIXTURE, IMPORT, LIVE) with stability evidence |
| S1T-M10-02 | P4 | LEGACY_ARITHMETIC_RESULT keeps m10's value; UNDEFINED; NOT_APPLICABLE; coverage mass |
| S1T-TIME-01 | P4 | time domains in schemas, no wall clock in scientific artifacts, hashes and fingerprints free of time |
| S1T-LIVE-01 | P5 | record and replay: a real-provider run (OpenAI-shaped, over HTTP) exported as fake recordings replays offline with identical reconstructions; unrecorded requests are provider errors |
| S1T-LIVE-02 | P5 | `openai_compatible` over the real HTTP transport (OpenAI-shaped stub): readiness, probe, wire body and headers, 429 with Retry-After, 429 out of credit (`insufficient_quota` / `credit_balance_exhausted`, no retry), backoff without Retry-After, form rules in the instruction text with the live deviations still rejected (P5.3), output contract ↔ every structural/reference/evidence check (P5.4), usage, model evidence, secrets only in the vault; manual run against api.openai.com (`CIRA_LIVE_OPENAI=1`, never in CI) |
| S1T-LIVE-03 | P5 | series end to end over HTTP: MODEL × REPLICATE with stability, 24 calls, comparison and M10 eligibility |
| S1T-ACC-01 | P6 | AI configuration over the API the UI uses: preset, form schemas, provider/model/parameters/credential/profile, sealed binding (same parts ⇒ same hash), readiness R0–R4, secret never echoed (`tools/cira_acceptance.py`) |
| S1T-ACC-02 | P6 | customer JSON → mapping with preview → intake → validate, freeze → closed CUSTOMER snapshot; origin CUSTOMER on sources, definitions, snapshot, use view |
| S1T-ACC-03 | P6 | series MODEL × THETA × REPLICATE (8 cells): preflight, estimate (calls/tokens), approval, run, comparison with state and numeric comparison separate; customer snapshot to an unreleased endpoint blocked before sending; job result readable after a background 202 |
