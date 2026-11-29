# Why did some screened households not cross?

The [single-queue forecast](REGIME_SINGLE_QUEUE_FORECAST.md) tested a
pre-queue screen for first crossings. Here we replay those same 48
worlds (seeds 908–911, two environments, six placements) without fitting
anything. At queues 2 and 3, connect each living, never-crossed opening
founder to their current household, the two opening margins and admission
quotes, and the ordered request and commit records for that household.
A household may contain multiple eligible founders. Household and founder
counts are reported separately.

The screen requires both destination margins to be observable, at least
one positive margin with an accepted quote, and a unique highest margin
among eligible choices. An opening quote includes the current payment and
destination admission checks, but does not promise that origin exit or
governance checks pass or that the live quote stays the same. In the journal,
a first rejection and a later commitment are not a failure to cross.
An application to the pre-queue preferred site is tracked separately from
the first request and the final committed destination.

The audit rejects an instrumented replay if its trace or final RNG
fingerprint differs from the plain replay, or its trace and current
risk-set counts differ from the pinned forecast archive. The audit compares
the full commit journal to the replay, including households outside the
eligible founder sample. The report preserves ordered requests for every
screened-on noncrossing and screened-off crossing, plus counts for all
households with eligible founders.

## What the recorded requests show

| Queue | Screened on but no crossing | Preferred request: capacity | Preferred request: governance unfunded | Screened off but crossed |
|---|---:|---:|---:|---:|
| 2 | 31 | 21 | 10 | 4 |
| 3 | 16 | 6 | 10 | 3 |

Each discrepancy happened to represent one eligible founder per
household. At queue 3, all ten governance rejections in the screened-on
nonevents came from the same seed and regime placement across two
environments; they are not ten independent outcomes. All screened-on
nonevents at both queues attempted their preferred site and no fallback
crossed. By contrast, at queue 2 six other screened households crossed
by fallback after a first public-liquidity rejection. All six committed
to their screened site.

All four screened-off crossings at queue 2 and two of three at queue 3
had one missing comparison. The engine could still apply to an observable
destination. In one of those queue-3 cases its chosen site's opening
capacity rejection became a live admission. In the remaining screened-off
crossing, the chosen site's opening quote already passed, but its opening
margin was −151/28 and the journaled live margin was +83/4. These are
different paths; the report does not attribute the change in margin
or capacity to a particular earlier transaction.

These are recorded paths and reason codes inside the simulator. They do
not estimate the effect of removing a gate, changing queue order, or
switching regimes. No new seeds, probability fits, or real outcomes were
introduced. Existing Lean timing results establish conditional cohort
arithmetic; they do not prove that this observer captures every engine
event or that the simulator models real migration.

```sh
python -m validation.regime_queue_request_audit.assay
python -m unittest discover -s tests -p 'test_regime_queue_request_audit.py'
```

For a separate intervention holding the queue opening fixed while reversing
the household order, see [REGIME_QUEUE_REVERSAL.md](REGIME_QUEUE_REVERSAL.md).
