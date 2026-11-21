"""Check stored common-support evidence against raw engine roster and moves."""

from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


def check(report, preceding):
    assert report["follow_up_openings"] == 8
    supported = []
    for row, old in zip(report["rows"], preceding["rows"], strict=True):
        assert row["seed"] == old["seed"]
        first = old["first_divergence"]
        appointment, = first["changed"]
        assert row["opening"] == first["tick"]
        for field in ("group", "former", "rotation", "priority"):
            assert row[field] == appointment[field]
        p = row["priority"][1]
        matches = [pid for pid, age, child in row["roster"] if age == p and not child]
        assert row["alternatives"] == matches
        if matches:
            supported.append(row["seed"])
            assert row["branch"]["same_age_non_child"]["pid"] == min(matches)
            assert row["branch"]["priority"]["pid"] == row["priority"][0]
            for out in row["branch"].values():
                assert out["end"] in ("DEATH", "DEPARTURE", "RIGHT_CENSORED")
                assert 1 <= out["elapsed"] <= 8
                if out["end"] == "RIGHT_CENSORED":
                    assert out["elapsed"] == 8
        else:
            assert row["branch"] is None
    assert report["supported"] == supported and report["unsupported"] + len(supported) == 16


def raw(row, substitute=None):
    seed, opening, site = (row[k] for k in ("seed", "opening", "group"))
    roster = {}

    class Raw(InstitutionalMechanismWorld):
        def _age_mortality(self, person):
            chance = min(4, max(person.age - 22, 0))
            n = sha256(b"succession-synthetic-age-v1:%d:%d:%d" %
                       (seed,self.tick,person.pid)).digest()[0]
            return n // 64 < chance

        def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
            children = [self.people[p] for p in candidates if previous in self.people[p].parents]
            if (upcoming_tick, group) == (opening, site):
                roster["items"] = [[p, self.people[p].age, previous in self.people[p].parents]
                                   for p in candidates]
                assert previous == row["former"] and not self.people[previous].alive
                if substitute is not None:
                    return substitute
            if previous is not None and not self.people[previous].alive and children:
                return sorted(children, key=lambda p: (-p.age, p.pid))[0].pid
            return super()._select_executive_replacement(group, previous, candidates, upcoming_tick)

    w, _ = make_world(seed, .5, horizon=48, exit_enabled=True, world_class=Raw)
    for _ in range(opening):
        w.step()
    assert roster["items"] == row["roster"]
    who = w.executives[site]
    assert who == (row["priority"][0] if substitute is None else substitute)
    for elapsed in range(1, 9):
        p = w.people[who]
        reason = "DEATH" if not p.alive else "DEPARTURE" if p.group != site else None
        w.step()
        if w.executives[site] != who:
            assert reason is not None
            return dict(pid=who, end=reason, elapsed=elapsed)
    return dict(pid=who, end="RIGHT_CENSORED", elapsed=8)


if __name__ == "__main__":
    folder = Path(__file__).parent
    report = json.loads((folder / "report.json").read_text())
    old = json.loads((folder.parent / "succession_tenure_exposure/report.json").read_text())
    check(report, old)
    for row in report["rows"]:
        p = raw(row)
        if row["branch"] is not None:
            assert p == row["branch"]["priority"]
            assert raw(row, min(row["alternatives"])) == row["branch"]["same_age_non_child"]
    print("All rosters and supported branches independently replayed.")
