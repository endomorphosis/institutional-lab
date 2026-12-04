# Does the availability of electoral removal discipline diversion?

This opt-in finite model extends the [one-deviation accountability example](ACCOUNTABILITY.md)
with a specified binary recall and a distinction between submitted and
counted ballots. The same nominal removal rule can create different private
incentives when the location of counted ballots changes, even with identical
total turnout and counted capacity. Neither hereditary nor elected office
is assigned an intrinsic payoff advantage. This is not a new integrated
regime, a comparison of observed elections, or a policy recommendation.

## Fixed matched design

The incumbent privately chooses compliance or diversion. A risk-neutral
incumbent gets immediate net private gain g from diversion and loses
continuation value L if removed, regardless of the initial action. g and L
are nonnegative and L can already incorporate discounting. The two action
counterfactuals have the same eligible electorate, ordinary turnout, and
number submitted and counted in each disjoint provisional stratum. They can
differ in how many of those ballots favor removal. Counts and support are
stipulated; there is no behavior fit, bargaining, new turnout, exit or
jurisdictional movement, or endogenous adjudication or agenda.

Each ordinary ballot is counted in the recall. The provisional count is the
number counted **for this contest**, not necessarily the number counted in
part or full on a multi-contest ballot. All counted ballots choose exactly
one of remove or retain. A counted-ballot quorum is a fixed integer;
a strict majority of counted ballots triggers removal only when the quorum
is reached. A tie (including zero votes) does not remove. Thresholds are
stylized, not asserted law or actual administrative practice.

## Exact bounds and a separate probability model

For a stratum with n provisional submissions, s supporting removal, and c
counted, the number of counted removal votes is in
[max(0, s+c−n), min(s,c)]. Both endpoints are attainable without specifying
who was counted. Add endpoints across disjoint strata. Pooling first keeps
the totals but discards those constraints. With a fixed counted turnout,
it suffices to check each endpoint for possible and guaranteed removal.
The result is an identification bound, not the probability of a particular
ballot assignment.

For a **separate synthetic null**, a uniformly chosen subset of size c
within each stratum assigns an integer weight of
`comb(s,k) * comb(n-s,c-k)` to the overlap k. Draws across strata are
independent for this calculation. Exact convolution yields the majority
probability. Pooling here means a different probability model, uniform
sampling over all provisionals; it is not a statistical uncertainty estimate
for the stratified null. Neither random selection model is asserted of
election officials or fitted to data.

If p_D and p_C are removal probabilities conditional on diversion and
compliance, the incremental private advantage is `g - L*(p_D-p_C)`.
It is not `g - L*p_D` unless removal under compliance is impossible.
The reported unrestricted gain endpoints are sharp across possible ballot
assignments to the two counterfactuals with no cross-arm matching constraint.
The model does not assert that every actual adjudicator could implement
each boundary, or that selection or preferences in both counterfactuals
are independent. Zero advantage is indifference, not strict deterrence.

## Same totals, different discipline

Each constructed case has 16 ordinary ballots split 8–8, plus 20
provisional submissions across two strata with 10 counted in total. The
quorum is 25, so with 26 counted ballots, six of the ten counted provisional
votes must favor removal. The two strata submit 8 and 2 votes for removal
after diversion, and 2 and 2 after compliance. Compliance cannot lead to
removal in these three cases. Take private gain g=1 and lost office value L=3.

| Counted provisional slots (A,B) | After-diversion counted removal votes, local bounds | Local null removal probability | Private diversion advantage, local bounds |
| --- | ---: | ---: | ---: |
| 8,2 | 6–10 | 1 | −2 |
| 2,8 | 0–4 | 0 | +1 |
| 4,6 | 2–6 | 1/9 | [−2,+1] |

The pooled margins cannot distinguish the three: the gain bound is [−2,+1]
in all of them, and the pooled null assigns after-diversion removal
probability 30313/92378 (about 32.8%) and a slightly positive diversion
advantage. The local data in the first fixture guarantee deterrence, while
in the second they guarantee a private incentive to divert. Another
constructed case guarantees removal after both actions; that does not deter
diversion, because this office loss does not depend on the action. A separate
higher-quorum case blocks removal even with sufficient majority support.

**Lean 4:** `BallotVoiceDiscipline` proves vote-margin monotonicity, the
lower-endpoint sufficient removal rule, the gain bounds on scaled integers,
and cancellation when removal rates are equal. It does not prove or validate
the Python combinatorics, political assumptions, or society engine.

**Empirical evidence:** None added here. The [EAC benchmark](EAVS_PROVISIONAL_BALLOTS.md)
motivates retaining local adjudication margins, but does not observe
contest-specific submitted support or any response to incumbent diversion.
No EAC probabilities or reason labels are transferred. For a real application
one would need valid contest-specific denominators, local reporting, and
credible evidence on how support changes with officeholder conduct. This
assay is not a regime ranking or a new scientific holdout.

From the repository root:

    python3 -m validation.ballot_voice_discipline.assay
    python3 -m unittest tests.test_ballot_voice_discipline -v

The [paired-roster follow-up](PAIRED_BALLOT_OPTION.md) holds the counted
roster fixed across counterfactuals and tests what changes if the incumbent
knows the resulting recall consequences before choosing.

The [California recall benchmark](CALIFORNIA_RECALL_GATES.md) separately
replays petition qualification and a later certified no-removal vote.
It does not calibrate ballot choice or the effect of a recall threat.
