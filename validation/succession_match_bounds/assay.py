"""Binary end contrast under explicit hypothetical completion of unsupported rows."""

from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json
from pathlib import Path

from validation.succession_open_age_match.independent_review import raw


def contrast_bounds(factual, observed_alternative, missing):
    if any(type(v) is not int or v < 0 for v in (factual, observed_alternative, missing)):
        raise ValueError("counts must be nonnegative integers")
    return [factual - observed_alternative - missing, factual - observed_alternative]


def outcome(receipt):
    return int(receipt["end"] != "RIGHT_CENSORED")


def run(row):
    factual = raw(row)
    old = row["branch"]
    if old is not None:
        assert factual == old["priority"]
    return dict(seed=row["seed"], priority=factual,
                same_age_non_child=old["same_age_non_child"] if old else None)


def summarize(rows):
    assert [r["seed"] for r in rows] == list(range(100,116))
    supported = [r for r in rows if r["same_age_non_child"] is not None]
    factual = sum(outcome(r["priority"]) for r in rows)
    matched_factual = sum(outcome(r["priority"]) for r in supported)
    alt = sum(outcome(r["same_age_non_child"]) for r in supported)
    unknown = len(rows) - len(supported)
    lower, upper = contrast_bounds(factual, alt, unknown)
    return dict(rows=rows, denominator=len(rows), factual_events=factual,
                supported_factual_events=matched_factual, observed_alternative_events=alt,
                unsupported=unknown, full_panel_numerator_bounds=[lower, upper],
                full_panel_mean_bounds=[str(Fraction(k, len(rows))) for k in (lower, upper)],
                scope="hypothetical binary completion only; no unsupported intervention defined")


def evaluate():
    old = Path(__file__).parent.parent / "succession_open_age_match/report.json"
    rows = json.loads(old.read_text())["rows"]
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(run, rows)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
