"""Public metadata only, plus exact reoffer matching in a synthetic closed batch."""

import argparse
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
from itertools import permutations
import json
from pathlib import Path


MAX_BATCH = 8
CLOCKS = {
    "DAT_VOE": ("proposition", "proposal_date"),
    "DAT_PROP_VOE": ("opération", "candidate_operation_date"),
    "DAT_REP_VOE": ("réponse", "candidate_response_date"),
}
OTHER_FIELDS = ("IDENT_CAN", "COD_INS_FORM_VOE", "COD_GRP_VOE", "TYP_PHASE",
                "SITU_VOE", "ANC_SITU_VOE", "SITU_FIN_VOE")


def compatible_bounds(releases, offers, limit, *, closed, pinned=()):
    """Bound releases reoffered on time, conditional on a verified bijection.

    Inputs are labeled by their index, even with repeated timestamps.
    Pin pairs are (release index, offer index), not observed person IDs.
    `closed` is a claim supplied by the caller, never inferred from counts.
    """
    if type(closed) is not bool:
        raise ValueError("closed must be Boolean")
    a, b = tuple(releases), tuple(offers)
    if any(type(x) is not int or x < 0 for x in (*a, *b, limit)):
        raise ValueError("times and limit must be nonnegative integer ticks")
    if max(len(a), len(b)) > MAX_BATCH:
        raise ValueError("batch exceeds exact enumeration limit")
    pins, used = {}, set()
    for i, j in pinned:
        if type(i) is not int or type(j) is not int or not (0 <= i < len(a) and 0 <= j < len(b)):
            raise ValueError("invalid pinned index")
        if i in pins or j in used:
            raise ValueError("pinned links must be one-to-one and unique")
        pins[i] = j
        used.add(j)
    if not closed:
        return {"status": "unverified_closed_batch"}
    if len(a) != len(b):
        return {"status": "inconsistent_batch_counts"}
    if not a:
        return {"status": "empty_batch"}
    bound = {}
    total = 0
    for assignment in permutations(range(len(b))):
        if any(assignment[i] != j for i, j in pins.items()):
            continue
        delays = [b[j] - t for t, j in zip(a, assignment, strict=True)]
        if min(delays) < 0:
            continue
        timely = sum(delay <= limit for delay in delays)
        total += 1
        bound.setdefault(timely, list(assignment))
    if not bound:
        return {"status": "inconsistent_link_chronology"}
    return {
        "status": "conditional_bounds",
        "releases": len(a),
        "admissible_assignments": total,
        "attainable_timely_counts": sorted(bound),
        "timely_count_bounds": [min(bound), max(bound)],
        "timely_share_bounds": [str(Fraction(count, len(a))) for count in (min(bound), max(bound))],
        "endpoint_assignments": {"lower": bound[min(bound)], "upper": bound[max(bound)]},
    }


class CatalogPage(HTMLParser):
    """Extract plain HTML table cells and text, not attachments or data."""
    def __init__(self):
        super().__init__()
        self.text = []
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        if tag == "td" and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        self.text.append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None


def parse_landing(body, doi, family_phrase):
    p = CatalogPage()
    p.feed(body)
    text = " ".join(" ".join(p.text).split())
    for term in (doi, family_phrase, "Comité du Secret Statistique"):
        if term not in text:
            raise ValueError(f"landing evidence absent: {term}")
    return {"doi": doi, "year": 2025, "authorized_data_access_required": True,
            "source_level_only": True, "field_presence_in_vintage_unverified": True}


def parse_wishes(body):
    p = CatalogPage()
    p.feed(body)
    text = " ".join(" ".join(p.text).split())
    if "Psup'stat" not in text or "Table voeux 2019" not in text:
        raise ValueError("expected public 2019 statistical wishes table")
    rows = {r[0]: r[1:] for r in p.rows if len(r) >= 2}
    if len(p.rows) != len(rows) or not set(OTHER_FIELDS).issubset(rows):
        raise ValueError("unexpected duplicate, incomplete or missing dictionary rows")
    result = {}
    for field, (token, meaning) in CLOCKS.items():
        vals = rows.get(field, ())
        if len(vals) != 2 or token not in vals[0] or not vals[1].startswith("JJMMAAAA"):
            raise ValueError(f"unverified clock semantics: {field}")
        result[field] = {"meaning": meaning, "granularity": "calendar_date_label"}
    return {"fields_in_table": len(rows), "clock_labels": result,
            "other_verified_labels": list(OTHER_FIELDS),
            "complete_slot_linked_clock_verified": False, "applies_to_2025": False}


def source_receipt(root):
    spec = json.loads(Path(__file__).with_name("sources.json").read_text())
    bodies = {}
    for key, row in spec.items():
        raw = (root / row["filename"]).read_bytes()
        if sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError(f"source hash drift: {key}")
        bodies[key] = raw.decode("utf-8")
    return {
        "raw_2025": parse_landing(bodies["raw_2025"], spec["raw_2025"]["doi"], "Parcoursup brut"),
        "stat_2025": parse_landing(bodies["stat_2025"], spec["stat_2025"]["doi"], "Psup'stat"),
        "stat_2019_wishes": parse_wishes(bodies["stat_2019_wishes"]),
    }


def synthetic_witness():
    releases, offers, window = (0, 1), (2, 3), 2
    return {
        "releases": releases, "first_reoffers": offers, "inclusive_ticks": window,
        "unverified": compatible_bounds(releases, offers, window, closed=False),
        "closed_unlinked": compatible_bounds(releases, offers, window, closed=True),
        "closed_linked_early": compatible_bounds(releases, offers, window, closed=True, pinned=((0, 0),)),
        "closed_linked_late": compatible_bounds(releases, offers, window, closed=True, pinned=((0, 1),)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, required=True, help="directory with the pinned public HTML files")
    args = parser.parse_args()
    print(json.dumps({"scope": "public_metadata_and_synthetic_batch_only", "source_receipt": source_receipt(args.sources),
                      "synthetic_witness": synthetic_witness()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
