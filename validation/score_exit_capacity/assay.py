"""Exact three-jurisdiction test of exit discipline against display."""
from dataclasses import dataclass
from itertools import product
import json

from validation.eligibility_retention.assay import ACTIONS, COSTS, SIGNALS
TRUE_ORIGIN = (1, 4, 0)
OFFICIAL_ORIGIN = (1, 4, 4)
PASS_COUNT = SIGNALS["gameable"]
_SCALED_COST = tuple(8 * v for v in COSTS["capable"])
if any(int(v) != v for v in _SCALED_COST):
    raise ValueError("The cost scale must preserve exact effort costs")
COST_X8 = tuple(int(v) for v in _SCALED_COST)
RENT = 8
EXIT_LOSS_X8 = 3
ALWAYS, CONTESTABLE, IMMOBILE = 2, 4, 2


@dataclass(frozen=True)
class Settlement:
    demand: int
    arrivals: tuple[int, int]
    resident_value: int
    private_payoff_x8: int


def settle(action: str, informed: int, slots: tuple[int, int], c_access: bool) -> Settlement:
    """Allocate B then C by fixed priority, among strictly preferred routes."""
    a = ACTIONS.index(action)
    if type(informed) is not int or not 0 <= informed <= CONTESTABLE:
        raise ValueError("informed must count 0 through 4 contestable residents")
    if len(slots) != 2 or any(type(k) is not int or k < 0 for k in slots):
        raise ValueError("expected two nonnegative receiving capacities")
    if type(c_access) is not bool:
        raise TypeError("c_access must be boolean")

    actual = TRUE_ORIGIN[a]
    outside = [(6, 5)] * ALWAYS + [(3, 2 if c_access else -1)] * CONTESTABLE + [(-1, -2)] * IMMOBILE
    truth = [False] * ALWAYS + [i < informed for i in range(CONTESTABLE)] + [False] * IMMOBILE
    demand, arrivals, resident_value = 0, [0, 0], 0
    for menu, informed_resident in zip(outside, truth, strict=True):
        perceived = actual if informed_resident else OFFICIAL_ORIGIN[a]
        preferred = [j for j, value in enumerate(menu) if value > perceived]
        demand += bool(preferred)
        j = next((j for j in preferred if arrivals[j] < slots[j]), None)
        if j is not None:
            arrivals[j] += 1
        resident_value += actual if j is None else menu[j]
    payoff = RENT * PASS_COUNT[a] - COST_X8[a] - EXIT_LOSS_X8 * sum(arrivals)
    return Settlement(demand, tuple(arrivals), resident_value, payoff)


def choice(informed: int, slots: tuple[int, int], c_access: bool) -> tuple[str, dict[str, Settlement]]:
    """Ties favor idle, then genuine service, as in the retention assay."""
    options = {name: settle(name, informed, slots, c_access) for name in ACTIONS}
    return max(options, key=lambda name: options[name].private_payoff_x8), options


def report() -> dict:
    rows = []
    grid = ((0, 0), (1, 1), (2, 1), (2, 2), (2, 4))
    for access, informed, slots in product((True, False), (0, 1, 2, 4), grid):
        chosen, options = choice(informed, slots, access)
        rows.append([access, informed, slots, chosen,
                     [[s.demand, *s.arrivals, s.resident_value, s.private_payoff_x8] for s in options.values()]])
    return {
        "schema": "institutional-lab/score-exit-capacity/v1",
        "row_columns": ["contestable_can_use_c", "informed", "slots_b_c", "choice", "options"],
        "action_order": ACTIONS,
        "option_columns": ["demand", "arrive_b", "arrive_c", "resident_value", "private_payoff_x8"],
        "scope": "synthetic policy responses, not a calibration or full multi-regime model",
        "rows": rows,
    }


def render(result):
    rows = result["rows"]
    meta = json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True)
    rows_text = ",\n".join("  " + json.dumps(row, separators=(",", ":")) for row in rows)
    return meta[:-1] + ', "rows": [\n' + rows_text + '\n]}\n'


if __name__ == "__main__":
    print(render(report()), end="")
