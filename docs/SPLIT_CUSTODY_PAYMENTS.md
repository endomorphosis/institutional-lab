# Treasury payments during split custody

An office transfer does not by itself determine what the successor can
spend. Requiring the same actor to hold both office and treasury custody
could block discretionary spending while also interrupting standing
obligations. This small matched ledger separates those two effects. It
extends the question asked by the [prior observer](SPLIT_CUSTODY_OBSERVATION.md),
but does not use missing observations as known vacancies or infer fiscal
authority from that observer.

## Synthetic policies

Every arm sees the same exogenous office holder, treasury custodian,
requester, standing amount and discretionary amount at each close.
A vacancy is known in this model, not a missing record. There is no
separate validation of how custody is acquired or maintained.

- **Custodian only:** the requester needs to be the custodian for either payment.
- **Joint for both:** the requester must be both office holder and custodian.
- **Standing channel plus joint discretion:** discretionary spending still
  requires both roles. Standing payments have a fallback if a preauthorized
  automatic channel is live. Its schedule is an exogenous input. A requester
  cannot put an optional payment on it or increase its amount.

Payments use the same stock. Each close first attempts the entire
standing payment, then attempts the entire discretionary request
from what remains. An unaffordable payment is skipped, not partly paid,
and does not reserve balance, accrue arrears, or move to the next close.
There is no replenishment, interest, credit, or price change.

## Model results

The three-close handoff starts with actor 1 in both roles. Actor 2 takes
office at close 2 and custody at close 3. The requests come from actors
1, 1, and 2; all three closes have a standing obligation of 2 and a
discretionary request of 3. The policies see exactly this same schedule.

| Opening balance | Rule | Standing paid | Discretionary paid | Closing balance |
|---:|---|---:|---:|---:|
| 15 | Custodian only | 6 | 9 | 0 |
| 15 | Joint for both | 4 | 6 | 5 |
| 15 | Standing channel plus joint discretion | 6 | 6 | 3 |
| 10 | Custodian only | 4 | 6 | 0 |
| 10 | Joint for both | 4 | 6 | 0 |
| 10 | Standing channel plus joint discretion | 6 | 3 | 1 |

At 15, separating the payment types pays the standing obligation at the
split close without paying the outgoing custodian's discretionary request.
At 10, it still pays that obligation, but the later authorized discretionary
request cannot be funded. That later shortfall occurs **after** joint control
returns; it is not another authorization failure. In the outage control
the automatic channel is unavailable at the split close and the separated
rule matches the joint-for-both ledger. Where authority and custody move
together and the requester is their holder at every close, all three
policies agree in the supplied control.

## Formal and empirical boundaries

[Lean 4](../lean/SplitCustodyPayments.lean) proves one-close balance
conservation, the joint-identity requirement, no joint-policy discretionary
payment when the roles differ, and standing-channel and same-opening
outage properties. Separate finite examples verify the split and later
liquidity shortfall. Python independently checks the one-close rule
against all feasible whole-payment choices over a finite integer grid;
the Lean proofs are not a refinement proof of Python.

The split and the standing channel are assumptions, not enforcement
achievements. This does not simulate a ruler's response, model the
credibility or maintenance of the payment channel, value either payment,
or estimate the probability or duration of split custody. It changes no
society engine or frozen panel and adds no empirical evidence about any
regime. A calibration would require linked, dated authority and custody
records, evidence of the operation and funding of standing channels,
and counts of paid versus scheduled obligations on both sides of handoffs.

```sh
python3 -m validation.split_custody_payments.replay
python3 -m unittest discover -s empirical/tests -p test_split_custody_payments.py -v
```

For a separate administrative timing benchmark, see the
[Georgia split benefit calendar](GEORGIA_SNAP_SPLIT_CALENDAR.md).
It distinguishes first from full scheduled availability, not control
of an office or treasury.

The [Detroit contract docket](DETROIT_FRC_APPROVAL_DOCKET.md) supplies
a separate administrative example of a recorded deferral. It does
not measure treasury custody or when any disbursement took place.
