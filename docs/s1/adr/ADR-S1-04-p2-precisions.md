# ADR-S1-04 — P2 implementation precisions (Dynamic Data Configuration)

Status: ACCEPTED
Date: 2026-12-01

| # | v1.1 says | Implemented | Reason |
|---|---|---|---|
| 1 | CollectionRule with `fields` | additionally `children` (nested collections, iterator relative to the element; `@` iterates the element itself) | S₀ topologies nest attributes inside nodes; without nesting the mapping could not build them |
| 2 | `id_compose` from fields | parts are paths (`$…`, `@…`) **or literals**; separators `_ . / - :` | S₀ ids such as `attr:<node>/<name>` and `rel:<type>:<src>:<tgt>` need literal parts |
| 3 | path subset `$.a.b`, `[*]`, `[?(@.k=='v')]` | plus `[n]`; every read is recorded with its concrete path (unmapped detection, dispositions) | traceability of every value |
| 4 | null policies | `REJECT` + required ⇒ error (UNMAPPED), not required ⇒ EXCLUDED; `EXPLICIT_UNKNOWN` ⇒ explicit null, LOSSY_DECLARED — the S₀ contract decides whether null is allowed; `NOT_APPLICABLE_IF_DECLARED` ⇒ field omitted (S₀ contract default applies) | nothing is repaired; the S₀ contract stays the judge |
| 5 | `SourceSnapshot` | identity = SHA-256 of the bytes (`body_sha256`); same bytes ⇒ same source; carries `origin` (CUSTOMER default, SYNTHETIC on declaration) | stable reference for mappings, intakes and snapshots |
| 6 | intake states | sequence `CREATED → UPLOADED → PARSED → MAPPED → DEFINITIONS_CREATED → VALIDATED` (or `FAILED`); validation inside the intake uses the definitions of the same intake as bases | a definition must exist before it can be validated |
| 7 | long work as jobs (202) | validate, intake and snapshot run as jobs; with background execution off they run inline (`JobQueue(inline=True)`); preconditions (status FROZEN/RETIRED, closure) are request errors 409/422, not job failures | same event trail, deterministic tests |
| 8 | status `STALE_BASE` | derived on read (`effective_status`): a FROZEN revision whose base is RETIRED; the stored status stays FROZEN | no write cascade; history stays exact |
| 9 | derivations AUTHORED, FROM_FIXTURE, FROM_SNAPSHOT, FROM_MAPPING | plus `FROM_REVISION` (copy of an existing revision as start of a new one) | UI „duplicate and edit“ |
| 10 | origin CUSTOMER propagates | authored definitions need an explicit origin; origin is inherited along REF bindings; snapshot origin = CUSTOMER if any element is CUSTOMER | no silent SYNTHETIC label on customer data |
| 11 | ANNOTATIONS | library id `ann:<…>` (or `library_id`); structural check accepts nodes, attributes, relations and rules as subjects | S₀ annotation cases reference rules |
| 12 | VAL bases | missing VAL base ⇒ report INVALID with rule `bases`; REF base not in the library ⇒ UNVERIFIED + INVALID | no validation without its bases |
| 13 | `observation/preview.py` | `data/theta.py` | `app.observation` must not import `app.emulator` (import rules) |
| 14 | M06 projection | weighted share of applicable attributes observed KNOWN per tick, with the chosen weight set; explicitly a preview, not a measurement | the metric kernel is not called outside F06 |
| 15 | pseudonym table in the vault | namespace key (HMAC-SHA256) as vault entry `pseud:<ns>`; reverse table as AES-GCM records in the vault; available only with a vault key | stable pseudonyms, nothing readable on disk |
| 16 | form schemas for definition kinds | S₀ JSON schema plus a server-derived `x-cira-ui` overlay (widget from the JSON type) | S₀ contracts stay unchanged (INV-24 still holds) |
| 17 | re-validation | FROZEN and RETIRED revisions are not re-validated (409); a new content is a new revision | frozen means frozen |
