# What historical reign lengths do to a modeled exit incentive

A [previous experiment](LEVY_EXPOSURE_HORIZON.md) held expected tenure
constant and showed that uncertainty could reverse the modeled incentive
to restrain. This replay replaces the illustrative lottery with the
distribution of nominal reign lengths from a real archive. It borrows
only the timing, not a historical ruler's payoff or an estimate of
how a modern regime would behave.

## Historical input and hypothetical payoff

Kokkonen et al.'s [2021 study](https://www.journals.uchicago.edu/doi/abs/10.1086/715065)
covers 27 European monarchies over 1000–1799.
The [versioned replication archive](https://doi.org/10.7910/DVN/M2E5OI)
underlies the repository's [723-reign extract](../empirical/succession/RULER_RECORDS.md).
This replay includes the 716 reigns observed from accession, weighting
each reign once and excluding seven late entries. An accession in year
a and last observation in year z cover z−a+1 calendar bins. These are
inclusive bins, not elapsed years. Multiple reigns can occur in one bin.

The [Brooklyn Center scenario](LEVY_DISCIPLINE_HORIZON.md) supplies the
public gap: about $423,477 at the start and $73,277 per subsequent bin.
For this test only, one model period corresponds to one calendar bin.
Assume an immediate $1.6M-equivalent gain from deviation, one private
dollar of cost per public dollar lost until the earlier of the ruler's
departure or the model cap, and no private cost afterward. The ruler
decides before learning the duration and compares expected monetary
values. The fiscal loss path does not stop when private exposure ends.

Of the 716 reigns, 14 have no terminal row. A fully observed end fixes
the horizon up to the cap. For incomplete reigns the lower horizon is
the lesser of the observed span and the cap, and the upper horizon
is the cap. These are conservative bounds based on observed rows;
they deliberately ignore printed end dates for missing terminal rows.
The report also replays printed end years separately. No independent
censoring assumption or imputation is used for the envelopes.

## Does the mean tell the same story as the distribution?

Amounts below are expected discounted private losses, rounded to
thousands. The mean-only approximation uses certainty at an integral
mean, or the two adjacent integers otherwise. Both columns allow
the same missing-reign completions.

| Cap (bins) | Pure time discount | Full duration distribution | Mean-only approximation |
| ---: | ---: | ---: | ---: |
| 45 | .95 | $1,115k to $1,132k | $1,252k to $1,271k |
| 45 | .99 | **$1,544k to $1,583k** | **$1,601k to $1,642k** |
| 45 | 1 | $1,715k to $1,765k | $1,715k to $1,765k |
| 89 | .95 | $1,117k to $1,137k | $1,263k to $1,305k |
| 89 | .99 | $1,560k to $1,632k | $1,625k to $1,717k |
| 89 | 1 | $1,743k to $1,856k | $1,743k to $1,856k |

At 45 bins and .99 discount, the mean is between 18.63 and 19.31 bins.
The $1.6M gain is above every loss computed from the full reign
distribution and below every mean-only loss. The printed-end case
also reverses: $1,554,627.75 versus $1,612,278.22. This gain was chosen
as a witness inside the gap, not estimated. At the 89-bin cap, the
full-distribution interval crosses $1.6M and there is no uniform
strict decision. With no discount both methods coincide because the
loss is linear in duration.

Each interval is sharp under its stated finite completion set because
both valuation functions are nondecreasing in every horizon. The
lower and upper completions attain the respective bounds. These
are not confidence intervals and do not account for which polities,
reigns or calendar years were included in the archive. Lean verifies
aggregation of componentwise loss bounds and the separated-choice
implication, and checks the strict comparisons using supplied integer
survival counts. Independent SQL in the tests reconstructs the
counts from the versioned CSV. The proof does not validate the data
or the exposure assumptions.

Historical tenure is not effective control or the duration of private
financial exposure. In particular, a dynasty that bears costs after
a succession could face a different incentive. The replay makes no
causal claim about primogeniture, dynasties or monarchy versus another
regime. It isolates an approximation that can flip the answer.

[Exact report](../empirical/succession/reign_exposure_report.json):
`python -m empirical.succession.reign_exposure_replay`.

[Succession-linked stake follow-up](SUCCESSION_STAKE_REPLAY.md):
allow a hypothetical family financial stake to persist after a reign.
