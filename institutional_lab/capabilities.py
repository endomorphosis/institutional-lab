"""Read-only, source-grounded capability registry; never executes experiments.

Availability and compatibility are different: a retained module is not a claim
that its dynamics can be composed with every other model or with the v18 assay.
"""
from copy import deepcopy
from . import __version__


def _feature(identifier, introduced, title, modules, bundle, scope):
    return dict(id=identifier, introduced_in=introduced, title=title,
                modules=modules, bundle=bundle, scope=scope,
                availability="current_source")


_FEATURES = [
    _feature("resource-reference", "0.1", "Integer resource kernel and certificates",
             ["institutional_lab.kernel", "institutional_lab.coupled", "institutional_lab.evolution", "institutional_lab.institutions", "institutional_lab.experiments"],
             "reference", "Auditable bounded integer-resource/demographic reference."),
    _feature("societies", "0.2", "Society, governance and voluntary movement",
             ["institutional_lab.societies", "institutional_lab.governance", "institutional_lab.mobility"],
             "reference", "Paired shared-world experiments; distinct from the latest mechanism world."),
    _feature("tag-cooperation", "0.3", "Tag cooperation reference",
             ["institutional_lab.tag_baseline"], "reference", "Independent spatial reference model, not coupled into the latest assay."),
    _feature("behavioral-reciprocity", "0.3", "Behavioral reciprocity and fixation",
             ["institutional_lab.fairness"], "reference", "Standalone conditional invasion mathematics and simulations."),
    _feature("accountability", "0.3", "Diversion accountability",
             ["institutional_lab.accountability"], "reference", "Standalone exact incentive grid, not regime collapse."),
    _feature("environmental-stress", "0.4", "Environmental and multilevel stress",
             ["institutional_lab.multilevel", "institutional_lab.stress_experiments"], "evolving-worlds", "Explicit resource/population/institutional accounting."),
    _feature("conflict", "0.5", "Aid, theft, defense and conflict",
             ["institutional_lab.conflict", "institutional_lab.conflict_experiments"], "evolving-worlds", "Retained in earlier world family; explicitly excluded by the latest mechanism world."),
    _feature("strategic", "0.6", "Strategic choices, commitments, treaties and credit",
             ["institutional_lab.strategic", "institutional_lab.strategic_experiments"], "evolving-worlds", "Layered strategic model; not blanket compatibility with all mechanism configurations."),
    _feature("coevolution", "0.7", "Gene-cultural competition",
             ["institutional_lab.coevolution", "institutional_lab.coevolution_experiments"], "evolving-worlds", "Genetic/cultural adaptation is excluded from the latest mechanism allowance accounting."),
    _feature("resistance", "0.8", "Funded resistance and institutional replacement",
             ["institutional_lab.resistance", "institutional_lab.resistance_experiments"], "evolving-worlds", "Retained but explicitly excluded by the latest mechanism world."),
    _feature("social-genetics", "0.9", "Hypothetical inherited social dispositions",
             ["institutional_lab.social_genetics", "institutional_lab.social_genetics_experiments"], "evolving-worlds", "Hypothetical traits, not empirical human genetics; explicitly excluded by latest mechanisms."),
    _feature("reproductive-ecology", "0.10", "Reproductive strategies and finite resources",
             ["institutional_lab.reproductive_ecology", "institutional_lab.reproductive_ecology_experiments"], "evolving-worlds", "Latest mechanism world accepts only its declared restricted birth configuration."),
    _feature("viability", "0.11", "Viability gates and conditional invasion",
             ["institutional_lab.viability_baselines", "institutional_lab.viable_invasion_experiments"], "research-harnesses", "Retains screening and conditional challenge machinery; availability is not a positive viability result."),
    _feature("recruitment", "0.12", "Functional recruitment and liquidity",
             ["institutional_lab.recruitment_ecology", "institutional_lab.recruitment_experiments"], "evolving-worlds", "Recruitment accounting also underlies the circular adapter."),
    _feature("full-stress-and-incentives", "0.13", "Full stress and conditional owner/exit mathematics",
             ["institutional_lab.full_stress_experiments", "institutional_lab.owner_incentives", "institutional_lab.institutional_stationarity"], "research-harnesses", "Full-stress harness and separate analytical incentive/stationarity models, not one validated ESS model."),
    _feature("circular-resources", "0.14", "Circular material/energy and whole-worker accounting",
             ["institutional_lab.circular_resources", "institutional_lab.circular_recruitment"], "circular-worlds", "Explicit physical plans coupled to recruitment; optional funded governance extension."),
    _feature("funded-governance", "0.16", "Funded governance and headroom",
             ["institutional_lab.circular_recruitment", "institutional_lab.circular_resources"], "circular-worlds", "Governance labor/food commitments are explicit; heldout harness remains a separate research component."),
    _feature("institutional-mechanisms", "0.17", "Claims, financing, executive control and household exit",
             ["institutional_lab.institutional_mechanisms", "institutional_lab.claims_finance", "institutional_lab.household_migration"], "bounded-mechanisms", "Restricted three-jurisdiction fixed-cooperation model. See compatibility rules."),
    _feature("original-person-and-exit-restrictions", "0.18", "Original-person actions and funded exit restrictions",
             ["institutional_lab.institutional_mechanisms", "institutional_lab.household_migration", "institutional_lab.claims_finance"], "bounded-mechanisms", "Optional actor authorization and real food/worker-funded restrictions; not a validated unrestricted integrated society."),
    _feature("integrated-society", "0.19", "Interacting conflict, resistance, inherited traits, ecology and institutions",
             ["institutional_lab.integrated_society", "institutional_lab.integrated_ledger", "institutional_lab.integrated_runner"], "integrated-world",
             "Opt-in rich Python world with post-politics cash settlement, unified authority, fiscal feedback, mating/trait transmission and funded migration/resource controls. Synthetic research integration, not human calibration or an ESS proof."),
    _feature("empirical-demography", "0.20", "Sourced expected-cohort demography and optional descriptive fertility fit",
             ["institutional_lab.empirical_demography", "institutional_lab.demographic_calibration"], "empirical-components",
             "Separate fixed-period no-migration expected-cohort projection; provisional U.S. national scope. Default table forcing, optional three-coefficient 2024 age-rate curve. The retained curve loses to persistence in already-inspected 2025 retrospective assessment; no integrated society calibration."),
    _feature("empirical-household-income", "0.21", "Separate migration, household and income baseline",
             ["institutional_lab.empirical_society", "institutional_lab.empirical_households", "institutional_lab.empirical_household_joint", "institutional_lab.empirical_economics"], "empirical-components",
             "Signed migration in demographic projection; ACS household/income marginals and measured household-weighted PUMS joint. Optional closure is static reweighting, not physical household reconstruction. Weighting discrepancies and unfavorable income/population checks retained; no integrated society coupling."),
    _feature("empirical-labor", "0.22", "Independent CPS monthly E/U/N transitions",
             ["institutional_lab.empirical_labor"], "empirical-components",
             "Training-only 2022–2023 constant transition matrix and explicit external scope accounting. Loses all five reported aggregate 2024 comparisons; conditional reconstruction is not forecasting. CPS is not joined to ACS households or demographic age states."),
    _feature("empirical-exit-discipline", "0.23", "Savings-capacity bounds and conditional three-jurisdiction exit discipline",
             ["institutional_lab.empirical_exit_capacity", "institutional_lab.empirical_exit_game"], "empirical-components",
             "SHED adult emergency-savings capacity bounds plus explicit relocation/response scenarios. Not measured migration, household liquidity, or a fitted causal regime effect. Unknown response permits zero exit; Lean proves conditional finite-resident incentive bounds, not refinement of the expected-mass runtime."),
    _feature("ruler-preference-frontier", "0.24", "Conditional private and social preference incentive limits",
             ["institutional_lab.ruler_preferences"], "empirical-components",
             "Exact owner/executive exposure thresholds, bounded-preference guarantees and finite-deterrence limits; preferences are structural, not fitted biological or ethnic traits. Exit-dependent utility may reverse discipline. No whole-society validity or equilibrium-refinement claim."),
    _feature("credible-executive-enforcement", "0.25", "Conditional enforcement subgame and opt-in executive authority bridge",
             ["institutional_lab.enforcement_game", "institutional_lab.enforcement_bridge"], "integrated-world",
             "Exact three-action executor Nash/SPE and opt-in funded refusal, lawful transfer or capture using existing actors. Both legacy executive sanction paths gated; remaining taxes, borders and force technology are conditional. No whole-world equilibrium or evolutionary stability claim."),
    _feature("security-coalition-enforcement", "0.26", "Independent funded security participation and coordination multiplicity",
             ["institutional_lab.coalition_enforcement_game", "institutional_lab.coalition_enforcement_bridge"], "integrated-world",
             "Two to three existing actors choose refusal, lawful support or capture support; own costs, no pooled funding or seizures. All pure continuation equilibria and restricted SPE exposed, including no-pure gaps and strict coordination multiplicity. Selection is a scenario assumption, not solved bargaining or ESS."),
]

