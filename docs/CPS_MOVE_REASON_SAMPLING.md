# The 2026 move-reason gaps exceed design sampling error

The [prior replication](CPS_MOVE_REASON_MICRODATA.md) separated
within-county and domestic cross-county movers, and found that
arbitrarily reassigning all flagged reasons could change the sign of
either contrast. This follow-up measures a different uncertainty:
**sampling variability conditional on the reasons in the released file**.

| 2026 movement contrast | All domestic movers | Approx. 95% sampling interval | Known, zero-allocation-flag records | Approx. 95% sampling interval |
|---|---:|---:|---:|---:|
| Employment, cross minus local | +18.80 pp | [+15.53, +22.08] | +23.55 pp | [+19.40, +27.70] |
| Housing, cross minus local | −22.39 pp | [−26.24, −18.54] | −28.69 pp | [−32.92, −24.47] |

Both estimated signs are clear relative to design sampling error;
the intervals are pointwise, not simultaneous. They do not account for
allocation, selective nonresponse, geographic measurement, reason
misclassification, or what someone would have done under another
institution. The unflagged rows characterize a selected subgroup, not
a corrected estimate for all movers. The earlier worst-case
reassignment results remain valid and do not conflict with these
sampling intervals.

## Source and checks

From the [official 2026 release](https://www.census.gov/data/datasets/2026/demo/cps/cps-asec-2026.html),
merge the fixed-width person file to the separate replicate-weight
file on person PH_SEQ / PPPOS and replicate H_SEQ / PPPOS. The
[release-specific SAS layout](https://www2.census.gov/programs-surveys/cps/datasets/2026/march/CPS_ASEC_ASCII_REPWGT_2026.SAS)
matches the observed 1,456-byte rows and nine-character four-decimal
weight fields; the generic usage document's width table does not
match this archive. All 134,729 person records match exactly once.
Every PWWGT0 differs from the corresponding two-decimal MARSUPWT by
at most half its rounding unit; the full-sample mover totals and
reason numerators reproduce the preceding point-estimate report
exactly when using MARSUPWT. All 161 archive weight sums match the
SAS documentation, including the base weight. The code allows signed
replicate weights and does not truncate them; none are negative in
this release.

Each of the 160 replicates recomputes each weighted reason share,
including its own weighted denominator. Subtract the two shares
within that same replicate to preserve their covariance. The direct
variance is **(4/160) times the sum of squared deviations from the
full-sample contrast**, per the [2026 source and accuracy statement,
formula 2](https://www2.census.gov/programs-surveys/cps/techdocs/cpsmar26.pdf#page=368).
Intervals use the normal 1.96 multiplier. The
[aggregate report](../empirical/cps_move_reason_sdr/report.json) stores
the estimates, standard errors and scope covariance, not person data.
The repository's previous Lean result concerns allocation bounds;
it is not a proof about survey sampling.

Replay with the two compressed files from the [official directory](https://www2.census.gov/programs-surveys/cps/datasets/2026/march/):
`python -m empirical.cps_move_reason_sdr.assay asec2026_pubuse.dat.gz CPS_ASEC_ASCII_REPWGT_2026.DAT.GZ`.
