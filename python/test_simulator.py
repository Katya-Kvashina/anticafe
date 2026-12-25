import unittest
from allocation import select_table
from simulator import price, open_visit, finish_visit, pay_visit, simulate, load_scenario
from pathlib import Path
from tempfile import TemporaryDirectory

def req(i, a=0, size=2, duration=10, tariff="standard"):
    return dict(id=i, arrival=a, size=size, duration=duration, tariff=tariff)

class SimulationTest(unittest.TestCase):
    def test_strategies(self):
        t = {1: 4, 2: 2, 3: 6, 4: 2}
        self.assertEqual(select_table(t, {}, 2, "first"), 1)
        self.assertEqual(select_table(t, {}, 2, "best"), 2)
        self.assertEqual(select_table(t, {}, 2, "worst"), 3)
        self.assertEqual(select_table(t, {2: 99}, 2, "best"), 4)
    def test_no_table(self):
        self.assertIsNone(select_table({1: 2}, {}, 3, "first"))
        self.assertIsNone(select_table({1: 2}, {1: 4}, 2, "best"))
    def test_standard(self):
        self.assertEqual(price(60, 2, "standard"), 36000)
        self.assertEqual(price(0, 1, "standard"), 0)
    def test_cap(self):
        self.assertEqual(price(149, 2, "capped"), 119200)
        self.assertEqual(price(150, 2, "capped"), 120000)
        self.assertEqual(price(200, 2, "capped"), 120000)
    def test_invalid_price(self):
        for args in ((-1,2,"standard"),(1,0,"standard"),(1,1,"bad")):
            with self.assertRaises(ValueError): price(*args)
    def test_payment_retry(self):
        v, o = {}, {}
        visit = open_visit(v, o, {1:4}, req(1), "best")
        finish_visit(visit, 10)
        self.assertEqual(pay_visit(visit, o, False), 0)
        self.assertEqual(visit["status"], "awaiting_payment")
        self.assertEqual(o, {1:1})
        self.assertEqual(pay_visit(visit, o, True), 6000)
        self.assertEqual(o, {})
        self.assertEqual(visit["status"], "paid")
        with self.assertRaises(ValueError): pay_visit(visit, o, True)
    def test_bad_end(self):
        v, o = {}, {}
        visit = open_visit(v, o, {1:4}, req(1,5), "best")
        with self.assertRaises(ValueError): finish_visit(visit, 4)
    def test_departure_priority(self):
        visits, events = simulate({1:2}, [req(1),req(2,10)], "first")
        self.assertEqual([v["status"] for v in visits], ["paid","paid"])
        self.assertEqual(events[-1]["revenue_kop"], 12000)
        self.assertEqual(events[-1]["occupied_seats"], 0)
    def test_reject_overlap(self):
        visits, events = simulate({1:2}, [req(1),req(2,5),req(3,6,size=4)], "best")
        self.assertEqual([v["status"] for v in visits], ["paid","rejected","rejected"])
        self.assertEqual(events[-1]["revenue_kop"], 6000)
    def test_tie_break(self):
        self.assertEqual(select_table({1: 4,2: 4}, {}, 3, "worst"),1)
    def test_empty_scenario(self):
        visits, events = simulate({1:2}, [], "best")
        self.assertEqual(visits, [])
        self.assertEqual(len(events),1)
    def test_validation(self):
        with TemporaryDirectory() as p:
            p = Path(p)
            (p/"tables.csv").write_text("id,capacity\n1,2\n", encoding="utf8")
            (p/"requests.csv").write_text("id,arrival,size,duration,tariff\n1,0,2,0,standard\n",encoding="utf8")
            with self.assertRaises(ValueError): load_scenario(p)
if __name__ == "__main__": unittest.main(verbosity=2)
