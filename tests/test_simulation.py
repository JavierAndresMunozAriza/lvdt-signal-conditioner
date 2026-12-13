"""Behaviour of the simulated conditioner (LTspice results committed in simulation/conditioner)."""
import unittest

from common import SIM, read_csv


class SimulatedConditioner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {}
        for r in read_csv(SIM / "resultados.csv"):
            cls.cases.setdefault(r["case"], {})[float(r["x_mm"])] = (float(r["vout_V"]), float(r["ripple_mVpp"]))

    def test_three_sensor_cases_over_the_same_positions(self):
        self.assertEqual(len(self.cases), 3)
        positions = {frozenset(c) for c in self.cases.values()}
        self.assertEqual(len(positions), 1)
        self.assertIn(10.0, next(iter(positions)))
        self.assertIn(-10.0, next(iter(positions)))

    def test_output_sign_follows_the_side_of_the_null(self):
        for name, c in self.cases.items():
            for x, (vo, _) in c.items():
                if x >= 2.0:
                    self.assertGreater(vo, 0, (name, x))
                if x <= -2.0:
                    self.assertLess(vo, 0, (name, x))

    def test_recalibrated_sensors_give_the_same_curve(self):
        """Each case has its own trimmer setting; the curves overlap within 30 mV."""
        ref = self.cases["núcleo medido"]
        for name, c in self.cases.items():
            for x, (vo, _) in c.items():
                self.assertLess(abs(vo - ref[x][0]), 0.03, (name, x))

    def test_full_scale_and_ripple(self):
        for name, c in self.cases.items():
            self.assertAlmostEqual(c[10.0][0], 2.5, delta=0.05, msg=name)
            self.assertLess(max(q for _, q in c.values()), 5.0, name)       # mV pp


if __name__ == "__main__":
    unittest.main()
