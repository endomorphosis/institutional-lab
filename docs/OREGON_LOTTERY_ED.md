# Oregon lottery: coverage, people using emergency care, and encounters

This is an external validation fixture for **observed service use**. The
[coverage audit](OREGON_LOTTERY_COVERAGE.md) ends at insurance enrollment, not
visits. This fixture adds visits in a distinct linked sample from the same
lottery. A simulated access mechanism may affect both who uses a service
and how often; the two targets must not share a counter or be interpreted
as a queue's capacity. Nothing here changes the simulator's defaults.

## Empirical evidence: Portland-area cohort and observed endpoints

[Taubman et al. (2014), Science, DOI 10.1126/science.1246183](https://doi.org/10.1126/science.1246183);
the pinned [advance article](https://economics.mit.edu/sites/default/files/2022-12/OHIE_Science_2014_Medicaid%20Increases%20ED%20Use.pdf)
and [supplement](https://economics.mit.edu/sites/default/files/2022-12/OHIE_Science_2014_Supplemental%20Appendix.pdf)
give 24,646 ED-analysis individuals (9,626 selected, 15,020 controls), from
74,922 in the broader study. The other 50,276 are outside this ED analysis,
not identified as non-users. Eligibility for the geographic analysis was
based on residence at sign-up in 70 ZIP codes where at least 98% of
**ED-originating hospital admissions** in a 58-hospital statewide discharge
file went to the 12 Portland-area hospitals observed for ED visits. That
is a proxy for capture, not a measured 98% capture rate for all ED visits.
Records were probabilistically linked; this fixture does not obtain
protected participant records or estimate linkage errors.

The outcome window is March 10, 2008 (earliest selection notice) through
September 30, 2009, inclusive, 570 calendar days. The authors report an
average of 15.6 months since selected participants were notified, not
570 days of individual enrollment. The baseline outcomes have a separate
January 1, 2007 through March 9, 2008 window. Visits resulting in
hospital admission and visits without admission are visit-level categories,
not a division of patients into disjoint cohorts. Counts include people
with zero visits.

| Recorded endpoint | Control mean | Assignment ITT (SE) | Medicaid IV (SE) | Reported p |
| --- | ---: | ---: | ---: | ---: |
| Any ED visit | 34.5% | +1.7 pp (0.6) | +7.0 pp (2.4) | .003 |
| Any ED visit leading to admission | 7.5% | −0.3 pp (0.3) | −1.2 pp (1.3) | .385 |
| Any ED visit not leading to admission | 32.0% | +2.0 pp (0.6) | +8.2 pp (2.4) | <.001 |
| ED visits per person | 1.022 | +0.101 (.029) | +0.408 (.116) | <.001 |
| ED visits leading to admission per person | .126 | −0.006 (.007) | −0.023 (.028) | .396 |
| ED visits not leading to admission per person | .897 | +0.105 (.026) | +0.425 (.107) | <.001 |

Numbers are the authors' control means, regressions, and p-values
(Tables 2/3 and S2/S3), not results of a new regression. Assignment ITT
measures being offered the chance to apply through the lottery. IV is
intended to estimate the local effect of Medicaid coverage among compliers,
under identification assumptions including exclusion and monotonicity.
Medicaid includes lotteried and other programs. A statistically unresolved
inpatient result is not proof of no change, and the contrast is not a
test of substitution, health benefits, or the consequences of changing
a form of government.

**Transcription limits.** S2's all-visits row prints a 24.6 pp first stage;
S3's note, S7, and the main narrative print 24.7 pp. The replay keeps the
labels and does not divide all ITTs by a first stage borrowed from a
different specification. Also, the main text describes ever-coverage
through September 30 and S7 labels the study period as ending September
30, while one supplement paragraph gives July 30 for ever-coverage.
Both are retained; the comparison does not resolve the coding window or
reinterpret the ED observation window. Public-use visit counts are
additionally top-coded for disclosure; the authors warn that they do not
exactly reproduce many published count results.

## Exact accounting on printed aggregates

- **People:** Table S8 gives 15,020 controls. Rounding the three reported
  incidence margins to their displayed precision permits 5,175–5,189
  people with any ED visit, 1,119–1,134 with an admission-linked visit,
  and 4,799–4,813 with a visit not resulting in admission. With
  inclusion–exclusion, **729–772** could have had both types. This is the
  integer range from those three margins alone, not a confidence interval
  or a linked count. It does not say how many people had multiple visits
  of the same type.
- **Visits:** Table S9's raw control total of **16,016** equals 1,932
  admission-linked plus 14,084 other visits. For the individual count
  outcomes, S8 caps the three measures separately at 44, 18 and 40
  respectively. The 1.022 printed control mean implies **15,343–15,357**
  total visits in the capped all-visits measure, 659–673 fewer than
  S9's raw count, conditional on rounding the mean over the reported
  denominator. Capping the pooled measure and summing the capped
  parts are different operations. For example, 18 admission-linked
  and 40 other visits from one person would give 44 versus 58; 44
  admission-linked and no other visits would give 44 versus 18.
- **Effects:** For count effects, the baseline ITT all-minus-parts
  residual is +.002 visits per person and the baseline IV is +.006.
  Rounding to .001 cannot account for either. The baseline adjusts
  for the specific outcome's pre-period value. In S15's ITT without
  those outcome-specific baseline controls, the residual is still
  −.002 (.084 versus −.009 + .095); this is consistent with the separate
  caps and does not identify a causal contribution of capping alone.
  In that common-covariate specification the three **binary** ITTs
  instead permit a both-types ITT of −.15 to +.15 pp from rounding
  alone, conditional on the same OLS rows, weights, and design.
  The paper gives no standard error for that constructed contrast;
  the range is not evidence that the effect is zero.

## Formal and reproducible scope

Lean proves raw count addition, person-level inclusion–exclusion for
any visit type, the sharp per-person cap residual bound [−14, +26] with
endpoint witnesses, and rounding and source arithmetic. It does not
verify the regressions, resolve paper inconsistencies, or prove that
the Python parser refines a participant-level model. The replay checks
the preserved PDF bytes and table locators; the derived artifacts are
not newly observed microdata.

Use the fixture to keep observed distinct users, recorded raw encounters,
and analysis-capped encounters as separate outputs. These sources do not
observe applications for care, the queue or staffing, delayed or abandoned
requests, waits, unrecorded treatment, or clinical welfare. Do not transport
these urban sample estimates directly to statewide use, queues under
other rules, or comparative regime performance.

```sh
python -m empirical.ohie_ed.replay --source-dir /path/to/originals
OHIE_ED_SOURCE_DIR=/path/to/originals python -m unittest discover -s empirical/tests -p test_ohie_ed.py -v
```

[Source pins](../empirical/ohie_ed/sources.json) ·
[Printed observations](../empirical/ohie_ed/observed.json) ·
[Exact accounting](../empirical/ohie_ed/report.json) ·
[Lean module](../lean/OregonLotteryED.lean).
