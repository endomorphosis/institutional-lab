# v0.9 source-frozen pilot results

## What these results mean

This is a finite-horizon synthetic experiment with invented loci, not evidence about human genes, ethnic behavior, or the best real-world political institution. The expression contrasts identify the **whole new-channel intervention**, not a uniquely genetic share of every observed action. The reciprocal rare-vs-neutral contrasts isolate one specified inherited allele intervention on its matched resident background. No winner-directed retuning or post-hoc seed/horizon extension was performed.

Biological outcomes (births, survival, maturation, transmitted origin copies), cultural outcomes (learned norms and attitudes), and institutional copying are different. Resource transfers alone are not reproductive fitness. None of the tables certifies an ESS or comprehensive resistance to all possible mutants.

## Main findings

- No off-baseline contrast on the six prespecified expression-panel biological/resource outcomes has an unadjusted interval excluding zero. This small pilot does not resolve a broad benefit or harm; it does not establish equivalence.
- One other prespecified expression contrast has an unadjusted nonzero interval: constrained `both − state_only` gives +3 founder matured parenthood events [1.075, 4.925], without a resolved final-population difference. This isolated result among many comparisons is not a broad ranking and has no multiplicity adjustment.
- No primary rare-vs-neutral contrast for exploitation or resistance excludes zero in either direction. Both gains and losses remain plausible in the wider intervals; this is not evidence that the inherited variants are equivalent or stable.
- Every scarce main-study world is extinct by tick 60. Its zero final-population contrast means shared collapse, not success or harmlessness.
- The added mechanisms do activate: 2,196 paid personal-defense purchases, 2,970 units of state help, and 2,238 units of additional state extraction across the expression panel. These are realized channel totals, not isolated genetic causal increments.
- Matching nonhelpers receive the same cue-triggered aid probability as matching helpers; recombination creates marker/help mismatches. Neither result establishes invasion success or long-run stability.

## Frozen execution and validation

- Freeze: `2026-10-30T02:47:48.814008+00:00`; Python `3.12.14`.
- Combined source/protocol/tests SHA256: `e1a5f57fe4e60a56fbf5c415b28349131ba36a69a965ada7fe2cceb6a64ca99e`.
- Main runs: 288 expression + 576 introduction = 864; 8 independent seeds, 3 ecologies, 3 cyclic assignments, 60 ticks.
- Controlled inheritance: 16 additional expression-off worlds; 96 fixed-dyad conditions, 128 keyed cue observations each (not biological replications).
- Food and every new-locus census independently close in every retained world; pre-intervention physical, old/new genetic, identity and political state matching checks pass.
- Largest new-locus selection identity residual: 1.18e-16.
- Disabled individual/state action counters are exactly zero in their predeclared off-channel controls. Births/deaths/inheritance still occur in the no-expression control.
- Both predeclared final-seed, rotation-2 replays match the complete compact record and full-report SHA256 exactly.
- Event/full-report hashes use engine-side Python structures before JSON serialization. PID-indexed maps have integer keys; independent rehashing of parsed JSON restores those schema-known numeric keys rather than lexically sorting them. Deterministic replay also verifies the original hashes.
- Main-world raw history is compact gzip JSONL. Every world has ledgers, aggregate new events, hashes and replay inputs; seed 0/rotation 0 in every condition retains complete new-trait/new-behavior/new-political-field audits. Legacy all-world political histories are intentionally not retained.

## Expression effects

Entries are treatment minus matched baseline, averaged over rotations inside each seed, then over eight seeds. Brackets are unadjusted approximate 95% t intervals for model seed variation; displayed values are rounded to three decimals and full precision remains in JSON. `off` means only new v0.9 expression off; v0.8 mechanisms remain. These tables include all predeclared contrasts, not only favorable or nonzero ones.

