"""Audit the official Portland mayor RCV tally and two majority denominators."""

import argparse
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re

MANIFEST = Path(__file__).with_name("sources.json")
MANIFEST_SHA256 = "2360c44cb8ff0668a55bf3fcefc0c7c66b2b5366c2f27d0e6b58190dad75e85f"
N_ROUNDS = 20
WINNER = "Keith Wilson"
COUNT = re.compile(r"(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)")
HEADER = "How the votes were counted, round-by-round."
WINNER_HEADER = f"How {WINNER} met the threshold for election: what changed, round-by-round."


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.tables = [], []

    def handle_starttag(self, tag, _attrs):
        if tag == "table":
            self.stack.append({"table": [], "row": None, "cell": None})
        if not self.stack:
            return
        current = self.stack[-1]
        if tag == "tr":
            current["row"] = []
        elif tag in ("td", "th"):
            current["cell"] = []

    def handle_data(self, text):
        if self.stack and self.stack[-1]["cell"] is not None:
            self.stack[-1]["cell"].append(text)

    def handle_endtag(self, tag):
        if not self.stack:
            return
        row = self.stack[-1]
        if tag in ("td", "th") and row["row"] is not None and row["cell"] is not None:
            row["row"].append(" ".join("".join(row["cell"]).split()))
            row["cell"] = None
        elif tag == "tr" and row["row"] is not None:
            row["table"].append(row["row"])
            row["row"] = None
        elif tag == "table":
            self.tables.append(self.stack.pop()["table"])


def _uint(s):
    if COUNT.fullmatch(s) is None:
        raise ValueError(f"unexpected count cell: {s!r}")
    return int(s.replace(",", ""))


def _signed(s):
    if not s:
        return None  # Published blank, not an explicit printed zero.
    if s == "0":
        return 0
    if s[0] not in "+-" or s[1:] == "0":
        raise ValueError(f"unexpected transfer cell: {s!r}")
    return (1 if s[0] == "+" else -1) * _uint(s[1:])


def _percent_basis_points(s):
    if re.fullmatch(r"[0-9]{1,3}\.[0-9]{2}%", s) is None:
        raise ValueError("expected printed percent at hundredths of a percentage point")
    return int(s[:-1].replace(".", ""))


def _unique(tables, heading):
    found = [table for table in tables if table and table[0] == [heading]]
    if len(found) != 1:
        raise ValueError("official HTML does not have exactly one requested table")
    return found[0]


def parse_official_html(raw):
    parser = _Tables()
    parser.feed(raw.decode("utf-8-sig"))
    tables = parser.tables
    if not any(["ELECTION RESULTS - FINAL"] in t for t in tables):
        raise ValueError("official results are not marked final")
    table = _unique(tables, HEADER)
    winner_table = _unique(tables, WINNER_HEADER)
    meta = [dict(t) for t in tables if len(t) == 4 and all(len(row) == 2 for row in t)
            and t[0] == ["Contest", "City of Portland, Mayor"]]
    if not meta or any(row != meta[0] for row in meta):
        raise ValueError("inconsistent official contest metadata")
    if (len(table) != 28 or any(len(row) != 2*N_ROUNDS for row in table[1:5])
            or any(len(row) != 3*N_ROUNDS for row in table[5:])
            or len(winner_table) != N_ROUNDS+2):
        raise ValueError("unexpected round-table dimensions")
    if table[1] != [part for i in range(1, N_ROUNDS+1) for part in ("", f"Round {i}")]:
        raise ValueError("missing or out-of-order published rounds")
    met, defeated, threshold = table[2:5]
    if (met[0], defeated[0], threshold[0]) != (
            "Met threshold for election", "Defeated", "Election threshold in this round"):
        raise ValueError("unexpected official round metadata")
    if any(met[2::2]) or any(defeated[1::2]) or any(threshold[2::2]):
        raise ValueError("unexpected marker or threshold column")
    fields = ["", "# votes", "% ofvotes inround"] + ["votes transferred", "# votes", "% ofvotes inround"]*(N_ROUNDS-1)
    if table[5] != fields:
        raise ValueError("unexpected candidate vote and transfer columns")
    entrants = {}
    if table[-1][0] != "Inactive ballots":
        raise ValueError("missing inactive ballots row")
    for row in table[6:-1]:
        if not row[0] or row[0] in entrants:
            raise ValueError("missing or duplicate candidate/category label")
        entrants[row[0]] = row
    if WINNER not in entrants:
        raise ValueError("winner row missing")

    rounds = []
    for k in range(N_ROUNDS):
        count, pct, declared = 3*k+1, 3*k+2, 3*k
        c_votes, c_pcts, c_transfers = {}, {}, {}
        for candidate, row in entrants.items():
            if bool(row[count]) != bool(row[pct]):
                raise ValueError("candidate votes and percent must both be present or both blank")
            if row[count]:
                c_votes[candidate] = _uint(row[count])
                c_pcts[candidate] = _percent_basis_points(row[pct])
            if k and (delta := _signed(row[declared])) is not None:
                c_transfers[candidate] = delta
        inactive_row = table[-1]
        t = threshold[2*k+1]
        if not t.endswith(" votes") or inactive_row[pct]:
            raise ValueError("unexpected threshold or inactive display")
        rounds.append({
            "round": k+1, "published_candidate_votes": c_votes, "published_candidate_percent_basis_points": c_pcts,
            "published_candidate_transfers_into_round": c_transfers,
            "published_inactive_stock": _uint(inactive_row[count]),
            "published_inactive_transfer_into_round": _signed(inactive_row[declared]) if k else None,
            "published_majority_threshold": _uint(t.removesuffix(" votes")),
            "defeated_after_round": (defeated[2*k+2] or None) if k+1 < N_ROUNDS else None,
            "winner_marker": met[2*k+1] or None,
        })
    if winner_table[1] != ["Round", "What Changed", "Total Votes", "% of Votes in Round"]:
        raise ValueError("unexpected winner narrative headings")
    return meta[0], rounds, winner_table[2:]


