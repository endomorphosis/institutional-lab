import json
from itertools import product
from pathlib import Path
import unittest

from empirical.parcoursup_reoffer_clock.benchmark import (
    compatible_bounds, parse_landing, parse_wishes, synthetic_witness,
)


def independent_counts(a, b, limit):
    def go(rows, left, count):
        if not rows:
            yield count
            return
        t, *rest = rows
        for j in left:
            if b[j] >= t:
                yield from go(rest, left - {j}, count + (b[j] <= t + limit))
    return list(go(list(a), set(range(len(b))), 0))


class ReofferClockTests(unittest.TestCase):
    def test_strong_closure_is_not_inferred_from_matching_counts(self):
        no = compatible_bounds([0, 1], [2, 3], 2, closed=False)
        self.assertEqual(no, {"status": "unverified_closed_batch"})

    def test_same_observations_permit_opposite_threshold_counts(self):
        w = synthetic_witness()
        self.assertEqual(w["closed_unlinked"]["timely_count_bounds"], [1, 2])
        self.assertEqual(w["closed_unlinked"]["endpoint_assignments"], {
            "lower": [1, 0], "upper": [0, 1]})
        self.assertEqual(w["closed_linked_early"]["timely_share_bounds"], ["1", "1"])
        self.assertEqual(w["closed_linked_late"]["timely_share_bounds"], ["1/2", "1/2"])
        p = Path(__file__).resolve().parents[1] / "parcoursup_reoffer_clock/report.json"
        self.assertEqual(json.loads(json.dumps(w)), json.loads(p.read_bytes())["synthetic_witness"])

    def test_inclusive_and_repeated_labeled_times(self):
        p = compatible_bounds([0, 0], [1, 2], 1, closed=True)
        self.assertEqual(p["admissible_assignments"], 2)
        self.assertEqual(p["attainable_timely_counts"], [1])
        q = compatible_bounds([1], [1], 0, closed=True)
        self.assertEqual(q["timely_count_bounds"], [1, 1])

    def test_empty_inconsistent_and_pin_contradiction_never_emit_rate(self):
        for a, b, pins, status in (
            ([], [], (), "empty_batch"),
            ([0, 1], [2], (), "inconsistent_batch_counts"),
            ([3], [2], (), "inconsistent_link_chronology"),
            ([0, 3], [2, 3], ((0, 1),), "inconsistent_link_chronology"),
        ):
            self.assertEqual(compatible_bounds(a, b, 2, closed=True, pinned=pins), {"status": status})

    def test_exact_grid_matches_an_independent_assignment_enumerator(self):
        for a in product(range(3), repeat=3):
            for b in product(range(3), repeat=3):
                for lim in range(3):
                    oracle = independent_counts(a, b, lim)
                    row = compatible_bounds(a, b, lim, closed=True)
                    if oracle:
                        self.assertEqual(row["admissible_assignments"], len(oracle))
                        self.assertEqual(row["attainable_timely_counts"], sorted(set(oracle)))
                    else:
                        self.assertEqual(row, {"status": "inconsistent_link_chronology"})

    def test_invalid_input_guards_and_one_to_one_pins(self):
        for a, b, lim, closed, pins in (
            ([True], [2], 1, True, ()), ([0], [2], -1, True, ()),
            ([0], [2], 1, 1, ()), ([0] * 9, [2] * 9, 1, True, ()),
            ([0, 1], [2, 3], 2, True, ((0, 0), (1, 0))),
            ([0, 1], [2, 3], 2, True, ((0, 0), (0, 1))),
            ([0, 1], [2, 3], 2, True, ((0, 2),)),
        ):
            with self.assertRaises(ValueError):
                compatible_bounds(a, b, lim, closed=closed, pinned=pins)

    def test_dictionary_semantics_and_bad_version_fail_closed(self):
        html = "Psup'stat Table voeux 2019<table>"
        coding = (
            ("IDENT_CAN", "dossier"), ("COD_INS_FORM_VOE", "inscription"),
            ("COD_GRP_VOE", "groupe"), ("TYP_PHASE", "phase"), ("SITU_VOE", "situation"),
            ("ANC_SITU_VOE", "ancienne"), ("SITU_FIN_VOE", "version"),
            ("DAT_VOE", "proposition"), ("DAT_PROP_VOE", "opération"), ("DAT_REP_VOE", "réponse"),
        )
        html += "".join(f"<tr><td>{k}</td><td>{v}</td><td>JJMMAAAA</td></tr>" for k, v in coding)
        html += "</table>"
        result = parse_wishes(html)
        self.assertFalse(result["applies_to_2025"])
        self.assertEqual(result["clock_labels"]["DAT_PROP_VOE"]["meaning"], "candidate_operation_date")
        for changed in (html.replace("2019", "2025"), html.replace("opération", "new response")):
            with self.assertRaises(ValueError):
                parse_wishes(changed)
        with self.assertRaises(ValueError):
            parse_landing("Parcoursup brut 2025 sample", "some DOI", "Parcoursup brut")
