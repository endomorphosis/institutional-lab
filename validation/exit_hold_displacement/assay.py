"""Replay the preregistered equal-capacity fallback comparison."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from institutional_lab.exit_hold_displacement import compare


def report():
    rows = [compare(p=p, deadline=d, lag=lag, tie=tie, loss_y=loss)
            for p, d, lag, tie, loss in product(
                (F(0), F(1, 4), F(2, 5), F(1, 2), F(3, 4), F(1)),
                (0, 1, 2), (0, 1), ("accept", "wait"), (3, 0, -3))]
    return dict(schema="institutional-lab/exit-hold-displacement/v1", rows=rows)


def render(result):
    # Rows are isolated for readability without expanding each repeated key.
    rows = ",\n".join("    "+json.dumps(row, sort_keys=True, separators=(",", ":"))
                       for row in result["rows"])
    return '{\n  "schema": '+json.dumps(result["schema"])+',\n  "rows": [\n'+rows+'\n  ]\n}\n'


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    rendered = render(report())
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")
