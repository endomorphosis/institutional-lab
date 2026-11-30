# Effective control observation in the neutral simulator

`ObservedExecutiveWorld` calls the existing neutral mechanism transition without changing its choices, draws, transactions or raw report. It records the incumbent, whether that person is alive and present, the target of any due removal, and the successor, even at empty or unchanged openings. It is opt-in. This observer is not applied to models which use different rules for executive transition.

A funded removal is an observed end only when the **named** incumbent was still living and resident at opening and actually lost control. If the incumbent was already dead or elsewhere, that state takes precedence over the raw due-removal label. Death and departure are separate known ends for this narrow endpoint, not findings about cause of death, voluntary migration, or historical deposition. An unsupported end raises when converting to the descriptive outcome interface. Empty offices contribute no exposure; an observation cutoff with an incumbent still on the last executed roster is right-censored, even if a removal is due at the next opening. A person who returns to office starts a new spell.

The ordered phase index is 0 at initialization, `2k-1` at opening `k`, and `2k` at the cutoff just after completed step `k`. It orders simulated changes; it is not an elapsed-time model and cannot be rescaled to historical years. A complete ordered opening grid and continuity of incumbents are required. The observer does not time a death or move between settlements; classification is at the opening when effective control actually changes in this model.

In the controlled two-step assay, the same one-unit diversion is settled in both arms. With auditing enabled it schedules a removal, but the initial incumbent is still censored at the first settlement (phase 2); the replacement is observed at the next opening (phase 3). Without auditing, the initial incumbent still holds the role at the final cutoff (phase 4). Four tested seeds produce the same controlled pattern and are not four independent historical observations. This establishes that the observer separates detection from completed removal without changing a paired raw run. It is neither a measured hazard nor a comparison between succession regimes.

Reproduce: `python3 -m validation.succession_observer.independent_review`. The [assay output](../../validation/succession_observer/report.json) checks those expected control spells against raw settlement/transition receipts from the uninstrumented engine. See the [historical target](DEPOSITION_TARGET.md) for differences between the historical coding and this first effective-control measurement. No new Lean identification theorem is claimed by this adapter.

The [death-vacancy policy assay](VACANCY_POLICY.md) changes the choice within
the eligible pool while leaving the incumbent's recorded end fixed.

The [snapshot coarsening audit](../../docs/SUCCESSION_SNAPSHOT_COARSENING.md)
replays complete traces under sparse observation and checks the paired
turnover contrasts without changing the underlying worlds.
