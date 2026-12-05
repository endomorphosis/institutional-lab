# Can delayed back pay survive recurring extinction risk?

The [collection-delay sensitivity](SUCCESSOR_COLLECTION_DELAY.md) held
survival fixed at certainty, while the [claim-survival
sensitivity](SUCCESSOR_CLAIM_PERSISTENCE.md) allowed the claim to vanish
but assumed immediate collection. These two assumptions can both fail.
The existing archived clocks let us combine the frictions without
changing the sample or commissioning new simulation worlds.

Keep all 716 accession reigns, both historical link screens, both
observed terminal-code groups, the 45-bin fiscal cap, a 0.99 fiscal
discount, the hypothetical 9% retained share, and the $1.6M immediate
deviation gain fixed. As before, the lower and upper values use the
same allowed clock completions; missing outgoing endings are not
assigned a retained claim. Vary the delay from zero to eight bins and
the assumed probability of surviving each successive bin from zero to
one. Extinction is absorbing and risk begins on departure, not at
first collection. Survival is stipulated within each clock completion;
there is no estimate of a hazard or of its relation to historical events.

For a cash date at fiscal index `t` and successor age `a` (starting at
one), an expected unit of support is discounted by `0.99^t * p^a`.
A delay of `d` first permits collection at age `d+1`. Early bills
are either forfeited or rolled into the first collection **only if**
the eligible window reaches that date and the claim is still alive.
The catch-up lump receives the *same* discount and survival exponent
as the current bill. It is not separately promised at the original
dates and is not funded escrow. All subsequent bills remain at their
unchanged dates. The comparison is risk-neutral and expected, not a
guarantee that a realized payout will arrive.

## The modeled margin is sensitive to both frictions

A strict restraint result means the **lower** modeled loss exceeds the
deviation gain, so it holds at every allowed clock completion under these
payoff assumptions. In the table, "none" includes no guarantee even at
zero delay.

| Historical link screen | Latest delay with strict restraint, catch-up, 100% survival | Latest delay with strict restraint, catch-up, 99.5% survival |
| --- | ---: | ---: |
| Same or next year | 5 bins | 1 bin |
| Same year only | 2 bins | None |

At 99.5% assumed survival with the broader link screen, one bin with
catch-up clears the gain by **$328** on the lower endpoint, but two bins
fall short by **$227**. The stricter link screen is already **$1,535**
short with immediate collection. Forfeiting early bills rather than
rolling them into collection loses the guarantee at one bin, even
at 100% survival, under both screens. Losing the guarantee is not a
finding that deviation wins for every completion.

On a grid of one part per million, the broader screen first gives
strict restraint at 99.3710% with no delay, at 99.4472% with one bin
of conditional catch-up, and at 99.5360% with two. A five-bin delay
requires at least 99.9615% on that grid. These are not estimated
enforcement requirements or fitted values. The exact report retains
both endpoint margins and brackets the strict lower and weak upper
thresholds separately. At full survival it reconciles exactly to the
earlier delay report for every tested policy; at zero delay it
reconciles exactly to the recurring-survival comparison.

## What is verified

[Lean 4](../lean/SuccessorDelaySurvival.lean) verifies that same-date
bills share one weight, moving a fixed catch-up block to a later
date cannot increase its value when weights and eligibility are
nonincreasing, and increasing a survival factor at a fixed date cannot
decrease the cash value. In this calculation, delaying by one moves
the first catch-up block and the next regular bill to the next
collection date, if reached. The previously scheduled next regular
bill would already have received the later weight, so combining
these two bills there cannot increase their joint value.
Lean does not prove archival links, the Python replay, or real
enforcement behavior.

Calendar years and terminal codes are observed; collection terms,
ownership, discounting and extinction are modeled. The same clocks
for both code groups do not identify financial continuity or a causal
regime effect. No new world ran and no simulation default changed.

[Exact report](../empirical/succession/successor_delay_survival_report.json):
`python3 -m empirical.succession.successor_delay_survival`.

The [composition and survival replay](SUCCESSOR_COMPOSITION_SURVIVAL.md)
checks the same retention assumptions under equal polity weighting.

The [persistent-risk comparison](SUCCESSOR_PERSISTENT_CLAIM_RISK.md)
holds first-bin survival fixed but changes dependence within a claim.
