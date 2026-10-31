# v0.9: conditional inherited-social-trait bounds

## What is—and is not—formalized

`lean/SocialGenetics.lean` adds **33 named, audited theorems** and
`SocialGeneticsRegression.lean` adds **20 exact regression examples**. The full
Lean 4.19.0 build, all audits, all regressions, and the theorem/audit coverage
check pass: **233 named theorems across the project**. Proof dependencies are
restricted to the existing standard set (`propext`, `Classical.choice`,
`Quot.sound`). No additional trusted declarations or compiler-evaluated proof
shortcuts are introduced.

These results concern an explicitly hypothetical model of inherited binary
states and expressed dispositions. They do not identify human genes, ethnic
characteristics, clinical traits, or a biological genome for an institution.
The terms *helper* and *falsebeard* describe strategies in a limited marker game,
not human types. Evolutionary success is not moral worth, and an inherited
strategy can be behaviorally helpful while increasing its own expected
representation. No theorem establishes inevitable conflict, fixation,
long-run dominance, or an unrestricted evolutionarily stable strategy.

There are two different bridges:

1. **Mechanism-aligned algebra:** the help gate, cue-based recognition,
   exploitation score, resistance-benefit increment, paid defense, and strict
   weighted-majority authorization below follow the stated v0.9 equations.
   Lean does not execute Python or prove implementation refinement, stochastic
   sampling correctness, accounting correctness, or full trajectory equality.
2. **A separate conditional marker-payoff game:** a deliberately explicit
   association-dependent benefit and recognition-maintenance cost produce a
   testable mathematical threshold. This is not the simulator's fitness
   function, nor a claim that its measured outcomes satisfy that threshold.

## 1. Signal, recognition, and conditional help

For baseline helping probability `p`, expression weight `w`, inherited helping
state `h`, inherited recognition state `r`, configured strength `s`, and
recognized cue match `m`, the stipulated equation is

\[
p' = p + (1-p) w h r s m.
\]

The five gate inputs and `p` must each be in `[0,1]`. Lean represents each by an
integer numerator over a positive common scale `D`. Its help numerator is

\[
p_D D^5 + (D-p_D)w_Dh_Dr_Ds_Dm_D,
\]

over denominator `D^6`; no integer division or rounding occurs.

The proved bounds establish that the five-factor product and `p'` remain valid
probabilities, that the boost is nonnegative, and that a larger valid gate cannot
lower helping. Zero expression, absent help, or absent recognition removes only
the inherited increment: it does **not** remove culturally or otherwise
specified baseline help. A saturated baseline remains saturated.

### Recognition error and falsebeard access

With symmetric error probability `epsilon`, a genuinely matching cue is
recognized with probability `1-epsilon`; a nonmatching cue is mistaken for a
match with probability `epsilon`. Holding the actor and baseline fixed,

\[
E[p'\mid\text{same cue}]-E[p'\mid\text{different cue}]
 = (1-p)whrs(1-2\epsilon).
\]

When `p < 1` and all four gate factors are positive, matching cues receive more
expected help **if and only if** `epsilon < 1/2`. At chance the discrimination
vanishes; above chance it reverses. These are expectations for an affine
single-decision gate, not assumptions of independent cached draws over time.

`equalCuesMakeFalsebeardIndistinguishable` proves that two recipients with the
same visible cue have the same expected cue-based help, even if their helping
alleles or ancestry labels differ. The target's hidden helping allele is not
read. Different recipients may receive different realized cached recognition
draws; the theorem does not assert pathwise equal help. Thus signal-recognition
matching alone cannot establish that the target is actually a helper.

## 2. A conditional marker-payoff threshold, not a fitted fitness claim

The auxiliary game assumes a helper-minus-falsebeard expected payoff difference

\[
\Delta = w\,[B A(1-2\epsilon)-C_H-C_R],
\]

where `A` is an explicitly supplied signed association/return coefficient,
`B` is the benefit of the correlated helping channel, `C_H` is the helping cost,
and `C_R` is a recognition-maintenance cost. Common baseline and marker costs
cancel. The return to correlated helping is an **assumption**, not something
proved merely from marker similarity. In particular, `C_R` here is a parameter
of this analytical game, not a claimed extra debit in the executable model.

For positive expression, the exact results are:

- helper advantage iff `B A(1-2 epsilon) > C_H+C_R`;
- falsebeard advantage iff the reverse strict inequality holds;
- equality is indifference, not strict stability;
- zero association and positive combined cost favor the falsebeard;
- positive helping and recognition costs are compatible with a helper advantage
  at sufficiently favorable association, but not at every association/error.

Example: `w=1`, `B=10`, `epsilon=0.1`, `C_H=2`, `C_R=1` gives `Delta=3.4`
at `A=0.8`, but `Delta=-1.4` at `A=0.2`. Keeping `A=0.8` and raising error to
`0.4` also gives `Delta=-1.4`. These are exact constructed examples, not
empirical estimates.

### Linkage and exchange

The new file **reuses**, rather than duplicates, the existing `Coevolution`
identity for the four haplotype counts `(11,10,01,00)`:

\[
L = n_{11}n_{00}-n_{10}n_{01},\qquad L'=L-tN.
\]

