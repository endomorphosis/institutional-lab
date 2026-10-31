"""Reporting-only initial-population ancestry boundary; no demographic changes."""
import pickle
import unittest
from copy import deepcopy
from institutional_lab.coevolution import CoevolutionWorld
from tests.test_circular_recruitment import make_world


def snapshot(w):
    # Frozen technology contains an unpickleable mappingproxy; retain its
    # identity and full representation while pickling all other world/RNG state.
    values=dict(w.__dict__)
    values['technology']=(id(w.technology),repr(w.technology))
    return pickle.dumps(values)


class CircularLineageReportingTests(unittest.TestCase):
    def test_standard_founders_exact_legacy_output_and_nonmutation(self):
        w=make_world(fertility_probability_low=1,fertility_probability_high=1)
        for _ in range(4):
            before=snapshot(w)
            self.assertEqual(w._lineage_success(),CoevolutionWorld._lineage_success(w))
            self.assertEqual(before,snapshot(w))
            w.step()

    def test_initial_related_child_is_separate_boundary_root(self):
        w=make_world()
        # Parent IDs intentionally follow the related initial juvenile.
        w.people[0].parents=(1,2)
        before=snapshot(w)
        rows=w._lineage_success()
        self.assertTrue(all(r['descendant_share']==0 for r in rows))
        self.assertEqual(before,snapshot(w))
        self.assertEqual(w.people[0].parents,(1,2))
        self.assertTrue(w.close_kin(0,1))

    def test_post_initial_births_topological_with_reverse_id_order(self):
        w=make_world(fertility_probability_low=1,fertility_probability_high=1)
        w.step()
        expected=w._lineage_success()
        self.assertTrue(any(r['descendant_share']>0 for r in expected))
        w.people=dict(reversed(list(w.people.items())))
        before=snapshot(w)
        actual=w._lineage_success()
        self.assertEqual(expected,actual)
        self.assertEqual(before,snapshot(w))

    def test_descendants_of_initial_relative_do_not_double_count_ancestors(self):
        w=make_world()
        w.people[0].parents=(1,2)
        # Reporting isolation: synthetic post-boundary child, no stepping or
        # claim to demographic state validity; ancestry must be .5 roots0,3.
        child=deepcopy(w.people[0]);child.pid=999;child.parents=(0,3)
        w.people[999]=child
        rows={r['pid']:r for r in w._lineage_success()}
        self.assertEqual(rows[0]['descendant_share'],.5)
        self.assertEqual(rows[3]['descendant_share'],.5)
        self.assertEqual(rows[1]['descendant_share'],0)
        self.assertEqual(rows[2]['descendant_share'],0)

    def test_full_report_related_initial_people_read_only(self):
        w=make_world(social_genetics_enabled=True,coevolution_enabled=True)
        w.people[0].parents=(1,2)
        before=snapshot(w)
        report=w.report()
        self.assertEqual(report['lineage_ancestry_boundary']['schema'],'initial-population-pedigree-shares/v1')
        self.assertEqual(len(report['lineage_success']),len(w.initial_genomes))
        self.assertEqual(before,snapshot(w))

    def test_missing_parent_rejected_without_mutation(self):
        w=make_world();w.people[0].parents=(1,999)
        before=snapshot(w)
        with self.assertRaisesRegex(ValueError,'parent missing'):w._lineage_success()
        self.assertEqual(before,snapshot(w))

    def test_cycle_among_initial_people_not_hidden_by_root_boundary(self):
        w=make_world();w.people[0].parents=(1,2);w.people[1].parents=(0,3)
        with self.assertRaisesRegex(ValueError,'cycle'):w._lineage_success()

    def test_post_initial_parentless_or_duplicate_parents_rejected(self):
        w=make_world();child=deepcopy(w.people[0]);child.pid=999;w.people[999]=child
        with self.assertRaisesRegex(ValueError,'post-initial'):w._lineage_success()
        child.parents=(0,0)
        with self.assertRaisesRegex(ValueError,'distinct'):w._lineage_success()


if __name__=='__main__':unittest.main()
