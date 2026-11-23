# Protecting one block in the native three-jurisdiction model

The [fixed-state frontier](NATIVE_SERVICE_FRONTIER.md) describes a
potential trade-off without allowing feedback. This experiment
adds a tested, opt-in action, `protect_claim_block`, and reruns
the real engine. When the issuer can fund governance and has cash
after the existing stipend, the action earmarks one whole claim
block before the discretionary draws. It does not alter title,
create new cash, carry a reserve to the next tick, remove the
stipend or default to protecting all blocks. Both ordinary
dividends and dormant-slot escrow use the existing settlement path.

## Matched policy test

Focal jurisdiction 0 requests one native cash rebate to the
lowest-ID living resident each tick. Both arms request the same
rebate and no diversion. The counterfactual changes only
the focal issuer's priority for one initial complete dividend
block. Compare matched seeds 520–523 in abundant and constrained
environments for seven ticks. Repeat with migration open and closed,
and ceilings 5 and 6. Neighbors' policies are unchanged. The paired
arms share the pre-settlement opening-state hash. This actual native
rerun includes treasury, food, survival, office, and migration
feedback. The rebate is a direct cash transfer, not a public service.

| Ceiling | Mobility | Change in focal rebates | Change in focal dividends | To nonresidents (included in dividends) | Change in focal gross departures |
|---:|:---|---:|---:|---:|---:|
| 5 | Closed | −56 | +224 | 0 | 0 |
| 5 | Open | −21 | +100 | +45 | +8 |
| 6 | Closed | 0 | 0 | 0 | 0 |
| 6 | Open | 0 | 0 | 0 | 0 |

With open mobility and cap 5, four of eight seed/environment pairs
have more focal departures under protection (+3, +1, +3, +1); the
others tie. There are also three additional focal arrivals in
aggregate. The changes count crossings, not distinct people.
Total meal consumption among founding focal residents changes
by −4 units across the eight open pairs, with no aggregate change
in their survivor count. This gives no welfare ordering: these
are different outcomes and the period is short.

In abundant seed 520, tick 1 produces exactly the same
ledger budget of five at the focal site. Both arms pay a unit
stipend; one pays a rebate and no dividend, leaving three, while
the other pays four dividends, leaving no unallocated authorization.
Tick-one crossing counts are the same. By tick seven the protected
arm has recorded 17 focal departures and seven original-issuer
dividend units to nonresidents, versus 14 departures and none.
At cap 6, recorded rows and endpoint state/RNG digests match in
all pairs: protection did not bind in this panel.

This is an institutional-priority effect within the specified engine,
not an estimate that a real jurisdiction would lose people or
that a ruler would strategically reduce extraction. The experiment
does not enable an outside destination or a competitive response
by the ruler. Lean proves that a funded block survives subsequent
draws bounded by the unprotected cash, not that the native
implementation or empirical behavior is formally verified. The
native observer also checks paid credits against the actual journal
and a separate arithmetic expectation each window.

```sh
python -m validation.native_block_protection.assay
python -m unittest discover -s empirical/tests -p test_native_block_protection.py -v
```

The [next matched experiment](NATIVE_DIVERSION_INCENTIVES.md) holds
the initial diversion request fixed and measures the incumbent's
selected net cash, not just the captured unit.
