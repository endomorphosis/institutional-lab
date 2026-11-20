# Change the successor without changing why the incumbent left

The [historical role audit](KIN_ROLES.md) showed why the successor's identity must not substitute for the removal actor. This opt-in controlled simulation instead varies only how a previously eligible successor is chosen. If the incumbent has died and has at least one already-eligible, living, locally resident adult child, prefer the oldest child (lower ID breaks an age tie). If not, keep the neutral rotation. Eligibility and pending-removal exclusion are the inherited engine's; the policy cannot add an ineligible child. Political removal of a living incumbent does not activate the death-vacancy preference. The default world still uses the same rotation.

The assay sets common initial genealogies and an incumbent age that triggers the ordinary mortality step, or funds a diversion with auditing so the same first-step engine issues a removal receipt. The paired traces are identical through that first step, before any changed choice. At the next opening:

| Common opening case | Neutral choice | Child priority | Recorded end of original incumbent |
|---|---:|---:|---|
| Death, two eligible children | Person 6 | Person 23, the older child | Death in both arms |
| Death, no eligible children | Person 6 | Person 6 | Death in both arms |
| Named funded removal, two eligible children | Person 6 | Person 6 | Funded removal in both arms |

This tests selection conditional on a realized vacancy, not anticipatory deterrence, legitimacy, a regency, rivalry, or primogeniture as a historical package. It does not estimate how often any vacancy would occur, establish a welfare effect, or attribute a personal actor to automated auditing. The policy models direct children rather than the historical close-family category. No new formal theorem is claimed.

Reproduce: `python3 -m validation.succession_vacancy_policy.assay` yields the [paired receipt report](../../validation/succession_vacancy_policy/report.json). `python3 -m validation.succession_vacancy_policy.independent_review` separately computes each expected outcome from the unmodified world's candidate roster and checks raw transitions.

The [retention assay](RETENTION.md) feeds these conditional choices into an
explicit pre-vacancy decision on whether to stay. It does not alter the core run.
