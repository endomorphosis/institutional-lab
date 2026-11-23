# Does exit discipline depend on where a regime starts?

The [incumbent horizon audit](NATIVE_INCUMBENT_HORIZONS.md) kept the
focal neomonarchy at site zero. This experiment rotates the same
one-shot diversion request through **all three focal sites in all six
initial regime placements**. The two rival regimes can occur in either
order at every focal regime and site. This is a balanced comparison of
synthetic contexts, not proof the sites are interchangeable.

## Design and checks

The [fixed design](../validation/native_diversion_placement/design.json)
uses the endpoints of the prior seed range (601 and 608), both resource
environments, and the same seven ticks, cap five, unprotected dividends,
and no audit. In each context, one incumbent is selected before settlement;
the opening digest, incumbent and private food must agree in all four arms.
The same one-unit rebate request applies at that context's focal site in
all four arms. The sole experimental contrast is requesting one diversion
at the first settlement versus no request, separately under open and
closed exit. The model's actual journal confirms that the first request
paid in all 72 contexts under both gates.

Changing focal site also changes the placement of the standing rebate.
Changing initial regimes may change founder states, incentives, rivals
and later paths. While the digest is identical across focal sites within
a seed, environment and placement before the first settlement, the design
does **not** compare independent observations or isolate regime type from
all of its spillovers. The word “initial” matters: the actor is tracked
even if their later office, location or institutions change.

## The aggregate can hide the typical direction

The contrast below is **open minus closed of request minus control**,
on terminal private food of the fixed incumbent. The totals sum eight
matched contexts per cell. Negative means opening exit reduced the
net food benefit of the request; that need not make the request
unprofitable on its own.

| Initial regime | Site 0 | Site 1 | Site 2 | Total |
|---|---:|---:|---:|---:|
| Neomonarchy | +16 | −2 | −2 | +12 |
| Resident vote | −43 | −5 | −16 | −64 |
| Hereditary | 0 | +80 | −4 | +76 |

Pooled terminal food is +36 with closed exit and +60 with open exit, so
the total interaction is +24; selected focal fiscal cash is +60 closed
and +67 open. But in the 72 context-level food interactions there are
**27 losses, 31 ties and 14 gains**. Both largest gains (+32 each)
share the same seed, placement and hereditary focal site, one for each
environment. Removing both as an explicitly post-hoc sensitivity shifts
the pooled interaction to −40. The primary result retains all cases.

For neomonarchy alone the interaction is positive in aggregate at site
zero and negative at both other sites. This bounded design does not
rank actual governments or prove that a location caused the change.
It does show why a result at one fixed regime/site assignment isn't a
fair basis for a general claim about how much exit disciplines rulers.

The [pinned report](../validation/native_diversion_placement/report.json)
keeps each arm, paired accounting, first-stage grants and sign counts.
The existing [Lean stock accounting](NATIVE_INCUMBENT_STOCK.md) governs
the decomposition, not the stochastic behavior. The four cases in the
original placement and focal site reproduce their prior outcomes exactly.
No production simulator behavior was changed.

Replay: `python -m validation.native_diversion_placement.assay`.
