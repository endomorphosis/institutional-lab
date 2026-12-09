# The same expected exit count can give the incumbent opposite incentives

**Synthetic three-jurisdiction mechanism check.** Two receiving offices
each have one designated potential mover. Both residents would use their
matched routes under extraction if funded, and both stay under restraint.
The incumbent chooses before the pair of clearance timings is known, but
knows the joint law. A host funds the departure if the independently typed
receipts in the [transfer deadline ledger](PORTIN_LEGACY_TRANSFER.md)
cover its new bill that day. There are no alternative routes, reoffers,
shared collateral, additional forces, or borrowing.

Both hosts have the same authorized $100, $100 due on day 10, $80 of
current usable funding, and a distinct $20 recovery from a known legacy
claim. That recovery becomes usable either on day 10, closing the gap,
or on day 11, too late. In either case the same receipts show by review
and the host has the same $40 claim balance. The receipts are synthetically
matched and independently spendable; an obligation, authorization or
ledger posting alone never opens the route.

## Equal marginal access, different joint risks

Each host is early with probability one-half in all three laws. Offset
means one clears on time and one late, coincident means both on time or
both late, and independent is the intermediate law. Every law gives
**one expected departure if the incumbent extracts**. Only co-occurrence
changes. Stipulate a loss of two units per departure, plus a separate
fixed four-unit loss on the named trigger. A fixed loss could represent
a threshold in retained contract value. It is an assumption, neither a
deduction from having a host nor a sanction in the voucher program.
Normalize the payoff from restraint to zero. Gains are constant across
all three laws **within** each row.

| Trigger for fixed loss | Gain from extraction | Coincident margin | Independent margin | Offset margin |
| --- | ---: | ---: | ---: | ---: |
| At least one departure | 5 | +1 (extract) | 0 (tie) | −1 (restrain) |
| Both depart | 3 | −1 (restrain) | 0 (tie) | +1 (extract) |
| No fixed loss | 2 | 0 (tie) | 0 (tie) | 0 (tie) |

Let `j` be the probability both clear in time. With margins at one-half,
`P(any) = 1 − j` and `P(both) = j`. Coincidence makes simultaneous
departures more likely but makes any departure less likely. This gives
the opposite incentive effects above. It cannot change a linear loss
that depends only on the expected count. For general integer early
counts `b,c` in `n` equal tickets, the sharp joint count interval is
`max(0,b+c−n) … min(b,c)`. The two-host construction attains every
integer count in it. The model displays all 105 schedule/ticket rows,
including boundary laws and ties. This is not a forecast of chosen
actions or movers at ties.

## Evidence and boundary

[HUD OIG's January 2014 Paterson audit](https://www.hudoig.gov/sites/default/files/documents/2014-NY-1001.pdf#page=13)
(p. 11, PDF p. 13) reports a $440,173 port-in receivables write-off as of
March 31, 2012. Officials said they had billed initial agencies but had
not collected the written-off amount or sought HUD's collection help.
A separate $90,666 past-due balance at June 30, 2013 had no recovery
action at the time audited. Do not combine those balances, equate a
referral option with collection, or read the older guide cited in this
audit as an application of the later §7.6 transfer procedure. This is
one nonrepresentative audit, not a joined two-host payment series,
estimate of clearing dependence or evidence of any threshold loss.

Lean 4 proves the sharp overlap, mass and monotonicity arithmetic under
the model assumptions. The Python assay applies the Run506 cash gate
and enumerates the joint schedules; tests independently enumerate literal
ticket histories. Neither establishes that the fixed trigger or the
response to extraction occurs in practice. A calibration panel would
need same-window usable cash for both hosts and matched case admissions,
plus separate evidence on how continuation payoffs change with one
versus multiple exits. This tests where one channel of exit discipline
works or fails; it is not a comparison of actual regimes.

```sh
python -m validation.joint_clearing_exit.assay
python -m unittest discover -s empirical/tests -p test_joint_clearing_exit.py -v
make check
```

See the [design](../validation/joint_clearing_exit/design.md),
[full report](../validation/joint_clearing_exit/report.json), and
[Lean statements](../lean/JointClearingExit.lean). Set
`PAT_PORTIN_OIG_PDF` to the pinned audit for exact source replay.
