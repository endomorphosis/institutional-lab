# Independent circular-resource integration audit

## Verdict

**Narrow accounting and integration tests pass; full coupled population/resource
validation remains incomplete. Do not interpret this as a governance result or
as evidence that the ordinary integrated population can replace itself.**

Scope: exact single-industrial-material transactions; constant externally
**delivered** electricity; no astronomy. Historical engines are unchanged.

## Verified independently

- Frozen historical complete-instance and RNG digests: 732 states (12 fixtures,
  ticks 0–60), including every report, match the retained pre-edit baseline.
- Disabled circular factory returns the actual legacy class, not an adapter with
  hidden side effects; 2 seeds ×8 transitions separately match complete state.
- Eleven independent transaction fixtures cover fractional refining/recycling/
  collection residuals, non-unit equipment mass, atomic rejection, phase-snapshot
  input reservations, all 24 order permutations, distinct energy/labor/food/
  capacity limits, shared machine throughput, repeated retirement rejection,
  expired stock retention, storage/curtailment, uniform machine-mass and overcapacity initial-storage rejection, and tamper detection.
- A zero-virgin ideal material cycle executes 40 positive-energy circulations
  without destroying material. This fixture is a material-cycle check, not a
  population or industrial-service persistence claim.
- Six independent adapter fixtures cover zero harvest forecasts for hunger2
  adults, actual industry/harvest exclusion, explicit private-owner consent,
  dead-owner machinery retained but inaccessible, duplicate-worker rejection,
  and aggregate bank funding reservations across sites.
- Separate `independent_access_allocation.py` counterfactual allocates each
  available surplus unit only once. Its toy test funds one, not two, complete
  meals when two needy people share two units. It is **not** an intervention or a
  revised estimate of the previous 3,629 person-observation diagnostic.

Test sources: `tests/test_circular_independent_audit.py` and
`tests/test_circular_adapter_independent_audit.py`. Logs preserve initial and
revised-contract runs in this directory. An explicit later lifetime convention
change (built < tick <= expires, final use before collection) required changing
one boundary fixture and replacing simultaneous-use/retirement rejection with
repeated-retirement rejection; prior logs remain retained. A subsequent uniform-machine-type validation made two earlier fixtures invalid; the failed optimized-run log is retained as `independent_final_optimized_tests.log`. Fixtures now use the declared non-unit mass consistently, with a new explicit mismatched-mass rejection test; all 16 independent tests pass under optimized Python in `independent_uniform_machine_optimized_tests.log`. The review caught
transient adapter API mismatches and missing private retirement authorization;
these were corrected by the implementation owner before the successful probes.

Final frozen-source run: **17/17 independent tests pass in normal and optimized Python** (`independent_frozen_final_normal.log`, `independent_frozen_final_optimized.log`); hashes are in `independent_audit_final_freeze.json`. The storage-capacity edge found during review was fixed before this freeze; overcapacity initial storage is now rejected atomically. All 34 historical source files remain byte-identical to the pre-edit snapshot (`independent_original_source_parity.json`).

## Exact boundaries and limitations

1. The electricity identity includes delivered input, storage, usage and spill;
   used electricity is booked as heat once. Industrial chemical-potential
   differences are deliberately omitted. This is not a calibrated full-world
   energy or ecosystem elemental ledger. Industrial material loss and rejected
   heat are distinct quantities; positive energy dissipation is not material
   destruction.
2. Process capacity ceilings are external declared infrastructure services, not
   maintained material-bearing mining/refining/recycling factories. Harvest
   equipment is material-bearing with finite throughput and calendar life.
   No repair or dispersed-material recovery recipe is implemented; `dispersed`
   is retained mass, not proof that recovery is possible under this technology.
3. Policy orders are externally supplied plans. No autonomous, net-return
   government/private industrial planner is validated. Enabled forecasts use
   actual currently capable/unreserved adults and already-paid service, not
   free prospective equipment, but are not lifecycle demographic forecasts.
4. Private machines with dead/moved owners remain inaccessible; no transfer/
   salvage authority is invented. Site stocks and public plans follow the
   declared communal control boundary. Monetary consent is not simulated.
5. Whole-tick industry/care assignments displace harvest. Decision time is
   idealized as zero. The separate deterministic reference uses fractional
   harvest/care/reproduction time and scheduled paid births; its coefficients
   are **not** the integrated adapter's labor contract or ordinary fertility
   behavior. A later separately preregistered whole-worker reference has a coherent 14 harvest +4 care +2 industry budget, gross68 minus effort14 funding54 food outflows, but explicitly assumes zero additional birth labor. Its care is communal/abstract and births scheduled, unlike parent-only adapter care and ordinary distribution/fertility. Neither reference certifies integrated replacement feasibility.
6. Biological production remains a separate open biomass influx, and the
   inherited integer low-stock growth floor remains. Food inventory checks do
   not prove closed nutrient/element balance or human energetic calibration.
7. The proposed 128-world factorial remains gated: an exact feasible reference
   alone does not satisfy an integrated ordinary-recruitment positive-control
   gate. No completed stochastic comparative matrix is audited here. Capacity,
   enforcement, recoverable-dispersion and integrated labor/care negative arms
   are not all established by the current narrow fixtures.

## Interpretation

A lossless material loop with sufficient delivered energy and feasible food/
labor can operate without virgin extraction. A declared fixed inaccessible loss
can produce a conditional shortfall. Neither result implies universal societal
survival or doom. The old 432-world extinctions, with much virgin mineral and
abundant-world biomass remaining, must not be reclassified as mineral exhaustion
or repaired solely by pointing to a recycling module. No governance ranking,
empirical human calibration, or infinite-horizon stochastic survival is claimed.

Independent reference recheck: all four population-resource-control tests also
pass under optimized Python (`independent_reference_recheck.log`). This verifies
the reference's exact recurrences, negative control outcomes and inherited
meal-rescue timing under its stated assumptions, not equivalence to ordinary
integrated population replacement.
