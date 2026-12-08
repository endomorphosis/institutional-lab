# A possession order is not the measured end of a housing dispute

A model of institutional voice needs to predict who actually keeps
possession, not assume a court judgment relocates someone. The
[District Court][district] and [Housing Court][housing] studies by
Greiner, Pattanayak and Hennessy randomized **offers of full
representation** among eligible people in two Massachusetts pilots.
The two control bundles differed. Most District Court participants
received limited help at a clinic; Housing Court controls were referred
to lawyer-for-the-day assistance. Participants did not always use
the services offered. The figures below preserve assignment groups
and do not estimate the effect of using counsel.

## Compare the same published intake scope

Each entry is the displayed treated rate minus the control rate in
percentage points, from the evictor's side. Negative means a lower
reported rate of that endpoint under the offer. Actual possession is
the authors' coded end-of-dispute result, not a directly observed
long-term residence or an instance of forced removal.

| Trial, published scope | Actual evictor possession | Evictor judgment | Writ issued for evictor |
| --- | ---: | ---: | ---: |
| District, unweighted study cases | −28 pp (34% vs 62%) | −58 pp (17% vs 75%) | −48 pp (12% vs 60%) |
| Housing, unweighted cases already filed at intake | +8 pp (74% vs 66%) | +5 pp (32% vs 27%) | +6 pp (29% vs 23%) |

The District paper publishes the unweighted results in Table 3 on
pp. 927–928. At the point estimates, replacing actual possession
with judgment would more than double the apparent reduction: 58
points rather than 28. The paper's separate design-weighted actual
possession contrast is 38% versus 60%, a 22-point reduction; this
audit refuses to combine it with the unweighted legal rates.

The Housing manuscript's captioned Table 2 on p. 26 attaches the
actual rate of 67% versus 66% to **notice-to-quit plus complaint**
cases, but legal outcomes to complaints already filed when those
participants were recruited. Footnote 40 on pp. 43–44 reports
complaint-only actual possession of 74% versus 66%. Comparing the
judgment contrast of +5 to the broad +1 would make judgment look
4 points higher. Against the right intake scope it is 3 points
lower. The assay refuses the mixed-scope calculation. The published
Housing assignment differences do not establish that the offer
caused harm or precisely no effect.

### Rounding does not erase the main distinction

Allow each printed rate to be independently within half a point
of the displayed value, conservatively including ties and clipping
to 0–100%. The District judgment-minus-actual gap is bounded by
[−32, −28] pp and the writ gap by [−22, −18]. In Housing complaint
cases the judgment gap is [−5, −1] and the writ gap [−4, 0]. The
first three are strictly negative within display uncertainty; the
last can tie. This is **not** a confidence interval. The result
does not identify which occupant would have remained under a
different assignment, or whose paperwork and actual outcomes differ.
Aligning published intake scopes does not establish linked case
records or identical observed denominators.

## Reproduction and limits

- **Evidence:** Original assignment margins and outcomes reported by
  the two trial teams. No new participant data, pooled estimate, trial
  replication, causal comparison of courts or model calibration.
- **Computation:** The [locked protocol](../validation/counsel_possession/design.md)
  and [report](../validation/counsel_possession/report.json) retain eight
  rate pairs, four allowed comparisons and four rejected ones.
  The independent raw PDF replay checks exact hashes and locators.
- **Formal:** Four Lean declarations and three examples check a contrast
  identity, propagation of display error and sign boundaries.
  They do not prove a causal claim or equivalence to the Python.
- **Model implication:** Keep legal decision, executable writ, coded
  possession, reason for departure, destination and longer-term
  residence separate. The offer is an institutional voice input,
  not a regime label or an identified exit/compulsion parameter.
  No defaults or worlds changed.

```sh
python -m validation.counsel_possession.assay | cmp validation/counsel_possession/report.json -
python -m validation.counsel_possession.source_replay /path/to/district.pdf /path/to/housing.pdf
python -m unittest tests.test_counsel_possession -v
```

[district]: https://harvardlawreview.org/wp-content/uploads/2013/02/vol126_%20greiner_wolos_pattanayak_hennessy.pdf#page=27
[housing]: https://homelinemn.org/wp-content/uploads/1-Greiner-Housing-Court-Article.pdf#page=26
