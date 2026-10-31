# Exact owner-discipline mechanism: narrow scope

`institutional_lab.owner_incentives` evaluates a stipulated two-action controller comparison using exact rational arithmetic. Honesty is weakly optimal exactly when

    g <= p*C + delta*s*alpha*DeltaV.

It is strictly optimal when the inequality is strict; equality is indifference, not strict deterrence. `DeltaV` excludes independently counted claim-survival probability `s`, and the continuation loss excludes the immediate sanction `p*C`, avoiding double counting. Fraction/int inputs are required; inexact float inputs are rejected. The `discipline` function assumes nonnegative gain, sanction and continuation-value loss and discount strictly below one.

Retained cases in `validation/v13_owner_incentives.json` use p=1/2, C=2, delta=3/4, s=1, alpha=1/2, DeltaV=8: sanction1 plus continuation3. Gain3 is deterred strictly, gain4 weakly, gain5 not deterred. Further tests show no discipline from zero ownership exposure without sanction and insufficient discipline at a short horizon. These examples use synthetic rational numbers, not estimates of actual behavior or cash flows.

The permanent-loss function returns `alpha*eta*ell*delta*s/(1-delta*s)` assuming a constant permanent loss and observation/response probability eta, effective discount below one, independent claim survival and no offsetting rents. The separate exit-feasibility predicate requires destination acceptance/capacity, permitted departure, enough liquid moving funds and strictly higher destination utility net of cost. This explicitly distinguishes a nominal right from a feasible outside option, but it does not solve equilibrium admission or endogenous barrier policy.

No controller in the full integrated stress engine is replaced by this analytical module. The existing owner-franchise nutrition/reserve proxy remains what the full simulation measures. Incentive compatibility for one stipulated deviation is neither an ESS condition nor an empirical validation of a political package. Institutional transmission and the admissible mutant set are separate premises; the finite constant-N revision example is documented separately in `STATIONARY_STRATEGY_LIMITS.md`.
