from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.lodes_work_links.oregon_washington import (
    COLUMNS, PINS, aggregate, filename, summarize,
)


def block_row(work, home, jobs):
    return ",".join((work+"0000000000", home+"0000000000", str(jobs),
                     *("0",)*9, "20261014")) + "\n"


class LodesTest(unittest.TestCase):
    def source(self, directory, data):
        file = Path(directory) / "source.csv.gz"
        file.write_bytes(gzip.compress(data))
        return file, sha256(data).hexdigest()

    def test_weighted_counts_and_directions(self):
        header = ",".join(COLUMNS)+"\n"
        with TemporaryDirectory() as tmp:
            f, pin = self.source(tmp, (header + block_row("41051", "41005", 5)
                                       + block_row("41003", "41005", 2)).encode())
            main = aggregate(f, "or", "main", pin)
            f, pin = self.source(tmp, (header + block_row("41051", "53011", 3)
                                       + block_row("41009", "53011", 2)
                                       + block_row("41051", "16001", 4)
                                       + block_row("41051", "53049", 1)).encode())
            aux = aggregate(f, "or", "aux", pin)
            self.assertEqual(aux, dict(csv_rows=4, jobs=10, partner_home_jobs=6,
                                       corridor_pair_jobs=3, corridor_workplace_jobs=8))
            out = summarize(main, aux)
        self.assertEqual(out["workplace_jobs"], 17)
        self.assertEqual(out["other_out_of_state_home_jobs"], 4)
        self.assertEqual(out["partner_home_share_of_workplace_jobs"], "6/17")
        self.assertEqual(out["corridor_pair_share_of_bilateral_direction"], "1/2")
        self.assertEqual(out["opposite_corridor_home_share_of_corridor_workplace_jobs"], "3/13")

    def test_reject_inconsistent_files(self):
        header = ",".join(COLUMNS)+"\n"
        with TemporaryDirectory() as tmp:
            cases = [
                (header, "aux"),
                ("a,b,c\n" + block_row("41051", "53011", 1), "aux"),
                (header + block_row("53011", "41051", 1), "aux"),
                (header + block_row("41051", "53011", 1), "main"),
                (header + block_row("41051", "41005", 1), "aux"),
                (header + block_row("41051", "53011", 0), "aux"),
                (header + block_row("4101", "53011", 1), "aux"),
            ]
            for data, part in cases:
                f, pin = self.source(tmp, data.encode())
                with self.subTest(data=data, part=part), self.assertRaises(ValueError):
                    aggregate(f, "or", part, pin)
            f, pin = self.source(tmp, (header+block_row("41051", "53011", 1)).encode())
            with self.assertRaisesRegex(ValueError, "unverified"):
                aggregate(f, "or", "aux", "0"*64)

    def test_retained_source_pins_and_identifiable_margins(self):
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root/"lodes_work_links/or_wa_2024_report.json").read_text())
        expected = {
            "or": (1845536, 1724137, 93872, 27527, 57859, 960680),
            "wa": (3277733, 3177495, 41715, 58523, 15434, 170713),
        }
        for state, counts in expected.items():
            parts = data["source_components"]
            for part in ("main", "aux"):
                source = parts[f"{state}_{part}"]
                self.assertEqual(source["decompressed_sha256"], PINS[state, part])
                self.assertTrue(source["census_checksum_url"].endswith(filename(state, part)+".sha256sum"))
            r = data["by_workplace_state"][state]
            self.assertEqual(r, summarize(parts[f"{state}_main"], parts[f"{state}_aux"]))
            total, internal, partner, other, corridor, local_work = counts
            self.assertEqual(r["workplace_jobs"], total)
            self.assertEqual(r["in_state_home_jobs"], internal)
            self.assertEqual(r["partner_home_jobs"], partner)
            self.assertEqual(r["other_out_of_state_home_jobs"], other)
            self.assertEqual(total, internal+partner+other)
            self.assertEqual(r["corridor_pair_jobs"], corridor)
            self.assertEqual(r["corridor_workplace_jobs"], local_work)
            self.assertEqual(Fraction(r["corridor_pair_share_of_bilateral_direction"]),
                             Fraction(corridor, partner))
        self.assertEqual(data["bilateral_primary_jobs"], 135587)
        self.assertEqual(data["or_work_wa_home_minus_wa_work_or_home"], 52157)


if __name__ == "__main__":
    unittest.main()
