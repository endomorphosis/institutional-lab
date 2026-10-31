# Exact institutional revision limits (not the full ABM)

## Interpretation and frozen experiment

This deliberately small, constant-population owner-return game isolates one proposed
incentive mechanism. It is **not** a demographic simulation, a calibrated human model,
a monarchy-versus-democracy comparison, or a verdict on Yarvin's complete theory.
Strategies are H (honor service) and D (extract/defect). Institutional copying is
stipulated to favor positive affine owner return; it is not biological reproduction.
Residents, coercive enforcement, endogenous exit barriers, markets, coalitions,
and alternative constitutional packages are not modeled. Constant N removes the
closed ABM's extinction mechanism by assumption, not by repairing that ABM.

The matrix (row player return, columns H,D) is

```
       H                 D
H      L                 L+B
D      L+g-S-E           L+g-S
E = delta * survival * residual_stake * lost_value
```

S is an expected separately counted sanction (pC); g is immediate extraction gain.
E is the stipulated private loss from extraction when encountering H, not an
endogenously priced asset value. `lost_value` excludes the separately represented
claim-survival discount. B is a stipulated entrant/opportunity benefit to H against D.
None is empirically estimated. Owner return is not resident welfare. Adding a common
fitness offset preserves payoff ESS comparisons but **changes finite-population
selection strength**, so the chosen offset is part of the model, not innocuous
normalization.

Frozen before exact results: N=20, L=10, g=2, fitness=1+payoff, delta=3/4,
survival=1, stake=1. E=3 uses lost_value=4; E=0 uses lost_value=0.
Positive mutation rates are exactly 1/100 and 1/1000. Four cases were retained,
without outcome-based selection:

| Case | S | E | B | Matrix rows H; D |
|---|---:|---:|---:|---|
| favorable_exit | 0 | 3 | 3 | (10,13); (9,12) |
| blocked_exit | 0 | 0 | 1 | (10,11); (12,12) |
| bistability | 0 | 3 | 1 | (10,11); (9,12) |
| ties | 2 | 0 | 0 | (10,10); (10,10) |

The case names describe parameter stipulations. In particular `blocked_exit` is
represented by zero capital loss, not a simulated endogenous barrier decision.
The favorable and blocked cases also differ in B; they are illustrations of
parameter regions, **not a controlled causal estimate of changing exit alone**.

## Exact chain

State i in {0,...,N} counts H. No self-interaction is allowed. For 0<i<N,

```
f_H(i) = 1 + ((i-1)*a + (N-i)*b)/(N-1)
f_D(i) = 1 + (i*c + (N-i-1)*d)/(N-1)
r_i = i*f_H(i) / (i*f_H(i)+(N-i)*f_D(i))
q_i = mu + (1-2*mu)*r_i
T_i+ = q_i*(N-i)/N
T_i- = (1-q_i)*i/N
T_i0 = 1-T_i+-T_i-
```

At endpoints r_0=0 and r_N=1. An offspring flips strategy with probability mu;
a uniformly chosen incumbent is replaced, possibly the selected parent. All matrix
fitness entries must be strictly positive. The implementation accepts 2≤N≤30
and 0≤mu<1; it deliberately excludes mu=1 rather than claiming that boundary has
been analyzed. All algebra uses Python `Fraction`; floats are only used below to
print readable approximations, not to solve the chain.

For 0<mu<1, adjacent transition probabilities are positive, so the chain is
irreducible. Every state has a positive self-loop, so it is aperiodic. Its unique
stationary law has strictly positive mass everywhere, and from every initial state
the time-t distribution converges to it. A trajectory does **not** settle forever
on a strategy: all states recur. The time average converges to stationary frequency.
Detailed balance yields weights w_0=1 and w_(i+1)=w_i*T_i+/T_(i+1)-,
then pi_i=w_i/sum(w). Positive mutation is not an ESS definition.

At mu=0 the endpoints absorb; transient interiors have positive transitions in
both directions. Absorption occurs almost surely. Let R_0=1,
R_k=product_(j=1..k)(T_j-/T_j+). Then

```
h_i = sum_(k=0..i-1) R_k / sum_(k=0..N-1) R_k
rho_H = h_1
rho_D = 1-h_(N-1)
```

Here h_i is fixation at all-H from i, with h_0=0 and h_N=1. A zero-mutation
stationary law is any endpoint mixture; the limiting mixture from a specified
initial i has all-H weight h_i. There is no unique zero-mutation stationary law.

