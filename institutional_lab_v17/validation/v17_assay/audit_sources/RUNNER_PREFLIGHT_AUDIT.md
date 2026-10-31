# V17 independent runner preflight

Status: prospective review and seed0/synthetic tests only. No comparative seeds 17001/17002 transitions, H1/H2 outcome or comparative GO is established here. V16 remains sealed.

## Reviewed graph and information boundary

The fixed graph contains 720 planning branches, 180 paired evaluations and 60 simultaneous-policy evaluations (960 branches/15,840 ticks), plus two common 12-tick warmups (24 ticks). Planning streams are common across conditions, sites, candidate actions and horizons, independently derived for every one of ten named RNGs. Actual evaluation choices must come from the globally committed planning decisions. Simultaneous deployment uses the fixed slot 0 authority and all six site permutations; the four slot diagnostics remain separate and never select a favorable slot. Neutral-rival forecasts are not mutually best-responding joint policies.

Exact evaluation clones preserve the complete warmup RNG state; planning clones never read evaluation getstate and remain identical when evaluation RNG states alone change. Hidden/nested stochastic generators, aliased RNGs, hidden dataclass subclasses and unknown world subclasses fail closed. All mutable world data are copied; only the deeply immutable approved technology graph is shared. Actual funded and unfunded audit/settlement tests leave all ten RNG states unchanged: current observation/removal is deterministic 0/1, not an extra birth-stream draw. Common starting RNG streams are nevertheless not event-indexed identical shocks after state-dependent pairing/eligibility changes.

Every complete branch initialization is independently reconstructible without model imports from the frozen warmup typed state, its declared condition/actions and the independently computed planning seeds. The retained checker validates this complete hash, fixed actors/electorate, source/cache links, initial RNG fingerprints, full event/person continuity, honest continuation, full endpoint state, report brackets and retained payoff hashes. The companion independent receipt callback additionally reconstructs per-person/site food, escrow, signed allowance, paid roles, births, resource identities and objective receipts from raw events, using the decoded initial state as its first-row anchor.

## Tests and repaired prospective findings

Independent normal-mode evidence: 39 tests in `runner_all_tests_normal.log`, plus three offline authorization tests in `runner_authorization_tests_normal.log` (42 total). Optimized component logs exercise the same 42 tests. This includes:

- 13 clone/RNG/hash tests, 3 static matrix tests, 6 synthetic execution-fault tests;
- 6 retained pipeline/corruption tests with seed0 warmup 12 + planning 12/24 + evaluation 12 (60 development ticks per test invocation);
- 7 synthetic commitment/admission graph tests, 4 graph-to-aggregate tests, 3 independent authorization arithmetic tests.

The retained pipeline's latest optimized run completed in 166.584s, including report/event/state reading and independent economic callback; this is a development timing, not a heldout performance promise. A normal 39-test run completed in 166.329s. Repeated development runs were needed for source fixes; they are not additional study seeds or heldout evidence.

Fixed before freeze: hidden slotted dataclass/world state could escape early clone checks; actor/payoff integer-key hashes did not survive JSON roundtrip; initial exact-type whitelist omitted inherited Identity/InstitutionalGenome; partial process-launch/parent-interruption cleanup lacked guaranteed child joins; worker admissions lacked parent-liveness guards. Tests now cover these boundaries. JSON key-coercion collisions are rejected. No scientific outcome motivated these changes.

## Execution and retained audit

Source checks bracket freeze initialization and precede each admission. Exact no-overwrite admission identities reserve the entire attempted horizon, including failures. A shared auto-releasing POSIX lock linearizes STOP against new admissions; atomic complete-file publication prevents partial STOP metadata. Started children are joined after launch/poll failures before quarantine labeling, and orphaned workers cannot continue admitting. A correctness stop quarantines rather than retries; population decline, unfunded actions and unidentified incentives are retained scientific outcomes.

`runner_panel.py` imports no model or runner. It checks source coverage and active auditor byte identity, exact tick-zero states/matrix/stream derivations, common warmup, all 30 decision commitments and planning-only inputs, independent two-stream authorization including all four slots and resident pairwise ties,12/24 prefixes, all 962 admissions/worker partitions/stage ordering, aggregate choice/evaluation/joint provenance and forecast arithmetic. Synthetic tests demonstrate that a much richer heldout rebate cannot replace the committed planning choice. The companion economics audit separately validates utility definitions and H1/H2 interpretation.

Final initialization-only freeze verification and complete comparative artifact audit remain required. A source-bound freeze is not itself run authorization; root must issue explicit GO for its digest. No universal, population-general, constitutional, welfare-optimal, equilibrium or ESS conclusion follows from this assay design.
