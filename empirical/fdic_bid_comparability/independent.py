"""Recount the top FDIC P&A table and enumerate nominal-rank box vertices.

The factual transcriptions are independently read from the FDIC public case
page's Bid Summary link. These are row observations, not bidder identities.
"""
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).parent
BOUNDARIES = (0, 500, 1000, 2500, 2600, 2900, 3000, 5000, 10000, 15000)
# Exact dollar magnitudes in millions, percent None for a compound display.
WITNESSED = (
    ("W", "Y", "All Deposits", "0%", 16500, "$72B", 72000, "23%", 23, "N/A", "$5B/0%/50%", "N/A", "Y", "Y", "Y"),
    ("O01", "N", "Wine related - $300MM", "0.50%", 465, "$1.17B", 1170, "40%", 40, "No Shared Loss", "N/A", "N/A", "Y", "Y", "Y"),
    ("O02", "N", "All Deposits", "0%", 19400, "$75B", 75000, "26%", 26, "N/A", "$5B/0%/50%", "N/A", "Y", "Y", "Y"),
    ("O03", "N", "All Deposits", "0%", 22100, "$75B", 75000, "29%", 29, "No Shared Loss", "N/A", "N/A", "Y", "Y", "N"),
    ("O04", "N", "All Deposits", "0%", 19100, "$72B", 72000, "27%", 27, "No Shared Loss", "N/A", "N/A", "Y", "Y", "N"),
    ("O05", "N", "All Deposits", "N/A", 4650, "$15.8B + 2 Subs", None, "31%", 31, "No Shared Loss", "N/A", "N/A", "N", "Y", "N"),
    ("O06", "N", "All Deposits", "N/A", 10150, "$52.4B + 2 subs", None, "19%", 19, "No Shared Loss", "N/A", "N/A", "N", "Y", "N"),
    ("O07", "N", "All Deposits", "0%", 5800, "$28B", 28000, "19%", 19, "N/A", "$726MM/80%", "N/A", "N", "Y", "Y"),
    ("O08", "N", "All Deposits", "0%", 4500, "$18B", 18000, "25%", 25, "No Shared Loss", "N/A", "N/A", "N", "Y", "Y"),
    ("O09", "N", "$16.8B", "0%", 9850, "$38B book, $28B unfund loans / $10.4B - securities",
     None, "25% loans/ 2% securities", None, "N/A", "10% of par/ 80%", "N/A", "Y", "Y", "N"),
)
FIELDS = ("id", "winning", "deposits", "premium", "discount_m", "asset_display",
          "asset_m", "discount_pct_display", "discount_pct", "no_share", "commercial",
          "combined", "note", "nonconforming", "equity")


def read_check(path):
    with path.open(newline="", encoding="utf-8") as file:
        data = csv.reader(file, strict=True)
        assert tuple(next(data)) == FIELDS
        assert list(data) == [["" if x is None else str(x) for x in row] for row in WITNESSED]
    return sha256(path.read_bytes()).hexdigest()


def literal_perturbation(gaps, b):
    # Enumerate independently permitted corner assignments. A rival that is
    # lower at all corners is lower throughout; at least one lower corner
    # certifies possible strict dominance. Ties can live on interior slices.
    keys = list(gaps)
    ref = lambda offsets: {k for k, off in zip(keys, offsets) if gaps[k] + off < 0}
    lower_sets = tuple(ref(off) for off in product((-b, b), repeat=len(keys)))
    all_lower = set.intersection(*lower_sets)
    any_lower = set.union(*lower_sets)
    ranks = [1 + len(d) for d in lower_sets]
    assert 1 + len(ref((b,) * len(keys))) == min(ranks)
    assert 1 + len(ref((-b,) * len(keys))) == max(ranks)
    ties = []
    for k in keys:
        exact_offset = -gaps[k]
        if exact_offset in range(-b, b+1):
            # One explicit permissible assignment, with all other terms zero.
            assignment = {x: exact_offset if x == k else 0 for x in keys}
            assert all(-b <= x <= b for x in assignment.values())
            assert gaps[k] + assignment[k] == 0
            ties.append(k)
    return dict(bound_m=b, guaranteed_strictly_lower=[k for k in keys if k in all_lower],
                possibly_strictly_lower=[k for k in keys if k in any_lower],
                tie_possible=ties, best_strict_rank=min(ranks), worst_strict_rank=max(ranks),
                best_rank_all_relative_offsets_m=b, worst_rank_all_relative_offsets_m=-b)


def independent(path=HERE/"report.json"):
    digest = read_check(path.with_name("rows.csv"))
    # Membership explicitly transcribed as row IDs, rather than copying the
    # model's term predicates. O04 matches the printed asset amount; O02,
    # despite a different asset amount, matches the displayed terms.
    all_ids = tuple(row[0] for row in WITNESSED)
    screens = {
        "all_pa": all_ids, "all_deposits_label": ("W", *all_ids[2:9]),
        "same_printed_single_assets": ("W", "O04"),
        "same_printed_terms": ("W", "O02"),
    }
    projected = {r[0]:(r[4],r[6],r[8]) for r in WITNESSED}
    base,assets,pct = projected["W"]
    result = {}
    for scope, ids in screens.items():
        gaps = {i:projected[i][0]-base for i in ids[1:]}
        result[scope] = dict(rows=list(ids), lower_nominal=[k for k in gaps if gaps[k]<0],
            lower_percent=[k for k in ids if projected[k][2] is not None and projected[k][2]<pct],
            nominal_gaps_m=gaps, tie_relative_offset_m={k:-gaps[k] for k in gaps},
            no_single_published_percent=[k for k in ids if projected[k][2] is None],
            same_printed_assets=[k for k in ids if projected[k][1]==assets],
            sensitivity=[literal_perturbation(gaps,b) for b in BOUNDARIES])
    expected = dict(schema="institutional-lab/fdic-bid-comparability/v1", usd_unit="millions",
                    projection_sha256=digest, scopes=result)
    assert json.loads(path.read_text(encoding="utf-8")) == expected
    print("Independent source transcription, four scope inventories and 40 rank envelopes match exactly.")
    print("Verified projection SHA256:", digest)


if __name__=="__main__":
    independent()