| Ecology | Contrast | Population | Births | Matured offspring | Deaths | Nutrition fraction | Founder matured parenthood |
|---|---|---:|---:|---:|---:|---:|---:|
| abundant | individual_only − no_expression | -7.125 [-22.053, 7.803] | -19.667 [-66.796, 27.463] | -18.833 [-64.001, 26.334] | -12.542 [-45.118, 20.035] | -0.003 [-0.008, 0.003] | -0.583 [-2.88, 1.713] |
| abundant | state_only − no_expression | 9.458 [-4.417, 23.334] | 31.667 [-12.256, 75.59] | 30.042 [-11.855, 71.939] | 22.208 [-8.044, 52.461] | 0.001 [-0.005, 0.008] | 1.75 [-1.187, 4.687] |
| abundant | both − no_expression | 1.917 [-14.78, 18.613] | 10.083 [-48.47, 68.637] | 9.625 [-46.588, 65.838] | 8.167 [-34.563, 50.896] | 0.001 [-0.003, 0.006] | -0.125 [-2.827, 2.577] |
| abundant | both − individual_only | 9.042 [-4.61, 22.693] | 29.75 [-13.807, 73.307] | 28.458 [-13.012, 69.929] | 20.708 [-10.452, 51.869] | 0.004 [-0.002, 0.01] | 0.458 [-4.287, 5.204] |
| abundant | both − state_only | -7.542 [-17.921, 2.837] | -21.583 [-58.585, 15.419] | -20.417 [-55.159, 14.325] | -14.042 [-42.486, 14.403] | 0 [-0.004, 0.004] | -1.875 [-5.017, 1.267] |
| constrained | individual_only − no_expression | -1.875 [-7.164, 3.414] | -2.958 [-24.03, 18.113] | -2.417 [-23.323, 18.49] | -1.083 [-17.47, 15.304] | -0.006 [-0.02, 0.009] | 2.833 [-1.077, 6.743] |
| constrained | state_only − no_expression | -3.042 [-7.566, 1.482] | -15.833 [-33.358, 1.692] | -14.792 [-32.343, 2.759] | -12.792 [-26.38, 0.797] | 0 [-0.01, 0.009] | -1.208 [-4.654, 2.237] |
| constrained | both − no_expression | -3.042 [-8.754, 2.67] | -4.458 [-28.607, 19.69] | -4 [-27.543, 19.543] | -1.417 [-20.484, 17.651] | -0.006 [-0.017, 0.004] | 1.792 [-1.733, 5.316] |
| constrained | both − individual_only | -1.167 [-5.736, 3.403] | -1.5 [-16.963, 13.963] | -1.583 [-16.756, 13.59] | -0.333 [-12.066, 11.399] | -0.001 [-0.014, 0.013] | -1.042 [-3.097, 1.014] |
| constrained | both − state_only | 0 [-4.521, 4.521] | 11.375 [-7.569, 30.319] | 10.792 [-7.185, 28.768] | 11.375 [-3.38, 26.13] | -0.006 [-0.016, 0.004] | 3 [1.075, 4.925] |
| scarce | individual_only − no_expression | 0 [0, 0] | 0.417 [-0.971, 1.804] | 0.417 [-0.971, 1.804] | 0.417 [-0.971, 1.804] | -0.005 [-0.014, 0.004] | 0.833 [-1.794, 3.46] |
| scarce | state_only − no_expression | 0 [0, 0] | -0.458 [-1.156, 0.239] | -0.458 [-1.156, 0.239] | -0.458 [-1.156, 0.239] | 0.003 [-0.006, 0.012] | -0.875 [-2.103, 0.353] |
| scarce | both − no_expression | 0 [0, 0] | -0.5 [-1.746, 0.746] | -0.5 [-1.746, 0.746] | -0.5 [-1.746, 0.746] | 0.006 [-0.01, 0.022] | -0.833 [-3.281, 1.614] |
| scarce | both − individual_only | 0 [0, 0] | -0.917 [-2.049, 0.215] | -0.917 [-2.049, 0.215] | -0.917 [-2.049, 0.215] | 0.011 [-0.003, 0.025] | -1.667 [-3.779, 0.445] |
| scarce | both − state_only | 0 [0, 0] | -0.042 [-0.608, 0.524] | -0.042 [-0.608, 0.524] | -0.042 [-0.608, 0.524] | 0.003 [-0.008, 0.015] | 0.042 [-1.243, 1.327] |

