"""The simulated netlist implements the design equations documented in the README and the report."""
import math
import re
import unittest

from common import SIM, netlist_values, sensor_sweep, si

R_F_FIXED = 47e3          # fixed part of the rectifier feedback, in series with the trimmer RV1
RV1_MAX = 200e3           # trimmer value
TARGET = 2.5              # output at x = +10 mm [V]


class Netlist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cir = SIM / "conditioner.cir"
        cls.v = {k: si(x) for k, x in netlist_values(cir).items() if not x.startswith("{")}
        table = re.search(r"^\.param Rf=table\(\{case\},([^)]*)\)", cir.read_text(encoding="utf-8"), re.M).group(1)
        nums = [float(n) for n in table.split(",")]
        cls.rf_cases = dict(zip(nums[0::2], nums[1::2]))     # case index -> R_F + RV1 [ohm]

    def test_difference_amplifier_gain_is_3_9(self):
        self.assertAlmostEqual(self.v["R2"] / self.v["R1"], 3.9)
        self.assertAlmostEqual(self.v["R4"] / self.v["R3"], 3.9)

    def test_summer_has_unity_gain(self):
        self.assertEqual(self.v["R5"], self.v["R7"])
        self.assertEqual(self.v["R6"], self.v["R7"])

    def test_comparator_hysteresis_is_about_5_mV(self):
        vsat = 5.0                                           # TL084 output swing with +-6 V supplies
        self.assertAlmostEqual(vsat * self.v["R10"] / self.v["R11"], 5e-3, places=4)
        self.assertAlmostEqual(vsat * self.v["R12"] / (self.v["R12"] + self.v["R13"]), 5e-3, places=4)

    def test_sign_filter_time_constant_is_1_ms(self):
        self.assertAlmostEqual(self.v["RX1"] * self.v["CX1"], 1e-3)

    def test_full_wave_rectifier_weights(self):
        self.assertEqual(self.v["R15"], self.v["R16"])
        self.assertAlmostEqual(self.v["R17"] / self.v["R18"], 2.0)

    def test_output_stage_is_plus_or_minus_one(self):
        self.assertEqual(self.v["R19"], self.v["R20"])
        self.assertEqual(self.v["R20"], self.v["R21"])

    def test_rectifier_feedback_gives_2_5_V_at_10_mm(self):
        """|Vo| = G1 * GR * (2/pi) * Vdif_peak, with Vdif_peak measured at +10 mm."""
        vdif_pk = next(ac - bc for x, ac, bc in sensor_sweep() if x == 10.0) / 2 * 1e-3
        self.assertAlmostEqual(vdif_pk, 0.158, places=3)
        gr = TARGET / (3.9 * 2 / math.pi * vdif_pk)
        self.assertAlmostEqual(gr, 6.37, places=2)
        rf = gr * self.v["R17"]
        self.assertAlmostEqual(rf, self.rf_cases[0], delta=1.0)
        self.assertAlmostEqual((rf - R_F_FIXED) / 1e3, 80.5, delta=0.1)   # trimmer setting RV1

    def test_magnitude_filter_time_constant(self):
        self.assertAlmostEqual(self.rf_cases[0] * self.v["CF"] * 1e3, 12.7, places=1)

    def test_trimmer_range_covers_other_sensors(self):
        gr_min, gr_max = R_F_FIXED / self.v["R17"], (R_F_FIXED + RV1_MAX) / self.v["R17"]
        self.assertAlmostEqual(gr_min, 2.35)
        self.assertAlmostEqual(gr_max, 12.35)
        gr = self.rf_cases[0] / self.v["R17"]
        self.assertAlmostEqual(gr / gr_max, 0.52, places=2)    # weakest sensor that still reaches 2.5 V
        self.assertAlmostEqual(gr / gr_min, 2.7, places=1)     # strongest sensor
        for rf in self.rf_cases.values():                      # every simulated case is reachable
            self.assertTrue(R_F_FIXED <= rf <= R_F_FIXED + RV1_MAX)


if __name__ == "__main__":
    unittest.main()