def strict_majority(active):
    if type(active) is not int or active < 0:
        raise ValueError("active count must be a nonnegative integer")
    return active//2+1


def transition(before, after):
    old, new = before["published_candidate_votes"], after["published_candidate_votes"]
    defeated = before["defeated_after_round"]
    if defeated not in old or old.keys() - new.keys() != {defeated} or new.keys() - old.keys():
        raise ValueError("candidate retention does not match the declared defeat")
    if old[defeated] != min(old.values()):
        raise ValueError("declared defeated candidate is not at the round minimum")
    amount = old[defeated]
    gains = {c: n-old[c] for c, n in new.items()}
    inactive = after["published_inactive_stock"]-before["published_inactive_stock"]
    if min(gains.values(), default=0) < 0 or inactive < 0 or sum(gains.values())+inactive != amount:
        raise ValueError("candidate and inactive transfers do not reconcile to the defeated tally")
    declared = after["published_candidate_transfers_into_round"]
    if defeated not in declared or declared[defeated] != -amount or declared.keys() - old.keys() or any(
            declared.get(candidate, 0) != value for candidate, value in gains.items()):
        raise ValueError("printed candidate transfer cells disagree with tally change")
    printed_inactive = after["published_inactive_transfer_into_round"]
    if (0 if printed_inactive is None else printed_inactive) != inactive:
        raise ValueError("printed inactive transfer cell disagrees with stock change")
    return {
        "from_round": before["round"], "to_round": after["round"],
        "defeated_candidate_or_category": defeated, "defeated_tally": amount,
        "ballots_added_to_surviving_candidate_tallies": sum(gains.values()),
        "ballots_added_to_inactive_stock": inactive,
    }


def audit_rounds(rounds):
    if not rounds or [r["round"] for r in rounds] != list(range(1, len(rounds)+1)):
        raise ValueError("rounds must be consecutive")
    first = rounds[0]
    if first["published_inactive_stock"] != 0:
        raise ValueError("this comparison assumes nothing inactive at the first published round")
    initial = sum(first["published_candidate_votes"].values())
    fixed = strict_majority(initial)
    result = []
    for i, row in enumerate(rounds):
        votes = row["published_candidate_votes"]
        active, inactive = sum(votes.values()), row["published_inactive_stock"]
        threshold = strict_majority(active)
        if active+inactive != initial or threshold != row["published_majority_threshold"]:
            raise ValueError("round mass or published strict majority does not reconcile")
        published = row["published_candidate_percent_basis_points"]
        if active <= 0 or votes.keys() != published.keys() or any(
                abs(Fraction(10000*v, active)-published[c]) > Fraction(1, 2) for c, v in votes.items()):
            raise ValueError("printed vote share does not match the active denominator")
        leaders = sorted(c for c, n in votes.items() if n >= threshold)
        marker = [row["winner_marker"]] if row["winner_marker"] else []
        if leaders != marker or bool(marker) != (i == len(rounds)-1) or WINNER not in votes:
            raise ValueError("published election marker does not match observed threshold crossing")
        if bool(row["defeated_after_round"]) != (i < len(rounds)-1):
            raise ValueError("missing or unexpected published defeat")
        wilson = votes[WINNER]
        current = {
            **row, "active_candidate_votes": active, "active_plus_inactive": active+inactive,
            "computed_live_majority_threshold": threshold, "fixed_opening_active_threshold": fixed,
            "fixed_minus_live_threshold": fixed-threshold,
            "wilson_live_signed_majority_gap": wilson-threshold,
            "wilson_fixed_signed_majority_gap": wilson-fixed,
            "wilson_share_of_active_exact": str(Fraction(wilson, active)),
            "wilson_share_of_initial_active_exact": str(Fraction(wilson, initial)),
        }
        if i:
            prev = result[-1]
            ledger = transition(prev, current)
            win_increase = wilson-prev["published_candidate_votes"][WINNER]
            drop = prev["computed_live_majority_threshold"]-threshold
            improvement = current["wilson_live_signed_majority_gap"]-prev["wilson_live_signed_majority_gap"]
            if improvement != win_increase+drop:
                raise ArithmeticError("Wilson's round-to-round margin identity failed")
            current["transfer_from_previous_round"] = {**ledger, "wilson_vote_gain": win_increase,
                                                        "live_threshold_drop": drop,
                                                        "wilson_live_gap_improvement": improvement}
        else:
            current["transfer_from_previous_round"] = None
        result.append(current)
    return result


