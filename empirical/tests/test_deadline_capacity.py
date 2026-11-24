from collections import Counter
from itertools import product
from random import Random
import unittest

from empirical.timed_exit.deadline_capacity import Applicant, identify, witness
from institutional_lab.joint_exit_allocation import analyze, verify


class DeadlineCapacityTests(unittest.TestCase):
    def test_exhaustive_small_instances_against_applicant_first_enumeration(self):
        windows = [(0, 0), (0, 1), (1, 1)]
        ncases = 0
        for ws, losses, capacity in product(product(windows, repeat=3),
                                            product((-1, 2), repeat=3),
                                            product(range(3), repeat=2)):
            applicants = tuple(Applicant(*w, v) for w, v in zip(ws, losses, strict=True))
            # Enumerate choices per applicant instead of scanning offers.
            outcomes = set()
            choices = [(None, *range(start, end+1)) for start, end in ws]
            for ts in product(*choices):
                counts = Counter(t for t in ts if t is not None)
                if all(n <= capacity[t] for t, n in counts.items()):
                    outcomes.add((sum(counts.values()), sum(v for t, v in
                                 zip(ts, losses, strict=True) if t is not None)))
            result = identify(applicants, capacity, 1)
            count = max(n for n, _ in outcomes)
            self.assertEqual(result["maximum_completions"], count)
            for key, filtered in (
                ("all_feasible", [v for _, v in outcomes]),
                ("at_maximum_completions", [v for n, v in outcomes if n == count]),
            ):
                for extreme, target in (("min_loss", min(filtered)), ("max_loss", max(filtered))):
                    row = result[key][extreme]
                    self.assertEqual(row["owner_loss"], target)
                    self.assert_valid(row, applicants, capacity, 1)
                    if key == "at_maximum_completions":
                        self.assertEqual(row["completions"], count)
            self.assert_valid(result["fifo"], applicants, capacity, 1)
            edf = result["earliest_deadline"]
            self.assert_valid(edf, applicants, capacity, 1)
            self.assertEqual(edf["completions"], count)
            ncases += 1
        self.assertEqual(ncases, 1944)

    def assert_valid(self, row, applicants, offers, gain):
        counts, seen = Counter(), set()
        for t, i in row["assignments"]:
            self.assertNotIn(i, seen)
            self.assertTrue(applicants[i].earliest <= t <= applicants[i].latest)
            seen.add(i)
            counts[t] += 1
        self.assertTrue(all(n <= offers[t] for t, n in counts.items()))
        self.assertEqual(row["completions"], len(seen))
        self.assertEqual(row["owner_loss"], sum(applicants[i].owner_loss for i in seen))
        self.assertEqual(row["extraction_minus_restraint"], gain-row["owner_loss"])

    def test_against_certified_flow_on_eight_tick_instances(self):
        rng = Random(62043)
        for _ in range(32):
            slots = tuple(rng.randrange(4) for _ in range(8))
            windows = [sorted((rng.randrange(8), rng.randrange(8))) for _ in range(10)]
            applicants = tuple(Applicant(*w, rng.randrange(-10, 11)) for w in windows)
            graph = [dict(id=str(i), loss=a.owner_loss,
                          destinations=[str(t) for t in range(a.earliest, a.latest+1)])
                     for i, a in enumerate(applicants)]
            capacities = {str(t): n for t, n in enumerate(slots)}
            flow = analyze(graph, capacities)
            self.assertTrue(verify(graph, capacities, flow))
            r = identify(applicants, slots, 0)
            self.assertEqual(r["maximum_completions"], flow["maximum_exit_count"])
            self.assertEqual(r["earliest_deadline"]["completions"], flow["maximum_exit_count"])
            for key, scope in (("at_maximum_completions", flow["frontier"][-1:]),
                               ("all_feasible", flow["frontier"])):
                self.assertEqual(r[key]["min_loss"]["owner_loss"],
                                 min(x["minimum"]["loss"] for x in scope))
                self.assertEqual(r[key]["max_loss"]["owner_loss"],
                                 max(x["maximum"]["loss"] for x in scope))

    def test_paired_timing_and_fifo_divergence(self):
        early, late = (witness()["paired"]["cases"][k] for k in ("early", "late"))
        for case, count, incentive in ((early, 3, -3), (late, 2, 3)):
            self.assertEqual(case["total_offers"], 3)
            self.assertEqual((case["offers"][0], case["offers"][-1]), (0, 0))
            self.assertEqual(case["maximum_completions"], count)
            for row in case["at_maximum_completions"].values():
                self.assertEqual(row["extraction_minus_restraint"], incentive)
            self.assertEqual(case["earliest_deadline"]["completions"], count)
            self.assertEqual(case["earliest_deadline"]["extraction_minus_restraint"], incentive)
            self.assertEqual(case["fifo"]["completions"], 2)
            self.assertEqual(case["fifo"]["extraction_minus_restraint"], 3)
        self.assertNotEqual(early["fifo"]["assignments"], late["fifo"]["assignments"])

    def test_signed_incidence_at_equal_maximum_throughput(self):
        r = witness()["signed_incidence"]
        self.assertEqual(r["maximum_completions"], 1)
        bound = r["at_maximum_completions"]
        self.assertEqual(bound["min_loss"]["extraction_minus_restraint"], 5)
        self.assertEqual(bound["max_loss"]["extraction_minus_restraint"], -2)
        self.assertEqual(r["fifo"], bound["min_loss"])
        self.assertEqual(r["earliest_deadline"], bound["min_loss"])

    def test_empty_single_tick_and_invalid_inputs(self):
        for applicants, slots in (((), (2,)), ((Applicant(0, 0, 3),), (0,))):
            self.assertEqual(identify(applicants, slots, 0)["maximum_completions"], 0)
        self.assertEqual(identify((Applicant(0, 0, 2),)*12, (48,), 1)
                         ["maximum_completions"], 12)
        for a, o, g in (((), (), 0), ((), (49,), 0), ((), (25, 24), 0),
                        ((), (0,)*65, 0), ((), (True,), 0), ((), (0,), False),
                        ((), (1,), -1), ((), (1,), 10**12+1),
                        ((Applicant(0, 1, 3),), (1,), 1),
                        ((Applicant(1, 0, 3),), (1, 1), 1),
                        ((Applicant(0, False, 3),), (1,), 1),
                        ((Applicant(0, 0, True),), (1,), 1),
                        ((Applicant(0, 0, -10**12-1),), (1,), 1),
                        ((Applicant(0, 0, 0),)*13, (1,), 1)):
            with self.subTest(a=a, o=o, g=g), self.assertRaises(ValueError):
                identify(a, o, g)


if __name__ == "__main__":
    unittest.main()
