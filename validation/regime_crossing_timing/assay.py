"""Separate current/next queue first crossings and screened-preference turnover."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from validation.regime_crossing_incidence import assay as incidence
from validation.regime_migration_risk_set import assay as risk

HERE = Path(__file__).resolve().parent
SEEDS = (904, 905, 906, 907)
BINS = ("off", "on")


class TimingWorld(risk.LandmarkWorld):
    snapshot_ticks = (1, 2, 3, 4)


def empty_bins():
    return {label: dict(exposures=0, current_cross=0, death_before_next_queue=0,
                        next_queue_risk=0,
                        next={g: dict(risk=0, next_cross=0, alive_noncross=0) for g in BINS})
            for label in BINS}


def preference(choices, pid):
    return "on" if choices.get(pid, (None, None))[1] is not None else "off"


def movers(row):
    ids = {}
    for move in row["moves"]:
        for pid in move["people"]:
            if pid in ids:
                raise ArithmeticError("multiple same-queue crossings")
            ids[pid] = move["origin"], move["destination"]
    return ids


def one_timing(case, snapshots, t):
    initial = dict(case["founders"])
    now_risk, now_pick = snapshots[t]
    next_risk, next_pick = snapshots[t+1]
    first, second = case["trace"][t-1:t+1]
    if (first["tick"], second["tick"]) != (t, t+1):
        raise ArithmeticError("unmatched two-queue observation window")
    close1, close2 = dict(first["living"]), dict(second["living"])
    cross1, cross2 = movers(first), movers(second)
    start = {p: i for p, i in now_risk.items() if p in initial}
    later = {p: i for p, i in next_risk.items() if p in initial}
    if set(later) - (set(start) - cross1.keys()):
        raise ArithmeticError("next queue is not a subset of uncrossed first-queue risk")
    result = empty_bins()
    for pid, src in start.items():
        if initial[pid] != src:
            raise ArithmeticError("risk member not at opening origin")
        g = result[preference(now_pick, pid)]
        g["exposures"] += 1
        if pid in cross1:
            i, j = cross1[pid]
            if i != src or j == src or close1.get(pid) != j:
                raise ArithmeticError("bad first-queue chronology or post-queue death")
            g["current_cross"] += 1
            continue
        if close1.get(pid) != src:
            raise ArithmeticError("founder disappeared after pre-queue snapshot or moved without crossing")
        if pid not in later:
            if pid in close2 or pid in cross2:
                raise ArithmeticError("founder outside next risk set not a death")
            g["death_before_next_queue"] += 1
            continue
        if later[pid] != src:
            raise ArithmeticError("origin changed before next queue")
        h = g["next"][preference(next_pick, pid)]
        g["next_queue_risk"] += 1
        h["risk"] += 1
        if pid in cross2:
            i, j = cross2[pid]
            if i != src or j == src or close2.get(pid) != j:
                raise ArithmeticError("bad next-queue chronology or post-queue death")
            h["next_cross"] += 1
        else:
            if close2.get(pid) != src:
                raise ArithmeticError("founder disappeared after next queue or moved unlogged")
            h["alive_noncross"] += 1
    check_flow(result)
    return result


def check_flow(bins):
    for g in bins.values():
        if (g["exposures"] != g["current_cross"] + g["death_before_next_queue"] + g["next_queue_risk"]
                or g["next_queue_risk"] != sum(h["risk"] for h in g["next"].values())
                or any(h["risk"] != h["next_cross"] + h["alive_noncross"] for h in g["next"].values())):
            raise ArithmeticError("two-queue risk flow does not close")


def reconcile(bins, original):
    outcomes, screened = incidence.totals([original], "refreshed_screened")
    for label, g in bins.items():
        crossed = g["current_cross"] + sum(h["next_cross"] for h in g["next"].values())
        if (g["exposures"], crossed) != screened[label]:
            raise ArithmeticError("timing bins disagree with unchanged incidence observer")
    if (sum(g["death_before_next_queue"] for g in bins.values()) != outcomes["death_before_cross"]
            or sum(h["alive_noncross"] for g in bins.values() for h in g["next"].values())
            != outcomes["alive_without_cross"]):
        raise ArithmeticError("timing competing outcomes disagree with original")


def check_landmark_bridge(earlier, later):
    """The linked next-queue risk at tick 2 is the full tick-3 starting cohort."""
    for name in BINS:
        earlier_count = tuple(sum(g["next"][name][k] for g in earlier.values())
                              for k in ("risk", "next_cross"))
        if earlier_count != (later[name]["exposures"], later[name]["current_cross"]):
            raise ArithmeticError("adjacent landmark risk or crossing totals disagree")


def summarize(rows):
    total = empty_bins()
    for row in rows:
        for label, values in row.items():
            dest = total[label]
            for k, v in values.items():
                if k == "next":
                    for name, next_counts in v.items():
                        for counter, count in next_counts.items():
                            dest[k][name][counter] += count
                else:
                    dest[k] += v
    check_flow(total)
    for g in total.values():
        current = g["current_cross"]
        later = sum(h["next_cross"] for h in g["next"].values())
        n, remaining = g["exposures"], g["next_queue_risk"]
        g["rates"] = dict(current=str(F(current, n)) if n else None,
                          next_given_still_at_risk=str(F(later, remaining)) if remaining else None,
                          two_queue=str(F(current+later, n)) if n else None)
    return total


def aggregate(cells, forecasts):
    output = {}
    for t in map(str, risk.LANDMARKS):
        binary = incidence.score([c["rows"][t] for c in cells], forecasts[t])
        output[t] = dict(timing=summarize([c["timing"][t] for c in cells]),
                         frozen_two_queue_score=binary)
    return output


def report():
    if set(SEEDS) & (set(risk.SEEDS) | set(incidence.TARGET_SEEDS)):
        raise ValueError("timing seeds overlap prior risk-set or incidence seeds")
    forecasts = incidence.training_forecasts()
    cells = []
    for env, seed, p, case, snapshots in risk.observed_panel(SEEDS, TimingWorld):
        original = risk.score_case(case, snapshots)
        timing = {str(t): one_timing(case, snapshots, t) for t in risk.LANDMARKS}
        check_landmark_bridge(timing["2"], timing["3"])
        for t, bins in timing.items():
            reconcile(bins, original[t])
        cells.append(dict(environment=env, seed=seed, placement=list(p),
                          trace_sha256=case["trace_sha256"], rows=original, timing=timing))
    incidence.validate_panel(cells, SEEDS)
    return dict(schema="institutional-lab/regime-crossing-timing/v1",
                status="Synthetic audit of timing, not a separate timing forecast",
                design_sha256=risk.pinned.DESIGN_SHA256, worlds=len(cells), seeds=SEEDS,
                landmarks=risk.LANDMARKS, prior_forecast_sha256=sha256(risk.base.encode(forecasts)).hexdigest(),
                by_landmark=aggregate(cells, forecasts),
                by_seed={str(s): aggregate([c for c in cells if c["seed"] == s], forecasts)
                         for s in SEEDS},
                by_environment={e: aggregate([c for c in cells if c["environment"] == e], forecasts)
                                for e in risk.base.ENVIRONMENTS}, cells=cells)


if __name__ == "__main__":
    print(risk.base.encode(report()).decode("ascii"), end="")
