"""Re-estimate main columns of Alt, Bueno de Mesquita and Rose (2011), Tables 4–5."""

import argparse
import hashlib
import json
from math import sqrt
from pathlib import Path


SOURCE = "https://dataverse.harvard.edu/api/access/datafile/2138289?format=original"
SHA256 = "8dee38f246ff71787494dc38ff5f0d7acd7791d5bcd36fcbfcd8d23b4e04fc80"
MD5_IN_DEPOSIT = "5ce185481ff0832f6dc646816aaa8c29"
TABLE4 = frozenset("AL FL GA IN LA SC PA WV OK NC TN MO KY MS".split())
TABLE5 = frozenset("DE MD NJ OH OR CT ID IL NY UT WA".split())
TABLE5_BORROWING_EXTRA = frozenset("ME NE MA MN NV ND WI KS SD IA TX".split())
OUTCOMES = {
    "spending_log_per_capita": "logrgovexpupdated",
    "tax_log_per_capita": "logtaxtotupdated",
    "borrowing_cost_bps": "ave",
    "economic_growth_pp": "growth100",
}
CONTROLS = "stinc stpop demgov majdems majdemh comps comph div yrspolexp_new".split()
TERMS = ("firsttermeligible", "secondtermlameduck")


def source_bytes(path: Path) -> bytes:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("original Dataverse Stata file did not match the pinned SHA-256")
    return raw


def read_source(path: Path):
    from io import BytesIO
    import pandas as pd

    data = pd.read_stata(BytesIO(source_bytes(path)), convert_categoricals=False)
    data["calendar_year"] = data.year.dt.year
    if data.duplicated(["state", "calendar_year"]).any():
        raise ValueError("duplicate state-year")
    return data


def sample(data, table: int, outcome: str, drop_state=None):
    if table not in (4, 5) or outcome not in OUTCOMES.values():
        raise ValueError("unexpected table or outcome")
    covariates = [*CONTROLS, *(("kidsaged",) if outcome != "growth100" else ())]
    fields = ["state", "calendar_year", outcome, *TERMS, *covariates]
    if table == 4:
        match = data.state.isin(TABLE4)
    elif outcome == "ave":
        # The published Table 5 note excludes the earlier two-year Texas terms.
        match = data.state.isin(TABLE5 | TABLE5_BORROWING_EXTRA) & (
            (data.state != "TX") | (data.calendar_year >= 1979)
        )
    else:
        match = data.state.isin(TABLE5) & (data.calendar_year >= 1960)
    if drop_state is not None:
        match &= data.state != drop_state
    return data.loc[match, fields].dropna(), covariates


def fit_raw(y, x, groups):
    """QR OLS, HC1 covariance, and state-cluster covariance with CR1 scaling."""
    import numpy as np

    q, r = np.linalg.qr(x, mode="reduced")
    n, k = x.shape
    if np.linalg.matrix_rank(r) != k or n <= k:
        raise ValueError("unidentified or saturated design")
    beta = np.linalg.solve(r, q.T @ y)
    hat_weights = np.linalg.solve(r, q.T)
    resid = y - x @ beta
    weighted = hat_weights * resid
    hc1 = (weighted @ weighted.T) * n / (n - k)
    unique = sorted(set(groups))
    g = len(unique)
    if g < 2:
        raise ValueError("need at least two states for cluster sensitivity")
    scores = np.array([weighted[:, groups == value].sum(axis=1) for value in unique])
    cr1 = (scores.T @ scores) * g / (g - 1) * (n - 1) / (n - k)
    return beta, hc1, cr1


def design(frame, outcome: str, covariates: list[str]):
    import numpy as np
    import pandas as pd

    y = frame[outcome].to_numpy(dtype=float)
    years = frame.calendar_year.to_numpy(dtype=float)
    states = pd.get_dummies(frame.state, drop_first=True, dtype=float).to_numpy()
    times = pd.get_dummies(frame.calendar_year, drop_first=True, dtype=float).to_numpy()
    trends = states * ((years - years.mean()) / 10)[:, None]
    z = frame[covariates].to_numpy(dtype=float)
    if (z.std(axis=0) == 0).any():
        raise ValueError("empty variation in controls")
    z = (z - z.mean(axis=0)) / z.std(axis=0)
    x = np.column_stack((
        np.ones(len(frame)), frame[list(TERMS)].to_numpy(dtype=float), z, states, times, trends,
    ))
    return y, x, frame.state.to_numpy()


def result_for(data, table: int, outcome: str) -> dict:
    frame, controls = sample(data, table, outcome)
    y, x, groups = design(frame, outcome, controls)
    beta, hc1, cr1 = fit_raw(y, x, groups)
    states = sorted(set(groups))
    sensitivity = {}
    if outcome in ("logrgovexpupdated", "logtaxtotupdated"):
        omitted = []
        for state in states:
            sub, _ = sample(data, table, outcome, drop_state=state)
            b, _, _ = fit_raw(*design(sub, outcome, controls))
            omitted.append(b)
        sensitivity = {
            "leave_one_state_out": {
                term: [round(float(min(b[i] for b in omitted)), 8),
                       round(float(max(b[i] for b in omitted)), 8)]
                for i, term in enumerate(TERMS, 1)
            },
        }
    return {
        **sensitivity,
        "n": len(frame),
        "n_states": len(states),
        "years": [int(frame.calendar_year.min()), int(frame.calendar_year.max())],
        "estimates": {
            key: {
                "coefficient": round(float(beta[i]), 8),
                "hc1_se": round(sqrt(float(hc1[i, i])), 8),
                "state_cr1_se": round(sqrt(float(cr1[i, i])), 8),
            }
            for i, key in enumerate(TERMS, 1)
        },
    }


def report(path: Path) -> dict:
    data = read_source(path)
    return {
        "paper": "https://doi.org/10.1017/S0022381610000940",
        "source_url": SOURCE,
        "source_sha256": SHA256,
        "source_original_md5": MD5_IN_DEPOSIT,
        "replication_deposit": "https://doi.org/10.7910/DVN/CVYCFY",
        "tables": {
            str(table): {name: result_for(data, table, field) for name, field in OUTCOMES.items()}
            for table in (4, 5)
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stata", type=Path)
    print(json.dumps(report(parser.parse_args().stata), indent=2, sort_keys=True))
