"""Synthetic modeled endpoints, never copied ACS counts or a calibration claim."""
from dataclasses import replace
from datetime import date
import unittest

from empirical.residential_mobility.evaluate import evaluate
from empirical.residential_mobility.ingest import AGES
from empirical.residential_mobility.observe import (
    DOMESTIC, Residence, Resident, Snapshot, age_bin, aggregate_observations,
    observe_year_apart, year_before,
)


HOME = Residence(DOMESTIC, 'house-a', 'county-a', 'state-a')


def person(pid='p', residence=HOME, **kw):
    return Resident(pid, date(1990, 1, 1), residence, **kw)


def pair(old, new, observed=date(2024, 6, 15), coverage='households_only'):
    return (Snapshot(year_before(observed), tuple(old), coverage),
            Snapshot(observed, tuple(new), coverage))


def annual_pairs():
    # One modeled birth cohort in each bin, with no borrowed ACS frequencies.
    ages = (2, 10, 18, 22, 27, 32, 37, 42, 47, 52, 57, 62, 67, 72, 80)
    roster = tuple(Resident(str(i), date(2024-a, 1, 1), HOME,
                            housing='group_quarters' if i == 0 else 'household')
                   for i, a in enumerate(ages))
    return [pair(roster, roster, date(2024, month, 15), 'household_and_group_quarters')
            for month in range(1, 13)]