The factorial interaction `both - individual - state + off`, all secondary outcomes, missing-seed counts, and initial-regime intent-to-treat contrasts are in the machine-readable summary. They are not additional independent trials.

## Reciprocal allele introductions

Final founder survival is mechanically zero at this horizon because the model maximum age is 12; a zero survival contrast must not be read as evidence of equal lifetime survival. Offspring, maturation and living transmitted-copy paths are the informative biological endpoints here.

Each row compares a single rare variant with the neutral same-locus origin marker on the same resident background, with mutation disabled. The focal introduction is balanced over physical sites and initial regimes; initial frequency is 1/36 globally and 1/6 locally. An origin marker follows the sampled parental source at that locus, not generic genealogy or all copies of the same allele.

| Ecology | Rare variant (vs own neutral) | Final origin mass | Origin mass-time | Origin offspring | Origin matured offspring | Origin survival | World population |
|---|---|---:|---:|---:|---:|---:|---:|
| abundant | high exploitation | -1.25 [-3.412, 0.912] | -29.042 [-83.304, 25.22] | -0.042 [-0.14, 0.057] | -0.042 [-0.14, 0.057] | 0 [0, 0] | 1.208 [-3.544, 5.961] |
| abundant | low exploitation | 0.375 [-2.632, 3.382] | 7.667 [-66.976, 82.309] | 0.042 [-0.137, 0.22] | 0.042 [-0.137, 0.22] | 0 [0, 0] | -0.917 [-6.582, 4.749] |
| abundant | high resistance | 0.75 [-2.324, 3.824] | 25.75 [-81.415, 132.915] | 0.125 [-0.267, 0.517] | 0.125 [-0.267, 0.517] | 0 [0, 0] | 7.625 [-4.517, 19.767] |
| abundant | low resistance | 1.708 [-4.575, 7.992] | 31.625 [-119.702, 182.952] | 0 [-0.421, 0.421] | 0 [-0.421, 0.421] | 0 [0, 0] | 6.875 [-1.431, 15.181] |
| constrained | high exploitation | 0 [0, 0] | 1.375 [-4.05, 6.8] | -0.042 [-0.274, 0.191] | -0.042 [-0.274, 0.191] | 0 [0, 0] | 0.167 [-0.764, 1.097] |
| constrained | low exploitation | -0.208 [-0.701, 0.284] | -11.375 [-37.274, 14.524] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | -0.333 [-2.37, 1.704] |
| constrained | high resistance | 0 [0, 0] | 6.167 [-7.05, 19.384] | 0.083 [-0.274, 0.441] | 0.083 [-0.274, 0.441] | 0 [0, 0] | -0.417 [-4.04, 3.207] |
| constrained | low resistance | 0.208 [-0.284, 0.701] | 19.667 [-19.519, 58.853] | -0.042 [-0.274, 0.191] | -0.042 [-0.274, 0.191] | 0 [0, 0] | -0.792 [-2.522, 0.939] |
| scarce | high exploitation | 0 [0, 0] | -0.042 [-0.14, 0.057] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| scarce | low exploitation | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| scarce | high resistance | 0 [0, 0] | 0.042 [-0.632, 0.715] | 0.042 [-0.057, 0.14] | 0.042 [-0.057, 0.14] | 0 [0, 0] | 0 [0, 0] |
| scarce | low resistance | 0 [0, 0] | 0.125 [-0.171, 0.421] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |

