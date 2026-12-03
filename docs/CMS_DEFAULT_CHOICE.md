# Active plan choice is not the same as renewal or issuer exit

This benchmark uses official [2025](https://www.cms.gov/data-research/statistics-trends-reports/marketplace-products/2025-marketplace-open-enrollment-period-public-use-files) and [2026](https://www.cms.gov/data-research/statistics-trends-reports/marketplace-products/2026-marketplace-open-enrollment-period-public-use-files) CMS State-Level Open Enrollment Period Public Use Files. It tests a measurement distinction relevant to models of exit and competitive discipline: a change from an assigned default, an active confirmation of that default, and a default assignment made automatically are not interchangeable outcomes.

## Empirical observations

In the published HealthCare.gov rows, let **R** be returning consumers with a plan selection (`Tot_Renrl`), **A** the returning consumers who actively selected (`Actv_Renrl`), and **S** the active re-enrollees whose selections differed from the cross-walked plan CMS uses as the no-action default (`Actv_Renrl_Sw`). The file also reports automatic re-enrolment and active selection of the cross-walked plan. CMS's [2025 definitions](https://www.cms.gov/files/document/2025-public-use-files-definitions.pdf) and [2026 definitions](https://www.cms.gov/files/document/2026-public-use-files-definitions.pdf) define the fields; the [2026 FAQ](https://www.cms.gov/files/document/2026-public-use-files-faqs.pdf#page=6) explains the hierarchy.

The federal open-enrollment windows ran from November 1 to January 15 for each plan year. The 2025 CSV has 31 distinct HealthCare.gov state rows plus a separate federal-platform total, matching the CMS page’s introduction rather than the download-page bullets that say 32. The 2026 CSV and overview have 30. Illinois is present in both releases, but moves to the state-based platform, where the off-default metrics are not reported. We match the **30 states** with the federal fields in both years, not individual people. No missing switch field is replaced by zero, and totals are not added again as states.

| Matched-state pool | Returning selections R | Active A | Off-default S | A/R | S/A | S/R |
|---|---:|---:|---:|---:|---:|---:|
| 2025 | 13,932,781 | 7,551,744 | 3,837,836 | 54.20% | 50.82% | 27.55% |
| 2026 | 13,253,780 | 8,262,068 | 5,321,996 | 62.34% | 64.41% | 40.15% |

The **12.61-percentage-point** change in S/R can be written exactly as the change in A/R times the mean S/A, plus the change in S/A times the mean A/R. Those symmetric descriptive terms are **+4.69 points** and **+7.92 points**, respectively. Neither is a causal contribution; the pooled rates can also change when the mix of state totals or people changes.

At a given year the same recorded counts yield different state rankings. Among 435 unordered pairs of matched states, 142 pairs reversed strict ordering between S/A and S/R in 2025, and 124 in 2026. For example, Oregon's 2026 rate was **38.95%** versus Louisiana's **57.19%** among active re-enrollees, but **26.85%** versus **22.37%** among all returning selections. The same reversal appears in 2025. Those are two different denominators, not contradictory records.

## What the fields do not measure

An off-default selection can be another plan with the same issuer. Conversely, if the prior plan or issuer stops offering coverage, CMS may assign someone to a different plan or issuer without an active selection. The [separate published crosswalk audit](CMS_CROSSWALK_SUPPORT.md) measures nominal prior-plan to default-issuer mapping support, not this consumer selection population. A selection is not an effectuated policy, renewal among all previously covered people, issuer loss, geographic movement, or welfare. Active selection also does not establish that a person acted without assistance or had an equally useful set of choices.

CMS notes that the specific household-dependent bronze-to-silver crosswalk policy used for 2024 and 2025 is not accounted for in the PUF switching measure and was removed for 2026. The benchmark preserves both published vintages as-is. It cannot establish a stable choice rule across time or attribute changes to that policy, subsidies, the insurer menu, or any other cause.

## Formal result and simulation boundary

[Lean 4](../lean/DefaultPlanChoice.lean) treats prior, default and selected plan IDs as separate fields in the **same hypothetical population**. The count comparing any pair is at most the sum of the other two counts. In particular, even if the default and selected ID pair is known for each row, the number of changes from the prior plan can differ when the prior ID is not recorded. The proof does not claim that every possible prior/default pair is feasible under CMS's rules. It does not establish a nontrivial quantitative bound on actual issuer exit from these aggregate files.

No society simulations were rerun and no parameters or defaults changed. In a jurisdiction model, record default reassignment, active retention, active departure and completed movement separately. Then test the actual route and incumbent revenue exposure rather than treating a switch from the default as loss of an incumbent customer or resident. The reporting standard applies to all regime comparisons.

## Reproduce

```sh
for year in 2025 2026; do
  curl -fL "https://www.cms.gov/files/zip/$year-oep-state-level-public-use-file.zip" -o "/tmp/cms-$year.zip"
done
python -m empirical.cms_default_choice.build_benchmark /tmp/cms-2025.zip /tmp/cms-2026.zip --output /tmp/cms-default-choice.json
cmp /tmp/cms-default-choice.json empirical/cms_default_choice/benchmark.json
python -m unittest discover -s empirical/tests -p test_cms_default_choice.py -v
```
