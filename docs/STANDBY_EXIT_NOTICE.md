# A fuller destination can leave fewer people able to exit

[The hold-displacement test](EXIT_HOLD_DISPLACEMENT.md) lets a resident
tie up a scarce place while waiting for a better offer. This test turns
the problem around: a standby list uses vacancies **at the receiving
destination**, but can cost the standby applicant an alternative at a
third jurisdiction. No physical seat is added or withdrawn.

## Matched model

Two residents, X and Y, start in A. X always has priority for B's only
seat and cannot use C. If C is available, Y can claim its seat directly
for utility 4. In the standby arm Y can instead wait for B, worth 10
if X turns out not to be ready. Y knows their own readiness and the
joint readiness law, but not X's actual readiness. Y may stay and
may still take C directly; there is no obligation to join standby.
While on standby, however, Y cannot hold C. If denied B, Y can still
take C when the denial reaches them on or before its cutoff. Each
completed move uses one seat. Unready residents cannot move. Neither
resident moves under restraint by assumption; the owner chooses before
readiness is known.

At the same `pX` and `pY`, the overlap `q = P(X and Y ready)` determines
whether standby works. In a late-notice case with C available, standby
beats direct acceptance exactly when
`10(pY−q) > 4pY`. The two sides are probability-weighted utilities,
not probabilities; this compares conditional utility for a ready Y
when `pY > 0`. Choosing late standby adds `pY−q` expected occupants
of B, but loses `q` expected exits. On timely notice it adds the same B
occupancy with no change in total exits. If C is never available,
opting into standby adds `pY−q` exits instead. These changes apply
conditional on taking standby, not to all best responses.

## Worked case and sensitivity

X is ready on half the tapes and Y on all of them. The owner's gain
from extraction is 6; an X move costs the owner 4 and either Y move
costs 6. Positive margin rewards extraction.

| Rule with C available | Y's choice and expected utility | Expected B occupancy | Expected exits | Owner extraction margin |
| --- | --- | ---: | ---: | ---: |
| Exclusive | Direct C, 4 | 1/2 | 3/2 | −2 |
| Standby, denial at deadline | Standby, 7 | 1 | 3/2 | −2 |
| Standby, denial after deadline | Standby, 5 | 1 | 1 | +1 |

Y rationally chooses the late risk, yet Y's own chance of exit falls
from one to one-half. With timely denial Y retains a fallback but can
still take the better B seat; with no C the same standby arm raises
exits from one-half to one. Equal completion counts do not guarantee
equal margins either: if Y's move to B **saves** the owner 6 while a
move to C **costs** 6, the timely row has margin +4 instead of −2.
These are signed owner effects, not residents' welfare.

The [prospective design](../validation/standby_exit_notice/design.md)
declares 204 physical rows. Retaining every best-response tie gives
254 matched choice pairs. B occupancy rose while exits fell in **12**
pairs, all with a late denial and a feasible C. The four signed ledgers
produce 1,016 paired comparisons: 22 strictly change from restraint
to extraction, none strictly in the other direction **on this grid**.
The counts include repeated availability and notice controls and are
not an estimate of prevalence. Python produces the full ledger,
including choices that lose the utility comparison. Lean 4 proves six
statements about the scaled ticket counts, the inclusive boundary,
the late utility comparison and a concrete sign flip. It does not
verify the Python program or the choice assumptions.

## Empirical bridge and limits

A local utilization metric is not a measure of contestable exit. A fair
test of governance through jurisdictional competition would record
confirmed seats, priority, release and delivered-denial timestamps,
outside-offer expiry, whether applicants can hold parallel offers,
final routes including nonmoves, and net effects on the origin. Readiness
correlation cannot be inferred merely from occupancy or separate
willingness rates. The existing [Parcoursup offer-clock audit](PARCOURSUP_OFFER_CLOCK.md)
illustrates the measurement gap: it observes when selected offers were
issued, not linked alternative expirations or which applicants were
denied in time to take different seats. It supplies no calibration here.

The strongest limitation is the single-live-option rule: allowing Y to
hold C while waiting, or providing a binding timely denial, removes
the lost-exit mechanism in this fixture. At the same time a hold could
displace someone else, as in the separate hold-displacement test.
A real institution may have fees, a later reoffer, private signals,
waiting costs, heterogeneous deadlines, multiple applicants, or actual
departures under restraint. This is a risk-neutral finite stress test
with no calibrated probabilities, new empirical estimate, fit, society
run, or regime ranking.

```sh
python3 -m institutional_lab.standby_exit_notice > /tmp/standby-exit-notice.json
cmp /tmp/standby-exit-notice.json validation/standby_exit_notice/report.json
python3 validation/standby_exit_notice/independent.py
python3 -m unittest discover -s tests -p test_standby_exit_notice.py -v
```
