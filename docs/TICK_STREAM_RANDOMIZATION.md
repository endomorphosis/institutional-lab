# Opt-in tick/stream randomization for integrated experiments

## Core protocol

The integrated model has ten named `random.Random` streams. In ordinary runs
they continue across ticks. Once an intervention changes draw counts, future
random inputs can remain out of alignment even in unrelated later events.

`institutional_lab.tick_randomization.prepare_tick` provides an **explicitly
opt-in experimental protocol**. Immediately before each step it resets each
stream using a deterministic SHA-256 seed derived from:

`["institutional-lab/tick-stream/v1", namespace, run_seed, next_tick, stream_name]`

The preimage is UTF-8 JSON with `separators=(',', ':')` and `ensure_ascii=True`.
The full hexadecimal digest is converted to an integer for `Random.seed`. This
avoids salted Python `hash()` and ambiguous string concatenation. Initialization
draws remain untouched. Names are sorted, independent of attribute iteration
order; adding a stream does not change the mathematical seeds of existing names.
Changing the stream inventory during a prepared run is rejected, however, so a
reproduction cannot silently introduce a new stochastic channel.

The call requires a successfully completed tick boundary and permits each next
tick to be prepared only once. Invalid inputs, aliased streams, changed inventory,
in-progress steps and failed-step state are rejected before RNG mutation. All
Random-valued world attributes are included; no main-stream-only shortcut is used.
The protocol does not add draws to any stream or change people/resources itself.

`run_pair(..., randomization='tick_stream_keyed')` opts in with namespace
`paired-exit/v1`. It verifies identical opening RNG states in both arms every
tick and retains the complete per-tick/stream seed schedule. The default
`randomization='continuous'` is unchanged, including all old retained outputs.
No engine default, behavioral parameter or historical report is rewritten.

## What coupling this does and does not provide

Both arms start each tick with matching named streams, eliminating carryover of
previous ticks' draw-count offsets. **Draw alignment can still diverge inside the
tick.** The same draw index need not represent the same person, household,
conflict or event after roster/control paths differ. This is not an event-keyed
or person-keyed shock model, and it does not isolate a direct effect of migration.

The new schedule also changes the realized random inputs relative to a continuous
run. It is not a replay of that run and is not presumed to be more correct. SHA-256
domain separation supplies a deterministic reproducibility rule, not a proof of
statistical independence or exact equivalence of all stochastic process laws.
Results assume the repository's Python `Random` implementation; the retained
outcomes and tests, not cross-runtime universality, anchor reproduction.

## Fixed exit-policy comparison

`exit_randomization_assay.evaluate()` runs the same eight initial scenarios as the
paired-cohort study (seeds 0–3; abundant/constrained; 30 initial people; 12 ticks),
under both protocols and with exit disabled/enabled. That is 16 pairs and 32
worlds. Each scenario's initialization hashes match between protocols. The same
namespace is deliberately reused across environments, so environment cases are
not asserted to be independent. The previous continuous results reproduce exactly.

Every entry below is enabled minus disabled. Meals refer to the fixed initial
cohort, including death-tick meals, not a survivor-only or current-resident mean.

| Environment | Seed | Survivors: continuous → keyed | Meals: continuous → keyed |
|---|---:|---:|---:|
| Abundant | 0 | +3 → +1 | +37 → +49 |
| Abundant | 1 | 0 → −5 | +18 → −33 |
| Abundant | 2 | −5 → +2 | −92 → −36 |
| Abundant | 3 | +4 → +1 | +120 → +16 |
| Constrained | 0 | +2 → −2 | −25 → −32 |
| Constrained | 1 | +1 → +2 | −12 → −8 |
| Constrained | 2 | +5 → +4 | +11 → +24 |
| Constrained | 3 | −3 → −1 | −66 → −37 |

Strict survivor-effect sign reversals occur for abundant seed 2 and constrained
seed 0. Abundant seed 1 changes from a survival tie to a negative effect and its
meal difference changes sign. Other paths retain their signs but change magnitude.
These are sensitivity observations, **not evidence that continuous coupling is
biased or that keyed coupling recovers a true effect**. The schedules differ and
the grid is small. No confidence interval, p-value or empirical causal claim is
made. Survival and nutrition are distinct outcomes, not a combined welfare score.

## Verification

Run `python3 -m institutional_lab.exit_randomization_assay`. The retained result is
`validation/exit_randomization/report.json`. Tests independently check the exact
seed preimage, domain separation examples, all-stream rejoining after deliberate
draw perturbations, independent mutable RNGs, invalid-call nonmutation, duplicate
preparation and inventory guards, identical-arm identity, default preservation,
full retained reproduction and differences between protocol-specific exit effects.
The paired-cohort and placement tests remain part of the aggregate gate.

This is a modeling/experimental-control capability, not empirical calibration,
a machine-checked proof of the simulator, an institutional ranking, or validation
of a high-fidelity model of human societies.
