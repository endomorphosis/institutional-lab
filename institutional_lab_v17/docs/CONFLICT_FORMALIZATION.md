# Conflict: exact claims and interpretation boundaries

`lean/Conflict.lean` adds 24 named, audited theorems for v0.5. They are exact
accounting and incentive bounds, not a proof of a simulated institutional
regime, a real-world group trait, an ESS, or a political prescription. The
module uses only Lean's `Std`, integer arithmetic and kernel-checked proofs.

## Resource accounting: transfer is not production

Let attacker and victim stocks be `a,v`, transferred loot `L`, paid attack and
defense costs `cA,cD`, and destroyed resources `x`. The post-conflict stocks are

```
a' = a + L - cA
v' = v - L - cD - x
```

Theorems prove:

- `theftTransferConservesTotal`: when all costs are zero, `a' + v' = a + v`.
- `conflictLedgerIdentity`: generally, `a' + v' = a + v - (cA+cD+x)`.
- `nonnegativeConflictCostsCannotIncreaseTotal` and
  `positiveConflictCostsStrictlyReduceTotal`: nonnegative aggregate resource
  costs cannot increase stock, and positive aggregate costs strictly lower it.
- `feasibleConflictPreservesNonnegativeStocks`: sufficient affordability bounds
  are `L >= 0`, `cA <= a`, and `L+cD+x <= v`.

These are resource units, not arbitrary utility. A fine paid to another agent
is another transfer, not destruction. If a casualty's stores move to a society
bank, the bank must be included in the accounting boundary; death alone does
not imply that food disappeared. Production, subsistence and other flows must
be included separately when comparing full simulation ticks.

## Conditional raiding, peace and defense

A `Raid` has positive probability scale `q`, success numerator `p` with
`0 <= p <= q`, loot `L`, per-attempt cost `c`, and additional loss `f` on failure.
`ValidRaid` states these and the nonnegative cost/loot assumptions. No integer
division or rounding is used. The expected-return numerator is

```
R = p*L - q*c - (q-p)*f
```

The actual expected return is `R/q`, so signs agree when `q > 0`.
`raidProfitableIffExpectedLootExceedsCosts` proves the exact strict threshold
`p*L > q*c + (q-p)*f`. `raidDeterredIffExpectedCostsCoverLoot` proves the weak
reverse inequality. Peace is the explicit zero-payoff comparison, not a rule
that every feasible raid must occur. With positive cost, an opportunity to raid
need not be worth taking. `noLootRaidNotProfitable` covers the resource-depleted
case under `ValidRaid`.

For fixed loot and costs, reducing success from `p` to `p2` changes the numerator
by `(p-p2)*(L+f)` (`reducingSuccessChangesReturn`). Therefore lower success cannot
help the raider when `p2 <= p` and `L,f >= 0`
(`lowerSuccessCannotHelpRaider`). This does **not** say that every defensive
investment is socially or privately efficient.

The defender's simple expected avoided-loss numerator is
`(pBefore-pAfter)*L-q*defenseCost`. `defenseWorthCostIffAvoidedLossExceedsCost`
proves the corresponding break-even inequality.
`costlyIneffectiveDefenseHasNegativeReturn` proves that a positive-cost defense
which changes no success probability has negative return. The model excludes
signaling, repeated-game commitments, insurance and collateral benefits.

### Relation to executable conflict

The simulator additionally includes affinity-weighted target sampling,
casualty aversion, affordability caps, stochastic opportunity, party selection,
and resource-dependent realized penalties. These make its decision rule richer
than `Raid`. Its success probability and parameter values are not derived here.
The theorem is an exact material-payoff abstraction with explicitly held-fixed
inputs, **not a Lean/Python refinement theorem**. A separately specified expected loss could be included in comparable cost
units only after its scaling and conditioning were checked. Identity-dependent
target sampling is not an extra cost in the current executable model. A direct native/Python implementation comparison is separate work.

## Green-beard signals, copying and imperfect verification

A visible badge is not assumed to be genetically or behaviorally linked to
cooperation. `SignalGame` compares an honest contributor with a badge-copying
noncontributor receiving the same baseline benefit `B`. Let:

