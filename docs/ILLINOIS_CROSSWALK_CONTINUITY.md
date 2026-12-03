# Illinois plan continuity across the exchange transition

The [federal PY2026 crosswalk audit](CMS_CROSSWALK_SUPPORT.md) found
3,769 Illinois medical-plan rows with no published primary target.
Illinois moved from HealthCare.gov to its own exchange for 2026.
The [state's consumer crosswalk](https://getcovered.illinois.gov/plans-and-cost/2026-plan-changes.html)
publishes successors on the other side of that reporting boundary.
Matching the two catalogs recovers all 3,769 medical targets.
The federal placeholder did not indicate absence of a published state successor.

## What the catalogs show

The verifier joins on the exact pair of county FIPS and prior standardized
HIOS plan ID. Each side has 3,769 unique medical keys across 102 counties
and 347 distinct prior plan IDs. The pinned federal Illinois records are
county-level (ZIP placeholder `00000`); this is not a method for resolving
a ZIP-specific override. The separate 3,344 federal dental rows have
no counterpart in this state table, which contains only medical plans.
That source gap is not evidence that dental coverage ended.

| Published state successor class | County–plan keys |
|---|---:|
| Same HIOS plan ID | 1,882 |
| New plan ID, same five-digit HIOS issuer prefix | 211 |
| Different HIOS issuer prefix | 1,676 |

A different issuer prefix appears in **44.47% of keys**. Among the 347
prior plan IDs, 66 exclusively map to a different issuer prefix and six
do so in some counties but not others (72 with at least one such mapping).
Giving each prior plan one record and allowing its county to vary
independently produces a sharp **19.02% to 20.75%** support interval.
Neither the one-record-per-plan nor the county–plan measure weights people. Comparing the supplied issuer
labels literally would also flag 71 same-prefix rows. Neither prefixes nor
display labels establish ultimate ownership. Matching plan IDs does not
certify unchanged premiums, networks, or benefits.

## Selections are a separate measurement

The [state's March advisory dashboard](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/about-us/documents/lhbeac-march-2026-final.pdf#page=8)
reports **448,568 QHP selections** in its November 1, 2025 to January 31,
2026 reporting window: 74,773 new, 182,167 active re-enrollments, and
191,628 automatic re-enrollments. Automatic selection accounts for
**51.27% of returning selections**, not 51.27% of all previously enrolled
people. The dashboard includes both effectuated and non-effectuated
selections. Its 141,796 claimed migrated accounts are households, not
the QHP selection denominator. State totals do not link selections to
the catalog rows, and active re-enrollment does not imply an off-default
choice. In particular, multiplying 44.47% by the automatic count does
not estimate automatic issuer changes.

[Lean 4](../lean/DefaultRouteExposure.lean) proves a narrow accounting
result: if changed and unchanged defaults can receive arbitrary
nonnegative integer loads, then selection-mode totals alone allow any
changed-default exposure count up to each mode's total, independently.
This is an exact non-identification result for the abstract model,
not a claim that all allocations are feasible in Illinois. It proves
neither source identity nor behavioral switching. Population, geography,
capacity, and linkage information could narrow the range.

**Empirical evidence:** published plan mappings and separate aggregate
selection modes. **Simulation:** no worlds or parameters changed. For
regime comparisons, log catalog/default changes, active choices, realized
transitions, and incumbent revenue exposure separately. Linked member
transition and effectuation data would be needed to calibrate how often
a changed default actually becomes an issuer change. This is not a
causal estimate or a political-regime ranking.

## Reproduce

The [federal CSV](https://data.healthcare.gov/datafile/py2026/plan_id_crosswalk_PUF.csv)
and the [state machine-readable table](https://getcovered.illinois.gov/content/soi/getcovered/en/plans-and-cost/2026-plan-changes/jcr:content/responsivegrid/container/container/data_table.datatablejson.json)
are separate upstream artifacts. The state endpoint is declared by the
consumer page. Use the pinned snapshots; refreshed bytes are not
silently substituted.

Pass the downloaded federal CSV, state JSON, and unmodified advisory PDF
to the verifier. It extracts the same dashboard page with `pdftotext`;
the optional landing page verifies the state endpoint declaration.

```sh
python3 -m empirical.illinois_crosswalk.build_benchmark \
  /path/to/py26.csv /path/to/table.json /path/to/advisory.pdf \
  --verify-landing /path/to/landing.html \
  | diff -u empirical/illinois_crosswalk/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_illinois_crosswalk.py -v
```
