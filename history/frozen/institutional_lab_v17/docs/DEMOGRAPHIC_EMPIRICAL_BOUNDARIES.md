# Demographic evidence and the v0.11 calibration boundary

## An actual observed-data component

The new optional `empirical/v11` component ingests official, public aggregate
CDC/NCHS age-specific birth rates and period-life-table statistics. Its retained
sources have exact hashes, deterministic extraction, a six-bin cross-report
consistency check and numerical accounting tests. There are 16 fertility-rate
observations (eight age bins in 2024 and 2025) and 101 period-life-table rows
(ages 0 through the open-ended 100-and-older interval, 2023 total population).
No private microdata or synthetic replacement observations are used.

The primary sources are [Data Brief 571](https://www.cdc.gov/nchs/products/databriefs/db571.htm),
[Data Brief 535](https://www.cdc.gov/nchs/products/databriefs/db535.htm), and
[NVSR 74(6), Table 1](https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-06.pdf).
The unmodified life-table spreadsheet is also retained from its
[official download](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Publications/NVSR/74-06/Table01.xlsx).
These reports are public domain, freely available, and attributed to CDC/NCHS.
Their use does not imply endorsement by CDC, HHS or the United States Government.

A retrospective 2024-to-2025 age-rate prediction reproduces a simple fact about
these data: preserving the observed age profile substantially outperforms assigning
one constant rate to every age group. Equal-bin MSE is 4.38625 versus
1,285.79265625. The comparator is deliberately weak; this is not a fitted
institutional model, a clinical forecast, a novel demographic discovery, or a
prospectively preregistered result. Contemporary United States aggregates cannot
by themselves calibrate ancient, subsistence or otherwise different societies.

## Why the current simulation is not yet empirically calibrated

The engine has abstract ticks, a fixed maturity threshold and maximum age,
resource-conditioned reproduction, and either symmetric parent roles or an
abstract complementary-role cooldown. It has no chosen years-per-tick conversion,
complete age-specific fecundity/survival schedules, menopause, pregnancy duration,
multiple-birth process, or observed household production function. Adults' mating
opportunities and resources can create age patterns endogenously, but matching
one summary does not identify those mechanisms or validate all age profiles.

The empirical files do **not** silently replace any fertility probability,
food cost, genetic effect, government preference or survival parameter. No human
heritability estimate is inferred. A simulation run passing a viability gate
shows only that it meets a declared operational criterion under its assumptions.
It is distinct from parameter calibration and from evolutionary stability.

## The next defensible calibration contract

Before interpreting a simulation as a demographic model of a particular human
population, specify and independently validate:

1. **Population and period.** Choose the society, historical period, sex coverage,
   and migration regime. A single modern country is not a universal human prior.
2. **Time and age mapping.** Declare years per tick and distinguish birth, survival,
   maturation, reproductive onset and reproductive senescence. Match an age
   profile, not only total lifetime births or mean lifespan.
3. **Compatible denominators.** Births per female person-year differ from births
   per adult, births per pair, conception probability, and offspring reaching
   maturity. Period fertility differs from cohort fertility. Pair models must
   specify how sex/role ratios, availability and repeated births map to rates.
4. **Survival measurement.** Use age-specific hazards and censoring conventions.
   A period life table represents a hypothetical cohort under a year's death
   rates, not the observed experience of one real cohort. An open-ended terminal
   interval must not become a one-tick mortality cliff.
5. **Reproductive value.** For invasion fitness, record age and role structure,
   transmission and timing of reproduction. Mature offspring and surviving locus
   copies are useful outcomes but not automatically asymptotic growth rates.
6. **Resource and care evidence.** Measure household food/energy production,
   maintenance, child-care time, transfers and fertility responses using suitable
   observations. Aggregate national fertility rates do not identify a causal care
   effect, mate preference, bond cost, or inherited reproductive disposition.
7. **Identification and held-out validation.** Declare parameters, priors or bounds,
   loss functions, selection rules and independent evaluation populations/years
   before fitting. Preserve parameter uncertainty and alternative mechanisms that
   fit the same summaries. Withhold final validation data from model selection.
8. **Institutional counterfactuals.** Demographic fit is not identification of a
   government effect. A neutral institutional control must preserve the actual
   evolved state; endogenous regime transitions must be measured rather than
   recoded as a treatment label. These aggregate demographic sources contain no
   randomized or otherwise identified government contrast.

The official fertility table is appropriate for checking rate definitions and an
age-profile observation layer. The life table is appropriate for checking survival
and person-year accounting. Their years and population coverage differ, so this
release deliberately does not combine them into a net reproduction ratio. A
proper female-survival/female-birth projection would require compatible inputs
and a separately specified demographic method.

## Consequences for ESS claims

A persistent population, a good empirical fit, and resistance to a mutant are
three different requirements. A finite invasion experiment requires a resident
environment that exists long enough to expose the mutant, plus a defined unit of
transmission. A stable demographic baseline can still support individually
invasible strategies; a successful lineage can still deplete the environment.
Synthetic viability screening, held-out invasion evaluation, exact payoff-game
proofs and observed demographic checks should therefore remain separate outputs.