_BUNDLES = [
    dict(id="reference", support="separate_models", description="Reference kernels and standalone analytical or behavioral models; not all dynamically coupled."),
    dict(id="evolving-worlds", support="configuration_dependent", description="Earlier layered Python world families; use their own configuration checks and tests."),
    dict(id="circular-worlds", support="configuration_dependent", description="Circular resource/recruitment adapter with optional funded governance."),
    dict(id="bounded-mechanisms", support="restricted_combination", description="Preserved v17/v18 bounded mechanism implementation; its historical hard exclusions remain enforced."),
    dict(id="integrated-world", support="explicit_interaction_contract", description="IntegratedSocietyWorld composes rich inherited layers and new institutional adapters with a published phase/accounting contract."),
    dict(id="empirical-components", support="separate_sourced_component", description="Separate demographic/migration and household/income baseline plus independent CPS labor runtime with explicit sourced inputs; CPS is not joined to ACS/demographic age states. Not coupled to historical or integrated society engines."),
    dict(id="research-harnesses", support="guarded_source_workflows", description="Frozen experiment designs and historical study harnesses are not automatically rerun by discovery."),
]

_RULES = [
    dict(id="latest-excludes-conflict", status="incompatible", features=["institutional-mechanisms", "conflict", "resistance", "social-genetics"],
         source="institutional_lab/institutional_mechanisms.py:_initialize_mechanisms",
         reason="The preserved v17/v18 InstitutionalMechanismWorld rejects enabled conflict, resistance and social-genetic layers. Use the separate v0.19 IntegratedSocietyWorld for declared interacting contracts; legacy results do not transfer automatically."),
    dict(id="latest-fixed-cooperation", status="incompatible", features=["institutional-mechanisms", "coevolution"],
         source="institutional_lab/institutional_mechanisms.py:_initialize_mechanisms",
         reason="Nonzero genetic strength, cultural learning/mutation and non-C cultures are rejected; private-defection revenue attribution is not implemented."),
    dict(id="latest-no-legacy-copying", status="restricted", features=["institutional-mechanisms", "societies"],
         source="institutional_lab/institutional_mechanisms.py:_initialize_mechanisms",
         reason="Legacy exit_probability, institutional learning/mutation and monitoring_cost must be zero; the separate new household-exit mechanism is retained."),
    dict(id="latest-birth-and-topology", status="restricted", features=["institutional-mechanisms", "reproductive-ecology"],
         source="institutional_lab/institutional_mechanisms.py:_initialize_mechanisms",
         reason="Requires exactly three one-site jurisdictions, funded governance, reproduction cost 4, zero investment endowment/bond maintenance/reserve, and one pair per parent."),
    dict(id="integrated-scope", status="conditional_integration", features=["integrated-society"],
         source="docs/INTEGRATED_SOCIETY.md",
         reason="Three jurisdictions/one physical site each; actual treasury cash is not profit; conservative current-buffer admission; default public planner and explicit private plans; no full native implementation, empirical calibration or whole-program Lean proof."),
    dict(id="empirical-demography-not-society-coupling", status="unsupported_coupling", features=["empirical-demography", "integrated-society", "institutional-mechanisms", "reproductive-ecology"],
         source="docs/EMPIRICAL_DEMOGRAPHY.md",
         reason="Sourced marginal birth/death schedules operate only in a separate expected-cohort component. No pairing, food/cash, starvation, genome, ethnicity or institutional causal calibration; attaching legacy demographic gates would change the observation contract and can double-count mortality. Historical defaults and exclusions remain unchanged."),
    dict(id="empirical-components-not-causal-society", status="unsupported_coupling", features=["empirical-household-income", "empirical-labor", "empirical-demography", "integrated-society"],
         source="docs/EMPIRICAL_SOCIETY.md",
         reason="Causal whole-society validity remains false. CPS is not joined to ACS households or demographic age states; household-weighted joints do not establish person-weighted microstates. No empirical component calibrates the synthetic integrated engine's causal mechanisms."),
    dict(id="native-scope", status="separate_component", features=["native-pufferlib", "resource-reference"],
         source="native/README.md",
         reason="Native PufferLib implements only mine-only two-jurisdiction accounting, not harvesting, construction, demographics or the full Python/v18 world."),
    dict(id="evidence-layers", status="separate_component", features=["empirical", "formal"],
         source="README.md",
         reason="Observed benchmarks and the bounded demographic rate fit are not whole-society calibration; conditional Lean results are not whole-program refinement or political ESS validation."),
]

