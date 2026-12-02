from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from empirical.fannie_warranty.assay import (
    HEADER, METRIC_HEADER, cents, evaluate, number, overlap_bounds, parse_totals,
)


HERE = Path(__file__).resolve().parents[1] / "fannie_warranty"
COUNT = "reported_loan_count"
BALANCE = "reported_principal_balance_cents"
TOTAL = ("TOTAL", "", "", "1,000", "$12,345.67", "",
         "12", "$1,234.56", "", "3", "$314.15", "",
         "2", "$0.01", "", "1", "$20.10", "",
         "6", "$900.30", "", "0", "$0.00", "")


def row(cells):
    return "<TR>" + "".join(f"<TD><B>{v or '&nbsp;'}</B></TD>" for v in cells) + "</TR>"


def fixture(*rows, header=HEADER, filler=True):
    body = [row(header), row(METRIC_HEADER)]
    if filler:
        body += [row(("Total",) + TOTAL[1:5] + ("100%",) + TOTAL[6:])]
    body += [row(cells) for cells in rows]
    return "<table>" + row(("different table",)) + "</table><table>" + "\n".join(body) + "</table>"


class FannieWarrantyTests(unittest.TestCase):
    def test_exact_cents_and_single_counted_total(self):
        r = parse_totals(fixture(TOTAL, ("",)*24, TOTAL))
        self.assertEqual(r["assets_by_originator"], {COUNT: 1000, BALANCE: 1234567})
        self.assertEqual(r["subject_of_demand"], {COUNT: 12, BALANCE: 123456})
        self.assertEqual(r["repurchased_or_replaced"], {COUNT: 3, BALANCE: 31415})
        self.assertEqual(r["pending_repurchase_or_replacement"], {COUNT: 2, BALANCE: 1})
        self.assertEqual(r["demand_in_dispute"], {COUNT: 1, BALANCE: 2010})
        self.assertEqual(r["demand_withdrawn"], {COUNT: 6, BALANCE: 90030})
        self.assertEqual(r["demand_rejected"], {COUNT: 0, BALANCE: 0})

    def test_missing_nonterminal_ambiguous_or_unequal_duplicate_refused(self):
        changed = TOTAL[:4] + ("$12,345.68",) + TOTAL[5:]
        for html in (
            fixture(TOTAL), fixture(TOTAL, TOTAL, TOTAL),
            fixture(TOTAL, TOTAL, ("late content",)),
            fixture(TOTAL, changed), fixture(TOTAL, TOTAL, header=HEADER[:-1]),
            fixture(TOTAL, TOTAL) * 2, fixture(TOTAL[:-1], TOTAL[:-1]),
            fixture(TOTAL[:5] + ("100%",) + TOTAL[6:], TOTAL[:5] + ("100%",) + TOTAL[6:]),
        ):
            with self.subTest(html=html[-150:]), self.assertRaises(ValueError):
                parse_totals(html)

    def test_decimal_and_count_rejections(self):
        self.assertEqual(cents("$1,000.01"), 100001)
        for bad in ("1,000.01", "$1,000.001", "$-1.00", "$01.04", "$1,0.01", "$1,001"):
            with self.assertRaises(ValueError):
                cents(bad)
        for bad in ("-1", "1,00", "0.0", "1,1,001", "01", "1e3"):
            with self.assertRaises(ValueError):
                number(bad)

    def test_all_overlap_bounds_sharp_through_eight_units(self):
        for n in range(9):
            actual = {}
            for a, b in product(range(1 << n), repeat=2):
                actual.setdefault((a.bit_count(), b.bit_count()), set()).add((a & b).bit_count())
            for (k, r), attainable in actual.items():
                lo, hi = overlap_bounds(n, k, r, shared_unique_universe=True)
                self.assertEqual(attainable, set(range(lo, hi + 1)))
        for bad in ((-1,0,0), (2,3,0), (2,0,-1), (2,False,0), (2,0,1.0)):
            with self.assertRaises(ValueError):
                overlap_bounds(*bad, shared_unique_universe=True)
        with self.assertRaisesRegex(ValueError, "assumed explicitly"):
            overlap_bounds(10, 5, 4, shared_unique_universe=False)

    def test_hash_guard_and_signed_arithmetic(self):
        def write(label, total):
            data = fixture(total, total).encode()
            file = p / f"{label}.html"
            file.write_bytes(data)
            return dict(bytes=len(data), sha256=sha256(data).hexdigest()), file
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            q2, f2 = write("q2", TOTAL)
            q3, f3 = write("q3", TOTAL[:4] + ("$12,345.66",) + TOTAL[5:])
            manifest = p / "source.json"
            manifest.write_text(json.dumps(dict(issuer="fixture", form="fixture", filings=dict(q2=q2,q3=q3))))
            with patch("empirical.fannie_warranty.assay.SOURCE", manifest):
                r = evaluate(f2, f3)
                self.assertEqual(r["later_minus_previous_printed_totals"]["assets_by_originator"],
                                 {COUNT: 0, BALANCE: -1})
                f3.write_bytes(f3.read_bytes().replace(b"12,345.66", b"12,345.65"))
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch: q3"):
                    evaluate(f2, f3)

    def test_retained_filing_arithmetic(self):
        r = json.loads((HERE / "report.json").read_text())
        s = json.loads((HERE / "source.json").read_text())
        self.assertEqual(r["filings"]["q2"]["source"], s["filings"]["q2"])
        self.assertEqual(r["filings"]["q3"]["source"], s["filings"]["q3"])
        for f in r["filings"].values():
            self.assertEqual(f["printed_status_sum_minus_subject_of_demand"], {COUNT: 0, BALANCE: 0})
        observed = r["later_minus_previous_printed_totals"]
        self.assertEqual(observed["subject_of_demand"], {COUNT: 502, BALANCE: 15936579845})
        self.assertEqual(observed["repurchased_or_replaced"], {COUNT: 136, BALANCE: 3106426819})
        self.assertEqual(observed["demand_in_dispute"], {COUNT: -104, BALANCE: -3217242566})