For symmetric mutation, after first taking stationary time and then mu→0+ at
fixed N, interior mass tends to zero. Each endpoint emits a single opposite
mutant at rate mu per update; subsequent fixation probabilities give effective
rates mu*rho_H and mu*rho_D. Therefore all-H weight is
rho_H/(rho_H+rho_D), and all-D gets the complement. Since every positive-fitness
finite-N interior permits fixation in both directions, both endpoint weights are
positive. Under the usual positive-limiting-mass definition, **both endpoints are
stochastically stable in this fixed-N perturbation**, even if one is the only
infinite-population deterministic ESS. This is not a claim about an N→∞ limit.

## Deterministic infinite-population comparison

For the stated pairwise game and zero mutation, with H fraction x,

`dx/dt = x(1-x) * [x(a-c)+(1-x)(b-d)]`.

H is ESS iff a>c or (a=c and b>d). D is ESS iff d>b or (d=b and c>a).
Equalities in both directions are neutral, not strict ESS. A stable interior
mixed ESS may occur when a<c and b>d; the implementation reports its equilibrium
and stability. These are ESS claims only within the declared two-strategy game,
not immunity against every institutional alternative. No population-limit
convergence theorem from the finite Moran chain is claimed here.

## Results

Exact rational results, including all 21 stationary masses per positive-mutation
scenario, are in `validation/strategy_limits/exact_stationarity.json`.

| Case | Pure deterministic ESS | rare-limit all-H mass | mean H, mu=.01 | mean H, mu=.001 |
|---|---|---:|---:|---:|
| favorable_exit | H only | .8634700443 | .7814718295 | .8534962803 |
| blocked_exit | D only | .0917909234 | .1835330039 | .1030793361 |
| bistability | H and D | .5555500269 | .5407986806 | .5537079903 |
| ties | neither | .5000000000 | .5000000000 | .5000000000 |

The bistable deterministic basin boundary is x=1/2 (unstable interior). Neutral
single-mutant fixation is exactly 1/N. Finite-N no-self interaction and the
chosen payoff-to-fitness map matter; neither deterministic basin size nor one
pure ESS dictates a unique endpoint probability.

**What is established:** this toy's infinite-time laws are solved exactly under
its explicit assumptions. Favorable stipulated incentives can make H an ESS;
other stipulated incentives reverse or destroy that result. Fixed finite N
retains drift, and positive mutation prevents permanent fixation. These results
cannot determine whether a complete real-world political theory is stable.

## Reproduction and checks

From `institutional_lab_v13`:

```
python -m institutional_lab.institutional_stationarity > validation/strategy_limits/exact_stationarity.json
python -m unittest discover -s tests -p test_institutional_stationarity.py -v
```

Six test methods check row stochasticity, positive adjacent transitions/self-loops,
endpoint absorption, exact stationarity and detailed balance, fixation harmonicity,
neutral fixation, deterministic boundary ESS cases, mixed equilibrium stability,
invalid inputs, and convergence toward rare-mutation endpoint weights. Tests
include N=2,10,20,30 and mu above 1/2 as well as the frozen reported rates.
The small-mutation convergence check is numerical evidence using exact rational
arithmetic, not a substitute for the analytical rare-mutation argument above.

### Scope and provenance qualification

`blocked_exit` removes an express premise of the credible-exit mechanism; its
failure is **not a counterexample to a conditional claim that requires credible,
cheap exit**. B and the restriction of E to D-against-H are imposed opportunity
and discipline assumptions: the game supposes an H counterpart/environment
supplies the reputational exit exposure while a D counterpart does not. No
resident-response or accounting model derives these entries. The API allows
signed B and arbitrary L if all fitness entries remain positive; the four
reported cases use nonnegative values. It solves no physical resource ledger.

Scenario values were communicated to the run coordinator before implementation
and evaluation at approximately 2026-10-30 05:51:33 UTC. The first recorded focused
test run completed at approximately 05:52:38 UTC; the report was then generated.
This is a contemporaneous illustrative-case freeze, **not an external empirical
preregistration**. No pre-evaluation source hash was captured; claiming one would
be inaccurate. Post-evaluation source/output hashes recorded 05:54:20 UTC:

```
1411e7baa2a1fa613e650a1b0e484247cfbff631ad4347d85118d38592d94cca  institutional_lab/institutional_stationarity.py
6979e54d769e06e4e35fdadf6aa35eb9e712485da285c3564871817bdfa20362  tests/test_institutional_stationarity.py
0eca2713bfd38e635f5d24fa59235a78fe15f66731f83da0c78204860794885d  validation/strategy_limits/exact_stationarity.json
```
