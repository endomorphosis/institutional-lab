# Continued voucher assistance during a new-enrollment pause

A service can remain active for existing participants while entry is
closed. Los Angeles's housing reports let us separate those two margins
for Section 8 voucher homeownership assistance. This is a different
program and observation from the [Redding portability funding gate](VOUCHER_PORTABILITY_PREAPPROVAL.md),
not its comparison group.

## What Los Angeles reported

| Year-end snapshot | Cumulative clients helped into homeownership | Receiving assistance | Average HAP reported | Narrative on new enrollments |
|---|---:|---:|---:|---|
| [Dec. 31, 2024](https://planning.lacity.gov/odocument/2cf51eb8-5e44-48d7-b24d-27cee6a7f522/25.05.15_APR_TABLES.pdf#page=167) | 72 | 20 | $907.20 | Suspended |
| [Dec. 31, 2025](https://planning.lacity.gov/odocument/a622e3f8-496f-4b6f-8847-687ad0a0e14b/Updated_2025_HE_APR_Program_Status_Implemental.pdf#page=1) | 72 | 15 | $898.81 | Suspended |

Both rows are from the HACLA voucher-homeownership narrative in Table D.
The 2025 implementation status is labeled **Continuous** even though
its narrative says new enrollment is suspended. The adjacent category
count and the separate first-time-homebuyer loan program are not the
voucher participant count. The sources give two end-of-year assisted
rosters in aggregate and reported mean payment amounts, not transactions
or dates when each participant received assistance. The $8.39 decrease is
a difference of means, not a change for any given participant or a change
in annual dollars paid.

## What the snapshot counts identify

The reported net change is −5 participants. It is not a linked count of
departures. Under the explicit assumption that both marginals belong to
the same stable 72-client frame, the exact integer overlap spans **0–15**:

| Witness table (not observed) | Both snapshots | 2024 only | 2025 only | Neither |
|---|---:|---:|---:|---:|
| Maximum overlap | 15 | 5 | 0 | 52 |
| Minimum overlap | 0 | 20 | 15 | 37 |

Each intermediate overlap is also possible with these margins. The
2024-only count exceeds the 2025-only count by five in every table.
An additional assumption that no one is in the later snapshot without
being in the earlier one gives 15 in both and five in the earlier one only.
The suspension narrative and unchanged cumulative totals are not person
links and do not rule out renewed or resumed assistance for prior
clients. The examples are arithmetic witnesses, not a claim that such
renewals happened or were permitted under the local policy. Even a linked
overlap does not show uninterrupted assistance between endpoints.

[Lean 4](../lean/LAVoucherIncumbency.lean) proves the overlap bounds and
the net-accounting identity from the stated inputs. The city reports
provide those aggregate counts; they do not validate the closed-frame
assumption or identify departure reasons, entry attempts, terminations,
or policy effectiveness. For calibration, keep enrollment status
separate from incumbent coverage and seek dated household-linked spell
records before estimating transition hazards. No society worlds were
run and no regime or welfare conclusion follows.

The [source manifest](../empirical/la_voucher_incumbency/sources.json)
pins both original report PDFs and physical page numbers.

```sh
python3 -m empirical.la_voucher_incumbency.audit
python3 -m empirical.la_voucher_incumbency.audit --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_la_voucher_incumbency.py -v
```

## Even known linkage would not identify whose payments fell

Hold the 15 later recipients fixed as a subset of the earlier 20. This
is deliberately stronger than the reports justify. Treat the printed
means as exact in a constructed panel and assume positive cent amounts
with no other person-level payment constraints. Then **any integer from
0 to 15 linked participants** can have a lower payment amount in the
later snapshot, even while the reported means drop by $8.39.

| Synthetic panel | Earlier amount for each of the 15 linked recipients | Earlier amount for each of the five earlier-only recipients | Later amount for each linked recipient |
|---|---:|---:|---:|
| All linked amounts rise | $890.00 | $958.80 | $898.81 |
| All linked amounts fall | $900.00 | $928.80 | $898.81 |

For the intermediate cases, give $900.00 to any `k` linked people and
$890.00 to the other `15 − k` in the earlier snapshot. Give the five
earlier-only people $958.80 minus $2.00 times `k` each. These amounts
match both reported means and counts and keep the same 15 links. The
[Lean proof](../lean/LAVoucherIncumbency.lean) checks existence for
every admissible count using these three groups. This establishes a
measurement boundary: matching rosters alone would not let a society
model infer incumbent payment changes from two cross-sectional means;
it needs linked amounts at comparable dates. The amounts here are not
observed transactions, examples of known program-eligible awards, annual
outlays, adequacy measures, or evidence about any regime. No new worlds
or payment observations were produced.

```sh
python3 -m empirical.la_voucher_incumbency.payment_witness --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_la_voucher_payment_witness.py -v
```
