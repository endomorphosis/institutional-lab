import csv
import json
import unittest
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

from empirical.borrowit_ct.route_exposure import report_and_certificate, verify_witness

DATA = Path(__file__).resolve().parents[1] / "borrowit_ct"


def independent_affected(lent, borrowed):
    """No product imports: clear original denominators and compare exact cents."""
    g = sum(lent)
    old = [max(l-b, 0) for l, b in zip(lent, borrowed)]
    p = sum(old)
    affected = set()
    for i, j in product(range(len(lent)), repeat=2):
        if i == j:
            continue
        l1 = max(lent[i]+1-borrowed[i], 0)
        h1 = max(lent[j]-borrowed[j]-1, 0)
        p1 = p-old[i]-old[j]+l1+h1
        num = (g-lent[i])*p*p1 + (l1*p-old[i]*p1)*g*(g+1)
        denom = g*(g+1)*p*p1
        if num*28145550 <= 35*denom < num*35181900:
            affected.add((i, j))
    return affected


class BorrowITRouteExposureTests(unittest.TestCase):
    def test_independent_certificate_verification_without_max_flow(self):
        with (DATA / "fy2026.csv").open(newline="") as f:
            data = list(csv.DictReader(f))
        with (DATA / "route_exposure_certificates.csv").open(newline="") as f:
            certs = defaultdict(list)
            for r in csv.reader(f):
                if r[0] == "ledger_index":
                    continue
                m, p, e, i, j, q = map(int, r)
                certs[m, p, e].append((i, j, q))
        self.assertEqual(set(certs), set(product(range(2), repeat=3)))
        n = len(data)
        borrowed = [int(r["borrowed"]) for r in data]
        labels = [r["town_library"].split(" - ", 1)[0] for r in data]
        for m in range(2):
            lent = [5333 if m and r["town_library"] == "Waterbury - Silas Bronson Library"
                    else int(r["lent"]) for r in data]
            marked = independent_affected(lent, borrowed)
            self.assertEqual(len(marked), 238)
            lenders = {i for i, _ in marked}
            self.assertEqual({labels[i] for i in lenders}, {"Darien", "Manchester"})
            cap = sum(lent[i] for i in lenders)
            self.assertEqual(cap, 222183)
            for policy, endpoint in product(range(2), repeat=2):
                cells = certs[m, policy, endpoint]
                self.assertEqual(len(cells), len({(i, j) for i, j, _ in cells}))
                table = [[0]*n for _ in range(n+1)]
                for i, j, q in cells:
                    self.assertTrue(0 <= i <= n and 0 <= j < n and q > 0)
                    if i < n:
                        self.assertNotEqual(i, j)
                        if policy:
                            self.assertNotEqual(labels[i], labels[j])
                    table[i][j] = q
                slack = sum(borrowed)-sum(lent)
                self.assertEqual(list(map(sum, table)), lent+[slack])
                self.assertEqual(list(map(sum, zip(*table))), borrowed)
                self.assertEqual(sum(table[i][j] for i, j in marked), cap if endpoint else 0)

    def test_exact_regeneration(self):
        report, certificate = report_and_certificate()
        retained = (DATA / "route_exposure_certificates.csv").read_bytes()
        self.assertEqual(retained, certificate.encode())
        self.assertEqual(report["certificate_sha256"], sha256(retained).hexdigest())
        self.assertEqual((DATA / "route_exposure_report.json").read_text(),
                         json.dumps(report, indent=2, sort_keys=True, default=str) + "\n")

    def test_verifier_rejects_ineligible_duplicate_and_wrong_margin(self):
        allowed = lambda i, j: i != j
        affected = {(0, 1)}
        self.assertEqual(verify_witness((2, 1), (1, 2), allowed, affected, [(0, 1, 2), (1, 0, 1)]), 2)
        for invalid in ([(0, 0, 2), (1, 1, 1)], [(0, 1, 1), (0, 1, 1), (1, 0, 1)],
                        [(0, 1, 1), (1, 0, 1)], [(2, 1, 2), (1, 0, 1)],
                        [(0, 1, True), (1, 0, 1)]):
            with self.assertRaises(ValueError):
                verify_witness((2, 1), (1, 2), allowed, affected, invalid)
