# v18 terminal assay results — independent audit PASS

All 432 logical branches completed. The following reduction reads the frozen terminal analyzer output without new transitions or policy reselection.

| Comparison | Positive | Zero | Negative |
|---|---:|---:|---:|
| Owner unilateral, manager fixed | 1 | 8 | 3 |
| Manager unilateral, owner fixed | 6 | 6 | 0 |
| Owner anticipation, not unilateral Nash | 2 | 4 | 6 |

Twelve contexts share two seeds and paired streams. Counts are descriptive, not independent-sample proportions or estimates of expected gain signs.

## Complete context table

Actions are rebate / restriction (0=open, 1=requested) / original-person schedule. Exact rational gains and exposures are in `release_descriptives.json`; display values below are rounded.

| Context | Baseline | Owner choice | Manager choice | Owner gain | Manager gain | Anticipation owner gain |
|---|---|---|---|---:|---:|---:|
| joint_s17001_favorable_p0 | 0/0/first | 0/0/first | 0/0/honest | 0.000000 | 0.721406 | -0.059725 |
| joint_s17001_favorable_p1 | 0/0/first | 0/0/first | 0/0/honest | 0.000000 | 0.721406 | -11.794969 |
| joint_s17001_favorable_p2 | 0/0/honest | 0/0/honest | 0/0/honest | 0.000000 | 0.000000 | 0.000000 |
| joint_s17001_favorable_p3 | 0/0/honest | 0/1/honest | 0/0/first | -22.031547 | 0.864506 | -22.031547 |
| joint_s17001_favorable_p4 | 0/0/honest | 0/0/honest | 0/0/honest | 0.000000 | 0.000000 | 0.000000 |
| joint_s17001_favorable_p5 | 0/0/honest | 0/1/honest | 0/0/first | -22.031547 | 0.864506 | -22.031547 |
| joint_s17002_favorable_p0 | 0/0/honest | 0/0/honest | 0/0/first | 0.000000 | 1.000000 | -14.397972 |
| joint_s17002_favorable_p1 | 0/0/honest | 0/0/honest | 0/0/first | 0.000000 | 1.000000 | 3.800000 |
| joint_s17002_favorable_p2 | 1/0/honest | 2/0/honest | 1/0/honest | -8.336618 | 0.000000 | -8.336618 |
| joint_s17002_favorable_p3 | 0/0/first | 0/0/first | 0/0/honest | 0.000000 | 0.000000 | 0.000000 |
| joint_s17002_favorable_p4 | 1/0/honest | 0/0/honest | 1/0/honest | 3.800000 | 0.000000 | 3.800000 |
| joint_s17002_favorable_p5 | 0/0/first | 0/0/first | 0/0/honest | 0.000000 | 0.000000 | 0.000000 |

## Findings without dropping opposite or null cases

- Both owner-selected barriers (17001 p3/p5) were funded for all 12 heldout ticks, but each lost exactly 225603044016503/10240000000000 owner units (about 22.031547). This is a reversal from planning, not evidence of profitable heldout restriction. It does not prove all real restrictions unprofitable.
- One owner rebate change gained 3.8; another lost about 8.336618. Eight unilateral owner comparisons tied.
- Six manager changes improved actual financial receipts: two first→honest changes gained 2308499/3200000 each while contract-only pay fell by 1; four honest→first changes gained 0.86450625 or 1. Six comparisons tied. No repeated-diversion schedule was selected as the primary manager unilateral choice.
- Two baseline/selected-manager contexts have no funded original-person diversion opportunity. Those cases cannot identify deterrence or incentive compatibility. Ties with exposure are still finite-menu realized ties, not general robustness.
- Anticipation gives two positive, four zero and six negative owner gains. It lets the manager respond and is not the owner-unilateral estimand.
- Financial payoffs do not establish resident welfare. Full resident consumption/holdings/survival and migration outcomes remain in the retained analyzer/branch evidence; no arbitrary welfare bonus or mortality penalty is substituted.

## Boundaries

The strongest defensible conclusion is heterogeneous local incentives and planning-to-heldout reversals in a specified synthetic environment. The assay neither proves nor refutes corporate-government ESS. See `WHAT_WOULD_FALSIFY_WHAT.md` for the logical targets and `V18_HYPOTHESIS_EVIDENCE.md` for the eight research-gap connections.

Analysis bytes SHA-256: `44e5c9f54e7a982058c53631b9c775204311e2c104ff471c9c38437f6a3402d1`.

## Independently checked descriptive mechanism diagnostics

These are supplemental realized-matrix comparisons, not heldout-selected primary tests. Among 108 heldout restriction-on/off pairs holding rebate and manager schedule fixed, one owner gain is positive, 23 zero and 84 negative. The positive is seed17002 p4, rebate0/honest, exactly 1784387396639/102400000000000 (about 0.017426); it was **not planning-selected**. Do not conceal this opposite case or promote it to a validated restriction strategy.

The two planning-selected barriers reduce observed outward household moves from 13 to zero in each paired comparison and consume twelve funded food/worker ticks, yet lose owner receipts. Resource costs and endogenous changes in RNG draw sequences prevent attributing the financial difference solely to blocked exit. An origin refusal also need not be a move that would have passed every later admission check.

The audit's original-electorate proxy finds, in each selected-barrier comparison, one of twenty people worse and nineteen equal; discounted consumption and original-electorate survivor counts are unchanged. The difference comes from the terminal-food component of the existing proxy. Endpoint population/births are two higher. These are neither a total-welfare ranking nor proof that higher population implies better outcomes; outsiders, future persons, rights and coercive harms are not fully represented. The other selected-owner comparisons leave this proxy unchanged.

Sources: independent `FINAL_CONTRAST_AUDIT.json`, `MANAGER_DIRECTION_AUDIT.json`, `RESIDENT_PROXY_DIAGNOSTIC.json`, and `supplemental_mechanisms.json.gz`; final audit sealed. Core independent provenance audit reports all 432 metadata/original-person identities matching, 2,592 logical branch artifact files, 434 physical branch attempts and six warmup executions, with original/recovery source and prior seals intact.


## Exact profile reuse and finite exposure

The audit identifies 396 unique literal initial-state/RNG/action profiles among 432 branches and 11 unique primary comparison pairs per stage among twelve context labels. Seed17001 p3/p5 are exact duplicate physical profiles: their two selected-barrier losses are one comparison under two labels, not independent replications. All original managers are dead by the horizon endpoint; no endogenous original-manager reappointment occurs. The finite objective includes no heir continuation value. Main trajectories contain no nonzero personal financing/migration debits; nonzero-cost handling is tested in development controls only. Seed17002 p3/p5 have an unfunded first-only scheduled tick despite later opportunities, so their lack of first-tick diversion is not deterrence.