class MobilityObservationTests(unittest.TestCase):
    def test_all_categories_and_return_move(self):
        origins = [HOME, Residence(DOMESTIC, 'house-b', 'county-a', 'state-a'),
                   Residence(DOMESTIC, 'house-c', 'county-b', 'state-a'),
                   Residence(DOMESTIC, 'house-d', 'county-a', 'state-b'),
                   Residence('foreign_country'), Residence('puerto_rico'),
                   Residence('us_island_area')]
        old = [person(str(i), r) for i, r in enumerate(origins)]
        new = [person(str(i)) for i in range(len(origins))]
        out = observe_year_apart(*pair(old, new))
        self.assertEqual(out['counts']['30 to 34 years'], dict(same_house=1, within_county=1,
            different_county_same_state=1, different_state=1, from_abroad=3))
        # Moves between observations are irrelevant, including away-and-return.
        self.assertEqual(observe_year_apart(*pair([person()], [person()]))['counts']['30 to 34 years']['same_house'], 1)
        self.assertNotIn('person', out)

    def test_current_resident_denominator_and_missing_history(self):
        old = [person('dead'), person('left'), person('absent')]
        new = [person('dead', alive=False), person('left', Residence('foreign_country')),
               Resident('baby', date(2024, 1, 1), HOME), person('new')]
        out = observe_year_apart(*pair(old, new))
        self.assertEqual(out['excluded'], dict(dead=1, outside_domestic_universe=1, under_one=1))
        self.assertEqual(out['unresolved']['missing_prior_residence'], 1)
        self.assertEqual(out['counted_person_observations'], 0)

    def test_unknown_geography_and_age_never_imputed(self):
        old = [person('geo', Residence(DOMESTIC)), person('region', Residence(None)),
               Resident('age', None, HOME)]
        new = [person('geo'), person('region', Residence(None)), Resident('age', None, HOME)]
        out = observe_year_apart(*pair(old, new))
        self.assertEqual(out['unresolved'], dict(unknown_current_region=1, unknown_age=1,
            missing_prior_residence=0, unknown_endpoint=1))
        self.assertEqual(out['counted_person_observations'], 0)

    def test_complete_annual_payload_works_with_existing_evaluator(self):
        pairs = annual_pairs()
        out = aggregate_observations(pairs, benchmark_use='not_used_for_tuning_declared')
        self.assertEqual(out['export_blockers'], [])
        result = evaluate(out['evaluator_payload'])
        self.assertEqual(result['simulated_population'], 180)
        self.assertEqual(result['pooled_simulated_shares']['same_house'], 1)
        self.assertFalse(result['scientific_validity_established'])
        self.assertFalse(result['held_out_validation_established'])
        self.assertEqual(pairs[0][0].residents, pairs[0][1].residents)

    def test_household_only_single_date_not_falsely_exported(self):
        out = aggregate_observations([pair([person()], [person()])], benchmark_use='unknown')
        self.assertIsNone(out['evaluator_payload'])
        self.assertEqual(len(out['export_blockers']), 3)

    def test_unresolved_prevents_export_even_if_bins_complete(self):
        pairs = annual_pairs()
        old, new = pairs[0]
        pairs[0] = old, replace(new, residents=new.residents + (person('missing'),))
        out = aggregate_observations(pairs, benchmark_use='unknown')
        self.assertIsNone(out['evaluator_payload'])
        self.assertIn('unresolved resident endpoints or ages', out['export_blockers'])

    def test_calendar_age_boundaries_and_leap_day(self):
        self.assertEqual(year_before(date(2024, 2, 29)), date(2023, 2, 28))
        self.assertIsNone(age_bin(date(2023, 6, 16), date(2024, 6, 15)))
        for index, age in enumerate((1, 5, 18, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75)):
            self.assertEqual(age_bin(date(2024-age, 6, 15), date(2024, 6, 15)), AGES[index])
        # Completed years advance March 1 in a nonleap year for Feb 29 births.
        self.assertIsNone(age_bin(date(2024, 2, 29), date(2025, 2, 28)))
        self.assertEqual(age_bin(date(2024, 2, 29), date(2025, 3, 1)), AGES[0])
        out = observe_year_apart(*pair([person()], [person()], date(2024, 2, 29)))
        self.assertEqual(out['counted_person_observations'], 1)

    def test_bad_dates_identity_and_revival_rejected(self):
        old, new = pair([person()], [person()])
        for a, b in [(old, replace(new, observed_on=date(2024, 6, 16))),
                     (old, replace(new, residents=(replace(person(), birth_date=date(1989, 1, 1)),))),
                     (replace(old, residents=(person(alive=False),)), new)]:
            with self.assertRaises(ValueError):
                observe_year_apart(a, b)
        with self.assertRaises(ValueError):
            Snapshot(date(2024, 6, 15), (person(), person()))
        with self.assertRaises(ValueError):
            Resident('p', 30, HOME)

    def test_dwelling_identity_cannot_change_geography(self):
        with self.assertRaisesRegex(ValueError, 'dwelling'):
            observe_year_apart(*pair([person()], [person(residence=replace(HOME, state='state-b'))]))

    def test_cross_wave_history_is_consistent(self):
        for change in ('revival', 'birth_date', 'dwelling'):
            pairs = annual_pairs()
            index = 0 if change == 'revival' else 1
            a, b = pairs[index]
            if change == 'revival':
                b = replace(b, residents=(replace(b.residents[0], alive=False),) + b.residents[1:])
            else:
                def changed(s):
                    if change == 'birth_date':
                        people = (replace(s.residents[0], birth_date=date(2021, 1, 1)),) + s.residents[1:]
                    else:
                        people = tuple(replace(p, residence=replace(HOME, state='changed-state')) for p in s.residents)
                    return replace(s, residents=people)
                a, b = changed(a), changed(b)
            pairs[index] = a, b
            with self.subTest(change=change), self.assertRaises(ValueError):
                aggregate_observations(pairs, benchmark_use='unknown')

    def test_overlapping_snapshot_dates_require_identical_rosters(self):
        pairs = annual_pairs()
        old, new = pairs[0]
        later = replace(new, observed_on=date(2025, 1, 15))
        conflicting = replace(new, residents=new.residents[1:])
        with self.assertRaisesRegex(ValueError, 'same date'):
            aggregate_observations(pairs + [(conflicting, later)], benchmark_use='unknown')

    def test_bad_coverage_and_duplicate_dates(self):
        with self.assertRaises(ValueError):
            Snapshot(date(2024, 1, 1), (person(housing='group_quarters'),))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            aggregate_observations(annual_pairs() + annual_pairs(), benchmark_use='unknown')
        with self.assertRaises(ValueError):
            aggregate_observations([], benchmark_use='unknown')
        with self.assertRaises(ValueError):
            aggregate_observations(annual_pairs(), benchmark_use='validated')


if __name__ == '__main__':
    unittest.main()
