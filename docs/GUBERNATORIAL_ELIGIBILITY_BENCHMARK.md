# Electoral eligibility and tenure are separate

A longer observed tenure can change incentives, but the people who
remain in office also differ from incoming officeholders. Treating
the difference between the first and second terms as a pure horizon
effect confounds those mechanisms.

This benchmark re-estimates the main specifications (columns 1, 3, 5
and 7) of Tables 4 and 5 in
[Alt, Bueno de Mesquita and Rose (2011)](https://doi.org/10.1017/S0022381610000940) from the authors'
[replication archive](https://doi.org/10.7910/DVN/CVYCFY). It uses
state and year fixed effects, state-specific linear trends, and the
published covariates. Table 4 compares first-term eligible and
second-term term-limited governors with first-term term-limited
governors. Table 5 compares first-term eligible and second-term
term-limited governors with second-term eligible governors in a
different state sample. No random assignment of term limits is
assumed. The archive is a state-year panel, not records of
individual public-service quality or governors' private choices.

## Re-estimation and sensitivity

All sixteen main estimates and their heteroskedasticity-robust
standard errors reproduce the printed precision. The paper distinguishes
an **accountability** comparison at the same term number from a
**competence** comparison at the same (in)eligibility status. Its
competence mechanism includes both selection and on-the-job experience;
these regressions do not separate them. Effects do not have the same
meaning in both tables, and regression contrasts depend on
the paper's comparability assumptions.

| Comparison versus the omitted category | Coefficient | Published-style HC1 SE | State-cluster CR1 SE |
| --- | ---: | ---: | ---: |
| Table 4 first-term eligible, log spending per capita | −.0477 | .0122 | .0262 |
| Table 4 second-term term-limited, log spending per capita | −.0411 | .0125 | .0280 |
| Table 4 first-term eligible, log taxes per capita | −.0394 | .0136 | .0409 |
| Table 5 second-term term-limited, state borrowing cost (basis points) | +12.21 | 3.21 | 3.55 |

Table 4 spending and taxes have 686 state-years in 14 states; its
borrowing model has 286 in 13 states. Table 5 borrowing uses 344 in
16 states, including Texas only from 1979. The replication script lists
the Texas state filter but omits that date restriction; matching the
printed table note (and its estimates) requires it.

Clustering standard errors by state allows within-state dependence.
For Table 4, the spending and tax eligibility contrasts are less
precisely estimated than under HC1, even though withholding one state
at a time keeps those point estimates negative. The Table 4 tax
coefficient for second-term term-limited governors ranges from
−.0456 to +.0020 when one state at a time is omitted. The Table 5
borrowing-cost contrast stays large relative to its reported CR1 SE,
but the cluster counts are small and CR1 is a sensitivity diagnostic,
not a definitive finite-sample test. The leave-one-out ranges are
not confidence intervals.

## Use in the three-jurisdiction model

Record whether current officeholders can retain office, how many
terms they have served, and whether they survived a prior selection
round. Vary future eligibility holding the incoming type distribution
fixed, then vary selection and experience holding eligibility fixed.
Compare spending, borrowing and service outcomes separately. Lower
spending or taxes alone does not establish higher welfare. Governors
are not sovereign owners; these data neither rank regime types nor
calibrate an owner discount factor. A separate [synthetic bounds assay](ELIGIBILITY_SELECTION_BOUNDS.md)
shows what pooled outcomes can hide when the starting type mix changes.

## Reproduce

Download the
[original Stata file](https://dataverse.harvard.edu/api/access/datafile/2138289?format=original).
The reader verifies its SHA-256, and its MD5 matches the deposit
metadata. The transformed TSV access response is not the original
binary and is not accepted. With pandas and NumPy installed:

```sh
OPENBLAS_NUM_THREADS=1 python -m empirical.political_horizons.gubernatorial_limits input.dta
```
