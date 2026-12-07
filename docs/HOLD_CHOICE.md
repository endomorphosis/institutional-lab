# A resident can avoid a refund bottleneck by choosing a different destination

**Synthetic three-jurisdiction test.** A resident at A may try an uncertain
offer at B or go directly to C. Trying B commits a holding deposit.
If B fails, they still want C only if its net utility is positive,
and they can only take it if the remaining cash plus the spendable
refund covers C's charge before its cutoff. The matching arms move
only failed-B refund spendability. The legal entitlement, amount,
offer set and outcome probability do not change.

The [Washington holding-deposit provision](https://app.leg.wa.gov/rcw/default.aspx?cite=59.18.253)
motivates the full-refund path for a qualifying inspection failure;
it does not supply move probabilities, utility, wait time, simultaneous
offer limits, or a particular legal duty to take a successful offer.
A successful B is accepted by model commitment, with the original
hold credited within B's charge; failure and timing are exogenous.
The resident is risk neutral, knows the odds and payment schedule, and
has no borrowing, substitute offers, or discounting. Neither A's action
can change the routing, odds or the refund.

## When direct substitution absorbs the delay

With 100 cash, hold 40, C costs 80, and net utilities 6 at B and 4 at C,
a failed B without spendable refund leaves only 60. At B success
chance 1/2, early refund makes trying B worth 5. With late refund it
is worth 3, so going straight to C at value 4 is optimal. In the
unrestricted case, **conditional exit stays certain**. A restricted
menu that offers only B-first or stay leaves the same resident
trying B at either date and misleadingly attributes a fall in exits
from 1 to 1/2 if used as a model of an unrestricted menu.

At success chance 3/4, late B is worth 4½, above 4 at C, and the
resident still tries B. Conditional exit then falls from 1 to 3/4.
If restraint implies no departures, A gains 3 from extraction and
loses 3½ per exit: early clearance gives extraction margin −1/2,
late clearance +3/8. At success probability 2/3 the late plans tie;
a positive tie in favor of direct C preserves exit but trying B
does not. At zero utility the model selects stay.

## Why the relative incentive can reverse either way

With success chance 3/5 and a two-unit relative staying premium
under restraint, the extraction utilities are still B=6,C=4,
while restraint makes them B=4,C=2. With early clearance both
actions lose the resident for sure. With late clearance the
resident goes directly to C under extraction (4 exceeds 3.6),
but still tries B under restraint (2.4 exceeds 2), giving
conditional exits 1 and 3/5. With gain 3 and per-exit loss 8, the
relative extraction margin falls from +3 to −1/5. The additional
discipline comes from **fewer restraint departures**, not increased
departures under extraction.

Out of 3,888 matched parameter settings, late clearance lowers
extraction-conditional exits in 540 with the restricted menu. Direct
choice absorbs 279 of those losses and leaves a loss in 261. No
extraction-conditional increases occur on this grid. With direct
choice, 37 rows flip strictly from restraint to extraction and four
from extraction to restraint. These are counts of designed settings,
not frequencies or estimated effects.

## Reproduce and interpret

This extends the [fixed failed-destination refund fixture](REFUND_CLOCK.md)
by letting the household choose whether to tie up the money in B in the
first place. It shares the offer-timing logic of [expiring fallback offers](EXPIRING_EXIT_OFFER.md)
but keeps the offer open and varies cash eligibility. It does not model
capacity or competing residents' displacement.

[Lean](../lean/HoldChoice.lean) checks common-denominator choice thresholds
and the sign of the relative extraction margin conditional on matched
departure rates. It does not verify the Python instrument, household
preferences or actual exits. No engine defaults, fitted parameters,
regime rankings, or observed rate claims change.

    python3 -m validation.hold_choice.assay --output /tmp/hold-choice.jsonl
    gzip -dc validation/hold_choice/report.json.gz | cmp /tmp/hold-choice.jsonl -
    python3 validation/hold_choice/independent.py --report validation/hold_choice/report.json.gz
    python3 -m unittest discover -s empirical/tests -p test_hold_choice.py