Complete local population, origin mass and frequency paths are retained. As a descriptive audit (not another primary contrast), final local frequency is defined in 105/192 abundant and 63/192 constrained introduction worlds, and 0/192 scarce worlds; local extinction leaves it undefined. Every observed origin copy stays in its initial group in these blocked-migration worlds. A lack of global fixation therefore cannot be interpreted as failed invasion across accessible groups; the rare transient global-fixation observations result from other groups disappearing, not colonization. Local denominator changes and absolute origin mass must be examined together.

Exact-zero origin loss, whole-world extinction, fixation and finite-horizon right censoring are distinct outcomes. Empty-population frequencies are undefined. The raw complete origin trajectories and summary fate contrasts are retained; a 60-tick origin-count difference is not long-run fixation probability or an ESS proof.

### Origin fates (treatment minus neutral)

| Ecology | Variant | Loss | World-extinction fate | Fixation | Right-censored |
|---|---|---:|---:|---:|---:|
| abundant | high exploitation | 0.042 [-0.057, 0.14] | 0 [0, 0] | 0 [0, 0] | -0.042 [-0.14, 0.057] |
| abundant | low exploitation | -0.042 [-0.14, 0.057] | 0 [0, 0] | 0 [0, 0] | 0.042 [-0.057, 0.14] |
| abundant | high resistance | 0.042 [-0.235, 0.318] | 0 [0, 0] | 0 [0, 0] | -0.042 [-0.318, 0.235] |
| abundant | low resistance | -0.125 [-0.421, 0.171] | 0 [0, 0] | 0 [0, 0] | 0.125 [-0.171, 0.421] |
| constrained | high exploitation | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| constrained | low exploitation | 0.042 [-0.057, 0.14] | 0 [0, 0] | -0.042 [-0.14, 0.057] | 0 [0, 0] |
| constrained | high resistance | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| constrained | low resistance | -0.042 [-0.14, 0.057] | 0 [0, 0] | 0 [0, 0] | 0.042 [-0.057, 0.14] |
| scarce | high exploitation | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| scarce | low exploitation | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| scarce | high resistance | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| scarce | low resistance | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |

## Controlled marker/recognition/help mechanisms

The marker has two matching colors, not an ethnic identity or on/off biological type. A matching nonhelper (false beard) receives exactly the same help probability as an otherwise identical matching helper. Actors cannot inspect the recipient’s hidden helping allele. The fixed-dyad probe measures probability, not executed aid or fitness.

| Recognition error | Matching-color analytic aid probability | Different-color analytic aid probability | Matching-color keyed-observation mean | Different-color keyed-observation mean |
|---:|---:|---:|---:|---:|
| 0 | 0.64 | 0.28 | 0.64 | 0.28 |
| 0.25 | 0.55 | 0.37 | 0.546 | 0.375 |
| 0.5 | 0.46 | 0.46 | 0.456 | 0.464 |

At error .5 the *analytic* matching advantage vanishes; finite keyed observations need not equal the expectation exactly. These observation keys are not biological replicates.

| Inheritance mode | Births | New-locus mutations | Marker/help mismatch births | Marker/help different-parent-source births |
|---|---:|---:|---:|---:|
| linked | 142 | 0 | 0 | 0 |
| unlinked | 142 | 0 | 38 | 74 |

The inheritance assay deliberately starts every founder with an engineered marker/recognition/help haplotype 000 or 111, alternating by founder ID. It is not a sample of naturally evolved populations. The controlled linked bundle has recombination zero; the unlinked comparison uses .5 at each interval. Both have expression off and mutation zero. Within each seed their demographic paths agree, so this is an inheritance-mechanics comparison, not evidence of a fitness advantage. The main linked worlds instead retain the frozen default .02 recombination. Independent recombination can separate marker, recognition and helping; linkage is not a guarantee against false beards.

## Culture and interpretation

### Planned secondary cultural/institutional outcomes

