"""Explain, without refitting, the opening-screen/current-queue discrepancies."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json

from validation.regime_single_queue_forecast import assay as forecast

timing, risk, incidence = forecast.timing, forecast.risk, forecast.incidence
TICKS = (2, 3)
FORECAST_SHA256 = "c269c845557f319bb96572148ce1b6103ba73fdf1ffdcb8be130e7ffc4f12721"
EVENTS = ("migration_no_application", "migration_rejected", "migration_committed")


class RequestWorld(timing.TimingWorld):
    """Read both opening quotes and the actual ordered migration event journal."""

    def _migration_phase(self):
        if self.tick not in TICKS:
            return super()._migration_phase()
        opening = defaultdict(list)
        for row in risk.opening.opening_rows(self):
            household = tuple(row["household"])
            answer = self.admission_quote(household, row["destination"])
            opening[household].append((row["origin"], row["destination"], row["margin"],
                                       answer["accepted"], answer["reason"]))
        start = len(self.mechanism_events)
        result = super()._migration_phase()
        log = [e for e in self.mechanism_events[start:] if e["event"] in EVENTS]
        base, prefs = self.snapshots[self.tick]
        self.snapshots[self.tick] = (base, prefs, opening, log)
        return result


def screen_options(options):
    if len(options) != 2 or len({r[0] for r in options}) != 1:
        raise ArithmeticError("expected two distinct destinations at one origin")
    if {r[1] for r in options} != set(risk.base.SITES) - {options[0][0]}:
        raise ArithmeticError("bad destination support")
    if any(row[2] is None for row in options):
        return None, "incomplete_comparison"
    positive = sorted((F(margin), dest, yes) for _, dest, margin, yes, _ in options if F(margin) > 0)
    if not positive:
        return None, "nonpositive_margin"
    eligible = [(m, d) for m, d, yes in positive if yes]
    if not eligible:
        return None, "positive_quotes_all_rejected"
    if len(eligible) == 2 and eligible[0][0] == eligible[1][0]:
        return None, "eligible_tie"
    return eligible[-1][1], "unique_eligible_positive"


def histories(log, opening, tick, moves):
    per_household = defaultdict(list)
    commits = []
    for e in log:
        h = tuple(e["household"])
        if (h not in opening or e["tick"] != tick or e["origin"] != opening[h][0][0]
                or e["event"] not in EVENTS):
            raise ArithmeticError("request outside the opening queue")
        if e["event"] == "migration_committed":
            commits.append(dict(origin=e["origin"], destination=e["destination"],
                                people=list(h), cost=e["food_cost"]))
        per_household[h].append(e)
    if commits != moves:
        raise ArithmeticError("journal commits disagree with the engine replay trace")
    if per_household.keys() != opening.keys():
        raise ArithmeticError("unexplained household absence from the application journal")
    return per_household


def request_path(log, options, preferred):
    dests = {r[1] for r in options}
    opening_quotes = {r[1]: r[4] for r in options}
    asked = [e for e in log if e["event"] != "migration_no_application"]
    terminal = log[-1]
    if ((len(asked) != len(log) and len(log) != 1)
            or len({e["destination"] for e in asked}) != len(asked)
            or any(e["destination"] not in dests for e in asked)
            or any(e["event"] != "migration_rejected" for e in asked[:-1])):
        raise ArithmeticError("invalid request sequence")
    no_application = terminal["reason"] if not asked else None
    commit = terminal["destination"] if terminal["event"] == "migration_committed" else None
    requests = [[e["destination"], e["reason"]] for e in asked]
    margins = [str(F(e["scores"]["benefit"])-F(e["scores"]["moving_threshold"]))
               if e.get("scores") is not None else None for e in asked]
    target_outcome = next((reason for d, reason in requests if d == preferred), None)
    live_quote = terminal.get("admission")
    return dict(no_application=no_application, requests=requests, request_margins=margins,
                preferred_request_outcome=target_outcome, committed=commit,
                committed_opening_quote=opening_quotes[commit] if commit is not None else None,
                committed_live_quote=live_quote["reason"] if commit is not None else None,
                disposition=("no_application" if not asked else
                             "all_rejected" if commit is None else
                             "first_commit" if len(asked) == 1 else "fallback_commit"))


def classify(case, snapshot, tick):
    roster, prefs, opening, log = snapshot
    events = histories(log, opening, tick, case["trace"][tick-1]["moves"])
    founders = dict(case["founders"])
    expected = {p for p, src in roster.items() if p in founders and src == founders[p]}
    if expected != roster.keys() & founders.keys():
        raise ArithmeticError("eligible founder outside their initial origin")
    covered = set()
    rows = []
    for h, options in opening.items():
        eligible = expected.intersection(h)
        if not eligible:
            continue
        src = options[0][0]
        preferred, label = screen_options(options)
        if (covered & eligible or any(roster[p] != src or prefs[p][1] != preferred for p in eligible)):
            raise ArithmeticError("quote reconstruction disagrees with the archived risk observer")
        covered.update(eligible)
        rows.append(dict(household=list(h), eligible=sorted(eligible), origin=src,
                         preferred=preferred, screen=label,
                         options=[list(r[1:]) for r in options],
                         **request_path(events[h], options, preferred)))
    if covered != expected:
        raise ArithmeticError("unmatched risk founders")
    return rows


def summarize(rows):
    out = {}
    for name in ("on_cross", "on_noncross", "off_cross", "off_noncross"):
        group = [r for r in rows if group_name(r) == name]
        summary = {k: {} for k in ("opening_screen", "queue_disposition", "first_result",
                                    "preferred_request_result", "committed_opening_quote")}
        for r in group:
            categories = (r["screen"], r["disposition"], r["requests"][0][1] if r["requests"]
                          else r["no_application"], r["preferred_request_outcome"] or "not_requested",
                          r["committed_opening_quote"] or "not_committed")
            for k, label in zip(summary, categories, strict=True):
                counts = summary[k].setdefault(label, {"households": 0, "founders": 0})
                counts["households"] += 1
                counts["founders"] += len(r["eligible"])
        out[name] = dict(households=len(group), founders=sum(len(r["eligible"]) for r in group), **summary)
    return out


def group_name(row):
    return ("on" if row["preferred"] is not None else "off") + (
        "_cross" if row["committed"] is not None else "_noncross")


def audit_panel(archive):
    archived = {(c["environment"], c["seed"], tuple(c["placement"])): c for c in archive["cells"]}
    cells = []
    for env, seed, p, case, snapshots in risk.observed_panel(forecast.TARGET_SEEDS, RequestWorld):
        prior = archived.pop((env, seed, p))
        if case["trace_sha256"] != prior["trace_sha256"]:
            raise ArithmeticError("trace differs from the frozen forecast archive")
        base = {t: s[:2] for t, s in snapshots.items()}
        old = risk.score_case(case, base)
        detail = {str(t): classify(case, snapshots[t], t) for t in TICKS}
        clocks = {str(t): timing.one_timing(case, base, t) for t in TICKS}
        timing.check_landmark_bridge(clocks["2"], clocks["3"])
        for t in map(str, TICKS):
            timing.reconcile(clocks[t], old[t])
            summary = summarize(detail[t])
            for b in ("on", "off"):
                hits = summary[b+"_cross"]["founders"]
                total = hits + summary[b+"_noncross"]["founders"]
                if [total, hits] != prior["counts"][t]["current_screen"][b]:
                    raise ArithmeticError("request cohort differs from the frozen forecast")
        cells.append(dict(environment=env, seed=seed, placement=list(p),
                          trace_sha256=case["trace_sha256"], detail=detail))
    if archived:
        raise ArithmeticError("incomplete request audit")
    return cells


def report():
    raw = (forecast.HERE/"report.json").read_bytes()
    if sha256(raw).hexdigest() != FORECAST_SHA256:
        raise ValueError("forecast archive hash mismatch")
    archive = json.loads(raw)
    cells = audit_panel(archive)

    def collect(subset):
        return {str(t): summarize([row for c in subset for row in c["detail"][str(t)]])
                for t in TICKS}

    # Publish detailed opening quotes and ordered application records only
    # for discrepancies; all households contribute to the count matrices.
    exceptions = []
    for cell in cells:
        for tick, rows in cell["detail"].items():
            for r in rows:
                if group_name(r) in ("on_noncross", "off_cross"):
                    exceptions.append({k: v for k, v in cell.items() if k != "detail"} | dict(tick=int(tick), **r))
    return dict(schema="institutional-lab/regime-queue-request-audit/v1",
                scope="Retrospective synthetic log reconciliation, not a forecast refit or intervention",
                forecast_archive_sha256=FORECAST_SHA256, design_sha256=archive["design_sha256"],
                worlds=len(cells), pooled=collect(cells),
                by_seed={str(s): collect([c for c in cells if c["seed"] == s]) for s in forecast.TARGET_SEEDS},
                exceptions=exceptions)


if __name__ == "__main__":
    print(risk.base.encode(report()).decode("ascii"), end="")
