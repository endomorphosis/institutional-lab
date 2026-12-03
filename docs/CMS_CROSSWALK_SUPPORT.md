# CMS plan crosswalk: rows, plans, and issuer identity

The [consumer selection benchmark](CMS_DEFAULT_CHOICE.md) measures switching away from a default in aggregate. The [CMS PY2026 Plan ID Crosswalk](https://data.healthcare.gov/dataset/ae346fd6-b777-4ba4-ab69-20da698c3a9c) describes a different object: published mappings from prior-year offered plans to nominal next-year destinations. An issuer ID can change in the mapping before a consumer makes any choice. Conversely, a new plan ID can keep the same issuer.

This audit reads the pinned 2025→2026 file's **primary** destination columns, distinguishing qualified health plans (QHPs, `DentalPlan=N`) from stand-alone dental plans. It groups records by state and prior plan ID, not by customer or company ownership. A paired plan-and-issuer placeholder is **no published primary target**, not an issuer or a statement about coverage. Alternate age-off and cost-sharing-reduction fields, activation or passive-selection counts, effectuation, moves, and parent-company ownership are outside scope.

| Published class | QHP rows | Prior QHP plans with only this class | Prior QHP plans with any row in class |
|---|---:|---:|---:|
| Same plan ID | 74,266 | 3,005 | 3,259 |
| Different plan, same issuer ID | 15,718 | 587 | 705 |
| Different issuer ID | 12,674 | 298 | 534 |
| No published primary target | 3,769 | 347 | 347 |

The **106,427 QHP rows** represent **4,541 prior QHP plans** across 31 states. There are 304 mixed-class plans; an any-class count can include a plan that also appears in another column. The separate dental scope has 52,319 rows and 699 prior plan keys, with no rows changing issuer ID in this primary mapping. The [CMS dictionary](https://www.cms.gov/files/document/plan-id-crosswalk-datadictionary-py26.pdf) explains why reason codes need a plan-year-specific reading. In the pinned QHP file, code 8 matches all and only different-issuer rows; code 10 matches all and only no-target rows. The audit verifies that correspondence without interpreting code 10 as an independent report of a local market exit.

**Illinois is the coverage trap.** All 3,769 QHP no-target rows are Illinois records, and every Illinois QHP record has that placeholder. [CMS confirms](https://www.cms.gov/files/document/2026-public-use-files-faqs.pdf#page=2) that Illinois moved from the federal platform to its own exchange for 2026. [Illinois separately describes](https://getcovered.illinois.gov/plans-and-cost/2026-plan-changes.html) automatic reassignment for ending plans. The federal crosswalk placeholder cannot establish nonrenewal or loss of coverage on Illinois's exchange. Excluding Illinois leaves 102,658 QHP rows and 4,194 prior plans, with the same 12,674 different-issuer rows and 298-to-534 plan support counts.

Two Texas QHP records specify ZIP 78666 in county 48209 while tagged level 2. Preserve the published geography keys. This audit does not interpret ZIP overrides or recover an exhaustive list of resident options.

## What the denominator changes

Different issuer IDs account for **11.91% of the published QHP rows**. In a different hypothetical exercise that gives **each prior QHP plan the same weight** and takes one of its observed mapping rows, the different-issuer share can range from **6.56% to 11.76%**. Both extrema are attainable by choosing in the required direction independently within each mixed plan. The published row share exceeds even the upper equal-plan share, without a contradiction: plans with more published geography rows receive more weight in the first statistic. Among the 30 states excluding Illinois the respective row share is 12.35% and the equal-plan range is 7.11% to 12.73%. The row share is inside the equal-plan range in that restricted scope, so the across-scope ordering is not a general rule.

[Lean](../lean/CrosswalkSupport.lean) verifies the count envelope given a bound on the contribution of mixed plans, and shows by construction that row multiplicity alone can reverse a majority without changing plan support. It does not verify the source extraction or establish a bound on people. These are **administrative mapping observations**, not model estimates of preference, actual plan or issuer switching, issuer exits, common-ownership exposure, revenue, or jurisdictional exit. No society worlds or calibrated parameters change here. An empirical transition model would need linked member geography and enrollment, applicable defaults including special rules, actual selections and effectuation. The need to distinguish assigned defaults, voluntary departures, and realized incumbent loss applies across governance regimes.

## Reproduce

From the repository root, supply the original [CSV](https://data.healthcare.gov/datafile/py2026/plan_id_crosswalk_PUF.csv) and optionally the pinned dictionary PDF. The verifier compares exact source bytes.

```sh
python3 -m empirical.cms_crosswalk_support.build_benchmark /path/to/py26.csv \
  --verify-dictionary /path/to/py26-dictionary.pdf \
  | diff -u empirical/cms_crosswalk_support/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_cms_crosswalk_support.py -v
```

The [Illinois companion](ILLINOIS_CROSSWALK_CONTINUITY.md) matches the
3,769 federal medical placeholder keys to the state-published catalog.
It keeps those mappings separate from statewide selection-mode totals.
