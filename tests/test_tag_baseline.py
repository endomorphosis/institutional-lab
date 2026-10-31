import unittest
from institutional_lab.tag_baseline import Parameters, TagWorld, run


class TagBaselineTests(unittest.TestCase):
    def test_wraparound(self):
        self.assertEqual(set(TagWorld(Parameters(size=3)).neighbors[0]), {6,3,2,1})

    def test_population_accounting(self):
        w = TagWorld(Parameters(size=7), 17)
        before = 0
        for _ in range(150):
            r = w.step()
            self.assertEqual(r['population'], before+r['immigrants']+r['births']-r['deaths'])
            self.assertLessEqual(r['population'], 49)
            self.assertGreaterEqual(r['population'], 0)
            self.assertEqual(r['population'], sum(g >= 0 for g in w.grid))
            self.assertLessEqual(r['cooperative_interactions'], r['directed_interactions'])
            before = r['population']

    def test_reproducibility(self):
        p = Parameters(size=5)
        self.assertEqual(run(3, 50, p, 10), run(3, 50, p, 10))

    def test_all_variants(self):
        for tags in (True, False):
            for local in (True, False):
                w = TagWorld(Parameters(size=5, tags=tags, local_offspring=local), 2)
                for _ in range(100):
                    w.step()
                    if not tags:
                        self.assertTrue(set(w.grid) <= {-1, 0, 3})
                    else:
                        self.assertTrue(all(-1 <= g < 16 for g in w.grid))

    def test_newborns_do_not_reproduce_immediately(self):
        w = TagWorld(Parameters(size=3, reproduction=1, cost=0, benefit=0,
                                death=0, mutation=0), 1)
        row = w.step()
        self.assertEqual(row['births'], 1)
        self.assertEqual(row['population'], 2)

    def test_newborns_face_mortality(self):
        w = TagWorld(Parameters(size=3, reproduction=1, cost=0, benefit=0,
                                death=1, mutation=0), 1)
        row = w.step()
        self.assertEqual(row['births'], 1)
        self.assertEqual(row['deaths'], 2)
        self.assertEqual(row['population'], 0)

    def test_no_mutation(self):
        for genotype in range(16):
            self.assertEqual(TagWorld(Parameters(mutation=0))._mutate(genotype), genotype)

    def test_certain_mutation(self):
        w = TagWorld(Parameters(mutation=1), 1)
        for genotype in range(16):
            child = w._mutate(genotype)
            self.assertNotEqual(genotype >> 2, child >> 2)
            self.assertEqual((child & 3), (genotype & 3)^3)
        w = TagWorld(Parameters(tags=False, mutation=1))
        self.assertEqual(w._mutate(0), 3)
        self.assertEqual(w._mutate(3), 0)

    def test_invalid_parameters(self):
        for kwargs in ({'size':2}, {'size':3.0}, {'benefit':float('nan')},
                       {'cost':.5}, {'benefit':.5}, {'death':1.01},
                       {'mutation':-1}, {'tags':1}, {'reproduction':False}):
            with self.assertRaises(ValueError):
                Parameters(**kwargs)
        for ticks, tail in ((0,1),(10,11),(1.5,1),(10,0)):
            with self.assertRaises(ValueError):
                run(ticks=ticks, tail=tail)

    def test_no_cooperation_for_defectors(self):
        w = TagWorld(Parameters(size=3, reproduction=0, cost=0, death=0, mutation=0))
        w.grid = [0]*9
        row = w.step()
        self.assertEqual(row['directed_interactions'], 36)
        self.assertEqual(row['cooperative_interactions'], 0)
        self.assertEqual(row['births'], 0)
        self.assertEqual(row['immigrants'], 0)

    def test_cooperation_when_all_help(self):
        w = TagWorld(Parameters(size=3, death=0, mutation=0))
        w.grid = [3]*9
        self.assertEqual(w.step()['cooperation'], 1.)

if __name__ == '__main__':
    unittest.main()
