# How much liquidity can a limited clearing agreement share?

The [QTAX reserve benchmark](QTAX_QUARTER_END_RESERVES.md) compares separate
accounts with unlimited pooling. This extension retains its same eight
published Census quarters, same 50 states, five overlapping windows and
equal quarterly bills. It replaces unrestricted pooling with an explicit
capped agreement. There is no observed U.S. clearing agreement in the model.

## Stipulated contract

Each state has a local account and can keep unspent cash for later quarters.
Collections arrive by the quarter's settlement, and all bills must be paid
at that settlement. A reciprocal clearing facility has no funds of its own:
what states send must equal what states receive in the same quarter. Per
state, cap gross sending and gross receiving separately at the **same**
limit. Netting is simultaneous. The facility cannot carry balances forward
or borrow from later collections. State balances need only be nonnegative
**after** each settlement. Fees, credit, earmarks, intraperiod timing,
political consent, default enforcement and donor welfare are not modeled.

For each window, cap each state's per-quarter sending and receiving at
0%, 0.25%, 1%, 5% of its own four-quarter total receipts (the stipulated
annual due), or remove the cap. Round finite caps down to the nearest
quarter of one source unit ($250). This computational quantum does not
increase source precision. The design allocates opening cash with full
knowledge of the realized path. It is a feasibility optimum, not a
forecast, a realized transfer policy, or evidence of cooperation.

## Exact settlement and certificate

The time-expanded network has one cash node per state and quarter. Edges
inject receipts and opening cash, retain cash to next quarter, route funds
through the current quarter's capacity-limited hub, and pay each bill.
A common gate limits total opening cash; no reserve injection occurs after
the first modeled quarter. The solver finds the least opening amount for
which the flow to bills equals the total due. A cash-ledger witness restores
any receipts the bill-paying flow left unused and checks bills clear,
balances stay nonnegative, and transfers fit their caps. Conversely a
conforming ledger can be decomposed into paths that fund bills and paths
that end in unused cash. Discard unused-cash paths and circulation to get
a feasible payment flow. A cut with capacity below the total due therefore
rules out a conforming ledger at that reserve.

For a positive optimum the report keeps the source side and capacity of
a cut at one less reserve quantum, which, along with monotonicity in
available reserve, rules out smaller amounts. It also retains a digest of
one reproducible optimal upper-bound ledger and that witness's gross
quarterly transfers. This flow is not optimized for low turnover, equal
treatment or administrative affordability. The x4 fields use four times
the amount in nominal thousands of dollars. The no-sharing and unrestricted
endpoints reproduce the prior benchmark on matched inputs.

## Constructed funding requirements with observed receipts

| Start quarter | No transfers | 0.25% cap | 1% cap | 5% cap | Unrestricted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 Q1 | $27.85B | $27.15B | $25.37B | $21.58B | $21.51B |
| 2024 Q2 | $12.70B | $10.65B | $8.15B | $1.79B | $0 |
| 2024 Q3 | $93.91B | $93.10B | $91.37B | $85.29B | $84.55B |
| 2024 Q4 | $57.04B | $56.41B | $54.80B | $48.73B | $48.67B |
| 2025 Q1 | $31.36B | $30.73B | $29.18B | $23.62B | $23.62B |

In the 2024 Q2 window, assuming full pooling eliminates the opening reserve.
A 1% cap still requires $8.15B, and even 5% leaves $1.79B. The same 5% cap
attains the unlimited result in the 2025 Q1 window, so the benefit depends
on the timing and location of the cash, not just the rule's headline cap.
The windows overlap and are not independent samples.

**Lean 4:** `CappedFiscalClearing` proves scaled-integer inequalities for a
supplied cut bound, and that a matched settlement cancels transfers in the
aggregate ledger. It does not certify network construction, max-flow code,
the reported certificates, or the contract assumptions.

**Evidence boundary:** The only observed financial inputs are published
tax collections from the prior QTAX benchmark. There is no new source,
calibration of caps, estimate of actual reserves or evidence that central
or decentralized government is preferable. Actual benchmarking needs
observed due schedules, permitted and realized settlement, opening cash,
credit, and appropriation rules. Integrated simulator defaults are unchanged.

    python3 -m empirical.qtax_quarter_end.clearing
    python3 -m unittest discover -s empirical/tests -p test_qtax_capped_clearing.py -v
