# Test household admission without changing the population cap

The [persistent cap experiment](REGIME_CAPACITY_EXIT_PROSPECTIVE_RESULTS.md)
changed a shared limit used by admission and demography. The
[one-phase intervention](MIGRATION_CAPACITY_INTERVENTION.md) isolated
admission at a fixed phase opening, but did not continue the expanded
branch. A persistent admission-only option now makes a new comparison
possible without changing the original engine or its frozen receipts.

Use `AdmissionCeilingWorld` from
`institutional_lab.migration_admission_ceiling`. Pass an integer
`migration_admission_ceiling` from zero through the opening
`IntegratedConfig.group_capacity`. The effective limit is the
minimum of the policy ceiling and the current physical cap. Omit the
ceiling for legacy behavior. This option applies uniformly across the
three sites and persists across ticks.

The ordinary integrated quote runs first. It retains its original
eligibility, payment, hard-cap and liquidity rules. Only an otherwise
accepted quote can be vetoed by the extra rule, for which a native
request logs `admission:policy_capacity` with occupied, incoming,
physical capacity and the effective admission ceiling. Native
`admission:capacity` continues to mean a physical-cap rejection.
A policy ceiling is not a maximum lawful population: it does not evict,
block recruitment or births, or change their capacity arithmetic.
Different admissions can still change later populations indirectly.
Nothing in this option reserves seats, creates food, changes preferences,
or bypasses a funded origin barrier.

## Matched controls and next freeze

With the physical cap fixed at 16 and ten occupants, the funded
single-person control is rejected at policy ceiling 10 and admitted at
11 for one food unit. Rejection changes neither the person's placement
nor the ledger accounts. An ordinary migration-phase test checks that
the same veto applies to naturally generated requests. An exit-off
control allows an already populated site to remain above a zero
ceiling, with matched observations, accounts, events and RNG states.

The six tests are **software controls**, not a new population panel.
[Lean 4](../lean/AdmissionOnlyCeiling.lean) checks the exact conjunction
of both capacity inequalities, neutrality when the limits coincide,
and widening monotonicity for **one fixed request against a fixed
occupancy**. It does not prove monotonicity of queue totals, later
population, or founder meals.

For a future experiment, hold physical capacity fixed while varying
this option. Pin the subclass and native engine bytes beforehand.
Record the constructor assignment separately from the native config
(an active assignment appears in the integrated opening hash and
report), and remove only the assigned factor when verifying common
opening state. Count policy and physical rejections separately and use
the same outcome definitions as the previous panel. The original
native engine and archived experiment bytes are unchanged. There is
no new empirical evidence or regime ranking.

```sh
python3 -m unittest discover -s tests -p test_integrated_admission_ceiling.py -v
```
