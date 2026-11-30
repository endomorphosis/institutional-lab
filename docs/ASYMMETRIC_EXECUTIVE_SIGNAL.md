# Matching average accuracy can reverse the accountability ranking

The [binary capacity signal assay](NOISY_EXECUTIVE_ACCOUNTABILITY.md)
assumes symmetric errors. Relax that assumption while keeping exactly the
same **overall** accuracy for both channels and the same resident response
in each world. The resulting identification question is whether overall
signal accuracy and the executive's payoff determine which institution
protects residents better.

## Setup

The true tight and roomy capacity states each have probability 1/2. In the
original three-jurisdiction configuration, extraction costs the origin
cohort 380 units per adult in the tight state and 320 in the roomy state.
Private consequences are 200 / 800 for residual ownership and aligned
oversight, and 800 / 200 for swapped oversight. Immediate private gain is
500. In every comparison all three arms see the **same** classifier, with
correct tight-label rate `t` in tight worlds and correct roomy-label
rate `r` in roomy worlds. Its average accuracy is `q = (t + r) / 2`.
There is no new calibration or signal data.

For `q > 1/2`, correct mass `t` exceeds false tight-label mass `1 − r`
(and `r > 1 − t` likewise). The unique best response is to extract on the
tight label under ownership or aligned oversight and on the roomy label
under swapped oversight. Executives in all three arms earn the same
optimized expected private surplus, `150(2q − 1)`. The `q = 1/2` tie case
is not assigned a behavior; see the prior assay.

## Sharp bounds

Let `Δ` be expected owner loss minus expected swapped-oversight
loss per origin adult. A positive value favors swapped oversight on
origin harm. Let `ΔE` be the owner-minus-oversight extraction
rate difference. With the optimal policies above:

- `ΔE = t − r`.
- `Δ = 350ΔE + 30(2q − 1)`.
- Holding only `q` fixed leaves
  `760q − 730 ≤ Δ ≤ 670 − 640q`.

The first term is the difference in **how often** executives extract,
weighted by mean loss across true states. The second is the difference
in **where** they extract, at the stipulated state loss contrast.
At fixed `q`, `t` can take any value in `[2q − 1, 1]` with `r = 2q − t`;
each endpoint attains its bound and every interior gap is feasible.
Swapped oversight has strictly lower origin loss for every such
classifier only above `q = 73/76`, about 96.1%. At the threshold the lower
bound is zero; below it (and strictly above chance) either ranking
is feasible. This is not a suggested empirical accuracy target.

| Same 75% mean accuracy | Tight / roomy accuracy | Owner / swapped extraction | Owner / swapped loss | Gap |
|---|---|---|---|---:|
| More missed tight states | 50% / 100% | 25% / 75% | 95 / 255 | −160 |
| Symmetric errors | 75% / 75% | 50% / 50% | 182.5 / 167.5 | +15 |
| More missed roomy states | 100% / 50% | 75% / 25% | 270 / 80 | +190 |

When the two extraction rates **also** match in this shared-classifier
model, the frequency term vanishes and the sign is determined by
placement. The reversal is therefore not a reversal with extraction
rates held fixed. The report tracks moves and oversight resource costs
separately; those costs need not match when signal errors are asymmetric.
Neither is included as a charge in the displayed origin losses.

Lean checks integer-scaled payoff accounting, the two-sided loss bound,
its exact witnesses, and the nonnegative threshold. Python enumerates
all four signal policies for each benchmark arm. These conditional model
results do not identify how actual executives learn or when they act,
destination residents' welfare, real policy rankings, or the validity
of neomonarchy. The design points to a concrete calibration need: measure
errors **by true state**, and compare extraction frequency as well as
which residents are exposed, instead of using average accuracy alone.

```sh
python3 -m validation.asymmetric_executive_signal.assay
```
