"""Compare historical NYC availability with nonaligned public asking-rent bands."""
import argparse
import csv
from decimal import Decimal as D
from hashlib import file_digest
import json
from pathlib import Path

from .estimate import WEIGHTS, Unit, count, estimate, index_rows, join, read_source, total_weights


SOURCES_2021 = {
    "all_units": "0b5a58855f65e88f610188d33076a1e86806dccfae037810911bb77f91185b74",
    "vacant": "450e5cfd48b27d59ab2e37cc68f2983343b76f52be0c1b0ca1a376a5b0fd1475",
}


def read_2021(path, key):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SOURCES_2021[key]:
            raise ValueError(f"source digest does not match pinned 2021 PUF: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def join_2021(all_rows, vacant_rows):
    """The 2021 vacancy file includes for-sale, unavailable, and dual-status records."""
    a, v = index_rows(all_rows), index_rows(vacant_rows)
    if any(row["OCC"] not in ("1", "2", "3", "4") for row in a.values()):
        raise ValueError("unknown 2021 occupancy code")
    if set(v) != {k for k, row in a.items() if row["OCC"] != "1"}:
        raise ValueError("incomplete 2021 vacant roster")

    out = []
    for key, u in a.items():
        if u["OCC"] != "2":
            continue
        rent_row = v[key]
        b, r = u["BEDROOMS"], rent_row["ASKINGRENT"]
        bf, rf = u["I_BEDROOMS"], rent_row["I_ASKINGRENT"]
        if b not in tuple("0123456") or r not in ("1", "2", "3", "4", "5"):
            raise ValueError("unknown 2021 bedroom or rental category")
        if bf not in ("0", "1") or rf not in ("0", "1"):
            raise ValueError("unknown 2021 allocation flag")
        weights = tuple(D(u[w]) for w in WEIGHTS)
        if any(not x.is_finite() or x < 0 for x in weights) or weights[0] <= 0:
            raise ValueError("invalid survey weight")
        if weights != tuple(D(rent_row[w]) for w in WEIGHTS):
            raise ValueError("2021 files have different weights for the same unit")
        out.append(Unit(int(b), int(r), bf == "1", rf == "1", weights))
    return out


def share(group, universe_weights):
    return estimate(tuple(100 * n / d for n, d in zip(total_weights(group), universe_weights, strict=True)))


def _range(lower, upper):
    return [round(float(total_weights(group)[0]), 4) for group in (lower, upper)]


def compare(earlier, later):
    """Within-cycle estimates and fixed-weight bounds, not a paired change test."""
    e_tot, l_tot = total_weights(earlier), total_weights(later)
    if any(x <= 0 for x in (*e_tot, *l_tot)):
        raise ValueError("positive full and replicate domain totals required")

    by_bedrooms = {}
    for b in (1, 2, 3):
        el = [u for u in earlier if u.bedrooms >= b and u.rent_band <= 2]
        eh = [u for u in earlier if u.bedrooms >= b and u.rent_band <= 3]
        lc = [u for u in later if u.bedrooms >= b and u.rent_band == 1]

        el_flags = [u for u in el if not u.bedroom_allocated and not u.rent_allocated]
        eh_flags = [u for u in earlier if (u.bedrooms >= b or u.bedroom_allocated)
                    and (u.rent_band <= 3 or u.rent_allocated)]
        lc_upper = [u for u in later if (u.bedrooms >= b or u.bedroom_allocated)
                    and (u.rent_band == 1 or u.rent_allocated)]

        # The printed 2023 lower band could include exactly the threshold.
        # It only provides a point-estimate upper comparator for strict <$2,400.
        # Do not assume a cross-cycle replicate alignment or report a change SE.
        lower_gap = total_weights(el)[0] - total_weights(lc)[0]
        robust_gap = total_weights(el_flags)[0] - total_weights(lc_upper)[0]
        by_bedrooms[str(b)] = {
            "2021_guaranteed_by_released_band": count(el),
            "2021_possible_by_released_band": count(eh),
            "2021_band_only_share_pct": [share(el, e_tot), share(eh, e_tot)],
            "2023_lower_released_band": count(lc),
            "2023_lower_released_band_share_pct": share(lc, l_tot),
            "2021_fixed_weight_band_plus_allocation_range": _range(el_flags, eh_flags),
            "2023_fixed_weight_upper_with_allocation": round(float(total_weights(lc_upper)[0]), 4),
            "minimum_2021_minus_2023_units_band_only": round(float(lower_gap), 4),
            "minimum_2021_minus_2023_units_with_allocation_stress": round(float(robust_gap), 4),
        }
    return {
        "schema": "institutional-lab/nychvs-rental-fit-cross-cycle/v1",
        "scope": "Nominal strict $2,400 benchmark, OCC=2 in each release, no paired inference",
        "2021_sources_sha256": SOURCES_2021,
        "2021_pooled": count(earlier),
        "2023_pooled": count(later),
        "2021_rent_allocation_flag_n": sum(u.rent_allocated for u in earlier),
        "2023_rent_allocation_flag_n": sum(u.rent_allocated for u in later),
        "minimum_bedrooms": by_bedrooms,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("all_2021", "vacant_2021", "all_2023", "vacant_2023"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    r = compare(
        join_2021(read_2021(a.all_2021, "all_units"), read_2021(a.vacant_2021, "vacant")),
        join(read_source(a.all_2023, "all_units"), read_source(a.vacant_2023, "vacant")),
    )
    print(json.dumps(r, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