`both − no_expression` uses the same paired seed design. Final norm/attitude means require complete surviving rotation outcomes: constrained uses only 4 paired seed blocks (4 missing), scarce has none (8 missing). Cumulative copy/adoption counts retain all 8 seeds, including extinct worlds. These are culture/institution outcomes of the full intervention, not biological fitness or isolated effects of the learning rate.

| Ecology | Learned resistance-norm mean | Ingroup-help attitude mean | Horizontal attitude copies | Institutional adoptions |
|---|---:|---:|---:|---:|
| abundant | 0.005 [-0.004, 0.013] | 0 [-0.004, 0.004] | 5.792 [-42.516, 54.099] | -0.167 [-0.781, 0.448] |
| constrained | 0.026 [-0.022, 0.074] | -0.001 [-0.011, 0.008] | 0 [-17.907, 17.907] | -0.167 [-0.561, 0.227] |
| scarce | undefined [no interval] | undefined [no interval] | -0.333 [-1.91, 1.243] | -0.25 [-0.497, -0.003] |

Final cultural attitudes and political grievance/resistance-norm means, horizontal copy counts, and institutional adoption are separately retained. New inherited resistance changes stipulated marginal protection/contest benefits conditional on observed harm; it does not erase learned grievance or supply cost-free immunity. Its individual actions pay for defense; state participation retains its costs, sanctions and failure risk.

Founder genotype aggregates use **pre-intervention/background genotype**. Even the edited focal founder remains in its original background class in that descriptive table. They are not post-intervention genotype effects; the paired rare-vs-neutral/origin comparisons support the tested direction.

Social action counters are **all realized actions while that channel is enabled**, not isolated genetic increments. Only paired treatment contrasts support statements about the modeled intervention. Selection bookkeeping separates survival, reproduction, transmission sampling and mutation, but these exact identities are accounting decompositions, not empirical causal estimates. Sums cover only defined nonempty-population transitions; they are not universal per-generation selection coefficients, and extinction does not create a zero-valued frequency.

The pilot has only eight seed blocks, a single horizon, a blocked-exit main setting, and no multiple-testing adjustment. Wide or zero-crossing intervals remain inconclusive; no extra worlds were added to resolve them. No empirical human or ethnic inference is justified.

## Artifacts

| File | Bytes | SHA256 |
|---|---:|---|
| `social_genetics_v09_design.json` | 15532 | `5082b617dbaf37670ffa550a4da8c1b5af1a1f811e95a85b4b12a3480fabbac8` |
| `social_genetics_v09_controlled.json` | 204970 | `8e0273f86445f300d7ddfe0bf47747d2e844197c8cca14240484ddf4d64d2cc9` |
| `social_genetics_v09_expression.jsonl.gz` | 3054735 | `d609c28578ccf1aa128265b87ffd7097d7a4d00cab9e38b4def03d00e0b0b530` |
| `social_genetics_v09_expression_summary.json` | 4303923 | `3bf684594e5c89d017b09d092412a593160de7208c9ac31134189b4be4197fc0` |
| `social_genetics_v09_introductions.jsonl.gz` | 10268052 | `b789cb8b72ae726e4a791f6d1c1ea84ac5829b6a1af68b9a73d8b9f73d509ccc` |
| `social_genetics_v09_introductions_summary.json` | 5895743 | `434e2303c8c4bcb2d8706a840d52ed35eac436bc45522a80a4ea2f142b2c6312` |

Total listed study artifact size: **23,742,955 bytes**. Each raw compressed part is below 30 MB. The progress log and this report are additional small files.

Run the frozen module command from [the protocol](SOCIAL_GENETICS_EXPERIMENTS.md) into a fresh output directory to reproduce; an existing freeze is never silently replaced. See [formalization](SOCIAL_GENETICS_FORMALIZATION.md) and [inference limits](SOCIAL_GENETICS_INFERENCE_LIMITS.md) for assumption boundaries.
