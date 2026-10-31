import unittest
from fractions import Fraction
from institutional_lab.reproductive_ecology_experiments import (
    classify_two_strategy_game, resident_advantage, exact_game_assays,
)


class ExactGameTests(unittest.TestCase):
    def test_coordination_has_two_ess(self):
        row = classify_two_strategy_game([[4,0],[0,3]])
        self.assertEqual(row['pure_ess'], [True, True])
        self.assertEqual(row['classification'], 'bistability')
        self.assertFalse(row['interior_ess'])

    def test_mutual_invasion_interior(self):
        row = classify_two_strategy_game([[1,4],[3,2]])
        self.assertEqual(row['pure_ess'], [False,False])
        self.assertEqual(row['strict_first_order_invasion'], [True,True])
        self.assertEqual(row['interior_frequency_strategy_zero'], '1/2')
        self.assertTrue(row['interior_ess'])

    def test_neutral_is_not_ess(self):
        row = classify_two_strategy_game([[2,2],[2,2]])
        self.assertEqual(row['pure_ess'], [False,False])
        self.assertTrue(row['neutral_everywhere'])

    def test_second_condition(self):
        self.assertTrue(classify_two_strategy_game([[2,3],[2,1]])['pure_ess'][0])
        self.assertFalse(classify_two_strategy_game([[2,1],[2,3]])['pure_ess'][0])

    def test_exact_mixture(self):
        self.assertEqual(resident_advantage([[2,3],[2,1]],0,Fraction(1,10)),Fraction(1,5))
        self.assertEqual(resident_advantage([[2,3],[2,1]],1,Fraction(1,10)),Fraction(-9,5))

    def test_reject_inexact_or_bool(self):
        for bad in ([[True,2],[3,4]], [[1.0,2],[3,4]], [[1,2,3],[4,5,6]]):
            with self.assertRaises(ValueError): classify_two_strategy_game(bad)
        for bad in (0,1,-1,True,0.2):
            with self.assertRaises(ValueError): resident_advantage([[1,2],[3,4]],0,bad)

    def test_exhaustive(self):
        self.assertEqual(exact_game_assays()['ordered_resident_checks'],1250)

from institutional_lab.reproductive_ecology_experiments import (
    design, resource_scenarios, _job, validate_accounting, validate_matching,
    origin_metrics, _aggregate_origin_path, summarize, PRIMARY_METRICS,
)
from copy import deepcopy

