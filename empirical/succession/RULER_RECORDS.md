# A ruler-level timing cross-check from a related, narrower panel

Source: Sundell, Kokkonen, Møller and Krishnarajan, [Journal of Politics Dataverse dataset, V1](https://doi.org/10.7910/DVN/M2E5OI), CC0 1.0, accompanying [Kokkonen et al. (2021)](https://doi.org/10.1086/715065). The [codebook](https://dataverse.harvard.edu/api/access/datafile/3876330) documents a monarch-year as the unit, including both the first and last named calendar years, and attributes the biographies and authors' deposition variable to Kokkonen and Sundell (2014). This is **not** the original 42-state sample, an independent replication, or a reconstruction of the published Cox estimates.

The deposited panel has 13,823 rows. Collapse by country and **reign**, not by person or country-year: a return to office can be a new reign, and multiple monarchs can appear in a turnover year. The derived CSV keeps 723 reigns in 27 polities, excludes 18 interregna and preserves both deposition indicators. There are 27 completed same-calendar-year reigns. Fourteen terminal rows are absent, seven ending observation at the 1799 panel cutoff and seven sooner; seven reigns are observed only after accession. The latter are excluded from the accession-cohort estimand, not assumed event-free or eliminated from the extract. The two recorded deposition indicators agree on 88 positive cases, with 98 authors-only and one Dynasties-of-the-World-only case in the 723 extracted reigns. Neither coding is treated as ground truth.

## Descriptive accession cohort

The archived primogeniture label is taken from the observed accession year and frozen for the comparison. The panel shows 17 reigns with changes in that label across their observed rows; the initial archival label is **not** an ex ante legal enactment date or a random treatment. Label 0 pools alternatives and is not an elective-monarchy estimate. An event in the fifth calendar-year bin means an end no later than the end of accession-year plus four, not five elapsed years. Known non-deposition endings are terminal; early missing terminal observations yield finite-cohort bounds obtained by assigning everyone unresolved before the horizon to no event or to an event by the horizon.

| Archived label at accession | Reigns | Authors' coding, fifth bin | Dynasties of the World, fifth bin |
|---|---:|---:|---:|
| 0 | 323 | 68–70 / 323 (21.1–21.7%) | 32–34 / 323 (9.9–10.5%) |
| 1 | 393 | 18–25 / 393 (4.6–6.4%) | 7–14 / 393 (1.8–3.6%) |

The ordering survives both codings and the completion bounds in this cohort; the estimated descriptive size is sensitive to coding. These are not statistical intervals or causal estimates. Geography, period, and institutional selection are uncontrolled. Neither these calendar bins nor nominal deposition events match the simulator's [effective-control outcome](OBSERVER.md) without further validation.

## Reproduce

Download the provider's [archival TSV](https://dataverse.harvard.edu/api/access/datafile/3876331), not the original Stata file. The archival TSV SHA-256 is `23b5740558bba45c50af20e99f38343451d8ed4dcc965c6cfefce7b9af14b4d7`. The [derived extract](../../validation/succession_ruler_records/reigns.csv) retains numerical source IDs and endpoint fields only. Use:

```sh
python3 -m empirical.succession.ruler_records --source-tsv bloodisthicker_data.tab --write-extract
python3 -m empirical.succession.ruler_records
python3 validation/succession_ruler_records/independent_review.py bloodisthicker_data.tab
```

The [report](../../validation/succession_ruler_records/report.json) records exact counts and fractions for bins 1, 5 and 10. The SQL check independently aggregates the raw TSV. No new Lean theorem or historical identification claim is made here.

See [common-support diagnostics](RULER_OVERLAP.md) for comparisons restricted to
archival labels observed within the same polity and fixed calendar bins.

See [deposition actors versus successors](KIN_ROLES.md) for the source's separate
close-family codes for who removed the ruler and who took the office.

See [terminal-event and successor-kin codes](NATURAL_ENDS.md) for a separate
natural-death-conditioned check and the limits on interpreting a child-priority rule.
