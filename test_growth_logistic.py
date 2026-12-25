import unittest
from growth_logistic import PARAMETERS,forward,inverse,estimate
class LogisticTest(unittest.TestCase):
    def test_all_published_curves(self):
        self.assertEqual(len(PARAMETERS),15)
        for d,h in PARAMETERS.values():
            for params in (d,h):
                for t in (24,80,140,218):
                    self.assertAlmostEqual(inverse(forward(t,params),params),t,places=7)
    def test_no_false_confirmation(self):
        r=estimate(height_m=1.5,cultivation="shade")
        self.assertFalse(r["locally_validated"])
        self.assertFalse(r["chronological_age_confirmed"])
        self.assertTrue(r["scenarios"])
    def test_pure_sun(self):
        r=estimate(height_m=1.5,cultivation="full_sun")
        self.assertTrue(r["scenarios"])
        self.assertTrue(all(s["treatment"].startswith("PS2") for s in r["scenarios"]))
    def test_extrapolation(self):
        params=PARAMETERS["C/Lime"][1]
        for t in (0,12,300,500):
            self.assertAlmostEqual(inverse(forward(t,params),params),t,places=7)
        r=estimate(height_m=forward(300,params),cultivation="shade")
        row=next(s for s in r["scenarios"] if s["treatment"]=="C/Lime")
        self.assertEqual(row["height_weeks_basis"],"extrapolated")
        self.assertFalse(r["chronological_age_confirmed"])
        self.assertFalse(r["locally_validated"])
    def test_asymptote(self):
        self.assertIsNone(inverse(3.08,PARAMETERS["C/Lime"][1]))
if __name__=="__main__":unittest.main()
