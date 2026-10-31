import unittest
from unittest.mock import patch
from institutional_lab.viable_invasion_experiments import (
    STRATEGIES,LOCI,DISCOVERY_SEEDS,HELDOUT_SEEDS,strategy_vector,changed_loci,
    diagnostic_design,challenge_design,config_for,profiles,ReproductiveWorld,
    state_digest,apply_institution_intervention,all_strategy_counts,
    trajectory_row,validate_rows,diagnostic_job,challenge_job,step_snapshot,summarize_challenges)
from institutional_lab.multilevel import REGIMES

class ViableInvasionTests(unittest.TestCase):
    def test_full_four_vectors(self):
        self.assertEqual([strategy_vector(s) for s in STRATEGIES],
            [dict(fertility=0,investment=0),dict(fertility=0,investment=1),dict(fertility=1,investment=0),dict(fertility=1,investment=1)])
    def test_bad_vectors(self):
        for value in ('','0','12',None,0):
            with self.assertRaises(ValueError):strategy_vector(value)
    def test_changed_loci(self):
        self.assertEqual(changed_loci('00','10'),('fertility',))
        self.assertEqual(changed_loci('10','01'),LOCI)
        self.assertEqual(changed_loci('11','11'),())
    def test_discovery_grid(self):
        cells=diagnostic_design();self.assertEqual(len(cells),96)
        self.assertEqual(len({c['condition_id'] for c in cells}),96)
        self.assertEqual(len(cells)*len(DISCOVERY_SEEDS),384)
    def test_disjoint_seeds(self):self.assertFalse(set(DISCOVERY_SEEDS)&set(HELDOUT_SEEDS))
    def test_all_directed_joint_changes(self):
        cells=challenge_design([dict(environment='abundant',profile_id=profiles()[0]['profile_id'])])
        joint=cells['joint'];self.assertEqual(len(joint),16)
        edges={(c['resident'],c['challenger']) for c in joint if c['arm']=='mutant'}
        self.assertEqual(edges,{(a,b) for a in STRATEGIES for b in STRATEGIES if a!=b})
        self.assertEqual(len(cells['institutions']),4)
    def test_no_selected_is_no_challenge(self):self.assertEqual(challenge_design([]),dict(joint=[],institutions=[]))
    def test_renewable_only_profile(self):
        for p in profiles():
            c=config_for('abundant',p['profile_id'],72)
            self.assertEqual(c.initial_minerals,0);self.assertEqual(c.reproductive_mutation,0)
    def world(self):return ReproductiveWorld(9011,config_for('abundant',profiles()[0]['profile_id'],72))
    def test_state_hash_pure(self):
        w=self.world();a=state_digest(w);self.assertEqual(a,state_digest(w))
    def test_rng_in_fingerprint(self):
        w=self.world();a=state_digest(w);w.rng.random();self.assertNotEqual(a,state_digest(w))
    def test_cache_in_fingerprint(self):
        w=self.world();a=state_digest(w);w._observed_reserves[0]=100;self.assertNotEqual(a,state_digest(w))
    def test_neutral_preserves_evolved_rules(self):
        w=self.world();w.societies[0]['regime']='resident_vote'
        before=[s['regime'] for s in w.societies];rng=w.rng.getstate()
        result=apply_institution_intervention(w,0)
        self.assertEqual(before,[s['regime'] for s in w.societies]);self.assertEqual(rng,w.rng.getstate());self.assertFalse(result['changed'])
    def test_same_rule_is_no_change(self):
        w=self.world();r=w.societies[0]['regime']
        self.assertFalse(apply_institution_intervention(w,0,r)['changed'])
    def test_only_focal_rule_changes(self):
        w=self.world();before=[s['regime'] for s in w.societies];controller=w.societies[0]['controller']
        result=apply_institution_intervention(w,0,'hereditary')
        self.assertTrue(result['changed']);self.assertEqual(before[1:],[s['regime'] for s in w.societies][1:]);self.assertEqual(controller,w.societies[0]['controller'])
    def test_actual_strategy_census(self):
        w=self.world();counts=all_strategy_counts(w);self.assertEqual(sum(counts.values()),len(w.living()))
    def test_snapshot_adult_deaths(self):
        w=self.world();d=[0,0,0];r=step_snapshot(w,d);self.assertEqual(r['tick'],1);self.assertEqual(r['adult_deaths'],sum(d))
    def test_small_diagnostic_accounting(self):
        cell=next(c for c in diagnostic_design() if c['environment']=='scarce')
        with patch('institutional_lab.viable_invasion_experiments.DIAGNOSTIC_HORIZON',24):row=diagnostic_job((cell,9012))
        self.assertEqual(validate_rows([row])['worlds'],1)
        self.assertEqual(row['history'][-1]['tick'],24)
    def test_failed_prefix_is_not_mutant_loss(self):
        cell=challenge_design([dict(environment='scarce',profile_id=profiles()[0]['profile_id'])])['joint'][1]
        with patch('institutional_lab.viable_invasion_experiments.FOLLOW_UP',1):row=challenge_job((cell,9013,0))
        self.assertNotEqual(row['intervention']['status'],'introduced')
        self.assertNotIn('joint_origin_final_mass',row['metrics'])
        self.assertEqual(validate_rows([row])['worlds'],1)
    def test_invalid_institution_targets(self):
        w=self.world()
        for site,rule in [(True,None),(-1,None),(3,None),(0,'bad')]:
            with self.assertRaises(ValueError):apply_institution_intervention(w,site,rule)

    def fake_paired_rows(self):
        cells=challenge_design([dict(environment='abundant',profile_id=profiles()[0]['profile_id'])])['joint'][:2]
        rows=[]
        for cell in cells:
            for seed in HELDOUT_SEEDS:
                for rotation in range(3):
                    value=int(cell['arm']=='mutant')
                    metrics={k:value for k in ('population','population_time_post','births_post','matured_post',
                        'investment_origin_final_mass','investment_origin_final_adult_mass','investment_origin_mass_time','focal_matured_offspring_post')}
                    rows.append(dict(condition_id=cell['condition_id'],panel='joint',seed=seed,rotation=rotation,
                        pre=dict(actual_incumbent=REGIMES[rotation],focal_pid=seed),
                        intervention=dict(status='introduced'),metrics=metrics))
        return rows,cells
    def test_paired_summary_seed_unit(self):
        rows,cells=self.fake_paired_rows();summary=summarize_challenges(rows,cells)
        self.assertEqual(summary['matched_pairs'],24)
        for result in summary['contrasts']:
            self.assertEqual(result['mean_difference'],1)
    def test_pairing_rejects_hidden_prefix_difference(self):
        rows,cells=self.fake_paired_rows();rows[-1]['pre']['focal_pid']=-1
        with self.assertRaises(RuntimeError):summarize_challenges(rows,cells)
    def test_nonexposure_origin_not_zero(self):
        rows,cells=self.fake_paired_rows()
        for row in rows:
            row['intervention']['status']='not_introduced_nonviable_prefix'
            for key in list(row['metrics']):
                if 'origin' in key:del row['metrics'][key]
        summary=summarize_challenges(rows,cells)
        for result in summary['contrasts']:
            if 'origin' in result['metric']:self.assertIsNone(result['mean_difference'])

if __name__=='__main__':unittest.main()
