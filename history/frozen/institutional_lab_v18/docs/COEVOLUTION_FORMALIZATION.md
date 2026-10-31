# Gene–culture competition: exact finite-population bounds

`lean/Coevolution.lean` adds **34 named, kernel-checked theorems** for v0.7
(**168 across the project**). It separates four questions that must not be
collapsed into one claim of “evolutionary success”:

1. Did realized births, mutations, deaths and interventions account for every
   change in an abstract inherited allele?
2. Does a specified rare strategy have positive **one-step expected drift** in
   a specified finite birth–death process?
3. How much of an observed frequency change is attributed algebraically to
   within-group covariance, between-group covariance and transmission?
4. Under what inheritance/mutation assumptions does a marker remain linked to
   a helping state?

These are model identities and conditional comparisons, not an empirical account
of human genes, ancestry, ingroup/outgroup attitudes or political ideology. A
binary locus is an invented inherited state. No theorem maps it to human DNA,
ethnicity, intelligence, moral worth or a real population. No new theorem claims
fixation, unrestricted ESS, causal group selection, or comparative real-world
superiority of a government.

## 1. A cumulative allele ledger, including interventions

A `Census` contains allele-0 and allele-1 counts. `GeneEvents` records newborn
alleles **before mutation**, mutation directions, deaths classified by the
individual's **actual allele at death**, and explicit intervention directions.
For one locus, `exactAlleleBalance` proves

```
A_final - A_initial = inherited_1 + mutation_01 - mutation_10
                    - deaths_1 + intervention_01 - intervention_10
```

The total-population balance is

```
N_final - N_initial = inherited_0 + inherited_1 - deaths_0 - deaths_1
```

Mutation and interventions transfer counts between alleles; they do not create
individuals. Internal migration is absent from this **whole-population** balance
because moving between groups does not change the global census. External
immigration/emigration would require explicit additional terms.

`eventLedgerComposes` proves that sequential updates equal one update with
componentwise-summed event counters. Thus the same accounting equation applies
to a whole run rather than only one generation. `AdmissibleEvents` additionally
requires nonnegative initial/event counts, newborn mutation losses no greater
than inherited counts, and cumulative death/intervention outflows no greater
than net available counts. Under those bounds the resulting counts are
nonnegative. This is a net-balance condition, **not a proof of arbitrary event
ordering, valid parent identities, fair random sampling, or probability bounds**.

`interventionsMustAppearInAlleleBalance` shows that omitting a positive net
0-to-1 intervention necessarily understates the final allele-1 count. Founder
settings belong in the initial census; changing a live allele after initialization
belongs in intervention counters. Random changes must not be silently counted
as fitness-driven selection.

The code-level correspondence is per abstract locus: initial allele-1 count,
`birth_inherited_1`, `mutation_0_to_1`, `mutation_1_to_0`, `deaths_1`, and the two
intervention counters. The ledger counts realizations, not expectations. A
separate implementation test must establish that the simulator emits each
counter correctly; Lean does not verify Python execution.

## 2. Finite-N rare-strategy drift is not an unrestricted invasion theorem

The formal comparison uses a separate, fixed-size Moran-style kernel:

- `N` individuals, `k` focal and `N-k` resident;
- a reproducing parent drawn proportional to **strictly positive** fitness;
- an independently uniform replacement/death target, including possible
  self-replacement;
- no mutation during this comparison.

Let `fM,fR` be focal/resident fitness weights. Exact common-denominator masses are

```
U = k*(N-k)*fM
D = k*(N-k)*fR
Z = N*(k*fM + (N-k)*fR)
P(up) = U/Z; P(down) = D/Z
```

For `0<k<N` and positive fitness, the proofs establish `U,D>=0`, `Z>0`, and
`U+D<=Z`. The unchanged-count mass is exactly

```
Z-U-D = k*k*fM + (N-k)*(N-k)*fR
```

`finitePopulationDriftIdentity` proves `U-D=k*(N-k)*(fM-fR)`, so upward drift is
positive exactly when `fM>fR`. Equal fitness gives zero drift; it does **not**
eliminate random movement in either direction. The next-count expectation is
`[k*Z+U-D]/Z`. At `k=1`, this exceeds the neutral next-count expectation of one
exactly under the finite-population threshold below.

### The rare mutant changes resident encounters too

Assume additive, self-excluding pair payoffs and a common fitness baseline `b`:

```
fM = b + (N-1)*uMR
fR = b + uRM + (N-2)*uRR
```

With `N>1` and both resulting fitnesses positive,
`singleMutantExpectedCountAboveNeutralIffFiniteThreshold` proves

```
E[k_next | k=1] > 1  iff  (N-1)*uMR > uRM + (N-2)*uRR
```

