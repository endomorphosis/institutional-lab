# Split office and treasury custody: a trace-validation contract

**Software fixture, not simulator output or empirical evidence.** The older
[enforcement trace](ENFORCEMENT_TRACE.md) observes sampled closes in an
integrated control. That reporter sets both actual office and treasury
custody from one controller field. It cannot tell installation without
custody apart from joint transfer. This separate observer accepts the roles
as two different inputs, does not infer one from the other, and leaves the
existing engine, observer and frozen archives unchanged.

## How a close is classified

Supply one nominee, an inclusive range of closes and an `as_of` tick.
The nominee is a caller-supplied target, not an adjudication of legal title.
The cutoff is one global reporting vintage for the retrospective span,
not a claim that participants knew each result at the effective tick.
Each feed has a distinct declared source identifier and zero or one
observation for each effective tick. An observation supplies the effective
tick, the first tick when the record is available, and the holder (an
integer actor ID, or explicit `null` for vacancy).

- **Confirmed:** both observations for that exact close are available by
  `as_of`, and both name the nominee.
- **Disconfirmed:** at least one available observation names a different
  holder or records a vacancy, even if the other feed is missing.
- **Unknown:** no available record disconfirms, but one or both feeds
  cannot confirm. A gap is not filled from an earlier or later close.

The observer rejects duplicate effective ticks within one feed and
availability earlier than the effective tick. It deliberately does not
adjudicate revisions, disagreements within a source or records that
may have been withdrawn. Distinct source identifiers only rule out one
obvious reuse error; they do not authenticate sources, establish genuine
independence or prove control over disbursements.

The requested span is disconfirmed if **any** close is disconfirmed,
confirmed if **all** closes are confirmed, otherwise unknown. The
confirmed prefix ends at the first gap or mismatch; a later confirmed
endpoint cannot join two separated runs. These are only observed closes.
No assertion is made about events between ticks or after the last close.

## A synthetic counterexample to endpoint-only scoring

The [fixture](../validation/enforcement_split_custody/synthetic_trace.json)
supplies office records naming nominee 2 at all four closes. Custody
also names 2 at closes 1 and 4. No custody record is supplied for close 3.
For close 2, the treasury feed names actor 1, but that receipt becomes
available only at tick 5.

| Reporting vintage | Close 1 | Close 2 | Close 3 | Close 4 | Joint continuity | Confirmed prefix |
| --- | --- | --- | --- | --- | --- | ---: |
| As of tick 4 | confirmed | unknown | unknown | confirmed | unknown | 1 |
| As of tick 5 | confirmed | disconfirmed | unknown | confirmed | disconfirmed | 1 |

The late receipt changes what the observer can say about the old close,
without changing the first or last observation or claiming when a real
handoff occurred. At tick 4, “not confirmed” is not a documented failure.
At tick 5 there is an observed counterexample, not evidence of the
duration of split custody.

## Verification and integration boundary

[Lean](../lean/SplitCustodyObservation.lean) proves the three-state
joint rule and that the finite continuity verdict is confirmed exactly
when every supplied close is confirmed and disconfirmed exactly when at
least one is disconfirmed. It does not prove the Python implementation
or identify a real custodian. The tests check all 729 three-close
paired histories with the abstract states, and exercise malformed,
missing, delayed and explicit-vacancy records.

A future integration needs independently observed custody or disbursement
authority, a stated observation window, and one actor-identity mapping
across feeds. An office title, legal nominee or successful transfer order
is not a substitute. No model world was run and no political outcome,
calibration or real-regime ranking follows from the fixture.

```sh
python3 -m validation.enforcement_split_custody.observer validation/enforcement_split_custody/synthetic_trace.json --as-of 5
python3 -m unittest discover -s empirical/tests -p test_enforcement_split_custody.py -v
```

The separate [split-custody payment ledger](SPLIT_CUSTODY_PAYMENTS.md)
takes a complete custody history as a synthetic input and tests what
payment rules imply. It does not impute any missing close in this observer.
