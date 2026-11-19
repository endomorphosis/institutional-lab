"""Prospective monthly measurement fixture, not a SIPP microdata importer."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Month:
    sample: str
    person: str
    month: int
    residence: str | None
    mover: int | None

    def __post_init__(self):
        if any(not isinstance(x, str) or not x.strip() for x in (self.sample, self.person)):
            raise ValueError('sample and person IDs required')
        if type(self.month) is not int or not 1 <= self.month <= 12:
            raise ValueError('calendar month 1..12 required')
        if self.residence is not None and (not isinstance(self.residence, str) or not self.residence.strip()):
            raise ValueError('residence ID or None required')
        if self.mover is not None and (type(self.mover) is not int or not 1 <= self.mover <= 7):
            raise ValueError('normalized TMOVER must be 1..7 or None')


def ratio(n, d):
    if not d:
        return None
    f = Fraction(n, d)
    return dict(numerator=f.numerator, denominator=f.denominator)


def observe(rows, *, baseline_ages, reference_year, clock_basis):
    """Fixed January adult cohort; no missing-month bridging or imputation.

    baseline_ages maps (sample, person) to completed January age. It must cover
    exactly January records, including excluded children; missing ages rejected.
    Unknown residence/flag values remain unknown. IDs are scoped by sample.
    """
    if type(reference_year) is not int or not 1900 <= reference_year <= 9998:
        raise ValueError('explicit reference year required')
    if clock_basis != 'calendar_month':
        raise ValueError('calendar-month observations required; tick conversion refused')
    by_person = {}
    for row in rows:
        if not isinstance(row, Month):
            raise ValueError('Month records required')
        months = by_person.setdefault((row.sample, row.person), {})
        if row.month in months:
            raise ValueError('duplicate person-month')
        months[row.month] = row
    january = {key for key, months in by_person.items() if 1 in months}
    if not isinstance(baseline_ages, dict) or set(baseline_ages) != january:
        raise ValueError('baseline ages must cover exactly January roster')
    if any(type(age) is not int or not 0 <= age <= 120 for age in baseline_ages.values()):
        raise ValueError('known completed baseline ages required')
    cohort = sorted(key for key in january if baseline_ages[key] >= 18)
    totals = dict(observed_person_months=0, missing_person_months=0,
                  residence_comparable_transitions=0, residence_changes=0,
                  flag_observed_months=0, flagged_move_months=0,
                  jointly_observed_transitions=0, discordant_transitions=0,
                  complete_residence_histories=0, complete_flag_histories=0,
                  repeat_residence_change_people=0, repeat_flagged_people=0,
                  complete_endpoint_return_people=0)
    for key in cohort:
        months = by_person[key]
        totals['observed_person_months'] += len(months)
        totals['missing_person_months'] += 12 - len(months)
        changes, flags = [], []
        for m in range(2, 13):
            a, b = months.get(m-1), months.get(m)
            change = None if a is None or b is None or a.residence is None or b.residence is None else int(a.residence != b.residence)
            flag = None if b is None or b.mover is None else int(b.mover != 1)
            changes.append(change)
            flags.append(flag)
            if change is not None:
                totals['residence_comparable_transitions'] += 1
                totals['residence_changes'] += change
            if flag is not None:
                totals['flag_observed_months'] += 1
                totals['flagged_move_months'] += flag
            if change is not None and flag is not None:
                totals['jointly_observed_transitions'] += 1
                totals['discordant_transitions'] += change != flag
        if None not in changes:
            totals['complete_residence_histories'] += 1
            totals['repeat_residence_change_people'] += sum(changes) >= 2
            totals['complete_endpoint_return_people'] += (sum(changes) >= 2 and months[1].residence == months[12].residence)
        if None not in flags:
            totals['complete_flag_histories'] += 1
            totals['repeat_flagged_people'] += sum(flags) >= 2
    return dict(reference_year=reference_year, window='January through December; transitions February through December',
                baseline_adults=len(cohort), excluded_baseline_children=len(january)-len(cohort),
                nonbaseline_people=len(set(by_person)-january), totals=totals,
                repeat_residence_share_complete=ratio(totals['repeat_residence_change_people'], totals['complete_residence_histories']),
                repeat_flag_share_complete=ratio(totals['repeat_flagged_people'], totals['complete_flag_histories']),
                national_estimate=False, actual_move_event_count_identified=False,
                institutional_feasible_exit_identified=False)
