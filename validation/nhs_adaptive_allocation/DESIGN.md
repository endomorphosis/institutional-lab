# Pre-output design: response feedback vs a fixed allocation

Base 949fe9b63dce31257f936bf6153990361e5aaf1b. Use prior Nottinghamshire
funnel only for disjoint pool sizes 27 and 180 (277 validated requests,
97 capacity identified, 70 accepted); no observed response parameters.
Use two synthetic latent worlds (responders in each pool) (18,30) and
(3,120), with first-world weights 1/4, 1/2, 3/4. Known equal-rate control
(9,60), no uncertainty. Slots in a given pool are uniformly sampled.
Each action serves one slot and reveals its binary response before
the next action; no interference, constant gain per acceptance,
equal action coverage not financial cost. Freeze budgets 1, 2, 4, 8,
always spend all actions. Static comparator commits to an exact split,
maximizing mean expected accepts under the same information.
Adaptive comparator maximizes exact expectation with sequential
feedback. A second, with-replacement IID draw arm holds same initial
probabilities and eliminates depletion; its draws are abstract repeatable
opportunities, not identifiable distinct people or new offers.
Match mode across adaptive and static. Report prior mixtures, controls,
selected first action and after-first branch, and exact differences.
On ties choose pool 0. Do not equate cross-mode differences to a pure
decomposition. Store exact Python results, independent algorithm and
Lean conditional inequalities. No causal, fiscal, policy adoption,
regime, engine, or empirical response inference.
