"""Independent pre-outcome audit: full-state neutrality and endpoint semantics."""
import inspect
import unittest
from types import SimpleNamespace
from institutional_lab.reproductive_ecology import ReproductiveConfig, ReproductiveWorld, REPRODUCTIVE_LOCI
from institutional_lab.recruitment_ecology import RecruitmentConfig, RecruitmentWorld, CohortTracker
from institutional_lab.viable_invasion_experiments import state_digest, _state_value


def normalized(world):
    state=_state_value(vars(world))
    state['config'].pop('bond_reserve_food',None)
    return state

class IndependentRecruitmentAudit(unittest.TestCase):
    def test_only_bond_reserve_expression_is_changed(self):
        legacy=inspect.getsource(ReproductiveWorld._pair_and_reproduce)
        new=inspect.getsource(RecruitmentWorld._pair_and_reproduce)
        self.assertEqual(legacy,new.replace('c.bond_reserve_food+c.bond_maintenance_cost','2+c.bond_maintenance_cost'))

    def test_passive_observer_and_reserve_two_preserve_complete_state(self):
        for maturity,conflict in ((2,False),(4,False),(2,True)):
            kwargs=dict(maturity=maturity,conflict_enabled=conflict,maximum_age=24)
            legacy=ReproductiveWorld(601,ReproductiveConfig(**kwargs))
            world=RecruitmentWorld(601,RecruitmentConfig(**kwargs))
            before=state_digest(world);tracker=CohortTracker(world)
            self.assertEqual(before,state_digest(world))
            self.assertEqual(normalized(legacy),normalized(world))
            for _ in range(10):
                legacy.step();world.step();before=state_digest(world)
                tracker.observe(world);report=tracker.report()
                self.assertEqual(before,state_digest(world))
                self.assertEqual(normalized(legacy),normalized(world))
                report['records'].clear()
                self.assertTrue(tracker.records)

    def test_full_digest_not_just_public_report_detects_rng_change(self):
        world=RecruitmentWorld(610);before=state_digest(world)
        report=world.report();world.reproductive_rng.random()
        self.assertEqual(report,world.report());self.assertNotEqual(before,state_digest(world))

    def test_free_bonds_do_not_waive_birth_funding(self):
        w=RecruitmentWorld(611,RecruitmentConfig(bond_reserve_food=0,
            bond_maintenance_cost=0,fertility_probability_low=1,fertility_probability_high=1))
        for p in w.people.values():
            p.food=0;p.nutrition=2
            w.reproductive_genomes[p.pid]['status_choice']=0
        before=w.inventory();n=len(w.people)
        w._pair_and_reproduce()
        self.assertTrue(w.pairs);self.assertGreater(w.reproductive_metrics['birth_unaffordable'],0)
        self.assertEqual(len(w.people),n);self.assertEqual(w.inventory(),before)
        self.assertEqual(w.outflows['reproduction'],0)

    def test_endowment_transfer_and_two_parent_credit_not_double_birth(self):
        w=RecruitmentWorld(612,RecruitmentConfig(bond_reserve_food=0,
            bond_maintenance_cost=0,fertility_probability_low=1,fertility_probability_high=1))
        for p in w.people.values():
            p.food=30;p.nutrition=2
            w.reproductive_genomes[p.pid].update(status_choice=0,investment=1)
        before=w.inventory();n=len(w.people);offspring=sum(p.offspring for p in w.people.values())
        w._pair_and_reproduce()
        children=[p for p in w.people.values() if p.pid>=n]
        self.assertTrue(children)
        self.assertEqual(before-w.inventory(),len(children)*w.config.reproduction_cost)
        self.assertEqual(sum(p.food for p in children),len(children)*2*w.config.investment_endowment)
        self.assertEqual(sum(p.offspring for p in w.people.values())-offspring,2*len(children))

    def test_competing_death_late_censor_and_same_tick_reproduction(self):
        # Explicit observation-only event fixture, not an ecological simulation.
        from institutional_lab.multilevel import Person
        p=Person(0,0,0,2,0,'C',0,0,())
        w=SimpleNamespace(tick=0,config=SimpleNamespace(reproductive_enabled=True,maturity=2,maximum_age=4),
            people={0:p},reproductive_events=[],reproductive_trait_events=[],conflict_events=[],
            reproductive_genomes={0:dict.fromkeys(REPRODUCTIVE_LOCI,0)},_worked_this_tick=set())
        t=CohortTracker(w)
        def newborn(pid,parents):
            w.people[pid]=Person(pid,0,0,0,0,'C',0,0,parents)
            w.reproductive_genomes[pid]=dict.fromkeys(REPRODUCTIVE_LOCI,0)
            w.reproductive_events.append(dict(event='birth',pid=pid,parents=list(parents),endowment=0))
        w.tick=1;newborn(1,(0,));t.observe(w)
        w.tick=2;w.people[1].age=1;w.people[1].hunger=1;t.observe(w)
        w.tick=3;w.people[1].age=2;w.people[1].hunger=2
        newborn(2,(1,));t.observe(w)
        r={x['pid']:x for x in t.report()['records']}
        self.assertEqual(r[1]['mature_tick'],3)
        self.assertEqual(r[1]['first_reproduction_tick'],3)
        self.assertIsNone(r[1]['first_work_capable_tick'])
        self.assertIsNone(r[1]['first_physiologically_capable_tick'])
        w.tick=4;w.people[1].alive=False;w.people[1].age=3;w.people[1].hunger=3
        w.people[2].age=1;newborn(3,(0,));t.observe(w)
        r={x['pid']:x for x in t.report()['records']}
        self.assertEqual(r[1]['death_cause'],'starvation')
        self.assertEqual(r[1]['endpoint_status']['first_survived_adult_tick'],'competing_death')
        self.assertEqual(r[3]['endpoint_status']['mature_tick'],'right_censored')
        self.assertEqual(r[3]['followup_ticks'],0)
        self.assertEqual(r[0]['endpoint_status']['mature_tick'],'left_truncated')
        w.tick=5;w.people[2].alive=False;w.people[2].age=4;w.people[2].hunger=3;t.observe(w)
        r={x['pid']:x for x in t.report()['records']}
        self.assertEqual(r[2]['death_conditions'],['starvation','maximum_age'])
        self.assertEqual(r[2]['endpoint_status']['mature_tick'],'competing_death')
        from institutional_lab.recruitment_experiments import summarize_cohorts
        w.tick=6;t.observe(w);summary=summarize_cohorts(t.report())
        birth=summary['birth_age_maturity_plus1']
        conditional=summary['conditional_maturity_plus1']
        self.assertEqual(birth['horizon_complete_births'],2)
        self.assertEqual(birth['dead'],2)
        self.assertEqual(birth['horizon_incomplete_births'],1)
        self.assertEqual(conditional['horizon_complete_matured'],1)
        self.assertEqual(conditional['dead'],1)

    def test_attempt_gross_net_and_fed_survival_are_distinct(self):
        from institutional_lab.multilevel import Person
        p=Person(0,0,0,2,0,'C',0,0,(),nutrition=2)
        w=SimpleNamespace(tick=0,config=SimpleNamespace(reproductive_enabled=True,maturity=2,maximum_age=4),
            people={0:p},reproductive_events=[],reproductive_trait_events=[],conflict_events=[],
            reproductive_genomes={0:dict.fromkeys(REPRODUCTIVE_LOCI,0)},_worked_this_tick=set())
        t=CohortTracker(w)
        w.tick=1;p.age=3;w._worked_this_tick={0}
        w.reproductive_events.append(dict(event='harvest',pid=0,amount=1));t.observe(w)
        r=t.report()['records'][0]
        self.assertEqual(r['first_attempted_harvest_tick'],1)
        self.assertEqual(r['first_positive_harvest_tick'],1)
        self.assertIsNone(r['first_net_food_producing_tick'])
        self.assertEqual(r['first_adequately_fed_adult_tick'],1)
        w.tick=2;p.age=4;p.alive=False
        w.reproductive_events.append(dict(event='harvest',pid=0,amount=2));t.observe(w)
        r=t.report()['records'][0]
        self.assertEqual(r['first_net_food_producing_tick'],2)
        self.assertEqual(r['adequately_fed_adult_ticks'],1)
        self.assertEqual(r['death_age_at_tick_start'],3)
        self.assertEqual(r['death_age'],4)

    def test_observer_refuses_duplicate_skipped_or_late_attachment(self):
        w=RecruitmentWorld(613);t=CohortTracker(w)
        with self.assertRaises(ValueError):t.observe(w)
        w.step();w.step()
        with self.assertRaises(ValueError):t.observe(w)
        with self.assertRaises(ValueError):CohortTracker(w)

    def test_transmitted_copies_are_one_per_locus_per_child(self):
        w=RecruitmentWorld(614,RecruitmentConfig(environment='abundant',bond_maintenance_cost=0))
        t=CohortTracker(w)
        for _ in range(8):t.step(w)
        r=t.report();births=r['totals']['births']
        self.assertGreater(births,0)
        self.assertEqual(r['totals']['child_parent_credits'],2*births)
        self.assertEqual(r['totals']['inherited_copies'],dict.fromkeys(REPRODUCTIVE_LOCI,births))
        keys=[(x['child'],x['locus']) for x in r['transmissions']]
        self.assertEqual(len(keys),len(set(keys)))
        for row in r['records']:
            if not row['founder'] and row['first_work_capable_tick'] is not None:
                self.assertGreater(row['first_work_capable_tick'],row['mature_tick'])

if __name__=='__main__':unittest.main()
