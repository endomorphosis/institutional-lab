"""Manufactured traces; these tests never import or instantiate a society."""
from copy import deepcopy
from itertools import permutations, product
import unittest

from validation.fiscal_channel_exit_prospective import scorer as s

NEO, VOTE, HEIR = "neo_monarchy", "resident_vote", "hereditary"
BLOCKS = tuple(product(("abundant", "constrained"), (1873295231, 4141991775)))
DENOMS = {NEO: (3, 4, 3, 5), VOTE: (4, 3, 4, 3), HEIR: (0, 3, 3, 3)}


def fake_trace():
    """All logical keys, arbitrary hand-designed accounts, no simulated state."""
    openings, arms = [], []
    for block, (env, seed) in enumerate(BLOCKS):
        for placement in permutations((NEO, VOTE, HEIR)):
            people = [dict(pid=10 * site + i, site=site, food=4 if i == 0 else 2,
                           age=2 if i < 3 else 1)
                      for site, regime in enumerate(placement) for i in range(DENOMS[regime][block])]
            bank, rng, obs = [9, 9, 9], "1" * 64, "8" * 64
            base = dict(key=[env, seed, list(placement)], people=people, banks=bank, executives=[0, 10, 20],
                        current_regimes=list(placement), opening_rng_sha256=rng, observation_sha256=obs)
            openings.append(base)
            frozen = s.digest(base)
            for site, joint, rail, exit_on in product(range(3), (False, True), (False, True), (False, True)):
                executive, payee, alternative = 10 * site, 10 * site + 1, 10 * site + 2
                eligible = bool(DENOMS[placement[site]][block])
                roles = (dict(native_executive=executive, eligible=True, requester=executive,
                              custodian=executive, standing_payee=payee, alternate_approver=alternative,
                              approver=executive if joint else alternative) if eligible else
                         dict.fromkeys(("requester", "custodian", "standing_payee", "alternate_approver", "approver"))
                         | dict(native_executive=executive, eligible=False))
                requests, journal, events = [], [], []
                food = {row["pid"]: row["food"] for row in people}
                sites = {row["pid"]: row["site"] for row in people}
                banks = bank.copy()
                for kind, pid, amount, allowed in (("standing", payee, 2, joint or rail),
                                                    ("discretionary", executive, 1, joint)):
                    before = banks[site]
                    paid = amount if eligible and allowed else 0
                    banks[site] -= paid
                    status = "paid" if paid else "unauthorized" if eligible else "ineligible"
                    requests.append(dict(kind=kind, recipient=pid if eligible else None, amount=amount,
                                         paid=paid, status=status, bank_before=before, bank_after=banks[site]))
                    if paid:
                        food[pid] += paid
                        journal.append(dict(tick=4, source=f"bank:{site}", destination=f"person:{pid}",
                                            amount=paid, cause=kind))
                fee = 0
                if not exit_on:
                    events.append(dict(tick=4, event="migration_closed", reason="exit_prohibited"))
                elif not joint and rail and eligible and (placement[site] == NEO or
                                                          (placement[site] == VOTE and block == 0)):
                    events.append(dict(tick=4, event="migration_committed", household=[payee],
                                       origin=site, destination=(site + 1) % 3, accepted=True, reason="accepted",
                                       movement_fee_per_adult=1, food_cost=1, public_resources_moved=0,
                                       payment_sources=[[payee, 1]], portable_food_before={str(payee): 4},
                                       portable_food_after={str(payee): 3}))
                    food[payee] -= 1
                    sites[payee] = (site + 1) % 3
                    fee = 1
                arms.append(dict(key=[*base["key"], site, joint, rail, exit_on], opening_sha256=frozen,
                                 roles=roles, requests=requests, journal=journal, native_events=events,
                                 closing_people=[dict(pid=p, site=sites[p], food=food[p]) for p in food],
                                 closing_banks=banks, transport_food=fee, closing_rng_sha256=rng,
                                 observation_sha256=obs))
    return dict(schema=s.TRACE_SCHEMA, design_sha256=s.DESIGN_SHA, openings=openings, arms=arms)


