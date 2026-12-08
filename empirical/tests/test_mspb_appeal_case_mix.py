from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from empirical.mspb_appeal_case_mix import replay

ROOT=Path(__file__).resolve().parents[2]


class MspbAppealCaseMixTest(unittest.TestCase):
    def test_exact_record_replay_and_mass(self):
        r=replay.replay()
        self.assertEqual(json.loads(json.dumps(r,default=str)),json.loads(replay.REPORT.read_bytes()))
        self.assertEqual(list(r["scopes"]),list(replay.SCOPES))
        for scope in r["scopes"].values():
            out=list(scope["outcomes"].values())
            for corner in out[0]["corners"]:
                self.assertEqual(sum(row["corners"][corner] for row in out),1)
            for name in ("change","mix","within"):
                self.assertEqual(sum(o[name] for o in out),0)
            for o in out:
                self.assertEqual(o["change"],o["mix"]+o["within"])

    def test_mix_sign_changes_when_probation_excluded(self):
        r=replay.replay()["scopes"]
        all_=r["all"]["outcomes"]["dismissed"]
        np=r["no_probation"]["outcomes"]["dismissed"]
        self.assertEqual(all_["corners"]["24w24r"],F(2951,4182))
        self.assertEqual(all_["corners"]["25w25r"],F(7632,9048))
        self.assertGreater(all_["mix"],0)
        self.assertLess(np["mix"],0)
        self.assertGreater(np["change"],0)
        self.assertEqual((r["no_probation"]["n24"],r["no_probation"]["n25"]),(3560,5513))

    def test_bad_rows_totals_and_partial_raw_rejected(self):
        f=json.loads(replay.DATA.read_bytes())
        for corrupt in ("row","total"):
            x=deepcopy(f)
            if corrupt=="row":
                x["rows"][0]["2025"][0]+=1
            else:
                x["totals"]["2025"][0]+=1
            with self.assertRaises(ValueError):
                replay.validate(x)
        with tempfile.TemporaryDirectory() as work:
            p=Path(work)/"invalid.pdf"
            p.write_text("invalid source")
            with self.assertRaisesRegex(ValueError,"SHA256 mismatch"):
                replay.replay(fy24=p,fy25=p)
            with self.assertRaisesRegex(ValueError,"both official PDFs"):
                replay.replay(fy24=p)

    def test_independent_receipt(self):
        got=subprocess.run([sys.executable,"-m","empirical.mspb_appeal_case_mix.independent"],
                           cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())

    def test_both_pinned_tables_when_supplied(self):
        a,b=(ROOT.parent/n for n in ("mspb-fy24.pdf","mspb-fy25.pdf"))
        if not a.is_file() or not b.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("optional pinned MSPB PDFs or pdftotext unavailable")
        self.assertEqual(replay.replay(fy24=a,fy25=b),replay.replay())
        got=subprocess.run([sys.executable,"-m","empirical.mspb_appeal_case_mix.independent",
                            "--fy24",str(a),"--fy25",str(b)],cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())
