import unittest
from datetime import date
from empirical.residential_mobility.world_observer import WorldObserver, Placement
from empirical.residential_mobility.observe import Residence, DOMESTIC, observe_year_apart, aggregate_observations
from institutional_lab.integrated_society import IntegratedSocietyWorld

class WorldObserverTests(unittest.TestCase):
    def setUp(self):
        self.world = IntegratedSocietyWorld(seed=4)
        self.observer = WorldObserver(self.world, namespace='replicate-4')
        self.births = {pid:date(1990,1,1) for pid,p in self.world.people.items() if p.alive}
        self.places = {pid:Placement(p.society, Residence(DOMESTIC, f'home-{pid}', 'county', 'state')) for pid,p in self.world.people.items() if p.alive}
    def capture(self, day=date(2023,1,1)):
        return self.observer.capture(day, birth_dates=self.births, placements=self.places)
    def test_roster_round_trip_and_coverage_block(self):
        first=self.capture()
        self.world.tick += 1; self.world.phase_events.append(dict(tick=self.world.tick,phase='final_audit'))
        second=self.capture(date(2024,1,1))
        report=observe_year_apart(first,second)
        self.assertEqual(report['counted_person_observations'],len(self.births))
        self.assertEqual(sum(row['same_house'] for row in report['counts'].values()),len(self.births))
        result=aggregate_observations([(first,second)],benchmark_use='unknown')
        self.assertIsNone(result['evaluator_payload'])
        self.assertIn('household-only coverage does not match ACS',result['export_blockers'])
    def test_unknown_birth_not_model_age(self):
        pid=next(iter(self.births)); self.births[pid]=None
        self.assertIsNone(self.capture().residents[0].birth_date)
    def test_missing_metadata_atomic(self):
        self.places.pop(next(iter(self.places)))
        with self.assertRaises(ValueError): self.capture()
        self.assertEqual(self.observer.captures,())
    def test_stale_migration_placement(self):
        pid=next(iter(self.places)); self.world.people[pid].society=(self.world.people[pid].society+1)%3
        with self.assertRaisesRegex(ValueError,'current society'): self.capture()
    def test_birth_date_consistency_atomic(self):
        self.capture(); self.world.tick += 1; self.world.phase_events.append(dict(tick=self.world.tick,phase='final_audit'))
        self.births[next(iter(self.births))]=date(1991,1,1)
        with self.assertRaisesRegex(ValueError,'birth date changed'): self.capture(date(2024,1,1))
        self.assertEqual(len(self.observer.captures),1)
    def test_tick_and_date_advance(self):
        self.capture()
        with self.assertRaises(ValueError): self.capture(date(2024,1,1))
        self.world.tick += 1; self.world.phase_events.append(dict(tick=self.world.tick,phase='final_audit'))
        with self.assertRaises(ValueError): self.capture()
    def test_mid_step_rejected(self):
        self.world._integrated_in_step=True
        with self.assertRaises(ValueError): self.capture()
    def test_dead_people_not_current_universe(self):
        pid=next(iter(self.births)); self.world.people[pid].alive=False
        self.births.pop(pid); self.places.pop(pid)
        self.assertEqual(len(self.capture().residents),len(self.births))
    def test_failed_step_rejected(self):
        def fail(): raise RuntimeError('injected settlement failure')
        self.world._tax_and_settle=fail
        with self.assertRaises(RuntimeError): self.world.step()
        with self.assertRaisesRegex(ValueError,'successful final audit'): self.capture()
        self.assertEqual(self.observer.captures,())
    def test_failure_before_tick_advance_rejected(self):
        def fail(): raise RuntimeError('injected opening failure')
        self.world.check=fail
        with self.assertRaises(RuntimeError): self.world.step()
        self.assertEqual(self.world.tick,0)
        with self.assertRaises(ValueError): self.capture()
    def test_invalid_construction(self):
        with self.assertRaises(ValueError): WorldObserver(object(),namespace='r')
        with self.assertRaises(ValueError): WorldObserver(self.world,namespace='')
        with self.assertRaises(ValueError): Placement(True, Residence(None))
    def test_world_step_does_not_infer_new_metadata(self):
        self.capture(); self.world.step()
        # Real step's deaths/births require explicit caller updates, not guesses.
        alive={pid:p for pid,p in self.world.people.items() if p.alive}
        births={pid:self.births.get(pid) for pid in alive}
        places={pid:Placement(p.society,Residence(None)) for pid,p in alive.items()}
        snap=self.observer.capture(date(2023,2,1),birth_dates=births,placements=places)
        self.assertEqual(len(snap.residents),len(alive))
        self.assertEqual(self.observer.captures[-1][0],self.world.tick)

if __name__=='__main__': unittest.main()
