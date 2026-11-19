# Exit disciplines owners only through incremental net loss

The existing `ExitDiscipline.lean` results explicitly model lost owner
contributions as nonnegative natural numbers. That is a substantive condition,
not something implied by legal permission to leave or by an observed exit count.

`SignedExitLoss.lean` removes that sign restriction and proves nine conditional
statements about finite lists of signed incremental owner losses. This directly
tests the logic linking feasible departure to owner discipline without another
numerical parameter sweep. Earlier theorem sources and empirical reports are
unchanged.

## Payoff law and interpretation

For a jointly feasible set of incremental departures E, define

L(E) = sum of signed contribution_i over i in E,
extraction return = baseline + gain - L(E).

All quantities use exact integer common-denominator units. A negative
contribution means departure **saves** the owner money relative to retention,
after replacement, avoided costs and other offsets. This is not a negative
resident welfare value or a judgment of human worth.

The model assumes:
- each list entry represents one resident counted once in the application;
- eligibility describes jointly feasible departures caused by extraction
  relative to restraint, not all movers or mere permission;
- the selected residents stay in the restraint counterfactual;
- signed losses already include discounted exposure, replacement, cost savings
  and every relevant owner-payoff offset;
- baseline and gain are otherwise fixed, with additive losses and no unmodeled
  spillover, strategic response or changed destination allocation.

The Lean list itself does not enforce distinct resident identities, verify
joint destination capacity, estimate contributions or establish those
counterfactuals. The predicate receives resident attributes, and a list can
contain repeated values. A real-data adapter must justify its unit mapping and
avoid duplicate people. Proof of arithmetic is not proof of these assumptions.

## What is proved

1. **Exact threshold:** restraint is weakly optimal iff gain<=L(E), with signed
   contributions allowed.
2. **Exact-count bounds:** if each eligible loss lies between m and M, then
   count(E)*m<=L(E)<=count(E)*M. The endpoints may be negative.
3. **Set-expansion identity:** for E contained in F,
   L(F)=L(E)+L(F\E).
4. **Conditional monotonicity:** widening feasible exit cannot lower owner loss
   if every *newly eligible* contribution is nonnegative. Existing eligible
   contributions may be negative; they cancel in the comparison.
5. Under that same condition, widening exit weakly lowers extraction return.
6. An aggregate lower loss bound covering gain suffices for restraint; an
   aggregate upper bound below gain implies strict extraction preference.
7. If newly eligible aggregate loss is negative, widening exit **strictly raises**
   extraction return under the same payoff law.

Items2 and6 each correspond to two named theorems, for nine in total.
`SignedExitLossAudit.lean` checks every named theorem. The audit permits only
the standard Lean logical dependencies; no extra assumptions are introduced as
proof escape hatches.

A lower bound on exit **count** cannot simply replace the exact count when its
per-exiter multiplier is negative. Multiplication reverses the useful direction.
The regression with two losses of -10 shows that using a lower count of one
would falsely claim -10<=-20. This is why the older nonnegative-mass argument
does not automatically generalize to signed contributions.

## Checked counterexample to unconditional discipline

Two entries have losses+5 and-10. Gain is3 and baseline100.

| Feasible incremental exits | Count | Net owner loss | Extraction return |
|---|---:|---:|---:|
|Only the +5 entry|1|5|98|
|Both entries|2|-5|108|

Initially restraint is strictly preferred. After widening eligibility, extraction
is strictly preferred. All arithmetic is checked by Lean regression examples.
The additional departure saves the owner10 units, overwhelming the initial
discipline. This is an existence counterexample to an unconditional monotonicity
claim, not evidence that actual exit usually benefits owners.

Conversely, an already eligible negative-loss entry does not invalidate
monotonicity when the newly added entry has positive loss. The theorem requires
the sign condition only on the increment, not on all residents.

## Implication for a fair empirical test

Counting departures or measuring moving affordability is insufficient to test
owner discipline. The relevant object is **incremental net owner loss under the
specified policy comparison**, with uncertainty about replacement and avoided
costs included. If an empirically supported aggregate lower bound exceeds gain,
the model's incentive prediction follows. If only exit counts are observed and
loss signs are unknown, neither the direction nor the magnitude follows.

This result does not establish actual owner objectives, causal resident response,
legal rights, institutional superiority, welfare effects, ESS, or a refinement
of Python/native dynamics. Negative continuation receipts in the recent stopping
scenarios motivate checking sign assumptions; they are not estimates of these
resident-level incremental losses and are not substituted into this theorem.

Run `bash lean/check.sh` using the pinned Lean4.19.0 toolchain. The new library,
audit and regressions are registered in the aggregate gate; the full repository
check remains `make check`.

[Joint admission certificates](JOINT_EXIT_ALLOCATION.md) supplies a bounded
executable allocation layer with signed-loss extrema at each feasible exit
count. It checks slot competition but does not infer an actual departure rule
or establish a Lean refinement.
