from pathlib import Path
import json
import unittest

from institutional_lab.boundary_mobility import Person, World, OUTSIDE
from institutional_lab.boundary_waitlist import Application, Queue, advance_waitlist
from validation.boundary_waitlist.assay import evaluate

CAP = {"a":1,"b":1,"c":1}
OFFERS = dict.fromkeys(CAP,3)


class BoundaryWaitlistTests(unittest.TestCase):
    def setUp(self):
        self.world = World((Person("r","a",3),Person("x",OUTSIDE,1),Person("y",OUTSIDE,2)))
        self.x = Application("x","a",3,3)
        self.y = Application("y","a",3,2)

    def test_wait_and_recheck_gives_priority_to_older_applicant(self):
        world,q,_,status = advance_waitlist(self.world,CAP,Queue(),OFFERS,submitted=(self.x,))
        self.assertEqual((q.pending,status),((self.x,),{"x":"waiting"}))
        end,q,moves,status = advance_waitlist(world,CAP,q,OFFERS,exits=("r",),submitted=(self.y,))
        self.assertEqual((q.pending,status),((self.y,),{"x":"admitted","y":"waiting"}))
        self.assertEqual(end.spending,2)
        self.assertEqual([m["id"] for m in moves],["r","x","y"])

    def test_worsening_offer_withdraws_even_when_a_vacancy_is_open(self):
        world,q,_,_ = advance_waitlist(self.world,CAP,Queue(),OFFERS,submitted=(self.x,))
        end,q,moves,status = advance_waitlist(world,CAP,q,dict(OFFERS,a=2),exits=("r",))
        self.assertEqual((q.pending,status),((),{"x":"withdrawn_offer"}))
        self.assertEqual([m["result"] for m in moves],["exit"])
        self.assertEqual(end.spending,1)

    def test_deadline_is_last_eligible_window(self):
        app = Application("x","a",1,3)
        _,q,_,status = advance_waitlist(self.world,CAP,Queue(),OFFERS,submitted=(app,))
        self.assertEqual((q.pending,status),((),{"x":"deadline"}))
        _,q,_,status = advance_waitlist(self.world,CAP,Queue(),OFFERS,submitted=(app,),exits=("r",))
        self.assertEqual((q.pending,status),((),{"x":"admitted"}))

    def test_unaffordable_is_not_an_implicit_credit_or_waitlist(self):
        _,q,moves,status = advance_waitlist(self.world,CAP,Queue(),OFFERS,submitted=(self.x,),moving_cost=2)
        self.assertEqual((q.pending,status),((),{"x":"unaffordable"}))
        self.assertEqual(moves[0]["cost"],0)

    def test_invalid_clock_duplicate_and_inside_applicant(self):
        for q, apps in ((Queue(-1),()),(Queue(0,(self.x,)),(self.x,)),
                        (Queue(3),(self.x,)),(Queue(),(Application("r","b",2,3),))):
            with self.assertRaises(ValueError):
                advance_waitlist(self.world,CAP,q,OFFERS,submitted=apps)

    def test_report_and_identical_terminal_state(self):
        data=json.loads(json.dumps(evaluate(),default=str))
        fixture=Path(__file__).resolve().parents[2]/"validation/boundary_waitlist/report.json"
        self.assertEqual(data,json.loads(fixture.read_text()))
        x,y=(data["arms"][a] for a in ("immediate","waitlist"))
        self.assertEqual(x["final"],y["final"])
        self.assertEqual(x["gross"],y["gross"])
        self.assertEqual(data["contrasts"][0]["immediate_gap"],"7/4")
        self.assertEqual(data["contrasts"][0]["waitlist_gap"],"-3/4")
