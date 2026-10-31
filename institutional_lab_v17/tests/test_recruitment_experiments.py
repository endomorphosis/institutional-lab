"""Prospective runner tests use synthetic records, not study outcomes."""
import unittest
from unittest.mock import patch, MagicMock
from institutional_lab.recruitment_experiments import design,config,summarize_cohorts,summarize,legacy_check,SEEDS,HORIZON

class RecruitmentDesignTests(unittest.TestCase):
    def test_complete_bounded_design(self):
        cells=design()
        self.assertEqual(len(cells)*len(SEEDS),384)
        self.assertEqual(len({c['condition_id'] for c in cells}),48)
        self.assertEqual(HORIZON,120)
        self.assertFalse(set(SEEDS)&set(range(100,104)))
        self.assertFalse(set(SEEDS)&set(range(1000,1008)))
        for cell in cells:
            c=config(cell)
            self.assertEqual(c.initial_minerals,0)
            self.assertEqual(c.bond_maintenance_cost,0)
            self.assertEqual(c.maximum_age,24)
            self.assertEqual(c.social_expression,'off')
            self.assertFalse(c.conflict_enabled)
            self.assertFalse(c.resistance_enabled)
            self.assertEqual(c.bond_reserve_food,cell['bond_reserve_food'])
            self.assertEqual(c.maturity,cell['maturity'])

    def test_factorial_contrasts_use_matched_seed_blocks(self):
        rows=[]
        for cell in design():
            for seed in SEEDS:
                rows.append(dict(cell=cell,condition_id=cell['condition_id'],seed=seed,
                    environment=cell['environment'],resident=cell['resident'],
                    metrics=dict(population=cell['bond_reserve_food']*cell['maturity']+seed),
                    cohorts=dict(summary={}),reproductive_metrics={},
                    gate=dict(passed=False,failure_reasons=['population_floor'])))
        with patch('institutional_lab.recruitment_experiments.validate_rows',return_value={}):
            report=summarize(rows)
        contrast=next(c for c in report['contrasts'] if c['kind']=='reserve_by_maturity_interaction')
        self.assertEqual(contrast['metrics']['population']['seed_differences'],[-4]*8)
        self.assertEqual(len(report['cells']),48)
        with self.assertRaises(RuntimeError):summarize(rows[:-1])

    def test_legacy_checker_preserves_integer_dictionary_keys(self):
        # JSON roundtrip would sort keys 10,2 rather than original integer 2,10.
        report={'config':{'bond_reserve_food':2},'counts':{2:1,10:1}}
        legacy=MagicMock()
        legacy.report.return_value={'config':{},'counts':{2:1,10:1}}
        with patch('institutional_lab.recruitment_experiments.run_world',
                   return_value=({},report,{'config':{'bond_reserve_food':2}})), \
             patch('institutional_lab.recruitment_experiments.ReproductiveWorld',return_value=legacy), \
             patch('institutional_lab.recruitment_experiments._state_value',return_value={'config':{}}):
            result=legacy_check(design()[0],0)
        self.assertTrue(result['exact_match'])
        self.assertIn('bond_reserve_food',report['config'])
        self.assertEqual(result['legacy_report_sha256'],result['compatible_report_sha256'])

    def row(self,birth,death=None,mature=None,reproduction=None):
        return dict(founder=False,birth_tick=birth,death_tick=death,mature_tick=mature,
            alive=death is None,adult_ticks_survived=0,work_capable_ticks=0,
            positive_harvest_ticks=0,care_received=0,birth_endowment=0,
            inherited_copies={'fertility':0},first_work_capable_tick=None,
            first_survived_adult_tick=None,first_reproduction_tick=reproduction)

    def test_survival_denominators_and_competing_death(self):
        # One died before maturity, one at maturity+1, one lives, one is late.
        rr=[self.row(1,2),self.row(1,4,3),self.row(1,None,3,5),self.row(9)]
        report=summarize_cohorts(dict(tick=10,maturity=2,records=rr,
            totals=dict(inherited_copies={'fertility':0})))
        birth=report['birth_age_maturity_plus1']
        self.assertEqual((birth['horizon_complete_births'],birth['alive'],birth['horizon_incomplete_births']),(3,1,1))
        mature=report['conditional_maturity_plus1']
        self.assertEqual((mature['horizon_complete_matured'],mature['alive']),(2,1))
        reproduction=report['first_reproduction_tick']
        self.assertEqual((reproduction['observed'],reproduction['competing_death'],reproduction['right_censored']),(1,2,1))
        self.assertEqual(reproduction['birth_to_event_or_exit_person_ticks'],1+3+4+1)

    def test_empty_cohort_does_not_create_survival_rate(self):
        r=summarize_cohorts(dict(tick=10,maturity=2,records=[],totals=dict(inherited_copies={})))
        self.assertIsNone(r['birth_age_maturity_plus3']['survival_fraction'])
        self.assertEqual(r['first_reproduction_tick']['observed'],0)

if __name__=='__main__':unittest.main()
