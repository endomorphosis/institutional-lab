from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from empirical.chile_sae.benchmark import BINS, OUTCOMES, SOURCE, compute, rows_d, sha


class ChileSaeFirstChoiceTests(unittest.TestCase):
    def test_program_and_rank_semantics(self):
        programs = [(10, 1, 100, 1), (10, 1, 101, 2), (20, 1, 100, 0), (99, 1, 100, 5)]
        choices = [(1, 1, 10, 100, 1, 0), (1, 1, 10, 101, 2, 0),
                   (2, 1, 10, 100, 1, 0), (2, 1, 99, 100, 2, 1),
                   (3, 1, 20, 100, 1, 0), (4, 1, 10, 101, 1, 1),
                   (5, 1, 30, 100, 1, 0), (6, 1, 10, 101, 1, 0),
                   (7, 1, 10, 100, 1, 1), (7, 1, 10, 101, 2, 0)]
        outcomes = [(1, 1, 10, 101), (2, 1, 99, 100), (3, 1, 20, 100),
                    (4, 1, None, None), (5, 1, 90, 100), (6, 1, 10, 101),
                    (7, 1, 10, 101)]
        r = compute(programs, choices, outcomes)
        grid = r["by_first_submitted_congestion"]
        self.assertEqual(grid["positive_over"]["later"], 1)
        self.assertEqual(grid["positive_over"]["continuity_only"], 1)
        self.assertEqual(grid["positive_not_over"]["first"], 2)
        self.assertEqual(grid["no_submitted"]["unassigned"], 1)
        self.assertEqual(grid["zero_vacancies"]["first"], 1)
        self.assertEqual(grid["missing_program"]["destination_unlinked"], 1)
        self.assertEqual(r["choice_rows_missing_a1_key"], 1)
        self.assertEqual(r["first_assignments_above_published_vacancies_positive_parts"], 1)
        self.assertEqual(r["summed_known_program_first_demand_minus_vacancies_positive_parts"], 2)
        self.assertEqual(r["vacancies_at_programs_with_no_first_demand"], 5)

    def test_empty_submitted_is_not_demand(self):
        r = compute([], [], [(1, 0, None, None)])
        self.assertEqual(r["pooled_first_choice_capacity_shortfall"], 0)
        self.assertEqual(r["by_first_submitted_congestion"]["no_submitted"]["unassigned"], 1)

    def test_join_validation(self):
        a, c, d = [(1, 0, 2, 0)], [(1, 0, 1, 2, 1, 0)], [(1, 0, 1, 2)]
        for bad in [(a+a,c,d), (a,c+c,d), (a,c,d+d), (a,c,[]),
                    (a,c,[(1,1,1,2)]), (a,c,[(1,0,None,2)])]:
            with self.assertRaises(ValueError):
                compute(*bad)

    def test_outcome_parser_distinguishes_initial_and_later(self):
        with TemporaryDirectory() as temp:
            p=Path(temp)/"fixture.csv"
            p.write_text("mrun;cod_nivel;rbd_admitido;cod_curso_admitido;rbd_admitido_post_resp\n"
                         "1;0; ; ;20\n2;1;20;100;999\n")
            self.assertEqual(list(rows_d(p)), [(1,0,None,None),(2,1,20,100)])
            p.write_text("mrun;cod_nivel;rbd_admitido;cod_curso_admitido\n1;0; ;2\n")
            with self.assertRaises(ValueError):
                list(rows_d(p))

    def test_checked_receipt_and_closed_grid(self):
        p=Path(__file__).resolve().parents[2]/"validation/chile_sae_first_choice/report.json"
        obj=json.loads(p.read_bytes())
        self.assertEqual(sha(SOURCE), obj["source_sha256"])
        grid=obj["by_first_submitted_congestion"]
        self.assertEqual(set(grid),set(BINS))
        self.assertEqual({o:sum(grid[b][o] for b in BINS) for o in OUTCOMES},obj["outcomes"])
        self.assertEqual(sum(obj["outcomes"].values()),obj["applicants"])
        self.assertEqual(obj["outcomes"]["unassigned"],34444)
        self.assertEqual(obj["outcomes"]["first"],246560)
        self.assertEqual(obj["published_vacancies"],1113257)
        self.assertEqual(obj["summed_known_program_first_demand_minus_vacancies_positive_parts"],173487)
        self.assertEqual(obj["first_assignments_above_published_vacancies_positive_parts"],50)
        self.assertEqual(obj["ministry_graph_comparison"]["first"]["replay_minus_ministry"],-6)
