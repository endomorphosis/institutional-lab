# A protected fallback can shift exit access to the first applicant

[Run 498](STANDBY_EXIT_NOTICE.md) showed why a late denial can hurt access
to a third jurisdiction. Could someone instead reserve their fallback
while waiting? With a fixed seat stock, the answer for that person need
not be the answer for the queue. Unlike the earlier
[hold-displacement test](EXIT_HOLD_DISPLACEMENT.md), a protected **C**
reservation now interacts with a priority contest at **B**, so a third
resident's fallback access depends on two different queues.

## Matched model

All three residents start in A. X always has priority for the only B seat
and cannot use C. Z is always ready and can use only C. A ready Y may
choose C directly or stay; in the two standby arms Y may also wait for B.
The unprotected arm lets Z take C at tick 0 if Y does not take it directly.
The protected arm reserves C for Y while Y waits. If a vacancy at B goes
to Y at tick 1, C is released and reoffered to Z at tick 1 or 2. Z can
only use it by tick 1, inclusive. If B denies Y, Y takes C as promised.
Neither B nor C ever admits two residents. No one moves under restraint,
and the owner's extraction decision comes before readiness is known.

In the worked case, Y and Z are always ready; X is ready on half the
tapes. B is worth 10 and C 4 to Y. The owner gains 41/4 from extraction,
loses 4 if X moves, 6 if Y moves to either destination and 5 if Z moves.
Positive margin favors extraction, conditional on this owner ledger.

| Rule | Y's choice and utility | Y exit probability | Z exit probability | Expected exits | Owner margin |
| --- | --- | ---: | ---: | ---: | ---: |
| Exclusive | Direct C, 4 | 1 | 0 | 3/2 | +9/4 |
| Unprotected | Standby, 5 | 1/2 | 1 | 2 | +1/4 |
| Protected, on-time reoffer | Standby, 7 | 1 | 1/2 | 2 | −1/4 |
| Protected, late reoffer | Standby, 7 | 1 | 0 | 3/2 | +9/4 |

The on-time reoffer leaves total exit unchanged relative to unprotected
standby but transfers a chance of leaving from Z to Y. With late
reoffer the protected arm keeps Y's private gain but loses a half exit
overall. Relative to the exclusive choice, on-time protection adds a
half exit and late protection adds none. Protection is not intrinsically
better or worse for incumbent discipline: changing Z's owner loss to
−5 instead of +5 leaves the same routes, but all four margins are positive
and the on-time margin is now higher than the late margin.

## Exact sweep and Lean boundary

The [frozen design](../validation/protected_exit_fallback/design.md)
uses 35 readiness laws on four equally weighted tapes, two lags and
eight signed ledgers. Every best-choice tie stays in the comparison.
Against unprotected standby **as an available option**, across 170
matched best-choice pairs, protection lowers exits in 17, leaves them
unchanged in 150 and increases them in 3. The increases come from a
change in Y's strategy rather than the same choice spontaneously gaining
capacity. With the same standby choice in both arms, timely reoffer
transfers only jointly-ready fallback exits, and late reoffer costs
one exit for each only-Y ticket. Against the exclusive menu, there
are 20 increases and no decreases in 140 pairs. The counts repeat
timing and choice-irrelevant cases and do not estimate prevalence.
The [report](../validation/protected_exit_fallback/report.json) records
the full-grid hash. Use the full output for route, best-choice and
owner-margin checks.

Lean 4 proves seven scaled-ticket statements, including the inclusive
deadline, route transfer, fixed-choice exit identities, utility thresholds
and owner margins. It does not prove that the Python implementation
refines Lean, that the allocation is socially optimal, or that its
institutional assumptions hold.

## Empirical bridge and limits

The [2026 Parcoursup admissions guide](https://www.parcoursup.gouv.fr/sites/default/files/database/documents/2026-05/livret-phase-admission-parcoursup-2026-1167.pdf#page=11)
documents retention of waitlist choices alongside an accepted offer.
The [public administrative release](https://www.data.gouv.fr/datasets/parcoursup-2025-voeux-de-poursuite-detudes-et-de-reorientation-dans-lenseignement-superieur-et-reponses-des-etablissements-1)
is organized by program and institution. It cannot track a released
seat to its next claimant on the same timeline; the earlier
[offer-clock audit](PARCOURSUP_OFFER_CLOCK.md) is not that linkage either.

An empirical test would start from **all provisional reservations** in
a fixed intake, including nonreleases. It would link a pseudonymous
reservation and slot to original and subsequent applicant ranks,
release and actual delivered-reoffer timestamps, the next claimant's
preexisting option expiry, eligibility at release, and eventual use
or nonuse. Include releases that never get reoffered and applicants
who never move. Comparing actual use by clock band would still be
descriptive: fast and slow releases can select different applicants and
institutions. A causal comparison needs an independently justified
timing intervention or counterfactual, plus any separate origin-loss
data. This run adds no fit, new empirical estimate, default change,
whole-society run, or verdict on neomonarchy. The strongest assumption
is that absent Y's hold, Z can and will take C at tick 0. Fees, later
windows and longer queues could change the result.

```sh
python3 -m institutional_lab.protected_exit_fallback > /tmp/protected-summary.json
cmp /tmp/protected-summary.json validation/protected_exit_fallback/report.json
python3 -m institutional_lab.protected_exit_fallback --full | sha256sum
python3 -m unittest discover -s tests -p test_protected_exit_fallback.py -v
```