It is insufficient merely to compare `uMR` with `uRR`. The exact witness
`N=4,b=10,uMR=3,uRM=8,uRR=2` has `uMR>uRR` but `fM=19<fR=22`, hence negative
rare-mutant drift. Its masses are `U=57,D=66,Z=340`.

This criterion is **one-step expected growth versus neutral drift**, not a
fixation-probability comparison with `1/N`, an ESS, a stationary distribution,
or long-horizon persistence. Frequency-dependent fitness beyond `k=1` can
change later selection. The simulator also has variable population, biparental
inheritance, spatial interactions and mutation, so this kernel is a diagnostic
abstraction, not its proved transition law.

### Uniform fitness scaling versus changing mechanisms

`uniformFitnessScalingPreservesTransitionRatios` proves exact equality of the
cross-products for both up and down probabilities under
`(fM,fR) -> (s*fM,s*fR)`. With `s>0` the denominator remains positive, so the
whole birth–death transition kernel is unchanged, not just the drift sign.

This extends the earlier `ResourceSelection` sign result. It does **not** say
that multiplying raw payoffs while leaving an additive baseline fixed preserves
the kernel, or that changing resource constraints, relative opportunities,
mutation, mortality or population size is mere uniform fitness scaling.

## 3. A true two-group Price decomposition, including transmission

The older resource module expanded pooled counts. The new identity separates
within and between group covariance terms and keeps transmission explicit.
Group membership is frozen at the **start of the measurement interval**.
Individuals who later move retain their start-group classification for this
calculation; reassigning their group midwindow changes the estimand.

For group `i=1,2` define:

- `n_i>0`: start-population size;
- `a_i`: focal-allele count at the start, with `0<=a_i<=n_i`;
- `W_i = sum(q*w_j)`: scaled parental descendant credit;
- `S_i = sum(q*w_j*z_j)`: scaled credit weighted by the parent's initial binary
  state `z_j`;
- `A'`: realized descendant focal-allele count;
- `N'`: realized descendant total;
- `q>0`: common credit scale; **require `W_1+W_2=q*N'`**.

The simulator's intended biparental credit is
`w_j = survival_indicator + newborn_parent_count/2`.
Choosing `q=2` makes every credit an integer. A newborn contributes one half to
each of two parents, not one whole descendant to each. Starting individuals are
included even if they later die; new offspring are descendants, not extra
start-population parents in the same calculation.

Put `N=n_1+n_2`, `A=a_1+a_2`, and `W=W_1+W_2`. The frequency gap numerator is

```
G = q*A'*N - A*W
```

Under the parent-credit balance, observed frequency change is `G/(N*W)`.
`exactTwoGroupPriceDecomposition` proves

```
n_1*n_2*G = WITHIN + BETWEEN + TRANSMISSION

WITHIN = N * [n_2*(n_1*S_1-a_1*W_1)
            +n_1*(n_2*S_2-a_2*W_2)]
BETWEEN = (a_1*n_2-a_2*n_1)*(W_1*n_2-W_2*n_1)
TRANSMISSION = n_1*n_2*N*(q*A'-S_1-S_2)
```

Each component divided by the common positive denominator `n_1*n_2*N*W`
is its contribution to observed mean change. These are respectively weighted
within-group covariance, between-group covariance of group mean credit and
initial allele frequency, and transmission bias/residual, all divided by mean
parental credit. Realized stochastic parental sampling, recombination and
mutation can enter the transmission residual; it is **not necessarily mutation
alone**, and need not vanish at zero mutation.

`parentCreditBalanceConnectsPriceGapToObservedFrequency` supplies the necessary
bridge from credit accounting to actual descendant counts. The raw algebraic
identity holds even for arbitrary signed integer inputs; interpreting it as a
population result additionally needs valid counts, valid parental credits,
positive group sizes, positive scale and the credit-balance equation.

`positivePriceComparisonDenominator` establishes denominator positivity from
positive start-group sizes and positive total credit. At complete extinction,
`W=0`, and `extinctionDoesNotHavePositivePriceDenominator` proves the denominator
is zero. **The resulting descendant frequency/change is undefined, not zero.**
Empty start groups must be omitted or handled by a separate lower-dimensional
formula. No theorem substitutes values into a zero denominator.

### Exact witnesses in both directions

For `n_1=n_2=10,a_1=8,a_2=2,W_1=30,W_2=10,q=1`, the higher-focal group has
larger mean credit and `BETWEEN=12000`:

- `S_1=17,S_2=0,A'=17` gives `WITHIN=-18000`, no transmission residual, and
  declining global focal frequency (`17/40 < 10/20`).
- `S_1=20,S_2=1,A'=21` gives `WITHIN=-10000`, no transmission residual, and
  rising global focal frequency (`21/40 > 10/20`).
- Keeping the latter credits but realizing `A'=19` gives
  `TRANSMISSION=-4000`; the positive selection component is reversed and the
  global frequency declines (`19/40 < 10/20`).

