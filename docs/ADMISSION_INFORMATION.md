# When the owner observes admission priority

The previous admission-policy comparison assumed a risk-neutral owner chose
extraction before seeing a random priority order. This addition makes the
information timing explicit, without changing allocation or simulator behavior.
It is a conditional political-economy result, not evidence about human rulers.

## Payoffs and exogeneity

For each finite draw i, let w_i be a nonnegative integer multiplicity and L_i
the signed incremental owner loss from extraction-induced departures relative
to restraint. Let g be the extraction gain. Relative to the restraint baseline,
extraction pays g - L_i and restraint pays zero. Both policies have the same
exogenous draw law. The owner cannot change that law, preferences, eligibility,
loss accounting or subsequent resident behavior by observing the draw.

L_i is a counterfactual policy-relative loss, not a loss incurred just because
the draw was revealed. Observing a realized departure after already extracting
would be a different decision problem. Any draw-dependent common baseline
cancels. Observation is costless and allows commitment to either action before
its consequences. Strategic response and the value or cost of commitment are
not modeled.

Define z_i = w_i (g - L_i), P = sum max(z_i, 0), and
N = sum max(-z_i, 0). With W = sum w_i > 0, the optimal expected incremental
payoffs are:

- choose before the draw: max(P - N, 0) / W;
- choose after observing the draw: P / W;
- value of observation: min(P, N) / W.

The value is nonnegative. It is strictly positive exactly when the support
contains both a strictly profitable extraction draw and a strictly unprofitable
one. Zero weights and exact ties contribute nothing to either side. With a
single supported draw, or one common weakly optimal action across the support,
observation has zero value. This is an owner's payoff result, not social welfare
or a claim that transparency makes institutions better.

## What Lean verifies

`lean/AdmissionInformation.lean` represents draws by natural multiplicities and
integer signed loss units. Theorems establish net = P - N, nonnegative totals,
the exact observation-value identity, nonnegative and strict information value,
and the zero-value/common-weak-action equivalence. `policy_upper` bounds every
Boolean draw-conditioned policy; `policy_attains` constructs an attaining policy,
extracting only on strict positive surplus. Ties favor restraint in this witness;
the optimal value does not require that tie convention.

The formal statements use unnormalized integer totals. Dividing by a positive
W gives the displayed expectation interpretation; division itself is not part
of these Lean statements. Natural multiplicities cover finite rational
probabilities after clearing denominators, and integer payoff units cover
rational payoffs after rescaling. Arbitrary real probabilities, infinite laws,
risk aversion, randomized-policy objects, observation costs and endogenous draw
laws are not formalized. The empty list and all-zero weights are valid algebraic
cases, but not probability distributions. The Python expectation adapter rejects
zero total weight.

A common weak action is an invariance of optimal choice, not of allocations:
P = 0 permits restraint everywhere; N = 0 permits extraction everywhere;
P = N = 0 makes both actions indifferent everywhere on the support. Mixed strict
signs rule out a common weakly optimal action. Draws may share the same loss and
are not required to have distinct identifiers; multiplicities are intentional.

## Executable bridge to the existing lottery

`python3 -m institutional_lab.admission_information` reads the prior constructed
admission examples through their evaluator. It uses each outcome's exact order
count as its multiplicity, preserving the uniform-permutation lottery rather
than imposing a uniform lottery on outcomes. Existing reports remain unchanged.

| Constructed case | Before value | After value | Information value |
|---|---:|---:|---:|
| Signed one-slot losses +5/-10, gain 3 | 5.5 | 6.5 | 1 |
| Rerouting gap losses 4/11, gain 10 | 2.5 | 3 | 0.5 |
| Preferences remove gap, loss 11, gain 10 | 0 | 0 | 0 |
| Losses 2/10, gain 5 | 0 | 1.5 | 1.5 |

Thus the last case's ex-ante restraint conclusion is not an after-observation
restraint guarantee. The owner waits for the favorable order and extracts on
half the draws. This is optimization under the stipulated payoff law, not an
estimate of actual extraction frequency or an equilibrium response.

The Python tests independently enumerate every Boolean contingent policy for
small signed-loss/weight cases, check ties, zero weights, degenerate laws,
weight rescaling, invalid inputs and exact retained-report reproduction.
Lean regressions cover the same numeric examples and signed/empty edge cases;
all named theorems have axiom audits. There is no machine-checked refinement
proof connecting Python allocation code, these payoff totals or the simulator
to Lean. No empirical behavior, causal institutional effect or normative ranking
is claimed.
