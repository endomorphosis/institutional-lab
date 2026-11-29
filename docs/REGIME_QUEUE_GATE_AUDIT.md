# Which live tests changed under queue reversal?

The [queue-3 reversal](REGIME_QUEUE_REVERSAL.md) changed which founders
crossed even though all-household commits stayed at 99 per arm. This
follow-up compares the request for each changed household's **winning
destination** against the request for that same destination in the other
arm. If it was not requested there, the audit reports that fact, not a
hypothetical gate result.

The audit reruns the same 48 synthetic worlds, reverses only the queue-3
order, and checks the frozen archive's opening and order digests, RNG,
full baseline trace, founder outcomes, all-household commit counts and
migration food debits. It reconciles every request in both arms against
the full ordered household journal, including non-founder moves.
For each destination, it checks that opening occupancy plus prior
arrivals equals independently observed live occupancy plus prior
departures. The score observations stay frozen, but each household
member's current claimholder and executive flags select the matched
observation class at the time of the request.

| Other arm's result at the same destination | Changed households | Eligible founders |
|---|---:|---:|
| Capacity rejection | 10 | 10 |
| No strict advantage | 2 | 2 |
| Not requested | 0 | 0 |

All 12 households have one eligible founder. Neither arm sent a founder
to a different winning destination. In all ten capacity comparisons,
the losing arm had 32 residents at the gate, the site cap; the winning
arm had 21 to 30 and could accommodate the whole household. The count
includes one two-person household. These counts refer to the prefix
*before* that household applied, not to period-end population.

The two strict-advantage rejections occurred in the same constrained
world (seed 910, site placement hereditary / neomonarchy / resident
vote). At site 1, founder 8's benefit minus moving threshold went from
−101/68 in the baseline as a non-executive to +35/4 in the reversal as an
executive. Founder 21 went the other way: +83/4 as an executive in the
baseline and −151/28 as a non-executive in the reversal. Claimholder
status was unchanged for both. These are comparison margins, not money,
welfare, or votes. The baseline also refused founder 8 at site 2 for
current public liquidity; that is a different destination, not a
contradictory classification. The integrated engine can update
controllers after each committed move: freezing the observation table
does not freeze the selection of its rows.

[Lean](../lean/QueueGateAccounting.lean) proves two count statements:
under an exact balanced prefix ledger, spare physical capacity is
equivalent to the additive ledger inequality; with the same opening
occupancy, incoming household size, and cap, a blocked arm must have
strictly greater prior net inflow than a clearing arm. It does not
verify this Python replay, the executive mechanism, or real behavior.

These are logged synthetic differences at matched destinations. The
audit does not isolate the first transaction responsible for a later
change, disable any gate, or estimate what removing a gate or changing
succession rules would do. It does not validate historical migration
data, estimate a causal regime effect, or settle Yarvin's thesis. No
default engine code or calibration inputs change. A [follow-up assay](REGIME_QUEUE_EXECUTIVE_FREEZE.md) holds only the executive scoring flag fixed to test those two differences.

```sh
python -m validation.regime_queue_gate_audit.assay
python -m unittest discover -s tests -p 'test_regime_queue_gate_audit.py'
```
