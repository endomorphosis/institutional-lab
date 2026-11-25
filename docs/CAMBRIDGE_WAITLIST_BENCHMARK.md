# Cambridge public housing: wait times and the offer funnel

This receiving-side benchmark reconstructs published aggregates from
[Waldinger (2021)](https://doi.org/10.1257/aer.20190516), not the
underlying household records. It tests two assumptions that matter to
the lab's exit simulations: that applicants turn into placements, and
that destinations can be ranked by a simulated wait.

## Application is not placement

The Cambridge mechanism let applicants initially select up to three
development lists. Later, a letter gave them their positions on those
lists and they had to select one. A vacancy without a ready applicant
could roll over; the [published algorithm](https://www.aeaweb.org/content/file?id=15000#page=8)
distinguishes queue entry, final selection and receipt of an offer.

[Appendix Table 11](https://www.aeaweb.org/content/file?id=15000#page=26)
reports 6,818 predicted eligible households, 1,725 initial choices, 573
final choices and 163 offers in the structural estimation sample.
Offers number 9.45 per 100 initial choices in those reported counts.
Final choices and offers are counted within the 2010–2014 sample
window; the eligible denominator is predicted rather than counted.
These are aggregate count ratios, not eventual transition probabilities,
an intention-to-treat estimate, or measurements of move-ins. The archive
[lists replication materials](https://doi.org/10.3886/E131162V1); no
household-level records were used here.

## A mean-wait model can misrank destinations

[Appendix Table 14](https://www.aeaweb.org/content/file?id=15000#page=27)
gives simulated and data columns for 13 development means and standard
deviations. Equal weighting across developments gives a simulated-minus-data
mean error of **+1.39 years**, a mean absolute error of **1.63 years**,
and an RMSE of **2.12 years**. Of 78 pairs, 47 agree on which development
has the shorter mean, 28 reverse that ordering, and three tie at printed
precision. For Jackson Gardens, the mean is 6.79 simulated versus 2.39
in the data. This is a diagnostic of published values, not a holdout of
the original structural fit.

A three-year **mean** screen retains four destinations from the
simulation and seven from the data. The membership differs at seven
of the 13 destinations. A common bias shift fitted to all developments
cannot repair any pair ordering. Estimating just that shift on the
other 12 developments and evaluating mean error on the one omitted
reduces MAE only from 1.63 to 1.52 years. This is a leave-one-development-out
arithmetic diagnostic for a scalar correction, not an independent
validation sample, causal estimate, or re-fit of the housing model.

## A short mean is not a reliable deadline

Even the published mean and SD do not identify the timely-placement
probability. To illustrate, take Jackson Gardens' data moments
(2.39 and 1.47 years) as exact population targets. A hypothetical law
with 80% at 1.655 years and 20% at 5.330 years has those moments. So does
a law with probability 4/13 at 0.185 years and 9/13 at 3.370 years.
The fraction by year three is respectively **80% and 30.8%**. Lean checks the two sets of exact moment equalities and deadline probabilities. These
are distinct mathematical witnesses, not housing estimates or optimal
bounds. They do not address households that were never housed.

The lab's next receiving-side calibration should record applicants,
offers and moves separately, retain the observation window, and validate
the timing distribution (and joint options) at the relevant decision
deadlines. Calibrating only to realized mean waits cannot do that.
The [synthetic joint-demand assay](AUDIT_EXIT_JOINT_DEMAND.md) isolates
the separate mechanism by which application overlap and priority
affect settled moves under fixed vacancies.

```sh
python -m empirical.cambridge_waitlist.replay
python -m unittest empirical.tests.test_cambridge_waitlist -v
```

The [deadline bounds follow-up](WAIT_DEADLINE_BOUNDS.md) finds the full range of timely-placement probabilities compatible with these moments under an explicit support ceiling.
