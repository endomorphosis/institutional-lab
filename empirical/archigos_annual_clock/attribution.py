"""Separate continuation and late-cause restrictions of the frozen leadership clock."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.archigos_annual_clock.audit import ARCHIVE, ARCHIVE_SHA, load_window
from empirical.archigos_joint_trajectories.assay import EVENTS, FULL, VALID, gap, margins, summarize

FORECASTS = Path(__file__).with_name("report.json")
FORECASTS_SHA = "f4f73eddae4a56d944ca0a992194ba5d86691959d30a6988031bd354acce6b6a"


def crossed_paths(constant, fitted):
    """First-year paths fixed; swap either final survival or conditional late-cause mix."""
    cont = "continuing"
    survivor = (cont, cont)
    early = [(event, event) for event in EVENTS]
    late = [(cont, event) for event in EVENTS]
    for law in (constant, fitted):
        if (set(law) != set(FULL) or sum(law.values()) != 1
                or any(type(p) not in (F, int) or p < 0 or (p and k not in VALID)
                       for k, p in law.items())):
            raise ValueError("invalid absorbing path law")
    if any(constant[k] != fitted[k] for k in early):
        raise ValueError("different first-year paths")
    laws = {}
    for duration, dlaw in (("constant", constant), ("fitted", fitted)):
        target = sum(dlaw[k] for k in late)
        for mix, mlaw in (("constant", constant), ("fitted", fitted)):
            base = sum(mlaw[k] for k in late)
            if base <= 0:
                raise ValueError("conditional late cause mix undefined")
            law = dict.fromkeys(FULL, F(0))
            law.update({k: constant[k] for k in early})
            law[survivor] = dlaw[survivor]
            law.update({k: F(target) * mlaw[k] / base for k in late})
            laws[duration + "_duration_" + mix + "_mix"] = law
    return laws


def contrasts(laws, path):
    cc = laws["constant_duration_constant_mix"]
    fc = laws["fitted_duration_constant_mix"]
    cf = laws["constant_duration_fitted_mix"]
    ff = laws["fitted_duration_fitted_mix"]
    d1, d2 = gap(cc, fc, path), gap(cf, ff, path)
    m1, m2 = gap(cc, cf, path), gap(fc, ff, path)
    return dict(duration_first=d1, duration_second=d2, mix_first=m1, mix_second=m2,
                total=gap(cc, ff, path), duration_average=(d1+d2)/2,
                mix_average=(m1+m2)/2, duration_minus_mix=gap(cf, fc, path))


def _pinned(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("frozen input hash mismatch")
    return json.loads(raw)


def evaluate(forecasts=FORECASTS, observations=ARCHIVE):
    old = _pinned(forecasts, FORECASTS_SHA)
    counts = _pinned(observations, ARCHIVE_SHA)
    laws = {}
    for entry, models in old["laws"].items():
        def unpack(name):
            return {tuple(k.split("→")): F(v) for k, v in models[name]["mass"].items()}
        laws[entry] = crossed_paths(unpack("constant_annual"), unpack("two_horizon"))
    scores = {g: {k: contrasts(model, k) for k in VALID} for g, model in laws.items()}
    combined = {}
    for window, row in counts["windows"].items():
        groups = load_window(row)
        def summary(group):
            def paired(name):
                return summarize(group, lambda g, k: scores[g][k][name], compatible_only=True)
            return {name: paired(name) for name in scores[next(iter(scores))][VALID[0]]}
        all_entries = summary(groups)
        frozen = old["constant_minus_two_horizon_joint_brier"][window]
        if all_entries["total"]["paired_gap"] != list(map(F, frozen["paired_gap"])):
            raise ValueError("both switches no longer equal the frozen paired contrast")
        combined[window] = dict(all_entries=all_entries, by_entry={
            g: summary({g: paths}) for g, paths in groups.items()})
    return dict(schema="institutional-lab/archigos-clock-attribution/v1",
                annual_forecast_sha256=FORECASTS_SHA, trajectory_archive_sha256=ARCHIVE_SHA,
                comparisons=combined,
                laws={g: {name: dict(mass={"→".join(k): x for k, x in law.items()},
                                     one_year=margins(law)[0], five_year=margins(law)[1])
                          for name, law in models.items()} for g, models in laws.items()},
                scope="Matched model-input swap on previously observed cohorts; neither causal "
                      "attribution nor annual hazard identification.")


if __name__ == "__main__":
    print(json.dumps(evaluate(), sort_keys=True, indent=2, default=str))
