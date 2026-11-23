"""Audit the public gate without mistaking it for a prediction of all moves."""
from collections import Counter
import json

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _rng_states
from .assay import FinancingWorld


def vacancy_need(world):
    """Only incumbents' meal deficits enter the public gate."""
    buffer = world.config.admission_meal_reserve
    return tuple(sum(max(0, buffer - p.food) for p in world.living(group=g))
                 for g in range(len(world.groups)))


def probe(seed, environment, ticks=12):
    counts = Counter()

    class Instrumented(FinancingWorld):
        def apply_migration(self, household, destination, require_advantage=True):
            before = vacancy_need(self)
            banks = tuple(s['bank'] for s in self.societies)
            fixed = self.config.treasury_reserve + self.config.governance_food
            quote_headroom = banks[destination] - fixed - before[destination]
            result = super().apply_migration(household, destination, require_advantage)
            if before != vacancy_need(self) or banks != tuple(s['bank'] for s in self.societies):
                raise ArithmeticError('Migration action changed public gate inputs')
            counts['requests'] += 1
            if result['accepted']:
                counts['commits'] += 1
                if quote_headroom < 0 or result['admission']['required_bank'] != fixed + before[destination]:
                    raise ArithmeticError('Accepted quote violates public gate')
            elif result['reason'] == 'admission:current_public_liquidity':
                counts['public_rejections'] += 1
                if quote_headroom >= 0:
                    raise ArithmeticError('Public-liquidity failure at funded bank')
            return result

        def _migration_phase(self):
            buffer = self.config.admission_meal_reserve
            fixed = self.config.treasury_reserve + self.config.governance_food
            roster = [[(p.pid, p.food) for p in self.living(group=g)] for g in range(len(self.groups))]
            result = super()._migration_phase()
            p = self.financing_phases[-1]
            a,b = p['external'], p['treasury']
            credit = Counter({g['pid']:g['amount'] for g in p['grants']})
            for site, residents in enumerate(roster):
                old = sum(max(0, buffer - food) for _,food in residents)
                after = sum(max(0, buffer - a['private'][pid]) for pid,_ in residents)
                bank = p['opening_banks'][site]
                debit = bank - b['banks'][site]
                useful = old-after
                local_credits = sum(credit[pid] for pid,_ in residents)
                if local_credits != debit or not 0 <= useful <= debit:
                    raise ArithmeticError('Local credit or deficit coverage mismatch')
                counts['paid'] += debit
                counts['deficit_covered'] += useful
                counts['paid_above_buffer'] += debit-useful
                if debit:
                    counts['debited_site_phases'] += 1
                ext_slack = bank-fixed-after
                dom_slack = b['banks'][site]-fixed-after
                flip = 0 <= ext_slack < debit
                if flip != (ext_slack >= 0 and dom_slack < 0):
                    raise ArithmeticError('Static financing flip interval mismatch')
                counts['opening_site_flips'] += flip
                ext = {tuple(m['household']) for m in a['outcome']['moves']
                       if m['destination'] == site}
                rejected = {tuple(r['household']) for r in b['outcome']['requests']
                            if r['destination'] == site and r['reason'] == 'admission:current_public_liquidity'}
                if ext & rejected and not flip:
                    raise ArithmeticError('Observed matched route does not cross opening threshold')
                counts['matched_route_flips'] += len(ext & rejected)
            return result

    cfg = IntegratedConfig(**dict(SETTINGS, horizon=ticks, environment=environment, exit_enabled=True))
    pair = [cls(seed=seed, config=cfg, regimes=REGIMES) for cls in (Instrumented, IntegratedSocietyWorld)]
    for _ in range(ticks):
        for w in pair:
            w.step()
        if pair[0].report() != pair[1].report() or _rng_states(pair[0]) != _rng_states(pair[1]):
            raise ArithmeticError('Threshold audit changed native baseline')
    return counts


def evaluate():
    counts = sum((probe(seed, env) for env in ('abundant','constrained') for seed in (0,1)), Counter())
    return dict(schema='institutional-lab/treasury-admission-threshold/v1',
                openings=48, counts=dict(sorted(counts.items())),
                scope='Fixed opening credits; no between-tick invariance or physical-seat or preference claim.')


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
