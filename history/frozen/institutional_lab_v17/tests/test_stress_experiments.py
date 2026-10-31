import unittest
from institutional_lab.stress_experiments import paired_summary, conditions, regime_rotations, summarize_runs


class PairSummaryTests(unittest.TestCase):
    def sample_rows(self):
        return [dict(condition_id='c00',seed=seed,rotation=rotation,
            initial_state_hash=str(seed),regime_metrics={r:{'population':v+rotation}
              for r,v in zip(regime_rotations()[0],(10,12,8))})
            for seed in range(2) for rotation in range(3)]

    def test_seed_not_rotation_is_analysis_unit(self):
        summary=summarize_runs(self.sample_rows(),['population'])
        self.assertEqual(len(summary['seed_blocks']),2)
        first=summary['paired_comparisons'][0]
        self.assertEqual(first['seed_blocks'],2)
        self.assertEqual(first['mean_difference'],2)

    def test_missing_rotation_rejected(self):
        with self.assertRaises(ValueError):summarize_runs(self.sample_rows()[:-1],['population'])

    def test_unmatched_world_rejected(self):
        rows=self.sample_rows();rows[0]['initial_state_hash']='wrong'
        with self.assertRaises(ValueError):summarize_runs(rows,['population'])

    def test_missing_metric_preserved(self):
        rows=self.sample_rows();rows[0]['regime_metrics']['resident_vote']['population']=None
        summary=summarize_runs(rows,['population'])
        first=summary['paired_comparisons'][0]
        self.assertEqual(first['seed_blocks'],1)
        self.assertEqual(first['missing_seed_blocks'],1)

    def test_complete_factorial(self):
        cells=conditions()
        self.assertEqual(len(cells),48)
        self.assertEqual(len({tuple(c.values()) for c in cells}),48)
        self.assertEqual({c['genetic_strength'] for c in cells},{0.,.5})

    def test_rotations_counterbalance_positions(self):
        rotations=regime_rotations()
        for position in range(3):
            self.assertEqual(len({r[position] for r in rotations}),3)

    def test_constant(self):
        result=paired_summary([2,2,2])
        self.assertEqual(result['mean_difference'],2)
        self.assertEqual(result['approximate_t95'],[2,2])

    def test_single_not_false_precision(self):
        self.assertIsNone(paired_summary([3])['approximate_t95'])

    def test_symmetric(self):
        result=paired_summary([-1,0,1])
        self.assertEqual(result['mean_difference'],0)
        self.assertAlmostEqual(sum(result['approximate_t95']),0)
        self.assertEqual(result['seed_blocks'],3)

    def test_invalid(self):
        for values in ([],[float('nan')],[float('inf')]):
            with self.assertRaises(ValueError):paired_summary(values)


class StressRunnerIntegrationTests(unittest.TestCase):
    def test_compact_run_keeps_intent_to_treat_and_gene_events(self):
        from institutional_lab.stress_experiments import _factorial_job,conditions
        result=_factorial_job((conditions()[0],0,0,3))
        self.assertEqual(set(result['regime_metrics']),set(regime_rotations()[0]))
        self.assertEqual(result['ledger']['balance'],0)
        self.assertIsNotNone(result['gene_events'])

    def test_allele_challenge_exact_singleton(self):
        from institutional_lab.stress_experiments import _allele_job
        result=_allele_job(('abundant','neo_monarchy',5,1.,1,1.,0,3))
        self.assertEqual(result['initial_mutant_carriers'],1)
        self.assertEqual(result['initial_population'],36)
        self.assertEqual(result['ledger_balance'],0)
        self.assertLessEqual(result['final_mutant_carriers'],result['final_population'])

    def test_institution_challenge_not_rare(self):
        from institutional_lab.stress_experiments import _institution_job
        result=_institution_job(('abundant','neo_monarchy','resident_vote',1.,0.,0,2,3))
        self.assertEqual(len(result['final_regimes']),3)
        self.assertLessEqual(result['challenger_lineage_live_sites'],result['final_live_societies'])
        self.assertEqual(result['ledger_balance'],0)

    def test_pure_control(self):
        from institutional_lab.stress_experiments import _viability_job
        result=_viability_job(('abundant','resident_vote',5,1.,0,0,3))
        self.assertEqual(result['pure_strategy'],'D')
        self.assertEqual(result['ledger_balance'],0)

if __name__=='__main__':unittest.main()
