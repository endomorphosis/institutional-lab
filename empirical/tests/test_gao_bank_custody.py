from fractions import Fraction
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.gao_bank_custody import build_benchmark as benchmark


HERE = Path(benchmark.__file__).parent
FIXTURE = HERE / "benchmark.json"


def table(rows):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>"
        for row in rows
    ) + "</table>"


def sample():
    rows = [benchmark.HEADER]
    rows.extend((program, "$1.04", marker, "$0.99", "$0.10")
                for program, marker in zip(benchmark.PROGRAMS, ["Expired", "-", "$0.08"] * 3))
    rows.append(("Total", "$9.36", "$0.24", "$8.91", "$0.90"))
    return rows


NOTE = (
    "<p>Source: Example.</p><p>Note: Dashes indicate that there were no amounts associated. "
    "Exclude funds whose entire period of availability occurs after September 30, 2025. "
    "Includes certain amounts designated for administrative costs and EPA operations. "
    "EPA disbursed all obligated GGRF National Clean Investment Fund and Clean Communities Investment Accelerator "
    "funds to the private bank that serves as the GGRF’s financial agent for distribution to grant recipients. "
    "The status of these GGRF grants is unclear due to ongoing litigation and undistributed funds are currently frozen.</p>"
)


def sample_html(rows=None, note=NOTE):
    return f"<p>{benchmark.CAPTION}</p>" + table(sample() if rows is None else rows) + note


class GAOBankCustodyTest(unittest.TestCase):
    def test_exact_amounts_and_unmerged_status_markers(self):
        html = table([benchmark.HEADER, ("Total", "$1.00", "$1.00", "$1.00", "$1.00")]) + sample_html()
        rows, total = benchmark.parse_table(html)
        self.assertEqual(len(rows), 9)
        self.assertEqual([row["rescinded"] for row in rows[:3]], ["Expired", "-", 8])
        self.assertEqual(rows[0]["appropriated"], 104)
        self.assertEqual(rows[0]["obligated"], 99)
        self.assertEqual(total["obligated"], 891)

    def test_wrong_table_malformed_cells_and_unattached_note_rejected(self):
        for bad in ("$1,00.00", "$1.0", "$01.01", "Expired", ""):
            rows = sample()
            old = rows[4]
            rows[4] = (*old[:4], bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                benchmark.parse_table(sample_html(rows))
        with self.assertRaisesRegex(ValueError, "row sequence"):
            benchmark.parse_table(sample_html(sample()[:-2] + [sample()[-1]]))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            benchmark.parse_table(sample_html() * 2)
        with self.assertRaisesRegex(ValueError, "financial-agent"):
            benchmark.parse_table(NOTE + sample_html(note="<p>Source: Example.</p><p>Note: unrelated.</p>"))
        with self.assertRaisesRegex(ValueError, "financial-agent"):
            benchmark.parse_table(sample_html(note=NOTE.replace("private bank", "public treasury")))

    def test_possible_and_guaranteed_thresholds_exhaustively(self):
        for total in range(1, 22):
            for bank in range(1, total + 1):
                for other in range(total - bank + 1):
                    result = benchmark.onward_sensitivity(total, other, bank)
                    possible = 100 * Fraction(result["possible_if_bank_onward_at_least_m"])
                    guaranteed = 100 * Fraction(result["guaranteed_if_bank_onward_at_least_m"])
                    for x in range(bank + 1):
                        total_through = [2 * (x + y) >= total for y in range(other + 1)]
                        self.assertEqual(any(total_through), x >= possible)
                        self.assertEqual(all(total_through), x >= guaranteed)
                    self.assertEqual(result["possible_at_some_bank_onward_in_assumed_range"], possible <= bank)
                    self.assertEqual(result["guaranteed_at_some_bank_onward_in_assumed_range"], guaranteed <= bank)
        self.assertEqual(benchmark.onward_sensitivity(9, 6, 2)["possible_if_bank_onward_at_least_m"], "-0.015")
        self.assertEqual(benchmark.onward_sensitivity(9, 6, 2)["guaranteed_if_bank_onward_at_least_m"], "0.045")

    def test_invalid_route_cap_or_units(self):
        for args in ((0, 0, 1), (12, 0, 0), (12, -1, 5), (12, 7, 6), (True, 0, 1), (12, "1", 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                benchmark.onward_sensitivity(*args)

    def test_pin_rejects_same_length_corruption(self):
        record = json.loads(FIXTURE.read_text())["source"]
        with TemporaryDirectory() as dirpath:
            fake = Path(dirpath) / "gao.html"
            fake.write_bytes(b"x" * record["bytes"])
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                benchmark.evaluate(fake)

    def test_snapshot_retains_reported_denominators_and_unknown_onward_range(self):
        result = json.loads(FIXTURE.read_text())
        self.assertEqual(result["source"]["sha256"], benchmark.SOURCE_SHA256)
        table_total = result["printed_total"]
        self.assertEqual(table_total, {"program": "Total", "appropriated": "41456.00",
                                      "rescinded": "1586.16", "obligated": "33121.68",
                                      "disbursed": "20867.27"})
        self.assertEqual(set(result["numeric_row_subtotal_minus_printed_m"].values()), {"0.00"})
        rows = result["program_rows"]
        self.assertEqual(len(rows), 9)
        self.assertEqual([r["rescinded"] for r in rows if r["rescinded"] in ("Expired", "-")],
                         ["Expired", "Expired", "Expired", "-"])
        hop = result["agency_hop"]
        self.assertEqual(hop["bank_tagged_disbursed_to_financial_agent_m"], "19970.00")
        self.assertEqual(hop["bank_tagged_obligated_m"], "19970.00")
        self.assertEqual(hop["all_rows_disbursed_over_obligated"]["fraction"], "2086727/3312168")
        self.assertEqual(hop["other_disbursed_over_obligated"]["fraction"], "89727/1315168")
        self.assertEqual(hop["bank_tagged_share_of_all_agency_disbursed"]["fraction"], "1997000/2086727")
        sensitivity = result["conditional_half_obligation_sensitivity"]
        self.assertEqual(sensitivity["hypothetical_bank_onward_m"], ["0.00", "19970.00"])
        self.assertEqual(sensitivity["hypothetical_other_onward_m"], ["0.00", "897.27"])
        self.assertEqual(sensitivity["possible_if_bank_onward_at_least_m"], "15663.57")
        self.assertEqual(sensitivity["guaranteed_if_bank_onward_at_least_m"], "16560.84")
