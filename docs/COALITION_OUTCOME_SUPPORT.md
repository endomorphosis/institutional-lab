# What the saved coalition rounds allow, and what they select

A central question for neomonarchy is whether a ruler is actually replaceable under the modeled rules. The [v26 controls](COALITION_ENFORCEMENT.md) enumerate conditional pure continuation equilibria and then apply a declared selection policy. The selected outcome alone cannot tell whether legal replacement was the only supported result, one of several, or absent altogether. This read-only diagnostic counts those cases separately in the [six fixed scenario traces](../validation/v26_coalition/integrated_trajectories.json). It neither generates a world nor recomputes the solver's set of equilibria.

A round has a due signal when the audit for its opening incumbent was effective by that tick. The tick's closing pending table is carried forward to the next opening; a claim created after the decision does not count as a due signal at that decision. A due signal is a model record, not independently verified wrongdoing. Persisting labels on later rounds are not fresh installation events. There are 13 due rounds over seven distinct scenario/target/effective-tick keys and 11 no-signal rounds. Neither keys nor rounds are independent trials.

| Recorded due rounds by immediate pure-outcome support | Rounds |
|---|---:|
| Empty pure set, no recorded pure choice | 3 |
| Nonempty, no lawful outcome | 6 |
| Both lawful and nonlawful outcomes | 3 |
| Nonempty, only lawful outcomes | 1 |

The actual selections include three lawful installations, two nonlawful replacements, five retained incumbents from selected profiles, and three unplayed rounds. All 11 no-signal rounds select stand-down. Leaving the incumbent in place after an unplayed round does not make stand-down an equilibrium. Likewise, a nonlawful replacement is not evidence that the process can legally remove an incumbent.

Among the **10 due rounds with nonempty pure support**, the lower count is one, the upper count four, and the selected count three. The interval permits every included row to choose *locally* from its archived support, keeping that row's input fixed. It is not a bound on the number of installations under alternative four-tick trajectories. Changing an earlier decision may change budgets, incumbents, audits, and subsequent support; even identical inputs in two separate rows might require common selections under one shared policy. The three empty-support rounds are not imputed as lawful or nonlawful pure outcomes and are not part of the denominator. The interval is not a confidence interval or a fitted probability.

The paired refusal and removal cases exhibit the distinction directly. At tick 3 the opening audit, decision-time actor inputs and two possible outcomes agree. The declared selections differ: stand-down versus lawful installation. Tick 4 no longer compares identical states. The archive does not independently measure treasury custody.

## Formal and empirical boundaries

[Lean](../lean/CoalitionOutcomeSupport.lean) proves that a total of locally admissible binary choices lies between the counts for necessarily lawful and possibly lawful rows. It also proves that the endpoints are attainable as lists of local choices on fixed supports, not under a common policy or a different sequence of world states. Python checks the archive's profiles and recorded choices, not Nash validity in the world or equivalence of Python and Lean.

**Empirical evidence added: none.** To use this distinction in calibration, observe due claims and their effective times, independently identify decision-time constraints, distinguish failure to act from lack of coverage, and verify who actually took office and controlled disbursement. Do not infer a choice set or willingness from an incumbent remaining in office. These synthetic scenarios do not rank regimes or establish the stability of neomonarchy.

## Reproduce

```sh
python3 -m institutional_lab.coalition_outcome_support | diff -u validation/coalition_outcome_support/report.json -
python3 -m unittest discover -s tests -p test_coalition_outcome_support.py -v
```

Pinned trace SHA-256: `f9a0ce730e4e083e5176805b8144210130413b0a573662443a8f0e8ce57f6f53`.

The [separate mixed-strategy diagnostic](COALITION_MIXED_WITNESS.md)
keeps those three empty-pure rounds unplayed in the archive and
characterizes an exact mixed Nash family for their common payoff table.
It is not a new trajectory or an empirical replacement rate.

The [common-selector audit](COALITION_COMMON_SELECTOR.md) checks whether
matched due rounds could have used one deterministic outcome rule, and
whether the pooled counts alone would reveal a disagreement.
