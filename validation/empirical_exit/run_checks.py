"""Execute the pre-fixed conditional exit envelope; no downloads or training."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from institutional_lab.empirical_exit_game import run_frozen_suite


def safe_output_path(path):
    """Allow repository runs/ JSON or the explicit retained report, never inputs.

    Resolve symlinks before checking. Outside the repository only a new JSON file
    is allowed. Atomic replacement avoids truncating a hard-linked source file.
    """
    output = path.resolve()
    runs = (ROOT / 'runs').absolute()
    retained = (ROOT / 'validation/empirical_exit/scenario_results.json').absolute()
    if output.suffix.lower() != '.json' or output.is_dir():
        raise ValueError('output must be a JSON file')
    if ROOT == output or ROOT in output.parents:
        if output != retained and runs not in output.parents:
            raise ValueError('output must be in runs/ or the explicit retained scenario_results.json; source/input/protocol paths are protected')
    elif output.exists():
        raise ValueError('outside the repository output must be a new JSON file')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'runs/empirical-exit.json')
    args = parser.parse_args()
    try:
        output = safe_output_path(args.output)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    results = run_frozen_suite()
    sources = ('institutional_lab/empirical_exit_game.py',
               'institutional_lab/empirical_exit_capacity.py',
               'institutional_lab/owner_incentives.py',
               'empirical/v23/capacity_profile.json',
               'empirical/v23/manifest.json',
               'empirical/v23/scenario_protocol.json',
               'empirical/v23/ingest.py',
               'docs/v23/EXIT_DISCIPLINE_PROTOCOL.md',
               'validation/empirical_exit/run_checks.py')
    results['source_sha256'] = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in sources}
    output.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(results, indent=2, sort_keys=True, allow_nan=False)+'\n'
    with tempfile.NamedTemporaryFile(mode='w', dir=output.parent, suffix='.tmp', delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(raw)
    try:
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    print(json.dumps({'output': str(output), 'fixed_cases': {r['scenario']['name']: r['classification'] for r in results['cases']},
                      'sensitivity_cases': len(results['sensitivity']), 'frozen_design_sha256': results['frozen_design_sha256']}, indent=2))

if __name__ == '__main__':
    main()
