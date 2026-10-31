import argparse
import json
from pathlib import Path
from .experiments import portfolio_experiment, matched_policy_sweep, verify_certificate


def main():
    parser = argparse.ArgumentParser(description="Auditable institutional toy experiments")
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("portfolio")
    demo.add_argument("--seed", type=int, default=0)
    demo.add_argument("--output", type=Path)
    sweep = sub.add_parser("sweep")
    sweep.add_argument("--seeds", type=int, default=10)
    sweep.add_argument("--output", type=Path)
    verify = sub.add_parser("verify")
    verify.add_argument("certificate", type=Path)
    society = sub.add_parser("society", help="Synthetic multi-generation shared world")
    society.add_argument("--seed", type=int, default=0)
    society.add_argument("--horizon", type=int, default=60)
    society.add_argument("--migration", action="store_true")
    society.add_argument("--mutation-probability", type=float, default=0.0)
    society.add_argument("--material-weight", type=int, default=2)
    society.add_argument("--output", type=Path)
    paired = sub.add_parser("paired", help="Counterbalanced rule/site assignments")
    paired.add_argument("--seeds", type=int, default=3)
    paired.add_argument("--horizon", type=int, default=60)
    paired.add_argument("--migration", action="store_true")
    paired.add_argument("--material-weight", type=int, default=2)
    paired.add_argument("--output", type=Path)
    accountability = sub.add_parser("accountability", help="Exact diversion incentive grid, not regime collapse")
    accountability.add_argument("--output", type=Path)
    tags = sub.add_parser("tags", help="Independent spatial tag reference model")
    tags.add_argument("--seed", type=int, default=0)
    tags.add_argument("--ticks", type=int, default=1000)
    tags.add_argument("--no-tags", action="store_true")
    tags.add_argument("--random-offspring", action="store_true")
    tags.add_argument("--output", type=Path)
    fairness = sub.add_parser("fairness", help="Conditional cooperation invasion experiments")
    fairness.add_argument("--replicates", type=int, default=200)
    fairness.add_argument("--population", type=int, default=50)
    fairness.add_argument("--max-steps", type=int, default=100000)
    fairness.add_argument("--seed", type=int, default=0)
    fairness.add_argument("--output", type=Path)
    stress = sub.add_parser("stress", help="Resource-funded environmental stress world")
    stress.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    stress.add_argument("--seed", type=int, default=0)
    stress.add_argument("--horizon", type=int, default=30)
    stress.add_argument("--trace", action="store_true")
    stress.add_argument("--output", type=Path)
    conflict = sub.add_parser("conflict", help="Resource-funded interpersonal and intergroup conflict")
    conflict.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    conflict.add_argument("--seed", type=int, default=0)
    conflict.add_argument("--horizon", type=int, default=30)
    conflict.add_argument("--trace", action="store_true")
    conflict.add_argument("--disable-conflict", action="store_true")
    conflict.add_argument("--verification", type=float, default=0.5)
    conflict.add_argument("--output", type=Path)
    strategic = sub.add_parser("strategic", help="Institutional decisions, commitments and adaptive conflict")
    strategic.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    strategic.add_argument("--seed", type=int, default=0)
    strategic.add_argument("--horizon", type=int, default=30)
    strategic.add_argument("--trace", action="store_true")
    strategic.add_argument("--disable-strategic", action="store_true")
    strategic.add_argument("--no-treaties", action="store_true")
    strategic.add_argument("--no-credit", action="store_true")
    strategic.add_argument("--output", type=Path)
    coevolution = sub.add_parser("coevolution", help="Abstract inherited traits and cultural competition")
    coevolution.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    coevolution.add_argument("--seed", type=int, default=0)
    coevolution.add_argument("--horizon", type=int, default=90)
    coevolution.add_argument("--trace", action="store_true")
    coevolution.add_argument("--disable-coevolution", action="store_true")
    coevolution.add_argument("--no-genetic-expression", action="store_true")
    coevolution.add_argument("--signal-linkage", choices=("disabled", "tight", "recombining"), default="disabled")
    coevolution.add_argument("--output", type=Path)
    resistance = sub.add_parser("resistance", help="Costly internal collective action and institutional replacement")
    resistance.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    resistance.add_argument("--seed", type=int, default=0)
    resistance.add_argument("--horizon", type=int, default=60)
    resistance.add_argument("--trace", action="store_true")
    resistance.add_argument("--disable-resistance", action="store_true")
    resistance.add_argument("--output", type=Path)
    social = sub.add_parser("social-genetics", help="Hypothetical inherited social dispositions and institutional expression")
    social.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    social.add_argument("--seed", type=int, default=0)
    social.add_argument("--horizon", type=int, default=60)
    social.add_argument("--trace", action="store_true")
    social.add_argument("--disable-social-genetics", action="store_true")
    social.add_argument("--expression", choices=("off", "individual", "state", "both"), default="both")
    social.add_argument("--assortment", choices=("marker", "kin", "tag"), default="marker")
    social.add_argument("--linkage", choices=("linked", "unlinked"), default="linked")
    social.add_argument("--output", type=Path)
    reproductive = sub.add_parser("reproductive-ecology", help="Abstract mating, parental investment and finite-resource dynamics")
    reproductive.add_argument("--seed", type=int, default=0)
    reproductive.add_argument("--horizon", type=int, default=60)
    reproductive.add_argument("--environment", choices=("abundant", "constrained", "scarce"), default="constrained")
    reproductive.add_argument("--disable-reproductive", action="store_true")
    reproductive.add_argument("--partnership-limit", type=int, choices=(1,2), default=2)
    reproductive.add_argument("--roles", choices=("symmetric", "complementary"), default="symmetric")
    reproductive.add_argument("--initial-minerals", type=int, default=12)
    reproductive.add_argument("--trace", action="store_true")
    reproductive.add_argument("--output", type=Path)
    integrated = sub.add_parser("integrated", help="Run the opt-in interacting society research model")
    integrated.add_argument("--seed", type=int, default=0)
    integrated.add_argument("--ticks", type=int, default=12)
    integrated.add_argument("--environment", choices=("abundant", "constrained", "scarce"))
    integrated.add_argument("--config", type=Path, help="JSON object of explicit IntegratedConfig fields")
    integrated.add_argument("--actions", type=Path, help="JSON list of three institution action announcements")
    from .multilevel import REGIMES
    integrated.add_argument("--regimes", nargs=3, choices=REGIMES)
    integrated.add_argument("--trace", action="store_true")
    integrated.add_argument("--output", type=Path)
    demography = sub.add_parser("empirical-demography", help="Separate sourced expected-cohort projection; not a calibrated society ABM")
    demography.add_argument("--profile", type=Path, default=Path("empirical/v20"),
                            help="Source data directory (table forcing) or serialized profile JSON; default: empirical/v20 in the working directory. Fitted JSON is opt-in.")
    demography.add_argument("--year", type=int,
                            help="Source-directory year (default: 2024); with JSON, must match its stored year")
    demography.add_argument("--months", type=int, default=12, help="Fixed-period no-migration scenario duration, 0..1200 (default: 12)")
    demography.add_argument("--steps-per-year", type=int, choices=(12, 24, 48, 96), default=12,
                            help="Numerical resolution, not empirical uncertainty (default: 12)")
    demography.add_argument("--profile-output", type=Path, help="Export the applied inputs/provenance as checksummed profile JSON")
    demography.add_argument("--output", type=Path, help="Write projection report JSON instead of stdout")
    capabilities = sub.add_parser("capabilities", help="List retained features and compatibility boundaries; no experiment is run")
    capabilities.add_argument("--json", action="store_true", help="Emit machine-readable capability metadata")
    capabilities.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "empirical-demography":
        from . import __version__
        from .empirical_demography import DemographyConfig, load_profile, project_months
        try:
            if not 0 <= args.months <= 1200:
                raise ValueError("--months must be in [0,1200]")
            if args.year is not None and not 1900 <= args.year <= 2200:
                raise ValueError("--year must be in [1900,2200]")
            source = args.profile.resolve()
            if not source.exists():
                raise ValueError("profile input does not exist: " + str(args.profile)
                                 + "; supply --profile with a source directory or serialized JSON (data are not bundled in the wheel)")
            outputs = [path.resolve() for path in (args.output, args.profile_output) if path is not None]
            if len(outputs) == 2 and (outputs[0] == outputs[1] or
                    (outputs[0].exists() and outputs[1].exists() and outputs[0].samefile(outputs[1]))):
                raise ValueError("--output and --profile-output must be different files")
            for target in outputs:
                if target == source or (target.exists() and target.samefile(source)):
                    raise ValueError("output must not overwrite the input profile")
                if source.is_dir() and target.is_relative_to(source):
                    raise ValueError("output must be outside the source-data directory")
            profile = load_profile(source, year=2024 if args.year is None else args.year)
            if args.year is not None and profile.year != args.year:
                raise ValueError("--year must match the serialized profile year")
            config = DemographyConfig(start_date=f"{profile.year}-07-01", steps_per_year=args.steps_per_year)
            value = project_months(profile, months=args.months, config=config)
            exported = profile.to_dict()
            value["profile_payload_sha256"] = exported["payload_sha256"]
            value["software_version"] = __version__
            text = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
            if args.profile_output:
                args.profile_output.parent.mkdir(parents=True, exist_ok=True)
                args.profile_output.write_text(json.dumps(exported, indent=2, sort_keys=True, allow_nan=False) + "\n")
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(text)
            else:
                print(text, end="")
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
            parser.error(str(error))
        return
    if args.command == "capabilities":
        from .capabilities import catalog, format_catalog
        value = catalog()
        text = json.dumps(value, indent=2, sort_keys=True) + "\n" if args.json else format_catalog(value)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text)
        else:
            print(text, end="")
        return
    if args.command == "integrated":
        from .integrated_runner import run_integrated
        try:
            overrides = json.loads(args.config.read_text()) if args.config else {}
            if type(overrides) is not dict:
                raise ValueError("--config must contain a JSON object")
            if args.environment is not None:
                overrides["environment"] = args.environment
            if args.trace:
                overrides["trace"] = True
            from .multilevel import REGIMES
            actions = json.loads(args.actions.read_text()) if args.actions else None
            value = run_integrated(args.seed, args.ticks, overrides,
                                   regimes=args.regimes or REGIMES, actions=actions)
        except (OSError, ValueError, TypeError) as error:
            parser.error(str(error))
        text = json.dumps(value, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text)
        else:
            print(text, end="")
        return
    if args.command == "verify":
        verify_certificate(json.loads(args.certificate.read_text()))
        print("Certificate replay verified")
        return
    if args.command in ("sweep", "paired") and args.seeds < 1:
        parser.error("--seeds must be positive")
    if args.command == "social-genetics":
        from .social_genetics import SocialGeneticsConfig, run
        if args.seed < 0 or args.horizon < 1:
            parser.error("social-genetics requires seed >= 0 and horizon >= 1")
        value = run(seed=args.seed, config=SocialGeneticsConfig(environment=args.environment,
                    horizon=args.horizon, trace=args.trace,
                    social_genetics_enabled=not args.disable_social_genetics,
                    social_expression=args.expression, social_assortment=args.assortment,
                    social_linkage=args.linkage))
    elif args.command == "resistance":
        from .resistance import ResistanceConfig, run
        if args.seed < 0 or args.horizon < 1:
            parser.error("resistance requires seed >= 0 and horizon >= 1")
        value = run(seed=args.seed, config=ResistanceConfig(environment=args.environment,
                    horizon=args.horizon, trace=args.trace,
                    resistance_enabled=not args.disable_resistance))
    elif args.command == "reproductive-ecology":
        from .reproductive_ecology import ReproductiveConfig, run
        if args.seed < 0 or args.horizon < 1 or args.initial_minerals < 0:
            parser.error("reproductive-ecology requires seed >= 0, horizon >= 1, minerals >= 0")
        value = run(seed=args.seed, config=ReproductiveConfig(environment=args.environment,
            horizon=args.horizon, trace=args.trace, reproductive_enabled=not args.disable_reproductive,
            partnership_limit=args.partnership_limit, initial_minerals=args.initial_minerals, reproductive_roles=args.roles))
    elif args.command == "coevolution":
        from .coevolution import CoevolutionConfig, run
        if args.seed < 0 or args.horizon < 1:
            parser.error("coevolution requires seed >= 0 and horizon >= 1")
        options = dict(environment=args.environment, horizon=args.horizon, trace=args.trace,
                       coevolution_enabled=not args.disable_coevolution,
                       signal_linkage=args.signal_linkage)
        if args.no_genetic_expression:
            options['trait_genetic_weight'] = 0.
        value = run(seed=args.seed, config=CoevolutionConfig(**options))
    elif args.command == "strategic":
        from .strategic import StrategicConfig, run
        if args.seed < 0 or args.horizon < 1:
            parser.error("strategic requires seed >= 0 and horizon >= 1")
        value = run(seed=args.seed, config=StrategicConfig(environment=args.environment,
                    horizon=args.horizon, trace=args.trace,
                    strategic_enabled=not args.disable_strategic,
                    treaty_mode="none" if args.no_treaties else "escrow",
                    credit_enabled=not args.no_credit))
    elif args.command == "conflict":
        from .conflict import ConflictConfig, run
        if args.seed < 0 or args.horizon < 1 or not 0 <= args.verification <= 1:
            parser.error("conflict requires seed >= 0, horizon >= 1 and verification in [0,1]")
        value = run(seed=args.seed, config=ConflictConfig(environment=args.environment,
                    horizon=args.horizon, trace=args.trace,
                    conflict_enabled=not args.disable_conflict,
                    verification_probability=args.verification))
    elif args.command == "stress":
        from .multilevel import StressConfig, run
        if args.seed < 0 or args.horizon < 1:
            parser.error("stress requires seed >= 0 and horizon >= 1")
        value = run(seed=args.seed, config=StressConfig(environment=args.environment,
                    horizon=args.horizon, trace=args.trace))
    elif args.command == "fairness":
        from .fairness import experiment_suite
        if args.replicates < 1 or args.population < 4 or args.max_steps < 1 or args.seed < 0:
            parser.error("require replicates >= 1, population >= 4, max-steps >= 1, seed >= 0")
        value = experiment_suite(replicates=args.replicates, population=args.population,
                                 max_steps=args.max_steps, seed=args.seed)
    elif args.command == "accountability":
        from .accountability import accountability_experiment
        value = accountability_experiment()
    elif args.command == "tags":
        from .tag_baseline import Parameters, run
        if args.ticks < 1:
            parser.error("--ticks must be positive")
        value = run(args.seed, args.ticks,
                    Parameters(tags=not args.no_tags, local_offspring=not args.random_offspring),
                    tail=min(100, args.ticks))
    elif args.command == "society":
        from .societies import run_experiment
        value = run_experiment(args.seed, args.horizon, migration=args.migration,
                               mutation_probability=args.mutation_probability,
                               material_weight=args.material_weight)
    elif args.command == "paired":
        from .societies import paired_experiments
        value = paired_experiments(range(args.seeds), args.horizon, migration=args.migration,
                                  material_weight=args.material_weight)
    else:
        value = portfolio_experiment(args.seed) if args.command == "portfolio" else matched_policy_sweep(range(args.seeds))
    text = json.dumps(value, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
