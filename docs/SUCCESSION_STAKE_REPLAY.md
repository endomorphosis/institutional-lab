# Can a stake that survives succession restore restraint?

The [historical-duration replay](REIGN_EXPOSURE_REPLAY.md) ended a
ruler's personal exposure when the reign ended. That assumption
can be unfair to a dynastic mechanism: a ruler might value a stake
that their family retains after succession. This replay asks how
large that assumed stake would need to be to change the result.

## Observed succession, hypothetical financial transfer

The [archival panel](https://www.journals.uchicago.edu/doi/abs/10.1086/715065)
provides reign timing and a [separate close-family successor code](../empirical/succession/NATURAL_ENDS.md).
Join by polity and reign. Of the 716 reigns observed from accession,
702 have an observed terminal row; 482 of those code a close-family
successor. The code does not show transfer of ownership, economic
exposure, actual control, or preferences.

Continue to use the modeled Brooklyn Center public gap and the same
illustrative $1.6M gain. Let L(h) denote discounted loss to horizon h,
C the cap, K the coded successor indicator, and ρ an assumed
share of post-departure losses valued by the original decision-maker.
They value the full loss while in office, plus ρ × K × (L(C)−L(h)).
A non-close-family successor is assigned no retained stake. A
close-family successor carries the modeled stake to the cap, whatever
the successor's own tenure. Neither assumption is in the source.

For each missing terminal record, use the observed horizon and no
family retention at the lower endpoint, and the cap at the upper
endpoint (where the kinship code no longer affects the payoff).
At any ρ in [0,1] those are sharp under the allowed completions:
loss increases in the initial horizon and in the retained share.
Observed terminal records keep the actual duration–kinship pairing.
The result is two parallel lines: the prior no-retention bounds
plus ρ times the cohort-average known close-family remainder.

## When the incentive returns

At cap 45 and time discount .99, the common slope is $867,152 per
unit share retained. The $1.6M gain strictly favors deviation for
every completion below about **2.00%** retention and strictly favors
restraint for every completion above about **6.50%**. Between those
thresholds there are completions on opposite sides. At a threshold
an admissible completion ties. The percentages are break-even
parameters in this scenario, not measured family stakes.

| 45 bins, .99 discount | Modeled private loss across completions | At $1.6M gain |
| ---: | ---: | --- |
| 0% retained | $1,543,646 to $1,582,659 | Deviation for every completion |
| 4% retained | $1,578,332 to $1,617,345 | Depends on completion |
| 7% retained | $1,604,346 to $1,643,359 | Restraint for every completion |

At cap 89 and discount .99, the zero-stake result is already unresolved
and restraint is uniform above about 2.00%. At discount .95, even 100%
retention does not deter deviation at either cap. These contrasts
state where the dynastic mechanism can and cannot work under the
same specified gain; they are not estimates of the effect of monarchy.

The duration–kinship pairing matters. Within the 702 known endings,
at cap 45 and .99, the observed-pair expected remainder attributable
to a close-family successor is **$884,446**. Multiplying the mean
remaining loss by the marginal close-family share gives **$1,003,851**,
overstating this modeled contribution by 13.5%. This comparison
is conditional on the observed terminal cohort and does not fill in
the missing kinship codes.

Lean verifies the scaled payoff's monotonicity and endpoint bounds and
checks the three strict/sign-straddling comparisons in the table
using supplied counts. The Python tests independently reconstruct the
empirical inputs via SQL and exhaustively enumerate joint completions
in a small synthetic example. Neither validates the financial
transfer assumption or the mapping from historical calendar bins
to modern fiscal periods.

[Exact report](../empirical/succession/succession_stake_report.json):
`python -m empirical.succession.succession_stake_replay`.

[One-successor clock](SUCCESSOR_CLOCK.md): end the assumed stake when
the next linked ruler departs rather than carrying it to the cap.
