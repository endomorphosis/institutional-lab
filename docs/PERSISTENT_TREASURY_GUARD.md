# Does a protected treasury grant still work when the world carries on?

The [one-phase test](TREASURY_ADMISSION_GUARD.md) resets policy arms to the
same unassisted state every tick. It cannot see whether today's transfers
change tomorrow's tax base, household food, authority or available moves.
Here the unassisted, original treasury, and guarded treasury arms each
continue on their **own** path for eight ticks. No outside aid is used.

Use the same 24 initialized cases as the preceding guard exercise, not a
new independent seed sample. Within a case, all three arms start with the
same world state and the same initial states of independent random
streams. Matching streams at initialization does not synchronize future
person-level shocks. Every receiving site and household retains the
engine's usual application and admission rules. The grant plan is
recomputed from each policy's own state just before migration, after
settlement, and the same eight-unit per-bank cap applies. The guard
filters that plan; it does not add back previously unselected households.

Every treasury credit is debited from actual bank food with no new stock.
The guard protects its own current opening public margin, not the bank
balance before earlier meals, taxes, distribution, or other endogenous
changes. Distinguish **grant-induced closure** (a funded gate goes negative
at the transfer) from **closed site-phase** (a negative margin after the
transfer, including already closed sites). Neither is a count of people
turned away. Grant transfers are not net resource costs; transport food
is a real debit in the model and is checked separately.

## Outcomes

| Outcome (24 complete paths per arm) | Unassisted | Unguarded | Guarded |
|---|---:|---:|---:|
| Person-moves | 691 | 697 | 712 |
| Founder meals | 9,613 | 9,639 | 9,636 |
| Founders alive at close | 530 | 530 | 536 |
| All people alive at close | 774 | 778 | 792 |
| Direct grant-induced closures | 0 | 5 | 0 |
| Closed site-phases | 452 | 457 | 453 |
| Funded governance site-phases | 512 | 487 | 494 |
| Grant food paid | 0 | 168 | 106 |
| Final treasury food | 194 | 179 | 190 |

The guard still prevented direct closure and had 15 more person-moves
than the unguarded treasury policy, but that gain was concentrated in
four paths; the other 20 tied. It had 21 more moves than baseline pooled,
yet two paths moved fewer people. And preventing a grant from closing a
funded gate did **not** preserve the unassisted trajectory's public
capacity: there was one additional closed site-phase and 18 fewer
funded governance site-phases than under no grants.

Against the original treasury rule, the guard added six surviving
founders pooled but reduced founder meals by three. Founder survival
increased in six scenarios, fell in seven, and tied in eleven. At least
one treated stream diverged from baseline at a tick close in 23 of the
24 cases. These outcomes are not a uniform improvement.

Founder meals are actual meals from the same initialized adult/child IDs
(fixed opening roster, including meals in a death tick). Living founders
and total living people are separate endpoints. These are synthetic
descriptive outcomes, not real migration rates, a welfare index, or
evidence that one constitution is superior. We do not attribute the
between-arm differences to migration alone.

The runner checks per-tick ledger reconciliation, unchanged world stock from
grants, actual post-grant transport debits, and baseline parity against
the ordinary engine in every case. Tests independently count founder
meals from raw observation rows, check the zero-cap identity, and compare
the first phase to the previous matched-state experiment.

```sh
python -m validation.persistent_treasury_guard.assay
python -m unittest discover -s empirical/tests -p test_persistent_treasury_guard.py
```
