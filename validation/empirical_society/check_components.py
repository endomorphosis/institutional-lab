"""Run every available component test except unrecovered legacy CLI integration.

The excluded v0.20 CLI file depends on the unavailable full v19 CLI. This is
not a full-monorepo check; no newly implemented component tests are excluded.
"""
from pathlib import Path
import json
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
EXCLUDED='test_empirical_demography_cli.'


def flatten(suite):
    for item in suite:
        if isinstance(item,unittest.TestSuite):yield from flatten(item)
        else:yield item


def main():
    loader=unittest.TestLoader()
    all_tests=list(flatten(loader.discover(str(ROOT/'tests'))))
    excluded=[test.id() for test in all_tests if test.id().startswith(EXCLUDED)]
    selected=[test for test in all_tests if not test.id().startswith(EXCLUDED)]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
    print(json.dumps(dict(component_tests_run=result.testsRun,successful=result.wasSuccessful(),
                          full_monorepo_regression=False,excluded_unavailable_legacy_cli_tests=excluded,
                          exclusion_reason='Exact v19 CLI source is unavailable; old CLI not reconstructed or overwritten.'),indent=2))
    return 0 if result.wasSuccessful() else 1

if __name__=='__main__':sys.exit(main())
