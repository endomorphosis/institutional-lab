# v18 execution and recovery provenance

Main terminal marker reports 432 logical branches / 5,184 branch ticks, 24 warmup ticks, 72 supplementary verification ticks and 5,280 total physical ticks. Independent terminal audit PASS: `../v18_audit/FINAL_INDEPENDENT_AUDIT.md`; seal SHA-256 `186d1a9c066e94c90cf9b1a39cdc0a32e5d7b95a2b02c85bee9d3baa9bd94f08` (81 files).

## First interruption

The initial environment loss left 172 admissions, 171 completed planning branches and partial branch `planning/joint_s17002_favorable_p3/r1_b1_honest` with all twelve retained tick rows but no final endpoint/payoff/completion. No heldout transitions or planning commitment existed. Original 1,214-file evidence was sealed and retained.

The first final recovery replayed two twelve-tick warmups and the interrupted branch, matching retained evidence, then continued 260 never-admitted branches. It referenced the 171 prior completions with relative links. The original 74 scientific bindings stayed unchanged; the recovery harness was separately frozen. An earlier amendment beginning `250…` was revoked while unconsumed, before a portability fix; it did not execute transitions.

## Second interruption

The next environment loss left 375 completed branches (216 planning, 159 heldout), 376 admissions and partial `heldout/joint_s17002_favorable_p2/r2_b1_honest` with all twelve tick rows, a zero-byte endpoint and no payoff/completion. The now-final planning commitment was copied and pinned byte-for-byte before reconstruction.

Recovery2 replayed the two warmups and the interrupted branch under exact comparison, then executed the 56 never-admitted branches. The remaining 57 logical completions therefore comprise one replay and 56 new branches—not 57 new admissions. Relative links reference 375 earlier completions. All original and first-recovery output trees, partial artifacts and consumed markers remain preserved.

## Exact identities

- Scientific freeze: `1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946`.
- First executed recovery freeze: `119b2bc0835a07dedccace4a83a280700558f9689cef7919ff54bb6b51f4c154`.
- Second recovery freeze: `7152a8af9b853130a1243ec0a52c422a05bbafeb87f1404a12f38977118a0dd5`.
- Planning commitment: `050bcfb0cbe5b9d248fdb7fa02dc43191595a2a06f5370825004acabef813d1d`.
- Terminal frozen analysis: `44e5c9f54e7a982058c53631b9c775204311e2c104ff471c9c38437f6a3402d1`.

## Why replay was necessary

Typed serialization captures values, types, ordering and RNG contents but not mutable alias identity. An equal typed snapshot alone does not prove decoder bisimulation. Recovery used factory-created worlds and deterministic warmup replay instead of assuming that decoded objects preserved all future behavior. Exact replay evidence is a local recovery check, not whole-program refinement.

Each recovery added 24 warmup-verification ticks plus twelve repeated interrupted-branch ticks. The two interrupted originals remain counted rather than erased. Logical 5,208 ticks plus supplementary 72 equals 5,280 physical ticks. Replays are not new seeds, conditions, independent samples or policy-search opportunities.

## Portable graph

Frozen recovery invariants include exact `os.readlink` strings. A release must retain the closed relative link graph across `institutional_lab_v18/`, `v18_recovery/` and `v18_recovery2/`, not silently omit directory symlinks or replace them with materialized copies while claiming those invariants still hold. A complete-union safe extractor validates link targets stay within the common extraction root and restores exact text. Compact-only test support is distinct from full raw-evidence restoration.


## Exact profile reuse and finite exposure

The audit identifies 396 unique literal initial-state/RNG/action profiles among 432 branches and 11 unique primary comparison pairs per stage among twelve context labels. Seed17001 p3/p5 are exact duplicate physical profiles: their two selected-barrier losses are one comparison under two labels, not independent replications. All original managers are dead by the horizon endpoint; no endogenous original-manager reappointment occurs. The finite objective includes no heir continuation value. Main trajectories contain no nonzero personal financing/migration debits; nonzero-cost handling is tested in development controls only. Seed17002 p3/p5 have an unfunded first-only scheduled tick despite later opportunities, so their lack of first-tick diversion is not deterrence.
