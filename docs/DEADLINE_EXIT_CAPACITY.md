# Exit capacity when offers and applicants have deadlines

The static [joint rental-fit diagnostic](JOINT_RENTAL_FIT.md) shows why
the same physical and budget margins can hide different matching edges. This
assay adds a different source of missing edges: the same number of offers can
occur at different times relative to applicant deadlines. It uses abstract
decision ticks and synthetic exact owner values, not NYCHVS counts or measured
lease-up hazards. Unlike [persistent stock](SHARED_EXIT_STOCK.md), an unused
offer expires rather than staying open. An offer is a one-use opportunity,
not a unit stock, and reopening would enter as a new exogenous offer.

Run `python -m empirical.timed_exit.deadline_capacity` from the root. Applicants
have inclusive earliest and latest acceptable ticks and a fixed signed owner
loss when admitted. Every modeled applicant would depart under extraction if
admitted and none would depart under restraint; common departures are not
represented. Capacity is one applicant per offer, with homogeneous fit within
each tick, no arrivals outside the fixed cohort, no strategic application,
and no endogenous openings. The extraction incentive is direct gain minus
the sum of losses for admitted applicants. Negative loss can represent net
savings, not resident welfare. Cash values are integer units and already net
and present-valued; the model does not discount them a second time.

## Matched timing and priority results

Hold fixed three applicants: flexible (ticks 0–4, loss 1), expiring
(tick 1 only, loss 6), and late-arriving (ticks 2–4, loss 4). Direct
extraction gain is 8. Both arms have three offers and zero offered capacity
at the opening and closing ticks 0 and 5. Move just one offer from tick 1 to
tick 3 and hold ticks 2 and 4 fixed:

| Offer ticks | Maximum completions | Extraction minus restraint at max throughput | FIFO completions / incentive |
| --- | ---: | ---: | ---: |
| 1, 2, 4 | 3 | −3 | 2 / +3 |
| 2, 3, 4 | 2 | +3 | 2 / +3 |

In the first arm, allocating tick 1 to the oldest applicant wastes the only
chance to admit the expiring applicant. FIFO cannot recover that opportunity.
Earliest-deadline-first instead takes the expiring applicant and reaches three.
In the second arm, no allocation can admit the expiring applicant, so even
the largest possible loss, 5, cannot discipline extraction. In the first arm,
restraint is strict **if** maximum throughput is achieved, not for every
feasible allocation. Same-window signed-loss case: one offer and two
applicants with losses −2 and +5, gain 3. Under either full allocation the
completion count is one, but the incentive is +5 or −2 depending on who gets
the offer. A completion target alone does not determine incidence.

## Exactness, bounds and scope

The offer-indexed DP begins at the empty admitted set. For each one-use
offer, keep the previous sets (skip) and add every reachable set formed by
selecting one eligible, previously unadmitted applicant. Induction over
offers proves that this gives exactly the feasible admitted sets: a schedule's
last decision is a skip or extends a feasible earlier schedule with one new
eligible applicant. Keeping just one witness per set is sufficient because
future eligibility depends only on time and whether the applicant has already
departed. More than the number of eligible applicants in a tick cannot
be served, so surplus offers need not be processed. The solver is bounded
to 12 applicants, 64 ticks, and 48 offers. FIFO takes the earliest
arrived unserved eligible applicant, using input order to break arrival ties;
it never looks ahead or sorts by owner loss. Earliest-deadline-first
chooses the smallest latest tick, breaking ties by FIFO. It also uses no
future offers or future arrivals. For these homogeneous one-use offers it
always reaches maximum throughput: take the first decision where a maximum
schedule differs and let it agree with the deadline policy. If that schedule
uses B while the deadline policy selects A, substitute A if absent, or
swap A and B if A was scheduled later. B is already available now and
its deadline is at least A's, so B can take that later offer. If the
maximum schedule skips now, move A earlier (or improve it if A was never
assigned). If the deadline policy skips, no unmatched applicant is eligible
at that common prefix. Repeating preserves optimal count. This guarantee
does not extend to net owner loss, heterogeneous fit, or jobs spanning
multiple offers.

The all-schedule extrema and the extrema conditional on maximum throughput
are separate, with actual schedules witnessing each endpoint. Between the
extrema, integer values need not all be achievable. The oracle supplies an
ex post range of losses, not a guarantee of loss under any online policy,
an equilibrium, or a policy recommendation. The test enumerates 1,944 finite
instances with a separate applicant-first assignment search and validates
the returned schedules. A further 32 larger instances are cross-checked
against the existing certified bipartite flow implementation, with ticks
as capacity nodes and applicant windows as edges. This is synthetic
accounting checked in Python, not a new Lean theorem, a calibration target,
a social-welfare ranking, or
evidence that a real owner or jurisdiction would behave this way. To apply
the diagnostic empirically would require timed willingness, offer and
deadline histories or independently justified bounds on them. No native
engine or default settings change.