class FiscalExitScorerTest(unittest.TestCase):
    def setUp(self):
        self.trace = fake_trace()

    def test_exact_pooled_weighting_and_partial_empty_scope(self):
        out = s.score_trace(self.trace)
        self.assertEqual(out["pooled"]["regimes"][NEO]["interaction"], "4/15")
        self.assertEqual(out["pooled"]["regimes"][VOTE]["interaction"], "1/14")
        self.assertEqual(out["pooled"]["neo_minus"], {VOTE: "41/210", HEIR: "4/15"})
        self.assertEqual(out["blocks"][0]["results"]["neo_minus"], {VOTE: "1/12", HEIR: None})
        rows = out["blocks"][0]["results"]["regimes"][HEIR]["cells"]
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["rate"] is None and r["counts"]["empty_openings"] == 6 for r in rows))
        counts = out["pooled"]["regimes"][NEO]["cells"][3]["counts"]
        self.assertEqual([counts[k] for k in ("focal_opening_people", "focal_alive_away",
                                              "transport_food", "standing_paid_openings")], [90, 24, 24, 24])

    def test_cash_priority_boundaries_and_roles(self):
        people = {p: dict(site=0, age=2, food=2 if p > 1 else 5) for p in range(4)}
        for bank, want in ((5, ("unfunded", "unfunded")), (6, ("unfunded", "unfunded")),
                           (7, ("unfunded", "paid")), (8, ("paid", "unfunded")),
                           (9, ("paid", "paid"))):
            roles, req, journal = s.expected_transfers(people, [bank, 0, 0], 1, 0, True, False)
            self.assertEqual((roles["standing_payee"], roles["alternate_approver"]), (2, 0))
            self.assertEqual(tuple(r["status"] for r in req), want)
            self.assertEqual(sum(j["amount"] for j in journal), bank - req[-1]["bank_after"])
        self.assertFalse(s.expected_transfers(people, [10, 0, 0], 5, 0, True, True)[0]["eligible"])

    def test_coverage_drift_fails_closed(self):
        for change, message in [
            (lambda t: t["arms"].pop(), "coverage"),
            (lambda t: t["arms"].__setitem__(0, t["arms"][1]), "reordered"),
            (lambda t: t["arms"][0].update(opening_sha256="9" * 64), "different shared opening"),
            (lambda t: t["arms"][0].update(closing_rng_sha256="9" * 64), "RNG"),
            (lambda t: t["arms"][0].update(observation_sha256="9" * 64), "observations"),
            (lambda t: t["arms"][0].update(transport_food=False), "sink"),
            (lambda t: t["arms"][0]["closing_people"].pop(), "closing roster"),
            (lambda t: t["arms"][0]["closing_banks"].__setitem__(1, 8), "reconciliation"),
            (lambda t: t["arms"][3]["journal"][0].update(amount=1), "journal"),
            (lambda t: t["arms"][3]["native_events"][0].update(origin=1), "household or origin"),
            (lambda t: t["arms"][3]["native_events"][0].update(portable_food_before={"1": 5}), "stock"),
            (lambda t: t["arms"][0].update(native_events=[]), "exit-off"),
        ]:
            with self.subTest(message=message):
                t = deepcopy(self.trace)
                change(t)
                with self.assertRaisesRegex(ValueError, message):
                    s.score_trace(t)

    def test_integrated_postcommit_events_are_retained_without_creating_screening(self):
        events = self.trace["arms"][3]["native_events"]
        events.append(dict(tick=4, event="political_contacts_expired_after_migration", edges=2))
        out = s.score_trace(self.trace)
        self.assertEqual(out["pooled"]["regimes"][NEO]["cells"][3]["native_screening"], [])
        self.assertEqual(out["pooled"]["regimes"][NEO]["interaction"], "4/15")
        events[0], events[1] = events[1], events[0]
        with self.assertRaisesRegex(ValueError, "invalid post-move contact event"):
            s.score_trace(self.trace)

    def test_joint_rail_native_parity_checks_even_equal_endpoint(self):
        self.trace["arms"][7]["native_events"] = [
            dict(tick=4, event="migration_no_application", reason="no_comparable_origin_observations",
                 household=[0], origin=0)]
        with self.assertRaisesRegex(ValueError, "joint standing-channel control"):
            s.score_trace(self.trace)

    def test_no_payment_native_parity_checks_ineligible_opening(self):
        # Block 0 has an empty hereditary site; nonfocal screening still must match.
        self.trace["arms"][17]["native_events"] = [
            dict(tick=4, event="migration_no_application", reason="no_comparable_origin_observations",
                 household=[0], origin=0)]
        with self.assertRaisesRegex(ValueError, "unpaid native parity"):
            s.score_trace(self.trace)


if __name__ == "__main__":
    unittest.main()
