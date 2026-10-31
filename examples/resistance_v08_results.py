"""Render every v0.8 condition and prespecified primary contrast, without filtering.

This post-outcome presentation script does not alter the frozen study, model,
raw evidence or statistical definitions. Independent verification is separate.
"""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'examples'
PANELS = ('extraction', 'collective_action', 'institutions')
ECOLOGIES = ('abundant', 'constrained', 'scarce')
REGIMES = ('neo_monarchy', 'resident_vote', 'hereditary')


def number(value):
    if value is None:
        return 'undefined'
    return f'{value:,.3f}'.rstrip('0').rstrip('.')


def table(headers, rows):
    return ['| ' + ' | '.join(headers) + ' |',
            '| ' + ' | '.join('---' for _ in headers) + ' |'] + [
            '| ' + ' | '.join(map(str, row)) + ' |' for row in rows]


def main():
    manifest = json.loads((EXAMPLES / 'resistance_v08_artifacts.json').read_text())
    reports = {}
    for panel in PANELS:
        path = EXAMPLES / f'resistance_v08_{panel}_summary.json'
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest['artifacts_sha256'][path.name]:
            raise ValueError('summary artifact differs from completed manifest')
        reports[panel] = json.loads(path.read_text())
    lines = ['# v0.8 complete condition and primary-contrast tables', '',
        'This supplement contains **all 45 ecology/scenario cells**, all three initial',
        'regimes in each cell, and every prespecified primary contrast. No row is',
        'selected by sign or interval. Read [the protocol](RESISTANCE_EXPERIMENTS.md)',
        'and [the interpretation](RESISTANCE_RESULTS.md) before drawing conclusions.', '',
        f'Frozen design: `{manifest["freeze_sha256"]}`. Recorded worlds: {manifest["world_runs"]}.', '',
        'Eight independent seeds; three assignment rotations are averaged within seed.',
        'Means with any missing seed block are undefined under the declared complete-block',
        'level summary. Paired intervals use the explicitly reported complete seed count.',
        'An extinct population is a defined zero; a resident mean at extinction is undefined.',
        'All intervals are approximate descriptive t95 intervals, unadjusted for multiplicity.',
        'Grievance exposure is accumulated resident-weighted post-political grievance,',
        'not a claim about human legitimacy. Food and demographic proxies are not a',
        'single normative welfare score.', '']
    outcome_columns = (
        ('population', 'Final population'), ('population_time_per_founder', 'Population-time/founder'),
        ('extinct_by_horizon', 'Extinct fraction'), ('nutrition_fraction', 'Nutrition fraction'),
        ('final_private_food_bottom_quintile_mean', 'Bottom-quintile food'),
        ('resistance.extracted_food', 'Extracted food'),
        ('resistance.grievance_exposure', 'Grievance exposure'),
        ('resistance.participants', 'Funded participants'),
        ('resistance.failed_replacements', 'Failed contests/installations'),
        ('resistance.successful_replacements', 'Installed replacements'),
    )
    for panel, report in reports.items():
        lines += ['## ' + panel + ': every world-level condition', '']
        levels = {row['condition_id']: row['metrics'] for row in report['condition_means']}
        for environment in ECOLOGIES:
            lines += ['### ' + environment, '']
            rows = []
            for cell in report['design']:
                if cell['environment'] != environment:
                    continue
                metrics = levels[cell['condition_id']]
                values = []
                for metric, _ in outcome_columns:
                    item = metrics[metric]
                    value = number(item['mean'])
                    if item['missing_seed_blocks']:
                        value += f' ({item["missing_seed_blocks"]}/8 missing)'
                    values.append(value)
                rows.append([cell['scenario']] + values)
            lines += table(['Scenario'] + [title for _, title in outcome_columns], rows) + ['']
        lines += ['## ' + panel + ': every initial-regime site outcome', '',
                  'These are initial-assignment intent-to-treat sites, not outcomes relabeled',
                  'by the current procedure after political replacement or ordinary succession.', '']
        regime_columns = (
            ('population', 'Population'), ('population_time_per_founder', 'Population-time/founder'),
            ('nutrition_fraction', 'Nutrition'),
            ('final_private_food_bottom_quintile_mean', 'Bottom-quintile food'),
            ('extraction_food', 'Political extraction'), ('replacements', 'Replacements'),
            ('regime_changes', 'Constitution changes'),
            ('occupied_initial_regime_retained', 'Occupied original rule retained'),
        )
        for environment in ECOLOGIES:
            lines += ['### ' + environment, '']
            rows = []
            for cell in report['design']:
                if cell['environment'] != environment:
                    continue
                for regime in REGIMES:
                    metrics = levels[cell['condition_id']]
                    rows.append([cell['scenario'], regime] + [number(metrics[
                        f'regime.{regime}.{metric}']['mean']) for metric, _ in regime_columns])
            lines += table(['Scenario', 'Initial regime'] + [title for _, title in regime_columns], rows) + ['']
        lines += ['## ' + panel + ': every prespecified primary contrast', '',
                  'Positive numbers mean the stated signed linear contrast, not “better.”',
                  'Factorial main effects average the other factor; interactions are differences',
                  'of differences. No confidence interval is an empirical political estimate.', '']
        for environment in ECOLOGIES:
            lines += ['### ' + environment, '']
            rows = []
            for item in report['paired_comparisons']:
                if item['environment'] != environment or not item['prespecified_primary']:
                    continue
                interval = item['approximate_t95']
                rows.append([item['contrast'], item['metric'], number(item['mean_difference']),
                    '[' + ', '.join(map(number, interval)) + ']' if interval is not None else 'undefined',
                    item['seed_blocks'], item['missing_seed_blocks']])
            lines += table(['Contrast', 'Metric', 'Difference', 'Approximate t95', 'Complete seeds', 'Missing seeds'], rows) + ['']
    path = ROOT / 'docs' / 'RESISTANCE_RESULTS_TABLES.md'
    path.write_text('\n'.join(lines) + '\n')
    print(json.dumps(dict(table_path=str(path), world_runs=manifest['world_runs'],
        condition_cells=sum(len(report['design']) for report in reports.values()),
        primary_contrast_rows=sum(sum(row['prespecified_primary'] for row in report['paired_comparisons'])
                                  for report in reports.values()))))


if __name__ == '__main__':
    main()
