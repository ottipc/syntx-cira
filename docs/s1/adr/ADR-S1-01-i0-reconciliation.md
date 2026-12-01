# ADR-S1-01 — I0 reconciliation with the code (main @ 42f352f)

Status: ACCEPTED
Date: 2026-12-01

## Context
S₁.1 v1.0 carried code facts as [CODE-O]/[RECON]. The repository was read on 2026-12-01 (read-only).

## Decision
The findings C-01…C-33 (architecture v1.1, Anhang C) are binding. Pins O and V are branches whose backend and
contracts equal `main`; S₁ is built on `main`. S₀ contracts change only by additive enum values (`FieldId` F08–F10,
`ErrorCode`/`ErrorCodeC`, `RecoveryAction`; `AdapterKind.LIVE` follows in P3), which changes generated schemas and TS
types but no stored byte.

## Consequences
`make sync` regenerates `contracts/schemas`, TS contracts and terminology; the regression bundles stay byte-identical.
New enum values carry EN/DE terms in `frontend/semiontics/cira.terms.yaml` (TX22).