def _winner_narrative(official, audited):
    if len(official) != len(audited):
        raise ValueError("winner narrative round coverage mismatch")
    for narrative, roll in zip(official, audited, strict=True):
        if len(narrative) != 4:
            raise ValueError("unexpected winner narrative cell count")
        round_name, how, votes, pct = narrative
        t = roll["transfer_from_previous_round"]
        if (round_name != f'Round {roll["round"]}' or
                _uint(votes) != roll["published_candidate_votes"][WINNER] or
                _percent_basis_points(pct) != roll["published_candidate_percent_basis_points"][WINNER]):
            raise ValueError("winner narrative differs from main table")
        if t is None:
            true_text = f"Received {votes} votes in the first round"
        elif t["wilson_vote_gain"] == 0:
            true_text = "No change"
        else:
            true_text = f'{t["wilson_vote_gain"]:,} votes transferred from {t["defeated_candidate_or_category"]}'
        if how != true_text:
            raise ValueError("winner narrative transfer differs from main table")


def _pins(path, digest, size=None):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest or (size is not None and len(raw) != size):
        raise ValueError(f"source byte pin mismatch: {path.name}")
    return raw


def build(html):
    manifest = json.loads(_pins(MANIFEST, MANIFEST_SHA256))
    receipt = manifest["official_html"]
    raw = _pins(Path(html), receipt["sha256"], receipt["bytes"])
    meta, received, story = parse_official_html(raw)
    initial_metadata = {"Contest": manifest["contest"], "Election Date": "November 05, 2024",
                        "Report Date": manifest["report_date_as_displayed"]}
    if any(meta.get(k) != v for k, v in initial_metadata.items()):
        raise ValueError("official contest metadata differs from pin")
    audited = audit_rounds(received)
    _winner_narrative(story, audited)
    first, last = audited[0], audited[-1]
    gain = last["published_candidate_votes"][WINNER]-first["published_candidate_votes"][WINNER]
    threshold_drop = first["computed_live_majority_threshold"]-last["computed_live_majority_threshold"]
    improvement = last["wilson_live_signed_majority_gap"]-first["wilson_live_signed_majority_gap"]
    if gain + threshold_drop != improvement:
        raise ArithmeticError("overall signed majority-gap identity failed")
    return {
        "schema": "institutional-lab/portland-mayor-rcv-tally-audit-v1",
        "source": manifest,
        "normalized_source_manifest_sha256": MANIFEST_SHA256,
        "registered_voters_in_district_as_printed_not_a_majority_denominator": _uint(meta["Registered Voters in District"]),
        "opening_active_tally": first["active_candidate_votes"],
        "official_winner": last["winner_marker"],
        "first_to_final_wilson_gap_accounting": {"wilson_vote_gain": gain, "live_threshold_drop": threshold_drop,
                                                 "wilson_live_gap_improvement": improvement},
        "embedded_wilson_narrative_reconciles_with_main_table": True,
        "rounds": audited,
        "scope": [
            "Replays official aggregate round cells and signed transfer columns, not individual rankings or ballots. "
            "Missing candidate cells indicate no report row entry for that round; printed zeros are retained.",
            "Strict-majority threshold is floor(active votes/2)+1. The fixed benchmark holds the round-one active "
            "denominator constant on these same observed tallies. It is accounting only, not an alternative tabulation, "
            "alternate winner, all-electorate threshold, or recommendation about election rules.",
            "The exact change in Wilson's live majority gap is his tally gain plus the fall in the live threshold. "
            "No inactive ballot preference, counterfactual transfer, voter motivation, or causal effect is inferred.",
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("official_html", type=Path)
    p.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = p.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        p.error("refusing to overwrite an existing file")
    text = json.dumps(build(args.official_html), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
