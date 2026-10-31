"""Fixed development manifest. Change this file explicitly, never search seeds."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Case:
    name: str
    purpose: str
    ticks: int = 6
    overrides: dict = field(default_factory=dict)
    required: tuple = ()


# Base intentionally permits all inherited mechanisms. No forced event counters,
# old study fixtures, or fabricated income observations are supplied.
BASE = dict(groups_per_society=1, founders_per_group=10, group_capacity=32,
    environment='abundant', initial_food=24, maximum_age=18, maturity=2,
    horizon=12, trace=True, genetic_strength=.4, genetic_mutation=0.,
    trait_mutation=0., social_mutation=0., reproductive_mutation=0.,
    fertility_probability_low=.5, fertility_probability_high=1.,
    status_threshold=100, partnership_limit=2, investment_endowment=2,
    bond_maintenance_cost=1, conflict_enabled=True, resistance_enabled=True,
    social_genetics_enabled=True, reproductive_enabled=True,
    exit_probability=0., institutional_learning=0., institutional_mutation=0.,
    monitoring_cost=0, resource_planning_enabled=False)

CASES = (
    Case('mixed_receipts', 'Private/cooperative harvest, public tax and claims',
         required=('private_harvest', 'cooperative_harvest', 'tax', 'dividend', 'industry')),
    Case('conflict_finite_labor', 'Paid aggression competes with finite industry',
         overrides=dict(raid_probability=1., theft_probability=1., defense_investment=0,
                        casualty_probability=0., defection_temptation=6),
         required=('raid', 'theft', 'conflict_exclusion', 'industry')),
    Case('resistance_turnover', 'Extraction and genuine coalition/controller turnover',
         ticks=8, overrides=dict(resistance_benefit=30., grievance_learning=1.,
                                grievance_decay=0., extraction_cap=4),
         required=('extraction', 'participation', 'coalition', 'turnover', 'repression')),
    Case('plural_birth_inheritance', 'Paid plural bonds, endowed birth and inherited traits',
         overrides=dict(fertility_probability_low=1., fertility_probability_high=1.),
         required=('plural_bond', 'birth', 'endowment', 'all_trait_births')),
    Case('migration_claim_descendant', 'Real observation-based move and origin claims/succession',
         ticks=12, required=('migration', 'cross_site_dividend', 'claim_succession', 'successor_dividend')),
    Case('signals_bias', 'Paid public signals and distinct ideological choice channels',
         overrides=dict(badge_spoof_probability=1., aid_probability=1.,
                        verification_probability=.5, signal_linkage='tight'),
         required=('aid', 'spoof', 'verification', 'social_state_authorization')),
    Case('combined_abundant', 'All-enabled abundance engineering envelope', ticks=8),
    Case('combined_constrained', 'All-enabled constrained engineering envelope', ticks=8,
         overrides=dict(environment='constrained', initial_food=10)),
    Case('combined_scarce', 'All-enabled scarcity engineering envelope', ticks=8,
         overrides=dict(environment='scarce', initial_food=3)),
    Case('ablate_private', 'Cultural/genetic private-defection expression removed', ticks=8,
         overrides=dict(genetic_strength=1.)),
    Case('ablate_conflict', 'Conflict disabled, other enabled channels retained', ticks=8,
         overrides=dict(conflict_enabled=False)),
    Case('ablate_resistance', 'Resistance disabled', ticks=8,
         overrides=dict(resistance_enabled=False)),
    Case('ablate_reproductive_expression', 'No new births or plural capacity/endowment', ticks=8,
         overrides=dict(fertility_probability_low=0., fertility_probability_high=0.,
                        partnership_limit=1, investment_endowment=0)),
    Case('ablate_migration', 'Household migration disabled', ticks=8),
    Case('ablate_social_expression', 'Social allele expression disabled, inheritance retained', ticks=8,
         overrides=dict(social_expression='off')),
)

assert len(CASES) == 15 and all(0 < c.ticks <= 12 for c in CASES)
