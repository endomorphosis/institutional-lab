# Independent v18 implementation review

2026-10-30. Development-only review; no main assay executed or approved.

## Verified findings

Eight independent tests in `institutional_lab_v18/tests/test_v18_audit.py` passed (log: `independent_unit_tests.log`). These cover:

1. A unilateral profile fork changes only the focal immutable mapping; no-change is represented explicitly.
2. Original-person financial scoring uses exact discounting, excludes other people/out-of-window receipts and duplicate payment wrappers, and subtracts actual migration costs.
3. A manager removed at opening cannot transfer its scheduled diversion to the replacement at settlement.
4. A funded barrier consumes one extra actual governance food unit and a separate reserved worker, acts only at the selected origin, and expires without renewal.
5. An unfunded origin restriction request does not become an active barrier.
6. An unfunded destination restriction request does not change the admission quote at the baseline-only opening-liquidity boundary.
7. Identical policy continuations yield identical complete state/RNG hashes; reporting does not mutate state.
8. Three seed-zero legacy-action ticks produce identical complete report and RNG output under frozen v17 and extension-disabled v18 (read-only subprocess uses `-B`).

All fixture changes are conservative initial redistributions in development seed-zero worlds, not new empirical trajectories or screened assay results. Frozen v17 source/evidence was not edited.

## Issue found and repaired during review

The first draft added destination admission overhead whenever a barrier was *requested*, regardless of optional funding availability. This could reject incoming households through an unpaid request, confusing paid origin restraint with an extra admission channel. Implementer changed the quote to add optional labor/food only after baseline overhead and industry funding and when a remaining worker exists. The exact-boundary parity test passes after this change. This remains a one-tick conditional forecast, not a guarantee of next-tick outcomes.

## Design clarifications accepted by designer

- Resident authority uses majority comparison, not a silently substituted cardinal welfare objective. Cardinal regret is inappropriate unless a scalar objective is defined.
- Legacy office-level first-action baseline and new original-person strategies have distinct semantics; loss of original-actor exposure must be reported, especially on opening removal.
- One fresh-stream positive gain is a held-out paired realized gain, not a reliable estimate of expected sign.

## Remaining gates

These focused tests do not validate an executable assay runner, full source freeze, admission budget, all held-out information barriers, outcome taxonomy, complete independent receipt extraction, or any institutional-fitness/transmission model. No assay runner currently formed part of this test scope. Reappointment strategy semantics are documented as identity-contingent resume, but the focused tests above do not exercise an actual multi-spell reappointment trajectory. No full-suite pass is asserted here. Existing `PROSPECTIVE_SCOPE_AUDIT.md` continues to define the interpretive boundaries.
