# v0.7: the first observed human-behavior benchmark

**An actual experimental dataset is now imported, with a reproducible train-only
fit and held-out-game prediction. The society simulator is still not empirically
calibrated, and this does not test which government is best.**

## Source and observation mapping

Durrheim, Quayle, Tredoux, Titlestad and Tooke (2016), *Investigating the Evolution
of Ingroup Favoritism Using a Minimal Group Interaction Paradigm: The Effects of
Inter- and Intragroup Interdependence*, PLOS ONE 11(11): e0165974.
[Article and methods](https://doi.org/10.1371/journal.pone.0165974),
[S3 observed Study 2 CSV](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0165974.s003&type=supplementary),
[S1 codebook](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0165974.s001&type=supplementary).
Copyright 2016 the authors; source material is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Our normalization and prediction analysis are modifications, not author outputs.

Study 2 used 224 student volunteers in 16 games, with monetary tokens allocated
over 40 rounds. Participants chose self or another player. Minimal-group visibility
and initial endowment were manipulated. Equal-status players started with 20 tokens;
unequal groups with 10 or 30. The source exports five eight-round waves per person.
In the individual condition, the analyst's group classification was not displayed;
unequal starting balances could nevertheless reveal it. These are experimentally
assigned categories, not ancestry or ethnicity. See the article's Study 2 Methods.

`observations.csv` retains anonymous game/participant codes, conditions, wave and
integer allocation counts. Source `ingroupfav` is in/(in+out), and `selfgiving` is
self/8. The normalization checks integer reconstruction and all 1,120 waves.
No per-round sequence or recipient network is invented. The 63 all-self waves
remain valid observations; their ingroup ratio is undefined, not evidence of
outgroup favoritism. Full-file and per-variable provenance is in `manifest.json`.

## What was computed here

These are **our recomputations from the CSV**, not numbers quoted from the paper:

- 8,960 observed allocations: 4,280 to ingroup-coded recipients (47.77%), 2,917
  outgroup-coded (32.56%), 1,763 self (19.68%). These pooled shares combine conditions
  and are not a treatment-effect estimate or a definition of fairness.
- Whole-game split: 12 training games / 168 participants and four test games /
  56 participants. All five waves of each person stay in the same partition.
- Held-out games: `EG03`, `EI01`, `IG04`, `II02`. A fixed hash chooses one game per
  group-visibility × equal/unequal stratum, without using outcomes.
- Both models are deliberately simple categorical frequency estimators with one
  pseudocount per outcome. The context model conditions on group visibility,
  starting status and wave; it does **not** learn genes, norms or reciprocity.

| Same-study held-out score; lower is better | Pooled frequencies | Condition × status × wave |
|---|---:|---:|
| Mean game log loss, nats per token | 0.983170 | 0.892368 |
| Mean game multiclass Brier | 0.591516 | 0.536089 |

The contextual table improves log loss on each of the four test games. The fixed
mean difference is −0.090802 nats/token. This is encouraging for modeling contextual
variation rather than one constant propensity, but not strong external validation:
there are only **four held-out games**, all from one study. Scores use observed
counts, not an assumption that 8,960 allocations are independent observations.
`results.json` includes per-game scores, train-only parameter tables and all
condition/status/wave descriptive cells, including unfavorable discrepancies.

The protocol is retrospective and literature-informed, not preregistered or
blind to published findings. The source paper and sample rows were read before
freezing the split. Do not tune on these test results and still call them holdout
validation. [`PROTOCOL.md`](PROTOCOL.md) records the frozen design.

## Reproduce and verify

From the project root:

```sh
python -m empirical.v07.benchmark --output empirical/v07/results.json
python -m unittest discover -s empirical/tests -p 'test_v07*.py' -v
python -O -m unittest discover -s empirical/tests -p 'test_v07*.py' -v
# Optional network refresh: fetch exact public source, verify pinned digest,
# normalize in memory, check normalized digest before replacing the local CSV.
python -m empirical.v07.benchmark --refresh-observations --output /tmp/v07-recheck.json
```

Normal evaluation needs no network or third-party packages. Tests cover checksums,
provenance labels, sample dimensions, count conservation, all-self denominators,
whole-game/participant separation, fixed split, changed-test-outcome leakage,
smoothed probabilities and exact result reproduction.

## Why this is not society calibration

Mandatory one-token allocation under the study's information/payoff structure is
not the simulator's voluntary, need-dependent, material-food aid with ideological
selection. No exact observation map connects their feasible actions or incentives.
The benchmark therefore deliberately does **not** import its fitted probabilities
into the society engine. Doing so would merely give synthetic coefficients an
empirical-looking label.

A defensible next step is a separately specified matching token-allocation assay,
using the same action set, group exposure, information, endowments and chronology,
then evaluated against a *new* study or untouched games. These compressed waves
cannot identify recipient-level reciprocity, inherited behavior or cultural
transmission. Even a successful matching assay would validate only that task,
not coercion, migration, welfare, demographics or governmental selection.

## Independent published aggregate, not fitted

Espín et al. (2025), [full primary article](https://doi.org/10.1098/rspb.2025.1363),
reports centre-ingroup minus centre-outgroup cooperation of 0.005 with
**enumerator-clustered SEM 0.045** among 194 participants (Results §2(a)(i)).
The outcome is a paired binary Prisoner's Dilemma difference, not this benchmark's
three-way allocation. Keep its near-zero aggregate distinct from contextual
subgroup results and from the token experiment. It is a useful warning against
imposing a universally positive ingroup advantage, not evidence of no group
process or an estimate of genetic effects.

The [Dryad metadata](https://doi.org/10.5061/dryad.rr4xgxdkv) was accessible and
listed a CC0 public dataset. Raw-file retrieval was blocked: API download returned
HTTP 401 and the website download link returned HTTP 403. No credentials were
requested, no protection bypassed, and no participant rows reconstructed from
its aggregate. `access_log.json` preserves the exact routes and statuses. The
independently public PLOS source above supplied the actual observations instead.
