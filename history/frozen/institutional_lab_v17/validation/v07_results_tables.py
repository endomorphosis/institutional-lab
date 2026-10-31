"""Render all prespecified primary tables from the fixed v0.7 summaries."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def number(value, digits=2):
    return 'undefined' if value is None else f'{value:.{digits}f}'


def interval(row):
    bounds = row['approximate_t95']
    return number(row['mean_difference']) + (f' [{number(bounds[0])}, {number(bounds[1])}]' if bounds else ' [undefined]')


def main():
    data = {panel: json.loads((ROOT / 'examples' / f'coevolution_v07_{panel}_summary.json').read_text())
            for panel in ('competition', 'introductions', 'institutions')}
    lines = []
    for panel, report in data.items():
        levels = {row['condition_id']: row['metrics'] for row in report['condition_means']}
        if panel == 'competition':
            lines += ['## All multichannel conditions', '',
                '| Ecology / condition | Final population | Births | Population-time/founder | Cultural copies | Institution adoptions |',
                '|---|---:|---:|---:|---:|---:|']
            for name, metrics in levels.items():
                keys = ('population', 'births', 'population_time_per_founder', 'coevolution.cultural_copies', 'institutional_adoptions')
                lines.append('| ' + name + ' | ' + ' | '.join(number(metrics[key]['mean']) for key in keys) + ' |')
        elif panel == 'institutions':
            regimes = {(row['condition_id'], row['initial_regime'], row['metric']): row['mean']
                       for row in report['initial_regime_levels']}
            pairs = {(row['condition_id'], row['contrast'], row['metric']): row
                     for row in report['initial_regime_comparisons']}
            lines += ['', '## All institutional robustness conditions', '',
                'NM = neo-monarchy; RV = resident voting; H = hereditary. Population differences are paired within seed after assignment averaging.', '',
                '| Ecology / condition | NM population | RV population | H population | RV−NM [t95] | H−NM [t95] |',
                '|---|---:|---:|---:|---|---|']
            for name in levels:
                means = [number(regimes[(name, regime, 'population')]) for regime in ('neo_monarchy', 'resident_vote', 'hereditary')]
                comparisons = [interval(pairs[(name, regime + '_minus_neo_monarchy', 'population')]) for regime in ('resident_vote', 'hereditary')]
                lines.append('| ' + name + ' | ' + ' | '.join(means + comparisons) + ' |')
            lines += ['', '### Population-time and reproduction, all three governments', '',
                '| Ecology / condition | NM / RV / H population-time per founder | NM / RV / H matured offspring |',
                '|---|---|---|']
            for name in levels:
                totals = [' / '.join(number(regimes[(name, regime, metric)]) for regime in ('neo_monarchy', 'resident_vote', 'hereditary'))
                          for metric in ('population_time_per_founder', 'offspring_matured')]
                lines.append('| ' + name + ' | ' + ' | '.join(totals) + ' |')
        else:
            comparisons = [row for row in report['paired_comparisons'] if row['metric'] == 'introduction_final_mass']
            lines += ['', '## Every prespecified mutant versus its matched neutral marker', '',
                'Final mass counts inherited locus origins for genetic arms and fractional learned-profile influence for cultural arms. These units are not interchangeable.', '',
                '| Ecology / mutant | Mutant / neutral final mass | Paired difference [t95] | Mutant / neutral loss before world extinction | Mutant / neutral right-censoring |',
                '|---|---:|---|---|---|']
            for row in comparisons:
                a = levels[row['environment'] + '/' + row['treatment']]
                b = levels[row['environment'] + '/' + row['baseline']]
                pairs = [' / '.join(number(metrics[key]['mean']) for metrics in (a, b))
                         for key in ('introduction_final_mass', 'introduction_fate_loss', 'introduction_fate_right_censored')]
                lines.append('| ' + row['environment'] + '/' + row['treatment'] + ' | ' + pairs[0] + ' | ' + interval(row) + ' | ' + pairs[1] + ' | ' + pairs[2] + ' |')
    intro = data['introductions']
    indexed = {(row['environment'], row['treatment'], row['metric']): row for row in intro['paired_comparisons']}
    lines += ['', '### Marker-time and fate contrasts, including extinct endpoints', '',
        '| Ecology / mutant | Cumulative marker-time difference [t95] | Loss-before-world-extinction difference [t95] | Local-fixation-observed difference [t95] |',
        '|---|---|---|---|']
    for row in intro['paired_comparisons']:
        if row['metric'] != 'introduction_mass_time':
            continue
        keys = ('introduction_mass_time', 'introduction_fate_loss', 'introduction_local_fixation_observed')
        values = [interval(indexed[(row['environment'], row['treatment'], key)]) for key in keys]
        lines.append('| ' + row['environment'] + '/' + row['treatment'] + ' | ' + ' | '.join(values) + ' |')
    path = ROOT / 'docs' / 'COEVOLUTION_RESULTS_TABLES.md'
    path.write_text('# v0.7 complete primary outcome tables\n\nAll means use eight seed blocks after averaging three site assignments. Approximate\nt95 intervals describe model-seed variation only; they are unadjusted across many\ncomparisons. Full metrics and missing-block counts remain in the JSON summaries.\n\n' + '\n'.join(lines) + '\n')
    print(path)


if __name__ == '__main__':
    main()
