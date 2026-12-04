# Wage remedy totals do not identify joint recipient exposure

An enforcement model should keep worker reach, repeat exposure, and dollars
separate. Paying minimum-wage and overtime back wages to the same workers
does not reach as many people as paying them to two disjoint groups.
Conversely, coding these categories as mutually exclusive would erase
multiple remedies for the same conduct history. This diagnostic targets
the enforcement observation layer, not who ought to govern.

## Official counts and their limits

The U.S. Department of Labor Wage and Hour Division
[FLSA table](https://www.dol.gov/agencies/whd/data/charts/fair-labor-standards-act)
and [linked CSV](https://www.dol.gov/sites/dolgov/files/WHD/data/2025/sheets/flsa.csv)
report FY2013–25 back wages and employee counts. This replay pins the CSV,
not the rendered table. The FY2013–18 tip-related count entries are dashes in
the CSV, although the web table displays zeros. The CSV counts are left
missing, even when the corresponding dollar entry reads zero. Three FY2022
employee entries have currency markers in the CSV; they are parsed as
integer counts based on their row labels. FY2022 retaliation and tip
*amounts* are retained at their published cent precision.

The row labels do not establish the unit and linkage needed for a
person-level cross-tab. Both of the following scenarios explicitly assume
that a fiscal year's total `N` counts distinct recipients in a common
universe and that named counts are sizes of subsets in that universe.
These assumptions cannot be certified from marginals. In particular,
do not treat the table as a national census of wage violations, an employer
panel, a table of investigation-to-collection transitions, or a count of
unique people across years. The agency describes its
[public enforcement database](https://www.dol.gov/agencies/whd/data/charts/additional-resources)
as concluded compliance actions with employee counts and wages at case
level; those aggregate counts alone do not provide the missing linkage.

## Sharp bounds conditional on the count model

Write `a` for minimum-wage count, `b` for overtime, `r` for retaliation,
`t` for tip-related, and `x` for the minimum-wage/overtime intersection.
Under the common universe alone, the four cells of the two-category
table are `x`, `a−x`, `b−x`, and `N−a−b+x`. Nonnegativity gives
`max(0,a+b−N) ≤ x ≤ min(a,b)`.

If the union of all four categories is also exhaustive, retaliation
and tip-related recipients must cover the `N−a−b+x` outside the first
two categories. The additional restriction is
`x ≤ a+b+r+t−N`. Given valid marginal cardinalities, any integer
in this interval is attainable: allocate outside recipients between
the other two categories up to their sizes; fill remaining slots
from members not yet assigned to that particular category. Recipients
may appear in both. This is a constructive sensitivity analysis, not a
claim that the reconstructed tables occurred.

| Fiscal year | Published total | Joint count, common universe | Joint count, also exhaustive |
| --- | ---: | ---: | ---: |
| 2019 | 268,310 | 19,550–95,209 | 19,550–20,146 |
| 2024 | 125,301 | 0–21,543 | 0–7,996 |
| 2025 | 145,798 | 6,565–41,812 | 6,565–20,361 |

All 13 common-universe rows are feasible. All seven rows with four numeric
category counts have a feasible and strictly narrower exhaustive interval.
The six CSV dash years do not have an exhaustive interval reported.
For FY2025, the two named rows sum to 152,363 memberships. Conditional
distinct reach (`a+b−x`) is **110,551–145,798**, or **132,002–145,798**
under exhaustion. Counting 152,363 people would exceed the published
total under either assumption. In FY2024, the pair's margins alone do not
force a positive overlap under either assumption.

The four displayed dollar lines add to the total exactly in six years.
The residual `total − sum(lines)` is −$1,501 in FY2024, −$0.51 in FY2022,
and −$1 or +$1 in the remaining nonzero years. An exact dollar sum, when
it occurs, is not proof of disjoint or exhaustive **count** categories:
one worker can receive dollars in multiple categories, and the aggregate
amount does not supply a linked recipient identifier.

## Use and non-claims

**Formal result:** Lean 4 proves the two-category cell equivalence, the
residual capacity condition, and the resulting exhaustive count interval.
The theorem concerns integer accounting; it does not certify the agency's
reporting unit or prove that the four lines exhaust the underlying cases.

**Model diagnostic:** The executable benchmark replays the official
margins into feasible joint-count ranges. For an eventual simulation
comparison, score receipt dollars and conditional distinct reach
separately, test both coverage assumptions symmetrically across
regimes, and keep joint recipient effects unidentified within the ranges
until matched records support them. No new society trajectories were
run and no calibration parameters or defaults changed.

**Empirical evidence:** The source measures published administrative
wage remedies, not untreated harm, discovery probabilities, whether an
individual was fully repaid, or the effect on later employer behavior.
It cannot show whether any regime deters misconduct more effectively,
or whether formal remedies substitute for political voice or exit.

## Reproduce

Download the CSV from the [source manifest](../empirical/flsa_recipient_overlap/sources.json).
The replay rejects changed bytes and reproduces the [retained result](../empirical/flsa_recipient_overlap/report.json).

```sh
python3 -m empirical.flsa_recipient_overlap.benchmark /path/to/flsa.csv
```
