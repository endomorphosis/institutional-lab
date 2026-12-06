# A fallback reservation can displace someone else's exit

[Run 450](EXPIRING_EXIT_OFFER.md) gave one resident a fallback and tested
when it can still be accepted. A provisional acceptance now actually
reserves scarce capacity: the next person cannot use that place until
the holder chooses a different destination. Capacity is fixed, unlike
the [priority-booking game](PRIORITY_BOOKING_CAPACITY.md).

## Matched model

Two residents, X and Y, start in A. B has one place that either can use; C
has one place offered only to X if a late draw succeeds. X values B at 4
and C at 10. Under the short offer, X must accept B irreversibly or give it
up before hearing from C. Under provisional acceptance, X can hold B
while waiting and switch to C if offered. The accept and hold decisions
require no money, and all values and timing are stipulated.

If X gives up B immediately it releases at tick 0. If X switches to C
it releases at tick 1. In either arm the released place is offered to
Y after the same lag. Y uses it only on or before their inclusive
deadline. A reoffer after the deadline can leave a place vacant. Counts
include only final departures: holding B and later taking C is one
departure, never two. The incumbent chooses whether to extract before
the offers; no one moves in the restraint counterfactual. The reported
departure rates are conditional on extraction.

## Results at a half chance of the late offer

X exits with probability 1/2 under the short offer and 1 under provisional
acceptance in all the rows below. The private gain from extraction is
27/4; the incumbent's signed losses are X→B 4, X→C 8, Y→B 3.

| Y's last usable tick; reoffer lag | Expected exits: short → hold | Y exit probability: short → hold | Extraction margin: short → hold |
|---|---:|---:|---:|
| 0; 0 | 3/2 → 1 | 1 → 0 | −1/4 → +3/4 |
| 1; 0 | 3/2 → 3/2 | 1 → 1/2 | −1/4 → −3/4 |
| 1; 1 | 3/2 → 1 | 1 → 0 | −1/4 → +3/4 |
| 0; 1 | 1/2 → 1 | 0 → 0 | +11/4 → +3/4 |

In row two, equal total exits conceal a transfer of probability from Y to X.
If neither release is usable (last row), a hold adds X's fallback exits and
cannot displace Y. All comparisons retain deadlines, lag and gain within
the row; only X's offer changes between arms. Changing Y's loss to −3
does not alter who moves, but reverses the direction of the margin change
in the first row (+23/4 → +3/4 instead of rising). A negative loss need not
mean a negative resident benefit. The full report preserves exact owner
ties in the evaluator and both resident tie conventions. For example, with
certain C, holding B has no value to X but can still hurt Y if the seat
is released too late.

**Formal:** Seven Lean declarations cover inclusive reoffers, departure
counts, and signed loss differences conditional on X waiting in the
short arm and holding in the new arm. Five numeric examples check the
dated and signed cases. These are scaled integer identities, not a proof
of implementation, stable matching, welfare, or constitutional behavior.

**Model:** The [locked design](../validation/exit_hold_displacement/design.md)
and [report](../validation/exit_hold_displacement/report.json) retain 216
matched policy pairs and both branches, even zero-probability branches.
An independent event-loop review checks capacity and reoffer timing.
Replay: `python -m validation.exit_hold_displacement.assay`. There is
no default or world change.

**Evidence and limits:** The fixed [2026 Parcoursup example](https://www.parcoursup.gouv.fr/sites/default/files/database/documents/2026-05/livret-phase-admission-parcoursup-2026-1167.pdf#page=12)
shows provisional acceptance alongside retained waitlist options, and replacement
of the old acceptance on taking a later offer. The ministry's
[2025 offer timing note](https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2025-11/nf-sies-2025-28-38282.pdf#page=1)
reports that by June 16, 86.3% of the stated new-baccalaureate cohort had
received an offer; 63.2% eventually accepted an offer issued by that date,
not necessarily accepted by then. Neither file identifies the next
eligible claimant or how many would have used a place under earlier release.
The [source pins](../validation/exit_hold_displacement/sources.json) retain
the reviewed versions. A displacement benchmark needs linked provisional
acceptance, switch/release, reoffer, the next applicant's eligibility as of
that date, and realized use, not merely aggregate offer or acceptance totals.
Admissions rules do not calibrate household exit, payoff signs, or
Yarvin's proposed regimes.
