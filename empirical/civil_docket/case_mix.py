"""Replay U.S. Courts C-12 aged civil pending stocks by case category."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "https://www.uscourts.gov/sites/default/files/document/jb_c12_0930.2025.pdf"
AS_OF = ("2024-09-30", "2025-09-30")
PROJECTION = "Selected printed aged-case counts, first two numeric columns"
TOP = ("contract", "real_property", "torts", "statutory")
PRODUCT = ("product_airplane", "product_marine", "product_motor_vehicle",
           "product_asbestos", "product_health_care_pharma", "product_other")
RIGHTS = ("civil_rights", "civil_rights_employment", "civil_rights_housing",
          "prisoner_civil_rights")
ROWS = {*TOP, *PRODUCT, *RIGHTS, "total", "product_liability", "prisoner_petitions"}


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate projection key: {k}")
        result[k] = v
    return result


def validate(data):
    if (not isinstance(data, dict)
            or set(data) != {"source", "table", "as_of", "projection", "rows"}
            or data["source"] != SOURCE or data["table"] != "C-12"
            or data["as_of"] != list(AS_OF) or data["projection"] != PROJECTION):
        raise ValueError("wrong source or observation scope")
    rows = data["rows"]
    if not isinstance(rows, dict) or set(rows) != ROWS:
        raise ValueError("incomplete or unexpected row set")
    for row in rows.values():
        if (not isinstance(row, list) or len(row) != 2
                or any(type(n) is not int or n < 0 for n in row)):
            raise ValueError("expected two nonnegative integer counts per row")
    for i in range(2):
        n = {k: r[i] for k, r in rows.items()}
        if (n["total"] != sum(n[k] for k in TOP)
                or n["product_liability"] != sum(n[k] for k in PRODUCT)):
            raise ValueError("printed partition does not reconcile")
        if (n["product_liability"] > n["torts"]
                or n["civil_rights"] + n["prisoner_petitions"] > n["statutory"]
                or n["prisoner_civil_rights"] > n["prisoner_petitions"]
                or n["civil_rights_employment"] + n["civil_rights_housing"] > n["civil_rights"]):
            raise ValueError("selected child rows exceed parent")
    return rows


def difference(whole, part):
    return [a - b for a, b in zip(whole, part, strict=True)]


def counts(levels):
    before, after = levels
    return {"as_of_counts": [before, after], "change": after - before}


def build(projection_bytes):
    data = json.loads(projection_bytes, object_pairs_hook=_unique)
    rows = validate(data)
    total, product, other = (rows[k] for k in ("total", "product_liability", "product_other"))
    return {
        "schema": "institutional-lab/civil-docket-case-mix/v1",
        "source": SOURCE,
        "table": "C-12",
        "as_of": list(AS_OF),
        "projection_sha256": sha256(projection_bytes).hexdigest(),
        "scope": "reported pending stocks aged at least three years; not filing cohorts",
        "total": counts(total),
        "broad_actions": {k: counts(rows[k]) for k in TOP},
        "nonoverlapping_components": {
            "product_other": counts(other),
            "product_except_other": counts(difference(product, other)),
            "outside_product_liability": counts(difference(total, product)),
        },
        "product_liability": counts(product),
        "exclude_product_liability": counts(difference(total, product)),
        "exclude_one_product_subcategory": {k: counts(difference(total, rows[k])) for k in PRODUCT},
        "selected_rights_rows": {k: counts(rows[k]) for k in RIGHTS},
    }


def render(projection_bytes):
    return json.dumps(build(projection_bytes), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(render((HERE / "c12_observations.json").read_bytes()), end="")