The auxiliary game may explicitly choose `A=L/D`, for example with fixed
`D=N^2` for a normalized covariance. Substituting the existing reciprocal
exchange table gives an exact payoff-numerator loss

\[
w_D B(D-2\epsilon_D)tN.
\]

That loss is nonnegative when expression, benefit, exchange, and population
are nonnegative and recognition is no worse than chance. Above-chance error
violates the monotonicity condition, and a regression checks the reversal.
A valid biological count interpretation additionally requires the existing
exchange feasibility conditions. This is an exact table comparison, not a
claim that every finite stochastic birth event equals an expected recombination
flow, nor a proof that linkage is the sole determinant of an allele's fitness.

## 3. Exploitation and paid resistance

### Individual exploitation

The inherited increment is a **proposed utility score**, not a probability of
successful theft:

\[
U_X^{\mathrm{increment}}=s_X w x r(1-m).
\]

Zero expression or recognition eliminates this increment. With positive
strength/expression/exploitation/recognition and symmetric error below chance,
the increment is larger for genuinely nonmatching cues. Success probabilities,
resource constraints, sanctions, and authorization remain separate mechanisms.
A positive inclination is neither guaranteed action nor guaranteed success.

### Political resistance

Increasing the value of removing an observed burden by `Delta B` changes
individual marginal participation utility by

\[
\Delta U = (p_{join}-p_{abstain})\,\Delta B.
\]

The comparison holds other actors' actions, participation costs, sanctions,
and selective/expressive utility terms fixed. Thus an inherited response to
burden gives **no extra private participation incentive when nonpivotal**.
A nonnegative benefit increment weakly encourages participation only under
nonnegative pivotality. There is no unconditional inherited expressive reward
in this bridge.

### Personal defense

The paid-defense comparison is

\[
U_D=(p_{old}-p_{new})B_D-C_{actual}.
\]

Defense is privately profitable exactly when avoided expected loss exceeds
its actual resource cost. With nonnegative loss value, no reduction in success
probability cannot cover a positive cost. The theorem does not equate private
utility, food balance, and reproductive fitness.

The explicit counterexample
`inheritedResistanceUtilityGainCanCoincideWithNegativeAlleleDrift` combines a
positive private resistance payoff with positive reproductive weights and a
negative one-step expected allele-count drift in the existing birth-death
kernel. An agent's preferred action is not automatically a reproductively
favored allele.

## 4. State action is franchise aggregation, not a group genome

A ballot contains an individual score and a nonnegative institutional weight.
An individual approves exactly when its score is positive. The authorization
rule is a nonempty electorate with **strictly more than half its weight** in
favor. This matches the enabled-authorization rule, not the simulator's explicit
authorization-bypass control.

Proved implications include:

- zero-weight people cannot change authorization by changing their score;
- equal total weight and equal approving weight yield equal authorization;
- ties and empty electorates do not authorize;
- an unchanged vector of individual scores can produce opposite outcomes under
  resident and shareholder weights;
- the same inherited disposition need not yield the same individual vote when
  material/cultural baseline scores differ.

The aggregation is discontinuous majority choice, **not** a linear population
mean phenotype and not an inherited state trait. Enfranchisement, resources,
observations, baseline preferences, and actual individual scores must be
specified separately.

## 5. Zero-expression neutrality requires an exclusion condition

`zeroExpressionIsNeutralUnderGenotypeBlindFitness` proves equal up/down masses
in the existing one-step kernel if:

- allele effects enter only through `baseline + expression*effect`;
- expression is zero;
- baseline/environment are held fixed; and
- the same genotype-blind fitness map is applied to both phenotypes.

A probability interpretation still needs the existing positive-fitness and
population-validity hypotheses. A regression demonstrates why the exclusion
condition matters: identical zero-expression phenotypes can coexist with
unequal allele drift if a separate genotype-dependent fitness path is supplied.
The theorem does not remove drift, mutation, intervention, linkage to another
selected locus, demographic change, or unrelated baseline behavior. It does
not prove equality of complete seeded trajectories or ancestral labels.

## Verification evidence

Run the complete repository Lean verification with:

```sh
PATH=/tmp/lean-4.19.0-linux/bin:$PATH bash lean/check.sh
```

The path above is the verified toolchain location in this execution environment;
any installation of the pinned `leanprover/lean4:v4.19.0` may be used.
`lean/audit.log` and `lean/verification.log` contain the completed audit/build
output. The 20 new regressions include saturation, zero expression, chance and
above-chance recognition, falsebeards, threshold equality, recognition costs,
feasible exchange, franchise reversals, nonpivotal resistance, and paid defense.

A separate Python `fractions.Fraction` check, importing neither the simulator
nor the Lean definitions, passed **46,103 exact finite cases**:

| Check | Cases |
|---|---:|
| Five-factor probability, exhaustive scales 1–4 | 20,514 |
| Recognition-error comparisons | 3,310 |
| Conditional payoff, seeded sample (`901731`) | 5,000 |
| Haplotype-exchange payoff identity | 1,916 |
| Strict weighted-majority franchise | 1,728 |
| Resistance pivotality | 3,535 |
| Paid defense | 10,100 |

These independent samples guard arithmetic/interpretation mistakes in the
stated equations; the Lean proofs establish the unbounded conditional
statements. Neither constitutes a whole-simulator refinement proof.
