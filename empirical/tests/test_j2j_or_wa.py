import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.j2j_work_flows.or_wa import (
    KEYS, PINS, REQUIRED, TOTALS, expected_rows, extract, summarize,
)


def fixture(state):
    out = []
    for quarter, origin, dest in sorted(expected_rows(state)):
        total = 100 if origin == "00" else 30 if origin == dest else 10
        out.append(dict(TOTALS, year="2024", quarter=str(quarter), geography=dest,
                        geography_orig=origin, geo_level_orig="N" if origin == "00" else "S",
                        agg_level="1025" if origin == "00" else "197633",
                        EE=str(total), AQHire=str(total//2), EES=str(total//2),
                        AQHireS=str(total//5), **{"s"+k: "1" for k in KEYS}))
    return out


class J2JTest(unittest.TestCase):
    def read_fixture(self, tmp, state, rows, expected=None):
        f = io.StringIO(newline="")
        w = csv.DictWriter(f, sorted(REQUIRED))
        w.writeheader()
        w.writerows(rows)
        payload = gzip.compress(f.getvalue().encode("ascii"))
        file = Path(tmp) / "fixture.csv.gz"
        file.write_bytes(payload)
        return extract(file, state, expected or sha256(payload).hexdigest())

    def test_mirrored_cells_counted_once(self):
        with TemporaryDirectory() as tmp:
            records = {s: self.read_fixture(tmp, s, fixture(s)) for s in ("or", "wa")}
        results, unique = summarize(records)
        self.assertEqual(len(unique), 24)
        for d in results.values():
            self.assertEqual(d["partner_origin"]["switches"], 60)
            self.assertEqual(d["all_origin_to_destination"]["switches"], 600)
            self.assertEqual(d["partner_share_of_all_origin_switches"], "1/10")
        records["or"][1, "41", "53"]["EE"] += 1
        with self.assertRaisesRegex(ValueError, "disagree"):
            summarize(records)

    def test_hash_cells_missing_suppressed_or_duplicate(self):
        with TemporaryDirectory() as tmp:
            rows = fixture("or")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                self.read_fixture(tmp, "or", rows, "0"*64)
            with self.assertRaisesRegex(ValueError, "Missing"):
                self.read_fixture(tmp, "or", rows[:-1])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                self.read_fixture(tmp, "or", rows + rows[-1:])
            for change, expected in (({"sEE": "5", "EE": ""}, "Unavailable"),
                                     ({"sAQHire": "-1", "AQHire": ""}, "Unavailable"),
                                     ({"sex": "1"}, "dimensions"),
                                     ({"EES": "999"}, "exceeds")):
                edited = [dict(rows[0], **change), *rows[1:]]
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, expected):
                    self.read_fixture(tmp, "or", edited)

    def test_retained_counts_scopes_and_denominators(self):
        root = Path(__file__).resolve().parents[1]
        report = json.loads((root/"j2j_work_flows/or_wa_2024_report.json").read_text())
        self.assertEqual(len(report["quarters"]), 24)
        rows = {(a["quarter"], a["origin_fips"], a["destination_fips"]): {k:a[k] for k in KEYS}
                for a in report["quarters"]}
        by_state = {s: {k:rows[k] for k in expected_rows(s)} for s in PINS}
        self.assertEqual(summarize(by_state)[0], report["by_destination"])
        for s, (num, denom, same) in (("or", (21112, 360076, 290905)),
                                       ("wa", (22605, 612332, 498193))):
            d = report["by_destination"][s]
            self.assertEqual(report["sources"][s]["gzip_sha256"], PINS[s])
            self.assertEqual(d["partner_origin"]["switches"], num)
            self.assertEqual(d["all_origin_to_destination"]["switches"], denom)
            self.assertEqual(d["same_state_origin"]["switches"], same)
            self.assertEqual(Fraction(d["partner_share_of_all_origin_switches"]), Fraction(num, denom))
        self.assertEqual((report["bilateral_switches"], report["excess_or_to_wa"]), (43717, 1493))


if __name__ == "__main__":
    unittest.main()
