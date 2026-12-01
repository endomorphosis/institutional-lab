"""C-12 exact changes, physical partitions and report replay."""
import copy
import hashlib
import json
import unittest

from empirical.civil_docket import case_mix as cm


RAW = (cm.HERE / "c12_observations.json").read_bytes()


class CivilDocketCaseMixTest(unittest.TestCase):
    def test_partition_and_exact_signed_changes(self):
        result = cm.build(RAW)
        self.assertEqual(result["total"]["change"], -88142)
        self.assertEqual(result["product_liability"]["change"], -88550)
        parts = result["nonoverlapping_components"]
        self.assertEqual([parts[k]["change"] for k in (
            "product_other", "product_except_other", "outside_product_liability")],
            [-90552, 2002, 408])
        for i in range(2):
            self.assertEqual(sum(row["as_of_counts"][i] for row in parts.values()),
                             result["total"]["as_of_counts"][i])

    def test_one_of_six_subcategories_flips_sign(self):
        r = cm.build(RAW)
        self.assertEqual(r["exclude_product_liability"]["as_of_counts"], [31011, 31419])
        excl = r["exclude_one_product_subcategory"]
        self.assertEqual({k: v["change"] for k, v in excl.items()},
                         dict(zip(cm.PRODUCT, (-88117, -88143, -88145, -88138, -90169, 2410),
                                  strict=True)))

    def test_distinct_rights_populations(self):
        rows = cm.build(RAW)["selected_rights_rows"]
        self.assertEqual({k: v["change"] for k, v in rows.items()},
                         dict(zip(cm.RIGHTS, (14, -22, 14, 79), strict=True)))

    def test_bad_source_and_invalid_rows_are_rejected(self):
        data = json.loads(RAW)
        for k, val in (("source", "https://example.com"), ("as_of", ["2025", "2024"])):
            with self.subTest(k=k), self.assertRaisesRegex(ValueError, "scope"):
                cm.validate(dict(data, **{k: val}))
        for key, row in (("product_other", [103124, 12571]), ("torts", [1, 2]),
                         ("civil_rights_housing", [True, 75]), ("civil_rights", [0, 0])):
            bad = copy.deepcopy(data)
            bad["rows"][key] = row
            with self.subTest(key=key), self.assertRaises(ValueError):
                cm.validate(bad)

    def test_unlabelled_or_duplicated_other_rejected(self):
        data = json.loads(RAW)
        data["rows"]["other"] = data["rows"].pop("product_other")
        with self.assertRaisesRegex(ValueError, "row set"):
            cm.validate(data)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            cm.build(b'{"rows": {}, "rows": {}}')

    def test_replay_and_transcription_digest(self):
        staged = (cm.HERE / "c12_report.json").read_text()
        self.assertEqual(cm.render(RAW), staged)
        self.assertEqual(json.loads(staged)["projection_sha256"], hashlib.sha256(RAW).hexdigest())
