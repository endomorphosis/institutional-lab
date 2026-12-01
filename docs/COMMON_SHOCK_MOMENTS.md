# Exact conditional survivor-count moments

`institutional_lab.common_shock_moments.survivor_count_moments(counts, matrix)`
compares one labor transition under independent residents and the existing
common-uniform scenario. Counts are E/U/N nonnegative integers totaling 0..100;
the matrix uses the existing bounded exact rational probability validation.
It returns exact expected counts, both count covariance matrices, their signed
difference, and the common-shock count distribution (at most seven outcomes).
It consumes no RNG and changes no simulator defaults or saved trajectories.

The calculation conditions on the survivor roster **after admission and before
labor transitions**. It is not an unconditional multi-opportunity exit forecast:
policy and exit selection make future survivor counts random. Both constructions
have the same conditional mean, but their joint distributions need not agree.
For 100 residents all starting in the same state, independent count covariance
is 100 times the single-resident covariance; under the common quantile it is
10,000 times that covariance. This illustrates a dependence assumption, not an
empirical estimate or a universal covariance ordering across mixed states.

For independence, sum each origin group's categorical covariance. For the common
shock, aggregate each exact quantile interval into its realized destination
counts, then take the probability-weighted centered outer product. Verify equal
means, covariance symmetry, positive semidefiniteness and count conservation.
An independent test enumerates all 216 independent rational tickets and all six
common tickets for each of 27 three-person initial configurations.

CPS marginal transitions do not identify this dependence. The nominal E/U/N
quantile order is arbitrary. These exact rational calculations are model
identities checked in Python, **not Lean proofs**, survey confidence intervals,
causal effects, or welfare rankings. Empty survivor rosters yield a point mass
at zero. No division by an empty population is performed.

Run: `python -m unittest discover -s tests -p test_common_shock_moments.py -v`.


The [pooled claim fixture](POOLED_CLAIM_MOMENTS.md) shows why matching pairwise
shock laws need not identify shortfall under a shared settlement cap. It
uses a separate synthetic fixture, not estimates from the labor model.
