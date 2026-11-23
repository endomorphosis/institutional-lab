# Preserve public admission while helping residents move

Previous work showed that a treasury can top up the food of residents who
have a better option and still close its own inbound admission gate. The
[threshold proof](TREASURY_ADMISSION_THRESHOLD.md) gives a simple guard:
only the part of a grant that does **not** fill an incumbent meal deficit
reduces public headroom. A site can pay that part up to its current headroom
without crossing below zero.

We tested a conservative add-on to the original [treasury policy](TREASURY_EXIT_READINESS.md).
Keep its opening balance, eligibility, cap of eight food units per bank,
and ordering. Scan only the household grants that the original rule
would make. Skip an entire grant if its above-buffer portion exceeds the
remaining nonnegative headroom. Do not make partial grants or backfill
previously unselected households. An already underfunded site's margin
cannot be worsened by the guard, but the guard does not make it pass.

The design fixes two new seeds (739 and 743), both environments and all
six placements of the three regimes. The 24 independently initialized
paths contribute eight migration phases each. In every one of the 192
openings, run four arms: unassisted, unguarded original treasury grants,
guarded treasury grants, and an outside match with **the same grants as
the guarded arm**. The outside comparator is not matched to the unguarded
arm. Each intervention terminates at the end of migration; only the
unassisted path continues. The four arms are within-opening comparisons,
not 192 independent samples or long-term policies.

The runner traces the public margin and every completed journey. The
guard cannot claim that private liquidity, vacancy or strict score
advantage stays favorable. Dropping an exit grant can prevent an outgoing
move that would have freed a vacancy, and sequence effects can change later
choices. Matching the outside arm controls grant incidence but does not
make outside food free in any real economy.

## Held-out results

| Arm | Completed person-moves | Initially funded gates closed | Grants paid |
|---|---:|---:|---:|
| Unassisted | 691 | 0 | 0 |
| Unguarded treasury | 704 | 6 | 192 |
| Guarded treasury | 713 | 0 | 110 |
| Outside match to guard | 713 | 0 | 110 |

The guard skipped 61 whole household-phase grants. Compared with the
unguarded rule it added 11 person-moves, lost two, and rerouted none,
for a net increase of nine. The net changes were +7, +4 and −2 across
three trajectories; the other 21 were unchanged. The negative case had
no baseline-funded gate closure to prevent: guarding a previously
underfunded site can still deny an exit grant. The guard is therefore
not a guarantee of more movement or a substitute for measuring who
benefits. Its 713 person-moves match the outside arm in count, not by
inference in individual itineraries or welfare. Grants are modeled food
units across separate phases, not a persistent budget.

The audit checks the native path against an ordinary simulation, treasury
stock conservation, exact matched private balances, actual migration-cost
debits, and unchanged public margins during every migration phase. An
independent small-state oracle recomputes the guard from integer unmet
meal levels and post-grant balances, not from the above-buffer formula.
These are model results, not evidence for a welfare or regime ranking.

```sh
python -m validation.treasury_admission_guard.assay
python -m unittest discover -s empirical/tests -p test_treasury_admission_guard.py
```
