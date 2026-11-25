# An accurate review can come too late for exit

The [procurement disclosure experiment](PROCUREMENT_EXIT_DISCLOSURE.md)
made a finding public in time for residents to move. Here a separate
review either reverses or confirms the finding. Only confirmation
completed before the settlement window closes can produce moves in
the modeled round. A late confirmation can still trigger an eventual
fine but cannot use the current vacancies. Late future moves and the
time value of fines are deliberately out of scope.

## Same audits, two review decisions

A's ruler still chooses between lawful procurement and fragmentation,
which earns a private gain of 2.5. The initial finding rates remain
5% and 40%; both receiving jurisdictions have one slot, and the same
households use the same fallback order. A fine costs 4, and two completed
moves cost the original ruler 4 in receipts transferred to destinations.
The review now has two distinct rates for each action: how many findings
it confirms, and how many of its confirmations arrive on time. No one
can act on a preliminary finding. The two fine rules differ only in
whether a charge on a reversed finding is paid: a nonrefundable initial
charge, or payment only on confirmation. These are matched mechanisms,
not a recommendation for either procedure.

For each action let `p` be the initial finding probability, `a` the
conditional confirmation rate, and `q` the on-time rate given
confirmation. The four exclusive paths have probabilities `1−p`,
`p(1−a)`, `pa(1−q)` and `paq`. The ruler's split advantage is 2.5
minus 4 times the difference in charge probabilities and 4 times the
difference in timely disclosure probabilities, with both differences
taken as fragmentation minus lawful. Charge probabilities are `p`
or `pa` under the two fine rules. The movement ledger charges only for
those who settle, not those who could have applied.

| Review and timing | Initial charge | Confirmed charge |
| --- | ---: | ---: |
| Immediate, no review | −0.30 | −0.30 |
| Selective review, all confirmations on time | −0.30 | −0.30 |
| Same review, 80% on time for both actions | −0.02 | −0.02 |
| Same review, 75% on time for both actions | +0.05 | +0.05 |
| Same review, all lawful confirmations and 75% of fragmentation confirmations on time | +0.06 | +0.06 |
| Lossy review, all confirmations on time | −0.10 | +0.10 |

Negative margins strictly favor lawful procurement. The selective
review confirms 20% of false findings and 90% of true findings. It
preserves the original 35-point gap in findings (now 36% versus 1%),
so with timely disclosure it leaves deterrence unchanged while
confirmation-only charging reduces the expected fine and expected
receipt loss on lawful procurement from 0.20 to 0.04 each. But at
two vacancies and a common on-time rate, deterrence is strict **only
above 11/14 (about 78.6%)**; exactly at that rate the ruler is
indifferent. The lossy review instead confirms 40% of false findings
and 80% of true ones, narrowing the gap to 30 points. With perfect
timing, waiting to charge then flips the ruler's choice relative
to charging immediately. A lower expected burden on lawful
procurement and a stronger deterrent are distinct objectives.

## Verification and limits

Lean verifies the scaled contrast, path-mass decomposition and the
strict and tied thresholds for the selective-review case. Python
replays the four paths using the existing settlement ledger and
checks exact rational probabilities over a grid against a separate
payoff formula. The timely fraction, conditional on confirmation, is
an input, not a fitted court or administrative delay. An eventual
confirmation rate alone cannot validate the exit channel. A field
version would need matched dates for initial findings, final decisions,
release to residents, and actual settlement opportunities, as well as
outcomes for reversed or late cases. This model does not identify
review accuracy from public releases alone or rank regimes.

```sh
python -m validation.procurement_review_window.assay
python -m unittest empirical.tests.test_procurement_review_window -v
bash lean/check.sh
```

The [physical hold extension](PROCUREMENT_WINDOW_HOLD.md) separates
preserving eligibility during review from preserving a receiving
vacancy, and accounts for outside applicants displaced by the hold.
