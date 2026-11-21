import json
import unittest

from empirical.succession.link_dependence import ROOT, signature


class LinkDependenceTests(unittest.TestCase):
    def test_signature_is_not_accent_or_alias_matching(self):
        a = dict(name="  Robert   III ", birth="1337", year="1406.0")
        b = dict(name="Robert III", birth="1337", year="1406")
        self.assertEqual(signature(a, b), signature(b, b))
        self.assertNotEqual(signature(a, b), signature(dict(a, name="John"), b))
        self.assertIsNone(signature(a, dict(b, birth=".")))

    def test_published_repeated_groups_keep_mixed_labels(self):
        r = json.loads((ROOT / "report.json").read_text())
        self.assertEqual(sum(r["label_patterns"].values()), 80)
        groups = r["repeated_reign_links"]
        self.assertEqual(sum(len(x["links"]) for x in groups), 13)
        self.assertEqual(sum(x["mixed_labels"] for x in groups), 2)
        self.assertEqual(r["rows"] - sum(len(x["links"])-1 for x in groups), 80)
