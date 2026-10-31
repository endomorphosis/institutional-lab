# Independent reproductive-ecology review

Scope: read-only review of `docs/VIABLE_INVASION_RESULTS.md`, `docs/REPRODUCTIVE_ECOLOGY_MODEL.md`, `empirical/v11/README.md`, and relevant engine/control code. No original project file modified. No new empirical calibration, political ranking, parameter search, or invasion claim. Findings below are implementation deductions, not experimental effect-size estimates.

## Immediate findings

1. **Maturation is not successful recruitment.** In `reproductive_ecology.py` maintenance loop, hunger death requires three consecutive underfed ticks, but maturity is two. A newborn receiving zero food at both juvenile maintenance passes reaches maturity alive with hunger=2, incrementing both society `matured` and each parent's `matured_offspring`. At the following tick, `_can_work` in `multilevel.py` rejects hunger>=2, so that entrant cannot rescue itself through production. Parental care has already ended because age>=maturity. Public transfers could rescue it; otherwise it starves. Thus care can affect *post-maturation* survival/work ability while its juvenile starvation-survival benefit is absent under these defaults. Conflict may independently kill juveniles; this claim is specifically about the starvation kernel.
2. **The investment phenotype bundles a liquidity cost with largely redundant juvenile provisioning.** Two high-investment parents endow a newborn with four food units; two juvenile meals require four total units. Absent other transfers/losses, this already covers the entire juvenile period and no subsequent parental care is needed. Two low-investment parents can jointly pay one child's meal (1+1) when solvent. High ongoing budgets matter mainly for overlapping siblings or other shortages. High investment also doubles the immediate per-parent birth debit from 2 to 4 (birth cost plus gift), so selection against it could chiefly reflect a liquidity constraint, not an observed human quantity/quality tradeoff.
3. **Adult production is a real bottleneck.** A fully harvested cooperative adult supplies 4 gross, pays effort1 and maintenance2, leaving 1 before dependent consumption, birth costs, monitoring, reserves, conflict, and bond endpoints. Bond1 consumes that remaining unit if degree1. This is a pooled resource identity, not a guarantee of that individual's receipt: cooperative output enters the society bank and distribution can differ. Defection5 in the v0.11 design, rather than the default defection2, alters the action comparison and must remain explicit.
4. **Free bonds retain a liquidity barrier.** Pair affordability requires food>=2+bond_cost *after* that tick's maintenance. With bond0, actors with 0 or1 remaining food still lose the bond. The retained two units are not locked against the later birth debit. This is coherent as an explicit reserve-at-bond-payment rule, but not equivalent to eliminating all reproduction liquidity thresholds and not a second meal actually consumed. Avoid calling it double-counted physical maintenance.

## Bugs versus assumptions

### No newly confirmed arithmetic/code-contract bug from this review

The kernel implements the described order: production, governance, care, maintenance/aging/death, then bonding/birth. Odd reproduction costs are disallowed; half-cost debit matches the total sink. Endowments and care are transfers, not extra system sinks. Maturation excludes deaths on the crossing tick. Inherited counters increment both parents, so summing parent offspring counts double-counts children; society maturation totals do not.

The hunger/maturity mismatch is a scientifically weak **parameter/timing combination**, not an arithmetic error: the documented counter really is survival of the crossing tick, not survival to independent reproduction. Likewise the bond reserve is explicit behavior. Rename/augment interpretations before silently changing their mechanics. Historical v0.11 remains valid evidence about its declared synthetic model.

### Explicit assumptions with major causal consequences

- Hard common death age12/24; no age-specific mortality/fecundity or senescence; reproduction can occur immediately on maturation but no labor occurred during that tick.
- Uniform maintenance2 for newborns/adults, binary work eligibility, complete work stop at hunger2, no partial production or gradual nutritional recovery.
- Fertility probabilities .25/.65 and spacing3/1 are synthetic pair-attempt parameters, not age-specific observed birth rates. Under permanent solvency and pairing, asymptotic waiting time is `(interval-1)+1/p`: rates approximately 1/6 and .65 births per pair-tick. Actual rates are reduced by nutrition, matching, kin exclusions, capacity and payment. Do not compare these directly to births per woman-year.
- Tiny societies, hard close-kin exclusions, random sex-role draw if complementary roles enabled, and no exogenous replenishment create demographic stochasticity and mating bottlenecks. These are separate from energy scarcity.
- Resource renewal has stock dependence and integer-floor extinction traps. Capacity is not flow supply; capital increases extraction capacity, not sustainable resource input.
- Resource transfers, political distribution, endogenous action changes, and minimum population requirements mean aggregate accounting bounds are necessary conditional tests, not sufficient individual reproduction guarantees.

## Minimal scientifically sound repair sequence

