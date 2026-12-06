"""Replay the exact preregistered expiring exit offer comparisons."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from institutional_lab.expiring_exit_offer import compare_offer


def report():
    rows = [compare_offer(p=p, b=4, c=10, deadline=deadline, early_tie=tie,
                          loss_b=loss, loss_c=8, gain=gain)
            for p, deadline, tie, loss, gain in product(
                (F(0), F(1, 4), F(2, 5), F(1, 2), F(3, 4), F(1)),
                (0, 1), ("accept", "wait"), (4, -4, 0), (3, 5))]
    controls = [compare_offer(p=F(1, 2), b=b, c=c, deadline=deadline,
                              early_tie="accept", loss_b=4, loss_c=8, gain=5)
                for (b, c), deadline in product(((4, 4), (4, 3), (0, 0)), (0, 1))]
    return dict(schema="institutional-lab/expiring-exit-offer/v1", rows=rows,
                controls=controls)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, help="write exact JSON instead of printing it")
    args = cli.parse_args()
    rendered = json.dumps(report(), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")
