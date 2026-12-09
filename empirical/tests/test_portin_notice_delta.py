"""Reproduce the exact report and check notice timing versus matched payments."""

from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from institutional_lab.portin_notice_delta import review_change
from validation.portin_notice_delta import assay

ROOT = Path(__file__).resolve().parents[2]
SOURCES = Path(os.environ.get("PORTIN_NOTICE_DELTA_SOURCE_DIR", ROOT.parent / "source"))


class PortInNoticeDeltaTest(unittest.TestCase):
    def test_matched_increase_same_owner_and_origin_cash_different_authority(self):
        rows = assay.report()["synthetic_only"]
        timely, late = rows["up_timely"], rows["up_late_two_old_rate_periods"]
        for field, expected in (("host_paid_owner_cents", 48000), ("attributed_origin_hap_cash_cents", 40000),
                                ("signed_host_cash_gap_before_offsets_cents", 8000)):
            self.assertEqual((timely[field], late[field]), (expected, expected))
        t, l = (r["at_lowest_authorized"] for r in (timely, late))
        for field, expected in (("authorized_unpaid_cents", (8000,4000)),
                                ("owner_cost_above_authority_cents", (0,4000))):
            self.assertEqual((t[field], l[field]), expected)

    def test_day10_day11_discontinuity_requires_linked_period(self):
        timely = review_change(100, 120, 4, 400, notice_business_days=10)
        late = review_change(100, 120, 4, 400, notice_business_days=11, linked_old_rate_periods=1)
        self.assertEqual(timely["at_highest_authorized"]["authorized_hap_cents"], 480)
        self.assertEqual(late["at_highest_authorized"]["authorized_hap_cents"], 460)

    def test_decrease_offset_is_not_cash_return(self):
        rows = assay.report()["synthetic_only"]
        t, l = (rows[k] for k in ("down_timely", "down_late"))
        self.assertEqual(t | {"notice_status": "late"}, l)
        self.assertEqual(l["attributed_origin_hap_cash_cents"], 40000)
        self.assertEqual(l["at_lowest_authorized"]["excess_cash_subject_to_offset_cents"], 8000)
        self.assertEqual(rows["unchanged_late"]["at_lowest_authorized"]["excess_cash_subject_to_offset_cents"], 0)

    def test_unlinked_periods_and_unverified_timing_are_not_point_claims(self):
        rows = assay.report()["synthetic_only"]
        for key in ("up_late_link_unknown", "up_notice_timing_unknown"):
            w = rows[key]
            self.assertFalse(w["identified_authorized_amount"])
            self.assertEqual(w["authorized_amount_scenarios"], {"first_cents":40000,"step_cents":2000,"count":5})
            self.assertEqual(w["at_lowest_authorized"]["owner_cost_above_authority_cents"], 8000)
            self.assertEqual(w["at_highest_authorized"]["authorized_unpaid_cents"], 8000)
        self.assertEqual(rows["up_late_link_unknown"]["notice_status"], "late")
        self.assertEqual(rows["up_notice_timing_unknown"]["notice_status"], "unverified")

    def test_independent_period_vectors_and_signed_cash(self):
        for old, new, n, cash in product(range(5), range(5), range(1,5), range(22)):
            for day in (None, 0, 10, 11, 99):
                links = (None,) if day is None or day <= 10 or new <= old else (None, *range(n+1))
                for linked in links:
                    possible = []
                    prefixes = range(n+1) if linked is None else (linked,)
                    for k in prefixes:
                        # Under an unresolved upward change, retain every
                        # hypothetical late-link completion. Otherwise only
                        # substantiated previous-rate records can change cash authority.
                        audited = [new for _ in range(n)]
                        if new > old and (day is None or day > 10):
                            audited[:k] = [old] * k
                        possible.append(sum(audited))
                    got = review_change(old,new,n,cash,notice_business_days=day,linked_old_rate_periods=linked)
                    s = got["authorized_amount_scenarios"]
                    self.assertEqual([s["first_cents"]+i*s["step_cents"] for i in range(s["count"])],
                                     sorted(set(possible)))
                    for endpoint in ("at_lowest_authorized", "at_highest_authorized"):
                        e = got[endpoint]
                        residual = e["owner_cost_above_authority_cents"]+e["authorized_unpaid_cents"]-e["excess_cash_subject_to_offset_cents"]
                        self.assertEqual(residual, got["signed_host_cash_gap_before_offsets_cents"])
                        self.assertFalse(e["authorized_unpaid_cents"] and e["excess_cash_subject_to_offset_cents"])

    def test_reject_contradictory_evidence(self):
        for args,kwargs in [
            ((100,120,0,50),{"notice_business_days":11}),
            ((100,120,2,True),{"notice_business_days":11}),
            ((100,120,2,0),{"notice_business_days":True}),
            ((100,120,2,0),{"notice_business_days":10,"linked_old_rate_periods":0}),
            ((100,120,2,0),{"notice_business_days":None,"linked_old_rate_periods":1}),
            ((100,120,2,0),{"notice_business_days":11,"linked_old_rate_periods":3}),
            ((100,80,2,0),{"notice_business_days":11,"linked_old_rate_periods":1}),
        ]:
            with self.subTest(args=args,kwargs=kwargs), self.assertRaises(ValueError):
                review_change(*args,**kwargs)

    def test_exact_frozen_report(self):
        self.assertEqual(assay.pretty(), (ROOT/"validation/portin_notice_delta/report.json").read_text())
        self.assertIsNone(assay.report()["documentary_boundary"]["empirically_paid_offsets_or_claims"])

    @unittest.skipUnless(all((SOURCES / spec["filename"]).is_file() for spec in assay.SOURCES.values())
                         and shutil.which("pdftotext"), "provide both pinned HUD/HACC PDFs and Poppler")
    def test_both_pinned_raw_documents(self):
        def read(p, start, end):
            x = subprocess.run(["pdftotext","-layout","-f",str(start),"-l",str(end),str(p),"-"],
                               check=True, text=True, capture_output=True)
            return re.sub(r"\s+", " ", x.stdout)

        for key,s in assay.SOURCES.items():
            p = SOURCES / s["filename"]
            data = p.read_bytes()
            self.assertEqual((len(data),sha256(data).hexdigest()),(s["bytes"],s["sha256"]))
            txt = read(p,*s["pdf_pages"])
            self.assertIn("10 business days following the effective date", txt)
            self.assertIn("offset future monthly payments until the difference is reconciled", txt)
            if key == "hud_notice":
                self.assertIn("revised HUD-52665 and HUD-50058 until 12/9/2016", txt)
                self.assertIn("prior to the payment for 01/2017", txt)
                self.assertIn("revised HUD-52665 and HUD-50058 until 1/10/2017", txt)
                self.assertIn("paid an additional $200", txt)
            else:
                self.assertIn("not responsible for any increase prior to notification", txt)
                self.assertIn("07/01/2026", read(p,2,2))
                self.assertIn("April 09, 2026", read(p,4,4))


if __name__ == "__main__":
    unittest.main()