_COMPONENTS = [
    dict(id="native-pufferlib", introduced_in="0.1", paths=["native/institutional.h", "native/check.sh", "native/check_backend.sh"],
         scope="Pinned PufferLib API integration for bounded mine-only core; full backend check also needs external raylib."),
    dict(id="native-learning", introduced_in="0.2", paths=["native/train_tabular.py", "native/train_bridge.c", "native/test_training.py"],
         scope="Centralized joint-action tabular Q-learning, not PPO, decentralized learning or a learned government."),
    dict(id="empirical", introduced_in="0.1", paths=["empirical/analyze.py", "empirical/v07/benchmark.py", "empirical/v11/benchmark.py", "empirical/v18_exit_validation/validate.py"],
         scope="Separate observed-data arithmetic/benchmarks; no implied full-model empirical validation."),
    dict(id="demographic-source-workspace", introduced_in="0.20", paths=["empirical/v20/source_data.py", "empirical/v20/source_manifest.json", "empirical/v20/calibrate.py", "empirical/v20/CALIBRATION_SCOPE.md", "empirical/v20/PARAMETER_REGISTRY.json"],
         scope="Retained source snapshots, extraction, restricted fit and retrospective assessment. Source files are not wheel data; installed CLI accepts an explicitly supplied source directory or serialized profile. Profile checksums establish integrity, not source authentication."),
    dict(id="household-income-source-workspace", introduced_in="0.21", paths=["empirical/v21/ingest.py", "empirical/v21/manifest.json", "empirical/v21/pums/verify.py", "docs/EMPIRICAL_SOCIETY.md"],
         scope="Retained official marginals and household-weighted joint with offline verification. Large raw PUMS ZIP is external; derivative checks do not re-extract it. Standalone source command: python -m institutional_lab.empirical_society."),
    dict(id="labor-source-workspace", introduced_in="0.22", paths=["empirical/v22/evaluate.py", "empirical/v22/fetch_sources.py", "empirical/v22/manifest.json", "empirical/v22/README.md"],
         scope="Retained revised-vintage CPS observations, training fit and unfavorable retrospective comparisons. Standalone source command: python -m empirical.v22.evaluate; not a new legacy-CLI subcommand."),
    dict(id="formal", introduced_in="0.1", paths=["lean/check.sh", "formal_boundaries/check.sh"],
         scope="Conditional accounting/incentive and limit theorems with separate Lean verification."),
    dict(id="v15-resource-holdout", introduced_in="0.15", paths=["history/frozen/institutional_lab_v15/validation/v15_resource_holdout/runner.py"],
         scope="Historical resource-envelope harness reference; not automatically an active port or a new study. Consult history inventory for its restored location/status."),
    dict(id="exit-discipline-source-workspace", introduced_in="0.23", paths=["empirical/v23/manifest.json", "empirical/v23/README.md", "docs/v23/EXIT_DISCIPLINE_PROTOCOL.md", "lean/ExitDiscipline.lean"],
         scope="Transparent official-table transcription, rounding bounds, frozen scenario witnesses and sensitivity grid. Source hash integrity is not transcription verification. No political PufferLib training or whole-society validation."),
    dict(id="ruler-preference-formal-workspace", introduced_in="0.24", paths=["lean/BiasedRuler.lean", "docs/BIASED_RULER_FORMAL_SCOPE.md", "docs/RULER_PREFERENCE_FRONTIER.md", "docs/RULER_BIAS_EVIDENCE.md"],
         scope="Conditional exact utility comparisons and audited Lean lemmas; an application of established incentive/agency logic, not a newly identified universal biological impossibility result."),
    dict(id="credible-enforcement-formal-workspace", introduced_in="0.25", paths=["lean/CredibleEnforcement.lean", "docs/CREDIBLE_ENFORCEMENT_FORMAL_SCOPE.md", "docs/ENDOGENOUS_ENFORCEMENT_EVIDENCE.md", "validation/enforcement_game/README.md"],
         scope="Exact finite two-stage pure-strategy Nash/SPE with refusal, lawful execution and capture. Existing-society bridge solves conditional executor response only, not ruler/coalition equilibrium, mixed equilibrium or ESS."),
    dict(id="coalition-enforcement-formal-workspace", introduced_in="0.26", paths=["lean/CoalitionEnforcement.lean", "docs/COALITION_ENFORCEMENT.md", "validation/coalition_enforcement/frozen_inputs.json"],
         scope="Finite simultaneous participation and two-history pure SPE; strict cooperation/refusal equilibria can support opposite ruler behavior in the same game. Joint-deviation diagnostics have explicit no-transfer/all-members-strict limits, not general coalition-proofness or evolutionary stability."),
]


