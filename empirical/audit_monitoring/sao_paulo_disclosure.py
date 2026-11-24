"""Reproduce the 2008 São Paulo flier experiment from a pinned public RData file."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, stdev


SOURCE = "https://dataverse.harvard.edu/api/access/datafile/5256832"
SOURCE_SHA256 = "d5892c914d79337463321aeb5b4bffb08283ef8f5ddcc248146cc4c8f1a5dc0e"


@dataclass(frozen=True)
class Precinct:
    pair: str
    treated: int
    registered: int
    turnout: float
    marta_share: float
    kassab_share: float
    blank: int
    null: int
    prior_pt_share: float

    def outcomes(self, named: str) -> dict[str, float]:
        """Rates in fractions; candidate shares use all ballots cast."""
        if named not in ("marta", "kassab"):
            raise ValueError("unknown candidate")
        if self.registered <= 0 or min(self.blank, self.null) < 0:
            raise ValueError("invalid ballot counts")
        if not all(0 <= v <= 1 for v in (
            self.marta_share, self.kassab_share, self.turnout, self.prior_pt_share
        )):
            raise ValueError("invalid precinct rates")
        if self.blank + self.null > self.registered:
            raise ValueError("too many blank and null ballots")
        target, opponent = (self.marta_share, self.kassab_share)
        if named == "kassab":
            target, opponent = opponent, target
        return {
            "named_share_of_cast_ballots": target,
            "opponent_share_of_cast_ballots": opponent,
            "turnout": self.turnout,
            "blank_per_registered": self.blank / self.registered,
            "null_per_registered": self.null / self.registered,
        }


def ballot_accounting(rows: list[Precinct]) -> dict:
    """Do not infer vote counts from archived columns that fail this identity."""
    def residual(row: Precinct) -> float:
        return ((row.marta_share + row.kassab_share - 1) * row.turnout
                + (row.blank + row.null) / row.registered)

    return {
        "tolerance_fraction": 1e-8,
        "by_assignment": {
            name: {
                "rows": len(gaps),
                "rows_not_reconciling": sum(gap > 1e-8 for gap in gaps),
                "rows_with_gap_over_one_pp": sum(gap > 0.01 for gap in gaps),
                "max_absolute_gap_pp": round(100 * max(gaps), 8),
            }
            for name, assignment in (("treated", 1), ("control", 0))
            if (gaps := [abs(residual(row)) for row in rows if row.treated == assignment])
        },
    }


def split_pairs(precincts: list[Precinct]) -> list[tuple[Precinct, Precinct]]:
    groups: dict[str, dict[int, Precinct]] = defaultdict(dict)
    for row in precincts:
        if row.treated not in (0, 1) or row.treated in groups[row.pair]:
            raise ValueError("each pair must have one treated and one control")
        groups[row.pair][row.treated] = row
    if len(groups) < 2 or any(set(g) != {0, 1} for g in groups.values()):
        raise ValueError("need at least two complete matched pairs")
    return [(group[1], group[0]) for _, group in sorted(groups.items())]


def estimates(diffs: list[float]) -> dict[str, float | list[float]]:
    effect = mean(diffs)
    se = stdev(diffs) / sqrt(len(diffs))
    return {
        "effect_pp": round(effect, 8),
        "se_pp": round(se, 8),
        "normal_95_pp": [round(effect - 1.96 * se, 8), round(effect + 1.96 * se, 8)],
    }


def paired_effects(rows: list[Precinct], named: str) -> dict:
    diffs = defaultdict(list)
    pairs = split_pairs(rows)
    for treated, control in pairs:
        y0, y1 = control.outcomes(named), treated.outcomes(named)
        for key in y1:
            diffs[key].append(100 * (y1[key] - y0[key]))
    return {"n_pairs": len(pairs), "outcomes": {k: estimates(v) for k, v in diffs.items()}}


def adjusted_hc2(rows: list[Precinct], named: str) -> dict:
    """Published adjustment: treatment, pair fixed effects, prior vote, size."""
    import numpy as np

    pairs = split_pairs(rows)
    ordered = [row for pair in pairs for row in pair]
    n = len(ordered)
    pair_dummy = np.eye(len(pairs)).repeat(2, axis=0)[:, 1:]
    x = np.column_stack((
        np.ones(n), [row.treated for row in ordered], pair_dummy,
        [row.prior_pt_share for row in ordered], [row.registered / 1000 for row in ordered],
    ))
    q, r = np.linalg.qr(x, mode="reduced")
    if np.linalg.matrix_rank(r) != x.shape[1]:
        raise ValueError("rank-deficient adjustment")
    leverage = (q * q).sum(axis=1)
    if np.any(leverage >= 1 - 1e-12):
        raise ValueError("unit leverage makes HC2 undefined")
    weights = np.linalg.solve(r, q.T)[1, :]
    result = {}
    for key in ("named_share_of_cast_ballots", "turnout", "blank_per_registered"):
        y = 100 * np.array([row.outcomes(named)[key] for row in ordered])
        residual = y - q @ (q.T @ y)
        effect = float(weights @ y)
        se = sqrt(float((weights**2 * residual**2 / (1 - leverage)).sum()))
        result[key] = {
            "effect_pp": round(effect, 8),
            "se_pp": round(se, 8),
            "normal_95_pp": [round(effect - 1.96 * se, 8), round(effect + 1.96 * se, 8)],
        }
    return result


def checked_source(path: Path) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("source file SHA-256 does not match Dataverse V1")


def _whole(v) -> int:
    if isinstance(v, str) and v in {"0", "1"}:
        return int(v)
    if not isfinite(v) or int(v) != v:
        raise ValueError("expected an integer count")
    return int(v)


def report(path: Path) -> dict:
    checked_source(path)
    import rdata  # Optional, used only to regenerate this report from the original archive.

    objects = rdata.read_rda(path)
    results = {}
    match_ids = set()
    columns = (
        "match.id", "treat", "voters", "turnout", "marta.pr", "kassab.pr",
        "branco.votes", "nulo.votes", "pt.pref.04",
    )
    for named in ("marta", "kassab"):
        frame = objects[named + ".data"].loc[:, list(columns)]
        rows = [
            Precinct(str(pair), _whole(t), _whole(v), o, m, k, _whole(b), _whole(z), p)
            for pair, t, v, o, m, k, b, z, p in frame.itertuples(index=False, name=None)
        ]
        pairs = {row.pair for row in rows}
        if len(rows) != 200 or len(pairs) != 100 or pairs & match_ids:
            raise ValueError("unexpected matched experiment roster")
        match_ids.update(pairs)
        results[named] = {
            "unadjusted_paired": paired_effects(rows, named),
            "adjusted_hc2": adjusted_hc2(rows, named),
            "ballot_accounting_diagnostic": ballot_accounting(rows),
        }
    return {
        "paper": "https://doi.org/10.1017/S0007123421000727",
        "replication_deposit": "https://doi.org/10.7910/DVN/PQ4JEZ",
        "source_url": SOURCE,
        "source_sha256": SOURCE_SHA256,
        "assignment_unit": "precinct; separate matched-pair experiments per flier",
        "results_by_named_candidate": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rdata", type=Path)
    print(json.dumps(report(parser.parse_args().rdata), indent=2, sort_keys=True))
