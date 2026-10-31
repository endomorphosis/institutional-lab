# Real CPU learning baseline (v0.2)

This is **centralized joint-action tabular Q-learning through the native
PufferLib environment callbacks**. It is not PufferLib's PPO/PuffeRL training
algorithm, not decentralized multi-agent learning, and not a learned government.
`train_bridge.c` allocates the actual pinned `Env`, connects its two agent buffers,
and calls its unchanged `puf_init`, `puf_reset`, `puf_step` and `puf_close`.
The learner has no direct replacement implementation of native transitions.

## Run and test

From the project root (Linux, C compiler, Python 3; no Python dependencies):

```sh
python native/train_tabular.py --episodes 30000 --seed 42 --eval-seed 1000 --eval-episodes 100
python -m unittest discover -s native -p test_training.py -v
```

A shared library is rebuilt locally in `native/build/`. The provided source
uses the already vendored and pinned headers, with no dependency download.
Outputs are `examples/native_training/policy.json` and `metrics.json`. The metrics
include an SHA-256 of the exact policy JSON and every evaluation episode, including
truncations and rejected proposals. `native/training-verification.txt` records the
executed reference run. Five bridge/training/evaluation tests passed.

## Model and learning method

A single learner chooses a pair `(mine_A, mine_B)` from 169 joint actions.
It maximizes the sum of the two native material-production rewards, not any
political-system score. This explicit aggregate objective is an engineering
baseline, not a normative assertion that aggregate output is resident welfare.
There is no genetic or institutional selection in this learner.

The state key is `(successful_physical_ticks, remaining_decision_budget)`.
Although native ore inventory is observed by the bridge, it cannot bind an action
in this fixed eight-tick episode: each site starts with 100 ore and mines at most
12 per successful tick, so at most 96 units are mined. Thus this state reduction
is valid for this fixed submodel, **not** for changed initial resources, longer
physical horizons, different mining bounds, or the full Python simulator.

Learning uses gamma 1, learning rate 0.15, and epsilon declining from 1 to 0.1
across the first 80% of training. Unvisited Q entries start at zero. Training
selects among greedy ties randomly using the training seed; exported greedy
policies use the smallest action index for ties. This fixed-rate Q-learning run
is not a convergence proof. Missing evaluation policy states default to no mining.

The environment's original episode ends after eight successful ticks. A separate
16-decision budget truncates pathological repeated infeasible proposals, without
altering native transition code. Terminal/truncated updates do not bootstrap.
The two agents' rewards are summed directly; no extra rejection penalty is added.
Consequently, with gamma 1 an avoidable rejection can be equally valuable if it
still leaves enough decisions to finish the production episode. The measured
learned policy demonstrates that inefficiency, rather than hiding it.

## Executed results

Run: 2026-10-28, training seed 42, 30,000 episodes, 264,121 native decisions,
zero training truncations. Evaluation used seeds 1000–1099 and did not update
Q-values or use learned-policy exploration.

| Controller | Mean native return | Mean decisions | Mean rejected proposals | Truncations / 100 |
|---|---:|---:|---:|---:|
| Learned greedy | 14.0000 | 9.00 | 1.00 | 0 |
| Uniform joint random | 7.5333 | 8.87 | 0.87 | 0 |
| Uniform feasible random | 7.5825 | 8.00 | 0.00 | 0 |
| Fixed feasible `(9,12)` control | 14.0000 | 8.00 | 0.00 | 0 |

The learned policy matches the feasible control's output return but spends one
extra decision on a rejected proposal. The control demonstrates that this toy
production task has a simple analytic solution; learning is not needed to find
it. The learner's result is evidence of functioning code, not novel institutional
performance. Random-controller standard deviations and all episodes are in JSON.

All evaluation worlds are identical. Seeds change baseline random actions, not
world parameters; these are **not held-out worlds, generalization evidence,
independent historical samples, or uncertainty intervals for political claims**.
The learned greedy evaluations are deterministic repeats. No GPU, PPO training,
full native governance/demography, or political conclusion is claimed.