def catalog():
    """Return independently mutable metadata; performs no filesystem/network work."""
    return deepcopy(dict(schema="institutional-lab/capabilities/v1", current_version=__version__,
                         execution="metadata_only", features=_FEATURES, bundles=_BUNDLES,
                         compatibility=_RULES, source_components=_COMPONENTS,
                         distribution_note="Python package installation exposes institutional_lab, including the empirical-demography CLI with user-supplied profile inputs. Empirical source data are not bundled. Household/income and CPS assessment workflows use standalone source commands, not new legacy-CLI subcommands. Standalone native, empirical-source, formal and research workflows require the source monorepo; a wheel is not the complete research workspace."))


def format_catalog(value=None):
    """Readable summary that keeps availability and composition limitations visible."""
    value = catalog() if value is None else value
    lines = [f"Institutional Lab capabilities (current Python {value['current_version']})",
             "Discovery only: no simulation, training or heldout study is executed.", ""]
    for row in value["features"]:
        lines.append(f"{row['id']} [since {row['introduced_in']}; {row['bundle']}]: {row['scope']}")
    lines.extend(["", "Compatibility boundaries:"])
    for row in value["compatibility"]:
        lines.append(f"- {row['id']} ({row['status']}): {row['reason']}")
    lines.extend(["", "Separate source components:"])
    for row in value["source_components"]:
        lines.append(f"- {row['id']}: {row['scope']}")
    lines.extend(["", value["distribution_note"]])
    return "\n".join(lines) + "\n"