**First add observation, not an outcome-seeking parameter patch.** Freeze current mechanics and report birth cohorts by age with numbers alive, fully nourished, hunger2, work-capable, actually working, paired, first reproduction, and deaths by cause/age. Keep legacy maturation counts and add (a) survival through the first adult maintenance tick and (b) first successful reproduction. Neither alone is complete fitness: survival to productive adulthood is recruitment; reproductive success requires subsequent descendants and transmission.

For locus fitness, retain exact inherited origin tags and genotype counts; report cumulative transmitted copies and living age/stage-specific copies. Count each offspring once in population accounting and each inherited copy by its sampled parental source. Parent reproductive success, allele transmission, and whole-person ancestry are different. Compare mutants against matched neutral tags. For overlapping generations, future reproduction depends on the age/stage composition of carriers; raw descendant counts or current mature carriers can misrank strategies. A stage-structured projection is an explanatory benchmark only after its transition/reproduction rates are defined, not an automatic proof of ESS for this nonlinear ABM.

**Then isolate mechanisms using a predeclared synthetic test bed.** No political treatments or new empirical claim needed. Hold governance/distribution, action policy, resource stock, mating pool, and mortality fixed as controlled fixtures. Establish:

- physically feasible adult and dependent budgets with no births;
- feasible births and juvenile-to-productive-adult recruitment when food is available;
- low/high care changes actual food delivered and recruitment under an explicitly declared shortage;
- matching and kin limits separately from food limits;
- resource renewal versus harvest in a constant-population fixture.

Use controlled transfers from a finite, ledger-accounted initial reserve or declared external-input test fixture; label exogenous provisioning a unit test, not an ecological viability result. Do not use an unbounded free-food rescue in the substantive model.

**If changing mechanics, make the smallest new version explicit.** Introduce separately named juvenile maintenance, adulthood/work age, reproductive age range, age-specific survival or nutritional survival rule, and care eligibility duration only as needed by the intended mechanism. It is not necessary to implement all human demography immediately. At minimum, choose a consistent relation between dependency duration and starvation/recovery and test the transition to self-support. Merely increasing maturity makes care matter but also increases dependency cost; merely lowering starvation latency increases mortality. Neither is scientifically justified just because it makes a desired strategy win. Likewise a higher harvest number is defensible as a declared synthetic feasibility assumption, not human calibration.

A transparent stationary synthetic budget benchmark is `gross harvest = 2*N + positive-harvest effort + 2*bond_cost*bonds + 4*births + other actual sinks`, with births balancing deaths and juvenile occupancy determined by survival/dependency duration. Care/endowment never appear as additional sinks. A working adult's surplus must fund dependency and reproduction after all actual sinks, and distribution must make that surplus accessible. State the feasible envelope before choosing test points and expose infeasible points as negative controls.

## Gate interpretation

The unchanged v0.11 conjunction is deliberately conservative, not a persistence theorem. Exact nonnegative changes in food *and* biomass over a single24-tick window can reject a sustainable oscillating population or an initial-stock relaxation. Twelve-tick replacement can reject a stable age-structured cycle when that window happens to contain more adult deaths than entrants; starting founder cohorts are narrow. Small populations can persist but fail fixed floors12/6. Requiring3/4 successes with only4 discovery seeds is an operational selection rule, not a calibrated confidence statement.

These possibilities do not explain away the actual constrained/scarce result: all256 worlds were extinct at72. No gate relaxation can turn terminal extinction into persistence. Among abundant nonextinct worlds, false-negative attribution requires longer independent observation of bounded stocks and non-collapsing recruitment, preferably multiple phase windows; a failed gate alone cannot establish it. Conversely, the single pass with an extinct site shows pooled viability does not imply each society survived. Preserve old results and gates; any revised diagnostic must be declared as new exploratory evidence with a separate confirmatory freeze if used for selection.

## Human evidence boundary

The retained CDC benchmark is not ABM calibration and supplies no care-response, household budget, genetic inheritance, or institutional causal parameters. It demonstrates that age structure matters in one aggregate forecast. Its fertility and survival sources differ in years and sex coverage and must not be combined casually into net reproduction. Human claims would require explicit tick-to-time units, compatible age/sex fertility and survival series, household production/consumption and transfer observations, and separately identified care-survival/offspring-reproduction relationships. No new human numeric claim is made here; primary-source lookup was not necessary for these code-derived findings.

## Status and blockers

- Review: complete; report written only to `/workspace/scratch/f3c063132eda/v12_diagnostics/independent_review.md`.
- Existing-project repair: not attempted; awaits parent-approved scope, because current assignment authorizes a report rather than engine edits.
- Human-calibrated care or production parameters: unresolved; action target is a separately scoped empirical model/data design, reason is absent units and compatible causal observations. Do not bypass using the CDC aggregate benchmark.
- Political or evolutionary winner: not established; action target is a valid viable baseline and subsequent matched invasion/neutral tests, reason is no v0.11 profile qualified and no universal ESS proof exists.
