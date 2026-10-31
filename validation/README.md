# Current validation and study tooling

These are maintained software controls and reusable analysis/protocol modules,
including inherited protocols whose versioned names retain their meaning.
Historical execution results, freezes, consumed markers, and audit seals are
canonical only under `../history/frozen/`; no old freeze attests to this current
source tree. The three source-baseline/lineage JSON files here are historical
reference inputs, not current-source verification claims.

Run the explicit root `make check` targets for software, formal, native, and
frozen-byte verification. Do not recursively execute every script here: some are
historical analysis or new-study entry points and may construct scientific worlds
or write output. New scientific execution requires separate authorization, a new
output directory, and matching approval for its new source freeze. Do not reuse a
historical freeze or delete consumed markers.

The v17 freeze tool now requires explicit `--audit-directory` and `--plan-path`;
it no longer reads untracked sibling workspaces. Its exposure scan includes prior freeze, attempt and admission records in the
frozen history, so historical seeds cannot silently be called unseen. The optional
v05 parity replay requires `--archive` and validates the supplied v0.4 archive
hash against the retained release inventory. Neither is a default test target.

## Retired and newly declared RNG domains

The active v16 freeze entry point refuses the already exposed fixed seeds
16001–16008. Seed-0 development controls remain testable; designing another v16
holdout is a separate protocol decision, not a packaging operation.

The active v18 freeze API requires `freeze(path, rng_domain="...")`, or the CLI
`freeze --manifest ... --rng-domain ...`. Missing domains and the original
`v18-owner-exit-fresh-v1` are rejected before output/world construction. Declared
domains **and actual RNG seed maps** are screened against included JSON records
under active validation, frozen history, runs and evidence. Old records without
a domain label are still checked through their RNG maps. This is a check against
included local records, not a global guarantee of novelty: external evidence
must also be reviewed before authorizing a study. The starting states and
contexts remain reused historical states; new continuation streams are not new
independent starting-state replications. Old v18 manifests are reference-only
and cannot be executed by the active schema-v2 runner.

Earlier v11–v14 experiment launchers retain fixed historical seeds and local
output-overwrite protection. They are replay/exploratory tooling, not certified
fresh-holdout launchers. Do not infer freshness from a new directory or hash.
