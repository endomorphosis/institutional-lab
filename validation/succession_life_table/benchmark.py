"""Sparse conditional-survival targets from Statistics Sweden's printed page 407."""
from fractions import Fraction
import json

AGES = (20, 30, 40, 50, 60, 70, 80, 90)
# Selected integer landmarks from the *printed* "Kvarlevande" column.
# These are not raw death counts, and not copied HLD data files.
SURVIVORS = {
    "1751–1790": {
        "male": (5679, 5101, 4477, 3699, 2775, 1609, 514, 35),
        "female": (5939, 5454, 4848, 4143, 3311, 2057, 692, 60),
    },
    "1791–1815": {
        "male": (5997, 5436, 4811, 3993, 2928, 1621, 413, 10),
        "female": (6292, 5803, 5184, 4447, 3473, 2065, 591, 23),
    },
}


def survival(survivors, start, end):
    if start not in survivors or end not in survivors or end <= start:
        raise ValueError("require increasing published age landmarks")
    if not 0 <= survivors[end] <= survivors[start] or not survivors[start]:
        raise ValueError("invalid life-table survivors")
    return Fraction(survivors[end], survivors[start])


def hard_cap_fit(targets):
    """Every cutoff gives a run of ones followed by zeros, including both extremes."""
    if not targets or not all(0 <= p <= 1 for p in targets):
        raise ValueError("require at least one valid survival target")
    return min(max(abs(int(i < k) - p) for i, p in enumerate(targets))
               for k in range(len(targets) + 1))


def _prob(p):
    return round(float(p), 6)


def evaluate():
    results = {}
    for period, strata in SURVIVORS.items():
        results[period] = {}
        for sex, values in strata.items():
            levels = dict(zip(AGES, values, strict=True))
            targets = [survival(levels, 20, end) for end in AGES[1:]]
            assert all(a >= b for a, b in zip(targets, targets[1:]))
            results[period][sex] = dict(
                conditional_survival_from_age_20={str(age): _prob(p)
                                                   for age, p in zip(AGES[1:], targets, strict=True)},
                decade_death_probability={str(x): _prob(1 - survival(levels, x, y))
                                          for x, y in zip(AGES, AGES[1:])},
                best_hard_cap_max_absolute_error=_prob(hard_cap_fit(targets)))
    return dict(
        source="Statistics Sweden, printed page 407, Kvarlevande, via Human Life-Table Database",
        published_age_landmarks=list(AGES), conditioning_age=20,
        type="all-cause period population survival; not incumbent mortality",
        results=results)


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2, sort_keys=True))
