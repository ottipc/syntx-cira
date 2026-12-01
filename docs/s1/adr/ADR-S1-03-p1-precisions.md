# ADR-S1-03 — P1 implementation precisions (Dynamic AI Configuration)

Status: ACCEPTED
Date: 2026-12-01

| # | v1.1 says | Implemented | Reason |
|---|---|---|---|
| 1 | ProviderPlugin with `to_wire`, `from_wire`, `count_tokens_locally` | P1 delivers configuration, validation, capabilities and the metadata probe; the call path methods follow in P3 with ModelRequest | ModelRequest is a P3 contract |
| 2 | `config_schema()/model_schema()/parameter_schema()` return JSON schemas | each family declares three pydantic form models; their JSON schema (with `x-cira-ui`) is served to the UI and the **same model** validates on the server | one source for form and validation (INV-24), no extra JSON-schema dependency |
| 3 | `prov:<id>:r<rev>` | ids carry their prefix (`prov:…`, `mdl:…`, `pset:…`, `eprof:…`, `cred:…`); logical key `<id>:r<rev>`, credentials `<id>:v<n>`, bindings `bind:<hex>` | same scheme, no double prefix |
| 4 | „Ändern heißt neue Revision“ | a POST with identical content to the latest revision returns that revision and writes nothing | no revision noise from repeated form submits |
| 5 | R0–R4 | readiness of a binding without run subject: R3 `NOT_EVALUATED` (approval is subject-specific, P3); R4 evaluates its static part (context bound, egress allowlist; `fake` needs no egress); new state `NOT_EVALUATED` | readiness per binding is what the UI shows before a run exists |
| 6 | `ExecutionBinding.credential: StableId` | optional, together with `credential_version`, for providers with `auth_scheme = NONE` | self-hosted endpoints without auth |
| 7 | Idempotency-Key on writes | mandatory on every `/s1` POST; records in the configuration index (`kind = idem`); for credential requests only a digest of the secret enters the record | v1.1 14.1; secrets never persisted outside the vault |
| 8 | AES-256-GCM vault | dependency `cryptography>=42.0.5,<51` (range, so existing installations such as pyOpenSSL 24 keep working; tested with 42.0.5 and 50.0.1); key file 32 bytes raw or base64; `tools/cira_admin.py vault-key FILE`; PENDING versions removed on start | stdlib has no AEAD |
| 9 | engine_profile written by F05 „über Fassade“ | the F08 service writes profiles with the F05 FieldWriter (capability W = F05) | single writer per type (TX01) |
| 10 | schema refs `contract/{name}` | input models (`ProviderConfigInput`, `ModelConfigInput`, `ParameterSetInput`, `EngineProfileInput`, `CredentialInput`, `CredentialRotateInput`, `BindingInput`, `ProbeInput`) are the form contracts; the server adds id revision and plugin version | the UI never invents revisions |
| 11 | text policy per profile | new profiles default to `OMIT_OPTIONAL_DISPLAY_LABELS` | v1.1 A.2 (OD-12.a) |
| 12 | probe „nur Metadaten“ | `openai_compatible`: `GET <endpoint><models_path>`; only after the egress allowlist check; HTTP proxies from the environment are honoured | — |
