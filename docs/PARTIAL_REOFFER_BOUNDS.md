# Earlier offer dates can hide slower reuse

[Run 500](PARCOURSUP_REOFFER_CLOCK.md) required independent verification
that all releases and offers were linked one-to-one. Run 501 keeps the
same clock but allows an offer to have no predecessor in the cohort and
a released reservation to remain unreoffered through the cutoff. This
matters for the [protected fallback experiment](PROTECTED_EXIT_FALLBACK.md):
counting every new dispatch as evidence that a specific reservation
became usable again could miss harm to the next person in the queue.

## What the public source establishes

The Parcoursup and Mon Master ethics and science committee's
[April 2026 report to Parliament, pp. 17–18](https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-04/8e-rapport-du-comit-thique-et-scientifique-de-parcoursup-et-mon-master-39958.pdf#page=17)
describes calling more candidates than available places, sometimes in
blocks. It documents default block calling for some nonselective
licence programs in the 2025 campaign, with local discretion. It also
describes a June 6 pause in overbooking and subsequent differences in
restoration. That is a documented reason to keep dispatch policy
separate from reservation releases. It neither labels an individual
offer as a replacement nor verifies a release census. No applicant
records, record linkage, parameter estimate, or causal effect is inferred.

## Exact synthetic diagnostic

The denominator includes every labeled release, not just those with
a known successor. The input must certify a comparable queue, a release
census, and complete dispatch candidates through a common cutoff.
Each release may link to at most one first dispatch through that cutoff,
and a dispatch cannot be used twice. Identical clock ticks do not merge
labels. Links require nondecreasing ticks, but day-level data would
require separately justified same-day ordering and would concern date-bin
separation, not hours. An unmatched offer could be newly issued,
attributed to a release outside the cohort, or otherwise ineligible
for linkage; it isn't labeled overbooking. An unmatched release
could still be linked after the cutoff. The evaluator refuses a rate
if any release lacks follow-up through its inclusive deadline.
Closure, a count restriction, a verified pin, or a known outside offer
must come from independent evidence, never equal list sizes.

| Synthetic evidence, two releases at 0 and 1, deadline two ticks | Timely share |
| --- | ---: |
| Offers at 2 and 3, open linkage | 0–100% |
| Same, at least one link verified but unknown which | 0–100% |
| Same, both links verified to exist | 50–100% |
| Same, release 0 verified to link to offer at 2 | 50–100% |
| Same pin, and offer at 3 verified outside both releases | 50% |
| Only offer at 2 observed, stopped at tick 2 | No rate: second release's deadline is tick 3 |

Comparing an earlier offer list (1, 2) with the later list (2, 3) across
two disjoint toy cohorts, the earlier-minus-later share ranges from
**0 to +50 percentage points** if both independently have all links.
Without closure it ranges from **−100 to +100 points**. For the negative
endpoint neither earlier offer belongs to a cohort release, while both
later offers do and make the deadline. The reverse linkage situation
attains the positive endpoint. These endpoints don't require any
same-tick links. No counterfactual, matched-pair interpretation, or
cross-cohort independence assumption about actual data follows.

- **Model:** bounded exact state enumeration (up to eight events per
  side), with joint support over total and timely links, integer
  multiplicities, and attaining assignments. Counts are not probabilities
  over histories. Independent cohort contrasts allow all combinations of
  histories, not constraints from a shared allocation.
- **Lean:** finite worlds witness either contrast sign and the closed
  two-link comparison. Separate statements bound timely counts from
  audited total and late/early limits and show what tightening a total
  link interval can do to feasibility. Lean does not prove that the
  Python code refines the Lean model or that a public data file qualifies.
- **Next evidence:** a verified release denominator, dispatch
  coverage through the target deadline, and a slot or validated
  allocation trace or audited linkage count. Acceptance, usable notice,
  an outside option's expiry and actual exit all remain separate. This
  diagnostic changes no model defaults or regime comparison.

```sh
python3 -m empirical.parcoursup_reoffer_clock.partial > /tmp/partial-reoffers.json
cmp /tmp/partial-reoffers.json empirical/parcoursup_reoffer_clock/partial_report.json
python3 -m unittest discover -s empirical/tests -p test_parcoursup_partial_reoffers.py -v
```
