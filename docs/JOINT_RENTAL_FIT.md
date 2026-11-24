# A vacancy must be both suitable and affordable

Counting homes by size and rent separately can overstate feasible exit, even
when each count is checked with an optimal allocation. The two separate
allocations need not use the same edges. This constructed stress test extends
the [nested-size test](TYPED_RENTAL_CAPACITY.md) using the existing
[certified exit allocation](JOINT_EXIT_ALLOCATION.md). It does not modify
the simulation or calibrate a parameter.

## Two stocks, same marginal counts

Hold demand fixed. One household accepts either size and can pay up to 10.
Two require a large unit, and each can pay up to 5. Both stocks have one small
unit, two large units and exactly the same rents (4, 5, 9). Only the pairing
of size and rent changes:

| Stock | Small rent | Large rents | Size only | Rent only | Both |
|---|---:|---:|---:|---:|---:|
| X: cheapest vacancy is small | 4 | 5, 9 | 3 | 3 | 2 |
| Y: cheapest vacancy is large | 9 | 5, 4 | 3 | 3 | 3 |

Every household in X has an individually usable unit. But the two
large-unit households compete for the same affordable large vacancy. In Y
they can take the two large units while the flexible household takes the
small unit. The comparison shows why neither a vacancy count nor separate
size and affordability checks identify how many households can actually
leave. It does not assume the rent swap is costless or achievable as policy.

## What changes in the exit-discipline test

Use the same illustrative owner payoff in both stocks: extraction yields 7
before exit losses, and each incremental exit costs the origin owner 2 for
the flexible household or 4 for either large-unit household. Assume the listed
households would leave in response to extraction if admitted. This is
deliberately fixed, not inferred from eligibility or observed behavior.

- **X:** At most two can leave and the loss is at most 6 under any admissible
  assignment. Extraction remains strictly profitable, even at maximum exit.
- **Y:** If all three leave, the loss is 10 and the net extraction payoff is
  −3. If only two leave, the net payoff is either −1 or +1 depending on who
  leaves. Feasible capacity can make discipline possible, not automatic.

The certificate supplies assignment witnesses and the minimum and maximum
signed loss at every attainable cardinality. Both constraints are evaluated
on each household–unit pair, inclusive at the size and rent thresholds. Counts
refer to households rather than people. The exercise assumes simultaneous
vacancies, one household per dwelling, additive losses independent of the unit,
and no further barriers; preferences, application risk, deposits, time to
lease, and other concurrent applicants are omitted.

```sh
python -m validation.joint_rental_fit.assay
python -m unittest discover -s empirical/tests -p test_joint_rental_fit.py
```

The solver's certificate verifier runs on all three eligibility graphs for
both stocks. An independent exhaustive test enumerates partial injections for
1,024 small crossed inputs, including signed loss, and checks each reported
frontier. These are executable certificates, not a new Lean theorem or a
forecast of a particular rental market or regime.
