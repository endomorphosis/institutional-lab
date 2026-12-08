"""Re-read the official disposition figure and check its exact accounting."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HTML = "2ead27cd207df290bf7ad10f13d497a91e8249e86ee7f3443df5ad8f4ec51ca2"
PNG = "aef8b598c3f133fcb5693591f2f31d37b2ac329035afcd6e0cd28514fcc24a04"
STATUSES = ("approved", "denied", "withdrawn", "other")
DENIED_PCT = (22, 39, 31, 8)
# Separate visual Figure 8 transcription, omitting rounded labels.
INITIAL = (5633, 23871, 22781, 9)
BRANCHES = ((3395, 2238, (1742, 390, 35, 71)), (22503, 1368, (305, 529, 427, 127)))


def need(ok):
    if not ok:
        raise ValueError("independent GAO disposition mismatch")


def raw_check(html, figure):
    if html:
        raw = html.read_bytes()
        need(sha256(raw).hexdigest() == HTML)
        body = raw.decode("utf-8").split('name="TOC_FIGURE_7"', 1)[1]
        notes = " ".join(re.sub("<[^>]+>", "", body.split("Miners may not qualify", 1)[0]).split())
        for phrase in ("closed claims filed from January 2013 to mid-August 2024",
                       "If no party appeals the PDO in 30 days, it becomes the final decision",
                       "administratively closed"):
            need(phrase in notes)
        need('src="d26107612_web_files/image009.png"' in body)
    if figure:
        need(sha256(figure.read_bytes()).hexdigest() == PNG)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--figure", type=Path)
    opts = parser.parse_args()
    raw_check(opts.html, opts.figure)
    source = json.loads((HERE / "disposition.json").read_bytes())
    need((source["source"]["html_sha256"], source["source"]["figure_sha256"]) == (HTML, PNG))
    need(source["initial"] == dict(zip(STATUSES, INITIAL, strict=True)))
    frequencies = {}
    appeal_sum = 0

    def rate(a, b):
        return str(Fraction(a, b))

    for i, (kept, appealed, dests) in enumerate(BRANCHES):
        name = STATUSES[i]
        need(kept + appealed == INITIAL[i])
        if i == 0:
            need(sum(dests) == appealed)
        need(source["paths"][name] == dict(not_appealed=kept, appealed=appealed,
                                          final=dict(zip(STATUSES, dests, strict=True))))
        frequencies[name] = dict(appeal_rate=rate(appealed, INITIAL[i]),
                                 opposite_given_appeal=rate(dests[1-i], appealed),
                                 opposite_given_initial=rate(dests[1-i], INITIAL[i]))
        appeal_sum += appealed

    net = 0
    flips = 0
    lost = 0
    final = 0
    for i, (kept, _, destinations) in enumerate(BRANCHES):
        final += (kept if i == 0 else 0) + destinations[0]
        for j, count in enumerate(destinations):
            flips += count if i != j and j < 2 else 0
            net += count * ((j == 0) - (i == 0)) if j < 2 else 0
            lost += count if i == 0 and j >= 2 else 0
    need(final-INITIAL[0] == net-lost)
    totals = dict(all=sum(INITIAL), binary_initial=sum(INITIAL[:2]), appealed=appeal_sum)
    expected = dict(totals=totals, rows=frequencies, gross_binary_flip=flips,
                    signed_binary_approval_change=net, nonbinary_loss_of_approval=lost,
                    carry_forward_final_approvals=final,
                    carry_forward_net_approval_change=final-INITIAL[0],
                    pooled_binary_flip_rates={k:rate(flips,n) for k,n in totals.items()})
    need(source["denied_final_percent"] == dict(zip(STATUSES, DENIED_PCT, strict=True)))
    _, denied_header, printed = BRANCHES[1]
    excess = sum(printed) - denied_header
    expected["discrepancy"] = dict(denied_terminal_sum=sum(printed),
                                   denied_header=denied_header, excess=excess)

    def half_up(n):
        return (Fraction(100*n, denied_header) + Fraction(1, 2)) // 1

    def matches(cells):
        return (min(cells) >= 0 and sum(cells) == denied_header and
                tuple(map(half_up, cells)) == DENIED_PCT)

    repairs = []
    for i, label in enumerate(STATUSES):
        candidate = list(printed)
        candidate[i] -= excess
        if matches(candidate):
            repairs.append(dict(status=label, count=candidate[i]))
    domains = [{n for n in range(denied_header+1) if half_up(n) == p} for p in DENIED_PCT]
    tables = [t for t in product(*domains) if sum(t) == denied_header]
    endpoints = [min(t[0] for t in tables), max(t[0] for t in tables)]
    old_flip = BRANCHES[0][2][1]
    robust = all(Fraction(t[0], denied_header) > Fraction(old_flip, BRANCHES[0][1])
                 and Fraction(t[0], INITIAL[1]) < Fraction(old_flip, INITIAL[0])
                 for t in tables)
    expected["rounding_sensitivity"] = dict(
        single_cell_repairs=repairs, compatible_tables=len(tables),
        denied_to_approved_bounds=endpoints,
        gross_binary_flip_bounds=[n+old_flip for n in endpoints],
        signed_binary_approval_change_bounds=[n-old_flip for n in endpoints],
        paired_ranking_robust=robust)
    report = json.loads((HERE / "report.json").read_bytes())
    need(all(report[k] == v for k,v in expected.items()))
    print("verified official Figure 8 transcription: 52294 displayed claims, 29504 binary origins, 3606 appeals")
    print("literal Figure 8 denied-terminal labels sum to 1388, 20 above the displayed 1368")
    print(f"conditional cell audit: 695 binary flips; {len(tables)} rounded reconciliations, "
          f"denied-to-approved={endpoints[0]}..{endpoints[1]}; ranking preserved")


if __name__ == "__main__":
    main()
