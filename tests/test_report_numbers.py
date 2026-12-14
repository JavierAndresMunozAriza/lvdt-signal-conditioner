"""Every number the final report takes from data is recomputed here from the raw files.

report/datos.tex is written by report/figuras_informe.py (which needs LTspice and numpy).
These tests recompute the same numbers with the standard library only, so a change in the
data or in the simulation results that is not carried into the report fails here.
"""
import math
import unittest

from common import (LAB, SENSOR_SWEEP, SIM, least_squares_slope, ltspice_measurements, read_csv, report_macros,
                    sensor_sweep, zero_crossing)


class SensorSweep(unittest.TestCase):
    """Case study 3, setup B: secondaries against the common terminal C at 10 kHz."""

    @classmethod
    def setUpClass(cls):
        cls.m = report_macros()
        cls.pts = sensor_sweep()
        cls.diff = {x: ac - bc for x, ac, bc in cls.pts}

    def test_secondaries_always_in_phase(self):
        self.assertTrue(all(r["en_fase"] == "si" for r in read_csv(SENSOR_SWEEP)))

    def test_differential_output_at_the_ends(self):
        self.assertEqual(f"{self.diff[10.0]:.0f}", self.m["SensDiffPos"])
        self.assertEqual(f"{self.diff[-10.0]:.0f}", self.m["SensDiffNeg"])

    def test_least_squares_slope(self):
        xs = [x for x, _, _ in self.pts]
        slope = least_squares_slope(xs, [self.diff[x] for x in xs])
        self.assertEqual(f"{slope:.1f}", self.m["SensSlope"])

    def test_null_position(self):
        x0 = zero_crossing([(x, self.diff[x]) for x, _, _ in self.pts])
        self.assertEqual(f"{x0:.1f}", self.m["SensNullB"])

    def test_negative_side_asymmetry(self):
        asym = (1 - abs(self.diff[-10.0]) / self.diff[10.0]) * 100
        self.assertEqual(f"{asym:.0f}", self.m["SensAsym"])

    def test_sum_reference_is_nearly_constant(self):
        sums = [ac + bc for _, ac, bc in self.pts]
        self.assertEqual(f"{min(sums):.0f}", self.m["SensSumMin"])
        self.assertEqual(f"{max(sums):.0f}", self.m["SensSumMax"])


class SimulatedOutput(unittest.TestCase):
    """LTspice results of simulation/conditioner/simular.py (resultados.csv)."""

    @classmethod
    def setUpClass(cls):
        cls.m = report_macros()
        rows = read_csv(SIM / "resultados.csv")
        cls.cases = {}
        for r in rows:
            cls.cases.setdefault(r["case"], []).append((float(r["x_mm"]), float(r["vout_V"]), float(r["ripple_mVpp"]),
                                                       int(r["Rf_ohm"])))
        cls.measured = sorted(cls.cases["núcleo medido"])
        cls.v = {x: v for x, v, _, _ in cls.measured}

    def test_end_points_and_centre(self):
        self.assertEqual(f"{self.v[10.0]:.2f}", self.m["SimVoPos"])
        self.assertEqual(f"{self.v[-10.0]:.2f}", self.m["SimVoNeg"])
        self.assertEqual(f"{self.v[0.0]:.2f}", self.m["SimVoZero"])

    def test_zero_crossing_and_slopes(self):
        self.assertEqual(f"{zero_crossing([(x, v) for x, v, _, _ in self.measured]):.1f}", self.m["SimZero"])
        self.assertEqual(f"{(self.v[10.0] - self.v[-10.0]) / 20:.2f}", self.m["SimSlope"])
        self.assertEqual(f"{(self.v[10.0] - self.v[8.0]) / 2:.2f}", self.m["SimSlopeEnd"])

    def test_ripple(self):
        self.assertEqual(f"{max(q for _, _, q, _ in self.measured):.1f}", self.m["SimRipple"])

    def test_feedback_resistor_of_each_case(self):
        tags = {"núcleo medido": "SimRfA", "núcleo 2× mejor": "SimRfB", "núcleo 0.6×": "SimRfC"}
        for case, tag in tags.items():
            self.assertEqual(f"{self.cases[case][0][3] / 1e3:.1f}", self.m[tag], case)

    def test_max_deviation_from_ideal(self):
        """Ideal output: the measured differential, scaled to 2.5 V at +10 mm."""
        pts = sensor_sweep()
        d10 = next(ac - bc for x, ac, bc in pts if x == 10.0)
        err = max(abs(self.v[x] - 2.5 * (ac - bc) / d10) for x, ac, bc in pts)
        self.assertEqual(f"{err * 1e3:.0f}", self.m["SimMaxDev"])


class LabCalibration(unittest.TestCase):
    """Values read in the lab (data/conditioner/acondicionador_lab.csv) against the design."""

    @classmethod
    def setUpClass(cls):
        cls.m = report_macros()
        cls.lab = {r["magnitud"]: r for r in read_csv(LAB)}
        cls.rf = int(read_csv(SIM / "resultados.csv")[0]["Rf_ohm"])

    def test_trimmer_and_gain(self):
        rv1 = float(self.lab["RV1 ajustado"]["valor_min"])
        self.assertEqual(f"{rv1:.2f}", self.m["LabRVone"])
        self.assertEqual(f"{47 + rv1:.2f}", self.m["LabRfTotal"])
        self.assertEqual(f"{(47 + rv1) / 20:.2f}", self.m["LabGR"])
        self.assertEqual(f"{self.rf / 20e3:.2f}", self.m["SimGR"])
        self.assertEqual(f"{(47e3 + rv1 * 1e3 - self.rf) / self.rf * 100:.1f}", self.m["LabRfDiff"])

    def test_calibrated_trimmer_within_one_percent_of_design(self):
        rv1 = float(self.lab["RV1 ajustado"]["valor_min"]) * 1e3
        self.assertLess(abs(47e3 + rv1 - self.rf) / self.rf, 0.01)


class NullFloor(unittest.TestCase):
    def test_output_floor_at_the_null(self):
        m = report_macros()
        vals = ltspice_measurements(SIM / "nulo.log", "vavg")
        xs = [-1.0, -0.5, -0.25, -0.1, 0.0, 0.1, 0.25, 0.5, 1.0]        # same as nulo.py
        self.assertEqual(len(vals), 2 * len(xs))
        i0 = xs.index(0.0)
        self.assertEqual(f"{vals[i0]:.2f}", m["NullFloorA"])
        self.assertEqual(f"{vals[len(xs) + i0]:.2f}", m["NullFloorB"])
        self.assertFalse(math.isnan(vals[i0]))


if __name__ == "__main__":
    unittest.main()
