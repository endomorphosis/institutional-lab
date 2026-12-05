"""Replay published CMTO residence snapshots and separately model missing outcomes."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
DATES = ("initial_lease", "2020-02-07", "2021-02-07", "2022-02-07")
DOI = "https://doi.org/10.1257/aer.20200407"
REPLICATION = "https://doi.org/10.3886/E193486V1"
SOURCES = {
    "no_lease_up_condition": dict(
        filename="cmto-aer-appendix.pdf", url="https://www.aeaweb.org/content/file?id=20485",
        page=37, figure="Online Appendix Figure 5", bytes=1647687,
        sha256="540db8c80dad4f8e63556d726f340230912e9655a901e96af069f31932ef6e2c",
        treatment=(538, 526, 506, 501), control=(166, 179, 178, 188), change=-59, se=66,
    ),
    "leased_households": dict(
        filename="cmto-aer-article.pdf",
        url="https://economics.mit.edu/sites/default/files/inline-files/creating-moves-to-opportunity.pdf",
        page=30, figure="Figure 6 (printed page 1310)", bytes=870862,
        sha256="a8d333fa23c4d6678d2d4360e59140b152264c30257355d77bc1f0647bdfd57b",
        treatment=(635, 638, 608, 586), control=(197, 219, 211, 224), change=-76, se=73,
    ),
}


def _tenth(value):
    return int(F(value.replace("−", "-")) * 10)


def _unique(label, text, pattern):
    values = re.findall(pattern, text, flags=re.I)
    if len(values) != 1:
        raise ValueError(f"expected one {label} annotation on the pinned page")
    return _tenth(values[0])


def verify_pdf(path, source):
    """Cross-check indexed label coordinates and printed change/SE on exact source bytes."""
    raw = path.read_bytes()
    if len(raw) != source["bytes"] or sha256(raw).hexdigest() != source["sha256"]:
        raise ValueError("PDF is not the pinned publication")
    page = str(source["page"])

    def extract(mode):
        return subprocess.check_output(
            ["pdftotext", mode, "-f", page, "-l", page, str(path), "-"], text=True,
        )

    charts = defaultdict(list)
    for word in ElementTree.fromstring(extract("-bbox")).findall(".//{*}word"):
        if word.text and re.fullmatch(r"\d{1,2}\.\d%", word.text):
            charts[F(word.attrib["xMin"])].append((F(word.attrib["yMin"]), _tenth(word.text[:-1])))
    if len(charts) != len(DATES) or any(len(v) != 2 for v in charts.values()):
        raise ValueError("pinned chart does not have four treatment/control columns")
    # The upper colored line/markers are treatment in both pinned charts.
    # Some control labels sit at different heights; use x positions, not text order.
    pairs = [tuple(n for _, n in sorted(charts[x])) for x in sorted(charts)]
    treatment, control = map(tuple, zip(*pairs, strict=True))
    layout = " ".join(extract("-layout").split())
    years = set(re.findall(r"Feb\.?\s+7,\s+(20\d\d)", layout))
    if years != {"2019", "2020", "2021", "2022"}:
        raise ValueError("pinned chart is missing a date label")
    change = _unique("initial-to-final change", layout, r"2022:\s*([−-]\d+\.\d)\s*pp")
    se = _unique("standard error", layout, r"SE:\s*\((\d+\.\d)\)")
    if (treatment, control, change, se) != tuple(source[k] for k in ("treatment", "control", "change", "se")):
        raise ValueError("pinned chart disagrees with source transcription")
    return treatment, control, change, se


def missing_bounds(p_t, p_c, q_t, q_c):
    """Sharp one-date bounds with compatible observed rates and coverage, all exact."""
    p_t, p_c, q_t, q_c = (F(x) if type(x) in (int, F) else None for x in (p_t, p_c, q_t, q_c))
    if (any(x is None or not 0 <= x <= 1 for x in (p_t, p_c, q_t, q_c))
            or q_t == 0 or q_c == 0):
        raise ValueError("exact observed rates in [0,1] and coverage in (0,1] required")
    base = q_t * p_t - q_c * p_c
    return base - (1 - q_c), base + (1 - q_t)


def _plot(source):
    t, c = source["treatment"], source["control"]
    gaps = tuple(x - y for x, y in zip(t, c, strict=True))
    if gaps[-1] - gaps[0] != source["change"]:
        raise ValueError("displayed endpoint difference does not reproduce the printed change")
    return {
        "source": {k: source[k] for k in ("filename", "url", "page", "figure", "sha256", "bytes")},
        "unit": "tenths of a percentage point",
        "initial_measure_average_move_date": "2019-02-07",
        "rows": [dict(date=d, treatment_adjusted=t_i, control_observed=c_i, difference=gap)
                 for d, t_i, c_i, gap in zip(DATES, t, c, gaps, strict=True)],
        "reported_initial_to_final_change": source["change"],
        "reported_standard_error_of_change": source["se"],
    }


def report():
    app = SOURCES["no_lease_up_condition"]

    def sensitivity(q_t, q_c):
        pairs = [missing_bounds(F(app["treatment"][i], 1000), F(app["control"][i], 1000), q_t, q_c)
                 for i in (0, -1)]
        (l0, u0), (l1, u1) = pairs
        return {
            "treatment_coverage": str(q_t), "control_coverage": str(q_c),
            "initial_difference": [str(l0), str(u0)], "final_difference": [str(l1), str(u1)],
            "change_if_date_completions_unrestricted": [str(l1 - u0), str(u1 - l0)],
        }

    final_gap = F(app["treatment"][-1] - app["control"][-1], 1000)
    return {
        "schema": "institutional-lab/cmto-later-residence/v1",
        "paper": DOI, "replication_archive": REPLICATION,
        "published_snapshots": {k: _plot(s) for k, s in SOURCES.items()},
        "hypothetical_only": {
            "assumptions": [
                "Treat displayed Appendix 5 rates as if they were compatible standardized observed rates.",
                "Coverage scenarios apply to both dates; they are not estimates or voucher retention.",
                "Outcomes for untracked units can be either binary value at each date without transition restrictions.",
            ],
            "unit": "fraction of opening target cohort",
            "equal_coverage_minimum_for_strictly_positive_final_lower_bound_is_exclusive": str(1 / (1 + final_gap)),
            "scenarios": [sensitivity(*args) for args in ((F(3, 4), F(3, 4)),
                                                          (F(4, 5), F(4, 5)),
                                                          (F(17, 20), F(4, 5)))],
        },
        "limits": [
            "Appendix 5 removes lease-up conditioning but refers to the tracking rules in Figure 6.",
            "The pooled control is a raw mean; adjusted treatment is that mean plus a housing-authority fixed-effect estimate.",
            "No matching observed/missing arm-by-authority counts found in the public materials checked.",
            "Qualifying-area snapshots are not linked returns, same-neighborhood residence, or political exit.",
            "The sensitivity bounds are not estimated full-cohort effects or statistical intervals.",
        ],
    }


def pretty(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(report()), end="")
