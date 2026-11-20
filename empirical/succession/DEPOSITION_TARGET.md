# Historical succession: observed deposition, not regime quality

[Kokkonen and Sundell (2014), Table 1 and Estimation Strategy, p. 445](https://gup.ub.gu.se/file/135245), [publisher DOI](https://doi.org/10.1017/S000305541400015X), report the following descriptive comparison of nominal reign records in 42 European states in 1000–1800. The explanatory classification is succession order, not whether the realized successor happened to be the ruler's son. Election here means **elective monarchy**, not resident democracy. The same person can appear under multiple crowns with distinct succession rules (p. 443).

| Succession order | Main sample | Deposed, authors' coding | Deposed, Dynasties of the World | Mean tenure, years |
|---|---:|---:|---:|---:|
| Primogeniture | 451 | 16% | 8% | 21.6 |
| Elective monarchy | 386 | 49% | 21% | 12.4 |
| Agnatic seniority | 124 | 57% | 43% | 9.1 |

Under the explicit assumption that whole percentages were rounded to nearest (include half-point ties conservatively), the authors' printed rates permit 70–74, 188–191 and 71 depositions, respectively, conditional on the stated group sizes. The elective-monarchy-minus-primogeniture contrast is 32.30–33.96 percentage points and the seniority-minus-primogeniture contrast is 40.85–41.74 points. In the alternative coding the printed percentages alone give contrasts of 12–14 and 34–36 percentage points. The study reports that analyses using Dynasties of the World cover 40 states rather than 42; this transcription does not reuse the main denominators to infer integer DoW counts. These are rounding ranges, not confidence intervals, and the codings are not independent replications.

The study's separate Cox analysis counts domestic murder, domestic forced abdication and death in civil war as failures under its primary coding; it treats peaceful exits such as natural death and voluntary abdication, plus deaths in external war, as censored for the cause-specific analysis. The code here does **not** fit a Cox model. A known non-deposition end is terminal for the absolute probability of deposition during that reign, distinct from follow-up ending with the fate unknown. When evaluating a simulation, predeclare nominal versus effective control (regencies), the time and rule for assigning a succession regime, event coding, clock, and the cutoff; legal office changes, shareholder votes, actual capture, and a natural death must not be treated as interchangeable. An explicit observation contract is needed before comparing real and synthetic shares; this tool computes descriptive diagnostics only.

A timing caveat for causal replication: on p. 443 the authors date a law to the adopting ruler's reign only if the next succession follows it and that successor is not deposed in year one. This uses future information, unlike an ex ante rule-on-the-books comparison, and may select out some failed implementations. Preserve enactment, realization, and confirmation separately rather than condition an ex ante simulator treatment on its outcome. The paper's de facto robustness analysis is separate; the magnitude or direction of any resulting bias is not estimated here.

Even the full pair of tenure durations `{2,10}` and a deposition share of 1/2 cannot say whether that deposition came by year five. Assign the deposition to the short reign and the by-year-five share is 1/2; assign it to the long reign and it is 0. Lean verifies the aggregate equality, the differing by-horizon count, the impossibility of reconstructing it from those aggregates, and the primary coding's integer rounding bounds and rank. This is a conditional arithmetic result, not a proof about a simulator or the empirical estimate. The paper's historical associations do not establish a causal welfare ranking, let alone a finding about the modern shareholder-control or resident-exit mechanism proposed by Yarvin.

Reproduce: `python3 -m empirical.succession.deposition`. The exact output is in [report.json](../../validation/succession_deposition/report.json); the [independent enumerator](../../validation/succession_deposition/independent_review.py) checks count arithmetic and censoring completions by direct enumeration. Next: obtain documented ruler-level records with date and terminal reason, preserve outcome and cutoff differences, and test an explicit succession-observation mapping against held-out states before calibrating any hazard.

For the distinct enactment/confirmation selection check, see the
[successor assignment audit](ASSIGNMENT_AUDIT.md).

The opt-in [effective-control observer](OBSERVER.md) now exercises a narrow
simulated funded-removal endpoint. It is not a historical deposition crosswalk:
the nominal/effective role, causal event codes and time units still differ.

A [ruler-level timing cross-check](RULER_RECORDS.md) uses the later 27-polity
kinship replication panel, not the original 42-state Table 1 sample.
