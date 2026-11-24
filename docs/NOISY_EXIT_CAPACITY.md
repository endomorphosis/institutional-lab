# When matching signal accuracy and pairwise dependence is not enough

The [three-jurisdiction exit assay](SCORE_EXIT_CAPACITY.md) showed that
low usable receiving capacity can block residents' response to display.
Here capacity stays fixed and the residents' independent source can
make mistakes. This isolates a different question: which features of
the joint information process are sufficient to predict exit discipline?

A has two baseline movers and four contestable residents, as before.
B and C each have two slots; the baseline movers' priority fills B.
Both routes are acceptable to any flagged contestable resident. Residents
who see a bad-service flag believe staying is worse than either route;
others believe the favorable official score. Under genuine service a flag
is a false alarm, but the person still applies. The incumbent selects an
action before signals are drawn and knows each action's flag-count law.
Given a count, a uniform subset of the four residents receives the
flags. This leaves resident-specific and pair-specific rates well-defined,
without making the flags independent. There are no additional booking
claims, destination choices about capacity, or costs for rejected applicants.

## Identification and a sharp bound

For flag count K and c reachable slack slots, extra settlements are
min(K, c). With n exchangeable residents and per-person rate p,
expected K is n × p. Pointwise, min(K, c) is at least c × K / n and at most both K and c.
Thus expected extra settlements lie in
[c × p, min(n × p, c)]. The lower end occurs when flags are all-or-none;
the upper end occurs when counts are restricted to the integers bracketing
n × p. Mixtures preserving p fill the intervening interval. Consequently
the differential in settled exits under display versus service lies in
[c × p_display − min(n × p_service, c),
 min(n × p_display, c) − c × p_service]. Both ends are jointly attainable
when the two conditional laws are otherwise unconstrained.

With n=4, c=2, display sensitivity 60% and service false alarms 20%,
this differential can be anywhere from 2/5 to 8/5. Service beats display
strictly above 4/3: the prior private display premium is 4 and each
completed extra exit costs the incumbent 3. The two baseline exits cancel.
Idle is not needed for this comparison: even with all four slots occupied,
service earns at least 40−12=28, above idle's no-exit upper bound of 16.

| Signal pattern | Expected display extra exits | Expected service extra exits | Service advantage | Choice |
| --- | ---: | ---: | ---: | --- |
| Independent flags in both states | 1122/625 | 482/625 | −116/125 | Display |
| All-or-none flags in both states | 6/5 | 2/5 | −8/5 | Display |
| Matched pairwise, low settlement | 8/5 | 2/5 | −2/5 | Display |
| Matched pairwise, high settlement | 9/5 | 2/5 | +1/5 | Service |

In both matched rows, under display the single-person flag probability
is 3/5 and the probability that any given pair both receive flags is 2/5
(pairwise correlation 1/6). The service law is identical in the two rows.
The two display count laws for K=0,1,2,3,4 are respectively
(0,4,0,4,2)/10 and (1,0,6,0,3)/10. The expected settlement extremes at
these first two display moments are 8/5 and 9/5. They fall on opposite
sides of the choice threshold after subtracting service exits. With four
spare slots instead of two, clipping disappears: both laws give a gap
of 8/5 and favor service. Under the
two-slot clipping rule, recovering expected settlement needs
the low-count tail P(K=0), P(K=1), or other information identifying
2 − 2P(K=0) − P(K=1), rather than only average accuracy and pairwise
dependence. These counterfactual count laws are not identified by exit
flows observed under just one chosen policy.

[Lean](../lean/NoisyExitCapacity.lean) checks the general pointwise
bounds, the fixed-example weighted bounds and their witnesses, and
the sharp matched-pairwise bound and choice reversal with integer
masses (the pairwise bound scales to any common denominator that is
a multiple of ten, which can represent any rational law here). The
[Python report](../validation/noisy_exit_capacity/report.json)
uses exact probabilities. Tests enumerate 1,001 tenths-grid count laws
against a separate subset-and-slot oracle and check the previous
resident allocator at all five realized counts. These are synthetic
mechanism results, not estimates of residents' beliefs, welfare, or
regime performance. Unmodeled features include heterogeneous routes,
implementation costs, endogenous sourcing, and the welfare effects of
erroneous moves.

Replay: `python -m validation.noisy_exit_capacity.assay`.