class ExperimentTests(unittest.TestCase):
    def test_predeclared_sizes(self):
        self.assertEqual({p:len(design(p)) for p in ('individual','kin','roles','bundles','institutions','resources')},
                         {'individual':60,'kin':24,'roles':24,'bundles':24,'institutions':27,'resources':27})
        self.assertEqual(60*8*3+(24+24+24+27+27)*4*3,2952)

    def test_reciprocal_matching_design(self):
        for panel in ('individual','kin','institutions'):
            cells=design(panel);ids={c['condition_id'] for c in cells}
            for cell in cells:
                self.assertIn(cell['environment']+'/'+cell['baseline'],ids)
                if panel!='institutions' and cell['arm']=='rare':
                    self.assertEqual(cell['value'],1-cell['resident_value'])

    def test_assumption_profiles_distinct(self):
        profiles=dict(resource_scenarios())
        self.assertEqual(profiles['renewable_only']['initial_minerals'],0)
        self.assertLess(profiles['strict_upward']['status_threshold'],0)
        self.assertEqual(profiles['free_bonds']['bond_maintenance_cost'],0)
        self.assertEqual(profiles['cheap_exit']['exit_cost'],0)

    def test_no_introduction_is_not_loss(self):
        self.assertTrue(all(v is None for v in origin_metrics([]).values()))

    def test_world_extinction_is_not_fixation(self):
        rows=[dict(tick=0,population=2,origin_mass=1,mature_origin_mass=1,origin_frequency=.5,
                   founder_offspring=0,founder_matured_offspring=0,founder_survivors=1),
              dict(tick=1,population=0,origin_mass=0,mature_origin_mass=0,origin_frequency=None,
                   founder_offspring=0,founder_matured_offspring=0,founder_survivors=0)]
        result=origin_metrics(rows)
        self.assertEqual(result['origin_world_extinction'],1)
        self.assertEqual(result['origin_fixation'],0)
        self.assertIsNone(result['origin_final_frequency'])

    def test_loss_precedes_extinction(self):
        rows=[dict(tick=t,population=n,origin_mass=m,mature_origin_mass=m,origin_frequency=m/n if n else None,
                   founder_offspring=0,founder_matured_offspring=0,founder_survivors=0)
              for t,n,m in ((0,2,1),(1,1,0),(2,0,0))]
        self.assertEqual(origin_metrics(rows)['origin_loss'],1)

    def test_short_jobs_account_and_match(self):
        cells=[c for c in design('individual') if c['environment']=='abundant' and c['locus']=='fertility' and c['resident_value']==0]
        rows=[_job((cell,1009,0,1,2)) for cell in cells]
        self.assertTrue(validate_accounting(rows)['mineral_ledgers_closed'])
        self.assertEqual(validate_matching(rows,cells)['matched_pairs'],1)
        self.assertEqual(rows[0]['pre_intervention_hash'],rows[1]['pre_intervention_hash'])
        self.assertEqual(len(rows[0]['origin_path']),3)
        self.assertEqual(rows[0]['origin_path'][0]['origin_mass'],1)

    def test_accounting_rejects_tamper(self):
        row=_job((design('resources')[0],1009,0,1,1))
        bad=deepcopy(row);bad['mineral_ledger']['remaining']+=1
        with self.assertRaises(RuntimeError):validate_accounting([bad])
        bad=deepcopy(row);bad['ledger']['remaining']+=1
        with self.assertRaises(RuntimeError):validate_accounting([bad])
        bad=deepcopy(row);bad['reproductive_trait_counts']['fertility']['1']+=1
        with self.assertRaises(RuntimeError):validate_accounting([bad])

    def test_institution_uniform_resident_before_intervention(self):
        cells=[c for c in design('institutions') if c['environment']=='abundant' and c['resident_regime']=='neo_monarchy']
        rows=[_job((cell,1009,0,1,1)) for cell in cells]
        self.assertEqual(len({r['pre_intervention_hash'] for r in rows}),1)
        self.assertEqual(validate_matching(rows,cells)['matched_pairs'],2)
        for row in rows:self.assertEqual(row['institution_path'][0]['lineages'],[0,1,2])

    def test_summary_requires_all_rotations(self):
        cell=design('resources')[0]
        row=dict(condition_id=cell['condition_id'],seed=0,rotation=0,metrics={'population':1})
        with self.assertRaises(RuntimeError):summarize([row],[cell],1)

    def test_summary_missing_is_explicit(self):
        cells=[c for c in design('resources') if c['environment']=='abundant'][:2]
        rows=[dict(condition_id=c['condition_id'],seed=seed,rotation=r,
                   metrics={'population':1+int(c['arm']!='neutral'),'origin_final_mass':None})
              for c in cells for seed in range(2) for r in range(3)]
        result=summarize(rows,cells,2)
        contrast=next(c for c in result['paired_comparisons'] if c['metric']=='origin_final_mass')
        self.assertEqual(contrast['missing_seed_blocks'],2)
        self.assertIsNone(contrast['mean_difference'])

    def test_bundle_has_two_marginals_one_joint(self):
        cell=next(c for c in design('bundles') if c['environment']=='abundant' and c['arm']=='rare')
        row=_job((cell,1009,0,1,2))
        self.assertEqual(len(row['marginal_origin_paths']),2)
        self.assertEqual(row['origin_path'][0]['origin_mass'],1)
        for point in row['origin_path']:
            self.assertLessEqual(point['origin_mass'],point['population'])
        self.assertEqual(row['metrics']['initial_cluster_size'],1)

    def test_role_aware_config(self):
        cell=design('roles')[0]
        row=_job((cell,1009,0,1,1))
        self.assertEqual(row['config']['reproductive_roles'],'complementary')
        self.assertIn(row['focal_reproductive_role'],(0,1))

    def test_resource_game_threshold(self):
        from institutional_lab.reproductive_ecology_experiments import restraint_game
        for b in range(4):
            for c in range(4):
                for g in range(4):
                    for p in range(4):
                        matrix=restraint_game(0,b,c,g,p,1)
                        self.assertEqual(classify_two_strategy_game(matrix)['pure_ess'][0],b+p>c+g)

    def test_bundle_joint_zero_can_reassemble(self):
        rows=[dict(tick=t,population=4,origin_mass=m,mature_origin_mass=m,origin_frequency=m/4,
                   component_origin_lost=False,founder_offspring=0,founder_matured_offspring=0,founder_survivors=0)
              for t,m in ((0,1),(1,0),(2,1))]
        self.assertEqual(origin_metrics(rows)['origin_loss'],0)
        self.assertEqual(origin_metrics(rows)['origin_censored'],1)
        rows[-1]['component_origin_lost']=True;rows[-1]['origin_mass']=0
        self.assertEqual(origin_metrics(rows)['origin_loss'],1)

    def test_descriptive_regime_count_not_paired(self):
        cells=[c for c in design('institutions') if c['environment']=='abundant' and c['resident_regime']=='neo_monarchy']
        rows=[dict(condition_id=c['condition_id'],seed=0,rotation=r,introduction_status='introduced',
                   metrics={'population':1,'descriptive_challenger_regime_occupied_sites':3 if c['arm']=='neutral' else 1})
              for c in cells for r in range(3)]
        result=summarize(rows,cells,1)
        self.assertFalse(any(r['metric'].startswith('descriptive_') for r in result['paired_comparisons']))