For `q=2`, doubling `W_i,S_i` produces the same interpreted frequencies; an
additional regression example checks this biparental-credit representation.

This is a **descriptive accounting decomposition**, not an intervention-based
causal identification theorem. A positive between-group component can reflect
initial composition, shared environments, sorting or individual processes; it
is not alone proof that an institution caused group-level adaptation. The
formal file contains exactly two groups; any multi-group simulator formula
requires its own tests and is not silently covered by this theorem.

## 4. Marker/help linkage has explicit failure conditions

The `HaplotypeCounts` table stores `(11,10,01,00)=(a,b,c,d)`, where the first bit
is an abstract marker and the second a helping state. Its association numerator
is `L=a*d-b*c`. `linkageNumeratorIsAssociationCrossProduct` proves

```
L = a*N - marker_count*help_count
```

Thus, for a nonempty population, `L/N^2` is the binary-state covariance. An exact
reciprocal exchange of size `t` changes the table to
`(a-t,b+t,c+t,d-t)`. With initially nonnegative counts and `0<=t<=min(a,d)`, the
result remains nonnegative. Population size and both allele margins are
unchanged, while

```
L_after = L_before - t*N
```

Positive exchange strictly reduces this numerator. This does **not** guarantee
monotonic movement of the absolute association toward zero: sufficiently large
exchange can make its sign negative. The witness `(2,0,0,2)` with `t=1` becomes
`(1,1,1,1)`, erasing association while preserving both marginal frequencies.
This is an exact feasible table operation, not a theorem that a finite random
birth sample equals the deterministic population-genetic recombination formula.

The Boolean child-inheritance results map more directly to the simulator's
paired-locus source choices:

- If both parents have `marker=help`, both child loci use the **same parent
  source**, and both mutation flip bits are equal, the child retains
  `marker=help`. The usual “no recombination and no mutation” case satisfies
  these conditions.
- Two perfectly linked parents `(true,true)` and `(false,false)` can produce
  a mismatched child when different parent sources are used for the two loci.
- Even with no recombination, flipping only one locus can break linkage.

Consequently, a setting called “tight linkage” does not guarantee permanent
marker/help identity if mutation draws remain independent or later interventions
change only one locus. Population association is also not an empirical measure
of a person's honesty or cooperation. No theorem licenses treating human group
membership as a reliable behavioral signal.

## 5. Relevance to the institutional research question

A conditional neomonarchy hypothesis could posit that its property, control,
commitment or enforcement mechanisms change survival, reproductive credit,
resource availability, cultural adoption or relative strategy payoffs. Those
are **distinct measurable inputs/outcomes**, not synonyms for owner profit.
The formal work says what must then be checked:

- specify which deviation and which comparison process the payoff threshold
  describes, with positive fitness and a stated population size;
- account for within-group losses and transmission, not only favorable
  between-group covariance;
- distinguish allele inheritance from cultural updating and regime copying;
- justify any reliance on marker/help linkage against recombination, independent
  mutation and interventions;
- test both supportive and adverse cases under matched structural assumptions.

The favorable and unfavorable Price witnesses show that these model conditions
can support **either sign** of frequency change. They neither affirm nor refute
neomonarchy in the real world. A formal counterexample refutes only a universal
claim whose assumptions actually include that counterexample. Government labels
do not occur in these equations; a label alone supplies no causal payoff,
fitness, transmission or welfare parameter. Empirical validation and executable
mechanism tests remain separate work.

## Verification and boundaries

Run with the pinned Lean 4.19.0 toolchain:

```sh
PATH=/tmp/lean-4.19.0-linux/bin:$PATH bash lean/check.sh
```

The full run is recorded in `validation/v07-lean.log`. The checker builds seven
libraries, checks exact coverage of all **168 named theorems** by audit entries,
prints their axiom dependencies, rejects proof escape hatches and dependencies
outside `propext`, `Classical.choice`, and `Quot.sound`, and runs the original
six plus six new exact regression examples. `CoevolutionAudit.lean` covers each
new named theorem. No new axioms, placeholders, unsafe proofs or native/compiler
trust dependencies were introduced.

`validation/v07_formal_semantics.py` additionally compares the cross-product
expressions with direct exact `Fraction` definitions: 5,000 two-group Price
cases, 3,234 birth–death kernels, 5,000 realized allele ledgers and 7,125 feasible
reciprocal exchanges passed. Results are recorded in
`validation/v07-formal-semantics.json`. These checks examine the intended
arithmetic interpretation independently of the Lean statement layout; they are
not simulator or empirical validation.

Kernel checking establishes the written propositions. It does not certify
floating-point Python formulas, pseudo-random sampling, source-code refinement,
probabilistic calibration, causal identification, or the social meaning of a
binary state.
