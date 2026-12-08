# Changing who votes is not the same as changing what they get

In [Olken's published experiment][primary], 49 Indonesian villages
were assigned to make local development choices by representative
meetings or by plebiscites. This was a change in **project selection**,
not assignment to different governments. It supplies evidence for
keeping participation, actual project choice, satisfaction, and
implementation distinct in the model.

Table 9 on printed page 261 compares the main regressions with six
alternative sets of controls describing selected projects and how
they matched respondents' preferences. We preserve all nine
perception and contribution-intention rows and seven specifications.
Eight rows have positive displayed coefficients in all seven columns;
the stated willingness to contribute money is negative in all of
them. These are point estimates. In particular, willingness to
contribute labor or money is not verified work or actual payment.

## A weaker coefficient is not necessarily a measured difference

The two estimates come from related regressions. Standard errors for
each are published; their **cross-regression covariance** is not
printed in the table. With standard errors \(s_1,s_j\), the paired
standard error on their difference can range from \(|s_1-s_j|\) to
\(s_1+s_j\) using only the reported marginals. Neither assuming
independence nor dividing one estimate's standard error by another
resolves the difference. These are pairwise bounds, not a simultaneous
covariance model for the whole table.

The following numbers use the printed coefficients and their native
0–1 scale. “Required correlation” is the value the unreported
correlation would have to **exceed** for the difference to be above
1.96 paired standard errors. It is a sensitivity diagnostic, not a
significance claim.

| Selected row | Main coefficient | All project controls | Required correlation |
| --- | ---: | ---: | ---: |
| Satisfaction with the program | +0.103 | +0.087 | 0.9943 |
| Intends to contribute labor | +0.155 | +0.107 | 0.9188 |
| Intends to contribute anything | +0.168 | +0.102 | 0.8010 |
| Intends to contribute money | −0.043 | −0.047 | 0.9971 |

For example, the “anything” coefficient moves down by 0.066. The
paired standard error is somewhere from 0.008 to 0.104 given only
the two displayed errors, so the change crosses the diagnostic at
some possible correlations and not others. Across all **54**
column-1-to-alternative contrasts, none crosses for every covariance
allowed by its reported marginal errors. Fifty-three cross for some
and one never crosses: satisfaction in the specification adding only
project-type dummies. The nine all-controls shifts all lie in the
“some” category. These counts are not tests with a known covariance,
statistical equivalence, or independent replications. Rounding,
uncertainty in the estimated errors and multiplicity are not modeled.

## Contribution to the model

The original experiment changed the selection process inside an
existing program. Conditional estimates need not identify a direct
effect of voting: selected project and endline preferences are
post-assignment variables. Persistence after adjustment is compatible
with process-related satisfaction, but it does not separate that
channel causally or establish improved realized delivery. Do not
fit resident loyalty, contributions, or overall regime welfare to
any one of these coefficients. A validation target should have
separate observed project, reported appraisal and delivered-service
records.

- **Evidence:** Published randomized village assignment and original
  regression coefficients. No new participant data, inference test,
  mediation estimate or new calibrated rate.
- **Computation:** The [locked protocol](../validation/plebiscite_robustness/design.md)
  and [report](../validation/plebiscite_robustness/report.json) preserve
  all 63 published coefficient/SE pairs and all 54 exact comparisons.
- **Formal:** Five Lean declarations and two examples check variance
  bounds and strict crossing arithmetic, not cluster inference or
  Python refinement. No simulator defaults or worlds changed.

```sh
python -m validation.plebiscite_robustness.assay | cmp validation/plebiscite_robustness/report.json -
python -m validation.plebiscite_robustness.source_replay /path/to/olken-paper.pdf
python -m unittest tests.test_plebiscite_robustness -v
```

[primary]: https://economics.mit.edu/sites/default/files/publications/100505%20IndoPolitics%20PUBLISHED%20for%20posting.pdf#page=19
