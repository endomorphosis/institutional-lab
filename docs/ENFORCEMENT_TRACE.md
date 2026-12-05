# Enforcement trace: from a due signal to sustained joint control

This read-only audit takes the saved [six v0.25 integrated controls](../validation/v25_enforcement/integrated_trajectories.json) as input. It does not generate a new trajectory, fit preferences, or change the simulator or its defaults. The question is whether a removal order that initially works still leaves the named successor holding both the office and treasury custody at later observed closes.

## Model evidence: reconstruct the exposure before counting success

The observer follows jurisdiction 0. The unit is a distinct audit episode within a trajectory, keyed by target and effective tick. The row's pending-audit table is an **end-of-tick** state. An effective claim in that table at tick 2 is available to the observer of tick 3, not automatically to the decision at tick 2. The initialized audit is the opening stock at tick 1. Continued exposure to the same unresolved audit is not a new episode.

A linked installation requires a due signal for the outgoing target, a successful `execute_order` event, and joint office and custody in the hands of the distinct named successor at close. A successful `capture_office` is not a legal installation. Follow-up is measured in contiguous recorded closes after installation, stopping at the first mismatch in either role. The table below excludes the installation close; the report’s contiguous-close count includes it. Right censoring at tick 4 does not imply that transfer was permanent, and there is no evidence here about changes between the recorded closes.

The v0.25 reporter projects both closing fields from the same society controller. Their equality is **not independent corroboration of treasury access**, and this source cannot test split custody. The audit names both fields to make the dependency visible. A future bridge would need an independent custody feed and an observation contract that permits split custody.

| Frozen control | Due-signal rows | Linked installation | Subsequent joint retention observed |
|---|---:|---|---|
| No executor | 4 | None | Not applicable |
| No accessible budget | 4 | None | Not applicable |
| Funded refusal | 4 | None | Not applicable |
| Lawful transfer | 1 | Tick 1, actor 2 | 3 closes, right-censored at tick 4 |
| Successor capture | 1 | Tick 1, actor 2 | 0 closes; actor 1 holds both roles from tick 2 |
| Actual diversion | 1 | Tick 3, actor 2 | 1 close, right-censored at tick 4 |

Fifteen due-signal observations represent six synthetic episodes, not fifteen independent opportunities. Three of the six have a linked installation; two of those retain both roles through their different observable horizons. The other is captured at the very next close **without** a due signal against the legal successor, after a declared preference intervention at tick 2. Five opening audits are injected controls, not evidence that the engine would detect a real violation at that rate.

The actual-diversion control has a one-unit diversion (bank 0 to actor 0) at tick 2; the row closes with a pending tick-3 audit. All three installations reconcile to a one-unit operation debit from actor 1's custody account. The later capture has its own one-unit operation debit. These debits are costs, not restitution: recorded seizure/collection is zero in these controls. Unavailable enforcement, a chosen stand-down, and an executed operation answer different questions.

## Formal result and empirical limit

[Lean](../lean/EnforcementTrace.lean) proves that a mismatch in either role at any observed follow-up row defeats joint retention. Two equally long histories can agree on the recorded installation and closing roles while disagreeing on continuous observed retention: an intervening custody lapse can be reversed before the endpoint. This is a finite-list result about actor identities, not a proof that the Python observer refines the simulator, that continuous real-time control was uninterrupted, or that any regime is stable.

There is no new empirical evidence here. An observational bridge would need identity-resolved incidents, effective dates, who actually took office, who controlled disbursement or treasury access, dated reversals, and observation/coverage windows. A lack of reported capture is not proof of retention; a lack of orders is not proof of either deterrence or impunity. Corporate disclosures or regime tenure summaries do not measure all these variables. Keep the lawful-transfer case as a favorable mechanism control and the failed or reversed transfers as adverse controls. Do not use the scenario fractions as calibrated transition probabilities or a comparison between political regimes.

## Reproduce from the retained artifact

```sh
python -m institutional_lab.enforcement_trace \
  validation/v25_enforcement/integrated_trajectories.json --output /tmp/enforcement-trace.json
cmp /tmp/enforcement-trace.json validation/enforcement_trace/report.json
python -m unittest tests.test_enforcement_trace -v
```

Source SHA-256: `1ae6177ef57703521190e7fe72f96b16c4d6e19f86cd3b4709a71dff42443909`.

For an opt-in checker with distinct office and custody feeds, see the
[split custody observation contract](SPLIT_CUSTODY_OBSERVATION.md). It
uses synthetic data and does not retrofit independent custody into this archive.
