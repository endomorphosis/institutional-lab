# Ghana audit timing: survey replication benchmark

Denny, Phan, Romero and Wibbels (2024), [*Governance*, 37(3), 729–750](https://doi.org/10.1111/gove.12798), randomized Ghanaian districts within 50 matched triplets. We replay their government-audit (GAS) versus control contrast, not the civil-society intervention. The paper places midline before public release of the audit findings. Its headline GAS-only series shows a steep early drop and little subsequent change.

The input is [Harvard Dataverse v1.0](https://doi.org/10.7910/DVN/3IFDXB), public CC0 file 7101208. Its 2,016 rows include the three arms; the benchmark reads the GAS and control rows only and excludes missing list assignment or outcome. In each wave and arm, the mean reported item count on the longer list minus the mean on the shorter list estimates the prevalence of the sensitive item under the list-experiment assumptions. The observations are officials' survey responses, not verified procurement records. We retain no respondent records and report exact rational point estimates from aggregate counts and sums.

| Survey wave | Control, % | GAS, % | GAS minus control, pp |
| --- | ---: | ---: | ---: |
| Baseline | 43.94 | 59.89 | +15.95 |
| Midline | 21.00 | 19.89 | -1.12 |
| Endline | 38.86 | 19.23 | -19.63 |

| Change in GAS relative to control | Point, pp | Independent-wave 95% interval, pp | Matched-across-waves 95% interval, pp |
| --- | ---: | ---: | ---: |
| Baseline to midline | -17.06 | [-64.27, +30.14] | [-63.84, +29.71] |
| Midline to endline | -18.51 | [-63.55, +26.53] | [-57.34, +20.32] |
| Baseline to endline | -35.58 | [-77.80, +6.65] | [-80.92, +9.76] |
| Early change minus late change | +1.45 | [-80.59, +83.48] | [-71.60, +74.50] |

The [archived Figure 4 script](https://dataverse.harvard.edu/api/access/datafile/7101205?format=original) computes all three changes, then plots only the baseline-to-endline contrast. Its GAS bootstrap samples triplet IDs independently at each survey wave. Our implementation repeats its GAS logic, with 10,000 draws per design rather than 1,000, Python seed 1 rather than R's random stream, and point-centered standard errors with the original draws-minus-one denominator. We also repeat the calculation with the same triplet draw across all three waves so that shared geographic variation is retained. Intervals are point estimates plus or minus 1.96 standard errors, not randomization-inference bounds or tests of equivalence. The archived R loop also refers to undefined CSO variables; this replay does not execute that unrelated line. There were no empty GAS/control list cells in either bootstrap at this seed.

**Use in Institutional Lab.** The control fell early and rebounded late. A model calibrated only to the treated series can therefore attribute too much of the early decline to audit anticipation and miss an equally large late adjusted *point estimate*. Both staged estimates and their difference are imprecise. Public release was not separately randomized, so the late contrast does not isolate sanctions or prove when enforcement operated. Use the six survey estimates and uncertainty to stress-test the timing and observation layers, not to fit a universal sanction probability, infer equivalence of early and late mechanisms, or decide between constitutional regimes. This is empirical replay, not a Lean theorem.

Rebuild the aggregate report without running the authors' external code:

```sh
curl -fL https://dataverse.harvard.edu/api/access/datafile/7101208 -o ghana.tab
python -m empirical.ghana_audit_timing.replay ghana.tab > /tmp/ghana-audit-timing.json
diff -u empirical/ghana_audit_timing/report.json /tmp/ghana-audit-timing.json
python -m unittest empirical.tests.test_ghana_audit_timing -v
```
