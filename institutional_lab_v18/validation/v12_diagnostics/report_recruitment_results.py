"""Descriptive rendering of the frozen experiment; no selection or retuning."""
import json
from pathlib import Path
from statistics import mean
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'examples/recruitment_v012'
def render():
    summary=json.loads((OUT/'recruitment_v012_summary.json').read_text())
    manifest=json.loads((OUT/'recruitment_v012_artifacts.json').read_text())
    frozen=json.loads((OUT/'recruitment_v012_design.json').read_text())
    lines=['# v0.12 controlled recruitment results','',
        '## Scope and provenance','',
        f"The fixed study completed **{summary['world_count']} new worlds × 120 ticks**: three ecologies, four fertility/investment vectors, reserve2/0, maturity2/4 and eight seeds12000–12007. No world was selected or dropped. No political or ESS invasion was run.",'',
        f"Frozen UTC: `{frozen['frozen_utc']}`. Source bundle: `{manifest['provenance']['combined_sha256']}`.",'',
        'The initial v0.12 attempt completed384 worlds but failed a verifier-only canonical serialization check: JSON roundtripping converted integer dictionary keys to strings. The original archive and data are retained. The sole checker correction uses deepcopy; all384 same seeded worlds were replayed, not counted as independent evidence. See RECRUITMENT_VERIFICATION_AMENDMENT.md and retained all-row identity audit. This is distinct from the v0.11 escrow-accounting correction.','',
        'The prior384-world v0.11 screen and12 overlapping observational replays generated hypotheses; they are not pooled with this sample. All new worlds use renewable-only, low-friction, free-bond, maximum-age24 settings. Maturity changes founder ages, dependent duration and adult reproductive exposure. Investment bundles newborn endowment and ongoing care. Thus neither factor is an isolated estimate of ongoing-care efficacy.','',
        '## Overall outcomes','',
        '| Ecology | Worlds | Old operational gate at120 passes | Extinct at120 | Mean final population |',
        '| --- | ---: | ---: | ---: | ---: |']
    for environment in ('abundant','constrained','scarce'):
        cells=[c for c in summary['cells'] if c['environment']==environment]
        lines.append(f"| {environment} | {sum(c['worlds'] for c in cells)} | {sum(c['gate_passes'] for c in cells)} | {round(sum(c['means']['world_extinct']*c['worlds'] for c in cells))} | {mean(c['means']['population'] for c in cells):.3f} |")
    lines += ['', '### Mechanism interpretation', '',
        '- No condition passed more than1/8 gate replicates. The four individual passes do not establish a robust validated baseline.',
        '- Higher-investment worlds have exactly zero ongoing-care transfers at maturity2, but positive care transfers in every maturity4 condition. Longer dependence exposes an ongoing-care interval; it does not identify care separately from endowment or the other lifecycle changes.',
        '- All1506 scarce offspring have complete birth+maturity+3 follow-up: none survived that endpoint, none reproduced, and none accumulated an adequately-fed adult person-tick. In constrained worlds246/2643 survived that endpoint, but only13 offspring ever reproduced across128 worlds.',
        '- In abundance, removing the residual-food reserve increases the prespecified average first-reproducing offspring count by10.516 per world and adequately-fed adult exposure by210.125 person-ticks, while final population rises only0.531 on average. This is a finite matched-model contrast, not proof of persistent replacement or a universal benefit.',
        '- These findings separate ongoing care activation and short-run reproductive throughput from long-run persistence. No political or ESS ranking follows.']
    lines += ['', 'The unchanged conjunctive gate is evaluated at120 rather than the historical72-tick screen. It is a finite operational diagnostic, not baseline validation, stationarity or ESS. A pass can coexist with loss of individual sites. Raw maturation is not functional recruitment.', '',
        '## Every condition (eight worlds per row)','',
        'Births and first reproduction below are mean offspring counts per world. Age+3 survival is pooled alive / horizon-complete births at birth+maturity+3, **including pre-maturity deaths**; it is descriptive, not a pooled-child significance test. First reproduction counts exclude founders, but late alive offspring remain censored and dead nonreproducers are competing events. No undefined denominator is imputed zero.','',
        '| Ecology | Vector | Reserve | Maturity | Gate passes | Mean births | Age+3 alive / exposed | Mean offspring reproducing | Mean care food | Mean fed adult person-ticks (offspring) |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for c in summary['cells']:
        m=c['means'];n=c['worlds'];p='cohort.birth_age_maturity_plus3.'
        lines.append(f"| {c['environment']} | {c['resident']} | {c['bond_reserve_food']} | {c['maturity']} | {c['gate_passes']}/8 | {m['births']:.2f} | {round(m[p+'alive']*n)}/{round(m[p+'horizon_complete_births']*n)} | {m['cohort.first_reproduction_tick.observed']:.2f} | {m['cohort.care_received']:.2f} | {m['cohort.adequately_fed_adult_person_ticks']:.2f} |")
    lines += ['', '## Matched factor contrasts','',
        'Each entry is the mean of the prespecified same-seed contrasts, averaged across all four strategy vectors (and the other factor level for main effects). Interaction is (reserve0−2 at maturity4)−(reserve0−2 at maturity2). These averages do not replace condition-level seed differences retained in JSON; they do not rank governments or certify a rescue.','',
        '| Ecology | Contrast | Final population | Offspring first reproduction | Offspring adequately-fed adult person-ticks | Care food |',
        '| --- | --- | ---: | ---: | ---: | ---: |']
    keys=['population','cohort.first_reproduction_tick.observed','cohort.adequately_fed_adult_person_ticks','cohort.care_received']
    for e in ('abundant','constrained','scarce'):
        for kind in ('reserve0_minus2','maturity4_minus2','reserve_by_maturity_interaction'):
            cc=[c for c in summary['contrasts'] if c['environment']==e and c['kind']==kind]
            values=[mean(c['metrics'][k]['mean_difference'] for c in cc) for k in keys]
            lines.append('| '+e+' | '+kind+' | '+' | '.join(f'{v:.3f}' for v in values)+' |')
    lines += ['', '## Verification and retained evidence','',
        f"All {summary['world_count']} physical/mineral/genetic ledgers and phenotype censuses passed runner validation. The three prescribed exact compact-row/full-report replays passed. Three legacy boundary checks passed complete report and instance/RNG identity after removing only the new config field. The source bundle remained unchanged through finalization.",'',
        'Compact shards retain configurations, initial founder ages, snapshots, per-person/cohort records, trait-copy transmissions and complete state/report hashes. Three full replays retain complete engine reports and states. The artifact manifest hashes each retained file. Source archive and pre-outcome passing test evidence are retained.','',
        'The controlled fixtures, rather than stochastic outcome selection, establish bookkeeping and timing: reserve0 does not waive birth funding; endowment/care transfer food without creating it; maturation can precede productive adulthood; first reproduction can occur at the maturity tick. Generalizing these synthetic mechanisms to humans requires empirical calibration and validation.','',
        'No parameters, seeds, gates or stopping conditions were altered after the freeze. Any future baseline validation or invasion assay needs a separately frozen design; this experiment does not authorize it.']
    target=ROOT/'docs/RECRUITMENT_RESULTS.md'
    target.write_text('\n'.join(lines)+'\n')
    print(target)
if __name__=='__main__':render()
