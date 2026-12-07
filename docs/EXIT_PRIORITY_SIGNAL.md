# The same signal accuracy can leave exit discipline intact or break it

The [admission-rule benchmark](JOINT_ADMISSION_POLICIES.md) has a
one-slot example where a ruler restrains before a priority lottery
but would extract if told that the low-loss resident would move.
Here the ruler gets an imperfect warning *before* choosing. Which
mistake the warning makes matters, even when its overall accuracy
is held fixed.

**Matched setup.** Replay the exact `expected_not_every_draw`
fixture: two equally likely priorities, one move triggered by
extraction, and source receipt loss 2 or 10 depending on priority.
Extraction gains 5 up front. Restraint is the zero reference and
triggers no move in this static model. There is no ability to
change admissions after seeing the signal. Write `p` for the
probability of a “low loss” signal in the low-loss draw and `q`
for a “high loss” signal in the high-loss draw. Restrict to
`p+q >= 1`, including uninformative and deterministic reports.
These are specified classifiers, not estimated signals.

The unconditional contribution to expected gain from extracting
only on the low signal is `(3p - 5(1-q))/2`; extracting only
on the high signal contributes `(3(1-p) - 5q)/2`. The latter
is never strictly positive on the specified domain. Extracting
without conditioning loses 1 on average whatever the signal.
With a symmetric warning, extraction on low is strictly profitable
only when accuracy exceeds 5/8. On a payoff tie the canonical
policy restrains; the report preserves the other optimal maps.

| p, q | Overall accuracy | Best expected gain | Exit rate for optimal maps | Mean loss among exits |
|---|---:|---:|---:|---:|
| 1/2, 1/2 | 1/2 | 0 | 0 | Undefined |
| 1, 1/4 | 5/8 | 0 | 0 | Undefined |
| 1/4, 1 | 5/8 | 3/8 | 1/8 | 2 |
| 5/8, 5/8 | 5/8 | 0 | 0 or 1/2 | Undefined or 5 |
| 1, 1 | 1 | 3/2 | 1/2 | 2 |

At `p=1/4, q=1`, the warning rarely says low, but every such
warning is right. Extraction then gains 3 and triggers one exit;
multiplying by the signal probability 1/8 gives expected gain
3/8. At `p=1, q=1/4`, the low warning is common but often wrong
in the costly direction. The same 5/8 overall accuracy gives
strict restraint. Both cases retain the exact same latent mean
departure loss of 6 *if extraction were forced on every draw*.
A mean calculated only from observed extraction-triggered exits
need not recover that counterfactual mean. In the first case it
is 2; in the second there are no such observations.

Across the 45 fixed grid cells, the canonical policy extracts in
25. Three cells tie between action maps, but two ties are only
on a zero-probability signal. Only the symmetric 5/8 fixture has
different exit rates across its pure optimal maps on this grid.
A mixture can interpolate between its two rates, but the model
does not say which rate occurs. Grid counts are not frequencies
of real institutions.

**Verification and limits.** [Lean](../lean/ExitPrioritySignal.lean)
proves scaled gain, threshold and selection identities. Python
replays the archived fixture and enumerates exact payoffs across
all 180 maps; a separate checker enumerates priority and signal
cells without importing the new scorer. This is a static model
extension, not a simulator parameter, new worlds or evidence
that rulers see such signals. For empirical calibration, record
pre-decision signals and verified priority even in restraint
windows, policy and actual completed moves in extraction windows,
and relevant eligibility and receipt exposure. Completed exits
alone cannot reveal which warning mistakes drove the decision
or what would have happened under the other action.

```sh
python3 -m validation.exit_priority_signal.report | diff -u validation/exit_priority_signal/report.json -
python3 validation/exit_priority_signal/independent.py | diff -u validation/exit_priority_signal/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_exit_priority_signal.py -v
bash lean/check.sh
```