- `c` be contribution cost, `s` honest signal cost, `k` honest verification cost;
- `m` be the mimic's total cost;
- `d/q` be mimic detection probability and `fp/q` false-positive probability;
- `X` be the benefit or comparable payoff lost on exclusion.

Assume nonnegative amounts and valid probabilities as stated in
`ValidSignalGame`. The common-denominator payoff numerators are

```
H = q*(B-c-s-k) - fp*X
M = q*(B-m)     - d*X
M-H = q*(c+s+k-m) - (d-fp)*X
```

`mimicPayoffGap` proves the identity, and
`mimicAdvantageIffSavedCostsExceedDetection` gives its exact sign threshold.
`unlinkedUnverifiedMimicHasHigherPayoff` proves that with no verification or
exclusion and `m < c+s`, the mimic earns strictly more. This supplies a
conditional profitable-deviation example; it does not prove fixation or an
ESS failure against an unrestricted dynamic strategy space.

`verificationBlocksMimicUnderExplicitBound` and
`verificationReversesMimicUnderStrictBound` prove weak resistance and strict
reversal when respectively

```
(d-fp)*X >= q*(c+s+k-m)
(d-fp)*X >  q*(c+s+k-m)
```

Thus verification must offset both the mimic's cost advantage and the honest
agent's verification burden. False positives matter: only the discriminatory
exclusion gap `d-fp`, not detection alone, enters the comparison.
`nondiscriminatingVerificationCannotBlockCheaperMimic` proves that if `d <= fp`
and the honest type still pays more overall, nonnegative exclusion loss cannot
remove the mimic advantage.

`verificationCanReverseUnlinkedMimicAdvantage` is a fully exact witness:
`q=10, B=8, c=3, s=m=0, X=8`. Without verification, `H=50, M=80`. With `k=1`,
`d=7`, `fp=1`, the numerators are `H=32, M=24`. Verification has false positives
and misses yet reverses this particular payoff comparison. These are constructed
numbers, not calibrated measurements. The source verifies both examples satisfy
`ValidSignalGame`.

This abstraction does not claim that a naturally inherited green beard exists,
that badges intrinsically certify altruism, or that real-world ethnic,
ideological or organizational categories imply behavior. It does not model
false-positive-dependent matching, heterogeneous losses, changing population
frequencies, verification evolution or behavior-conditioned retaliation.

## Predator/prey resource bounds, not population-cycle claims

Let prey stock regenerate by `g`, extraction be `L`, and predator cost be `c`:

```
prey'     = prey + g - L
predator' = predator + L - c
```

- `preyNondeclineIffExtractionWithinRegeneration`: prey stock does not decline
  exactly when `L <= g`.
- `predationJointResourceBalance`: joint stock changes by `g-c`; extraction is
  internal redistribution.
- `sustainableProfitableExtractionRequiresRegenerationAboveCost`: `c < L <= g`
  implies `c < g`. Sustained private profitability and nondeclining prey stocks
  require a regeneration margin in this simple balance.
- `profitablePredationCanDepletePrey`: an exact counterexample shows positive
  predator gain can coexist with declining, still nonnegative prey stock.
- `boundedExtractionPreservesNonnegativePrey`: extraction no greater than
  stock plus regeneration keeps the residual nonnegative.

These do not establish survival, equilibrium, war frequency, predator/prey
population cycles, or long-run institutional superiority. Resource stock and
population size are different variables. Reproduction, casualties, migration,
resource regeneration and policy adaptation require the separate executable
model and empirical checks.

## Reproduction and trust boundary

From the repository root, with the pinned Lean 4.19.0 toolchain on `PATH`:

```sh
bash lean/check.sh
```

The script builds all five theorem modules, runs every theorem audit including
`ConflictAudit.lean`, rejects proof escape hatches and compiler-trust dependencies,
and runs the existing regressions. `validation/v05-lean.log` records the v0.5 run.
`lean/audit.log` records per-theorem dependencies. The conflict module contains
no custom axioms, admitted goals, native-decision escape hatches or unsafe code.
Generic arithmetic proofs may depend on standard Lean logical axioms, as printed
by the audit; the finite witnesses are kernel-checked rather than trusted native
execution.
