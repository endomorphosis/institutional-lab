# Spatial tag-model control (v0.3)

This module is an **independent qualitative reconstruction**, not recovered author
code or a numerically exact replication. It reproduces the basic structural
controls before asking whether added information or institutions change outcomes.
It is not connected to the resource-accounting kernel, native PufferLib training,
or the E/F/D matrix model. No result here is evidence about monarchy.

## Primary sources and purpose

- Kaznatcheev and Shultz (2011), *Ethnocentrism Maintains Cooperation, but Keeping
  One's Children Close Fuels It*, CogSci 33, 3174–3179:
  https://escholarship.org/content/qt6jf3n0n5/qt6jf3n0n5.pdf
- Hartshorn, Kaznatcheev and Shultz (2013), *The Evolutionary Dominance of
  Ethnocentric Cooperation*, JASSS 16(3):7:
  https://jasss.soc.surrey.ac.uk/16/3/7.html

The 2011 study distinguishes offspring proximity from tags as mechanisms behind
cooperation. The 2013 study explains the success of tag-conditional cooperation
against unconditional out-group cooperation. Neither includes the behavior-based
fairness strategy from our separate matrix model, or political institutions.

## Implemented protocol

The default world is a 50×50 torus with four adjacent neighbors and one agent per
cell. Four tags coexist. Two action bits specify same-tag and different-tag
cooperation, giving D (neither), E (same only), T (different only), and H (both).
Each cycle adds one uniformly sampled immigrant to a random vacancy, computes
one-shot donation interactions, randomizes the existing agents' reproduction
order, permits clonal birth into free space, and applies mortality. Baseline
reproductive probability is 0.12; donation benefit 0.03, cost 0.01; mortality 0.10;
independent trait mutation probability 0.005. The structural controls remove tags,
local offspring placement, or both.

## Reconstruction decisions and limits

1. Newborns and immigrants face mortality in the cycle they arrive. The parent
   list is fixed after immigration and before reproduction. Thus the immigrant
   can reproduce immediately, but a newborn never enters that list during the
   cycle and must survive until the next cycle to reproduce.
2. Local birth selects uniformly among vacant adjacent cells, after the parent
   passes its reproduction draw. Global placement attempts up to four independent
   uniformly chosen cells, stopping at the first vacancy. This is not equivalent
   to always finding a random vacant cell.
3. Removing tags leaves a single mutable cooperation action, encoded internally
   as D or H. It does not retain a hidden, independently evolving out-group bit.
4. Tag mutations select uniformly among the other three tags. The two behavioral
   bits mutate independently in tagged worlds. There is no mating or cultural
   transmission here: heredity is clonal.
5. Interaction frequencies are measured before births/deaths; population and
   strategy counts after them. Tail frequencies are means of per-cycle proportions,
   not pooled counts. Empty-cycle proportions are defined as zero.
6. RP is a toy reproduction probability, not measured human fertility. Parameter
   validation rejects settings where any four-neighbor payoff could put it outside
   [0,1], instead of silently clipping it.
7. Equal numeric seeds across variants do not give identical random histories.
   Random-number consumption diverges with population and mechanisms.
8. This run tests benefit/cost ratio 3 only. It does not reproduce the 2011 ratio
   sweep, all 2013 restricted-strategy experiments, or their reported statistical
   analyses. There are no calibration or confidence claims about real populations.

## Reproduce

From the project root:

```sh
python3 -m unittest discover -s tests -p test_tag_baseline.py -v
python3 examples/tag_baseline_generate.py --seeds 30 --ticks 1000 --workers 4
```

`examples/tag_baseline_results.json` retains each run's parameters, seed,
last-100-cycle averages, selected snapshots and all-condition summaries. The
summaries contain between-seed sample standard deviations, not standard errors
or uncertainty intervals for real-world quantities. Tests cover topology,
population accounting, trait restrictions/mutation, bounds, directed interaction
counts and deterministic replay.

## Recorded results (30 seeds, 1,000 cycles, final 100-cycle means)

| Tags | Offspring placement | Cooperation mean | Between-seed SD | Mean population |
|---|---|---:|---:|---:|
| Four tags | Local | 0.769086 | 0.017436 | 1577.364 |
| Four tags | Random, four tries | 0.092283 | 0.024480 | 1363.801 |
| No tags | Local | 0.815821 | 0.028251 | 1579.666 |
| No tags | Random, four tries | 0.053691 | 0.012908 | 1322.663 |

In the standard tagged/local condition, final strategy frequencies average
D=0.080986, E=0.712510, T=0.026198, H=0.180307. This supports the qualitative
ethnocentric-dominance control and the strong importance of offspring locality.

**Non-replication boundary:** At the single benefit/cost ratio tested here (3),
the no-tag/local condition has *higher*, not lower, mean cooperation than the
with-tag/local condition. Thus this implementation does not establish the paper's
broader tag-maintenance advantage. It must not be described as a complete
replication of its conclusions. Resolving that difference requires further checks
of the no-tag mutation representation, event conventions, source code, and the
benefit/cost sweep. The parameters were not tuned after observing these results.
The finding also does not demonstrate that a behavior-conditioned fairness policy
wins: this control contains no such policy.
