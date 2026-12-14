# LVDT Signal Conditioner

[![CI](https://github.com/JavierAndresMunozAriza/lvdt-signal-conditioner/actions/workflows/ci.yml/badge.svg)](https://github.com/JavierAndresMunozAriza/lvdt-signal-conditioner/actions/workflows/ci.yml)
[![Simulation](https://img.shields.io/badge/simulation-LTspice%20%2B%20Python-lightgrey.svg)](simulation)
[![Hardware](https://img.shields.io/badge/hardware-TL084%20%C2%B7%20CD4070%20%C2%B7%202N7000-lightgrey.svg)](hardware)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**A hand-wound LVDT position sensor and the analog circuit that reads it: the conditioner turns the sensor's 10 kHz AC output into a signed DC voltage, about ±2.5 V for ±10 mm of core travel. Designed from measured data, simulated in LTspice, built and tested in the lab.**

| The build | Output against core position |
| :---: | :---: |
| <img src="photos/conditioner/montaje_laboratorio.webp" width="400" alt="Lab bench with the LVDT, the two-breadboard conditioner, multimeters and probes"> | <img src="docs/img/fig_vo_vs_x.png" width="400" alt="Output voltage against core position: simulation and lab readings"> |

## Documents

| | |
| :--- | :--- |
| [**Application note (PDF, English)**](docs/app-note/AN-01_lvdt_signal_conditioner.pdf) | How the sensor and the circuit work, design equations, schematics, build, calibration, results and troubleshooting. 11 pages. [Read it on GitHub](docs/app-note/AN-01_lvdt_signal_conditioner.md) |
| [Final report (PDF, IEEE format, Spanish)](docs/reports/03_signal_conditioner_report_es.pdf) | The report submitted for the course |
| [Assembly guide (PDF, Spanish)](hardware/1_armar_el_circuito.pdf) | Two-breadboard build in eight stages, with the expected reading at each test point |
| Sensor reports (Spanish): [design](docs/reports/01_lvdt_design_report_es.pdf) · [fabrication and measurements](docs/reports/02_lvdt_fabrication_report_es.pdf) | How the LVDT was designed, wound and characterized |

## Results

| | Simulated (LTspice) | Measured in the lab |
| :--- | :--- | :--- |
| Output at the ends of travel | +2.49 V / −2.30 V at ±10 mm | +2.6 to +2.7 V / −2.3 to −2.5 V near ±10.5 mm |
| Sensitivity | 0.24 V/mm | 0.2–0.3 V/mm |
| Gain trimmer RV1 | 80.5 kΩ, computed from the sensor data | 80.02 kΩ after calibration (−0.3 % on the feedback) |
| Ripple / settling time | ≤ 2.2 mV pp / 58 ms | not measured |

The output changes sign as the core crosses the centre, which a plain AC reading cannot do. The negative side is about 8 % weaker because one secondary coil has less wire. The simulation, fed with the measured sensor data, predicts the same asymmetry, so it comes from the sensor, not the circuit. **Limit:** the lab readings are characteristic values; no point-by-point table was recorded, so no linearity error is claimed.

## What we did

- **Built the sensor.** Wound a primary and two 196-turn secondaries on a 10 mL syringe, made an iron-wire core, and measured resistance, inductance and output against position.
- **Designed the conditioner from the measurements.** The gain was computed from the measured sweep, and one 200 kΩ trimmer covers sensors from 0.52 to 2.7 times as sensitive as this one.
- **Simulated before building.** Python writes the LTspice netlist from the measured sensor voltages, then checks the output against the ideal curve (max. deviation 7 mV). The likely build faults were also simulated, each with its own signature.
- **Built and tested it in stages.** Two breadboards, eight stages, a check after each one, then calibration on the bench.
- **Made the numbers verifiable.** 27 tests recompute every number of the report from the raw data and check the netlist against the design equations. CI runs them on every push.

## How it works

```mermaid
flowchart LR
    S["LVDT<br/>(A, B, C)"] --> D["Difference ×3.9<br/>v_d"]
    S --> R["Sum<br/>v_s (phase reference)"]
    D --> RECT["Precision rectifier<br/>+ filter → magnitude"]
    D --> X["Comparators + XOR<br/>→ SIGN"]
    R --> X
    RECT --> O["Gain ±1<br/>switched by a MOSFET"]
    X --> O
    O --> VO(["V_o = ± magnitude"])
```

The sensor's output amplitude gives the **distance** from the centre, and its phase (0° or 180°) gives the **side**. One path rectifies the signal to get the magnitude. The other compares its phase with the sum of both coils and gives the sign. A MOSFET-switched stage joins the two. Two TL084 op-amps, one CD4070B and one 2N7000 on ±6 V.

**Three changes to the published circuit** [[1]](#references). The literal circuit failed in simulation with this sensor, and each change fixed a measured problem:

1. A MOSFET replaces the bipolar switch: the negative-side error dropped from 4–7 % to below 0.7 %.
2. The sign is filtered after the XOR and buffered: ripple on the negative side dropped from 1.7 V to below 7 mV.
3. Smaller comparator hysteresis and a 0 V decision threshold: the sign stays correct down to 0.5 mm from the centre, instead of 1 mm.

## Lessons learned

- **A first build on one breadboard failed** and its cause was never found. Splitting the circuit over two boards, with a test at every stage and fixed probe points, made the second build work.
- **The sensor sets the limits.** The asymmetry, the offset of the null and the uneven curve all come from the hand-wound coils and the hand-positioned core; the simulation with the measured data reproduces the asymmetry.
- **Record a full table.** Next time: output against position with a graduated positioner, so the linearity can be measured and not only estimated.

## Repository

```
docs/        Application note, reports, sensor guides, README figures
hardware/    Assembly guide, design note, schematics, bill of materials
simulation/  Sensor model (Python) and conditioner simulation (LTspice + Python)
data/        Raw measurements          photos/   Sensor and circuit build
report/      LaTeX source of the final report          tests/    CI checks
```

The checks only need Python 3:

```bash
git clone https://github.com/JavierAndresMunozAriza/lvdt-signal-conditioner.git
cd lvdt-signal-conditioner
python -m unittest discover -s tests -v
```

Re-running the simulations: [`simulation/README.md`](simulation/README.md). Bill of materials and fault table: [`hardware/README.md`](hardware/README.md).

## References

1. A. Rerkratn, A. Luangpol, W. Petchmaneelumka and V. Riewruja, "Position signal detector for linear variable differential transformer," *Energy Reports*, vol. 6, pp. 603–607, 2020. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2352484720316061)

## Authors and license

[Javier Andrés Muñoz Ariza](https://github.com/JavierAndresMunozAriza) and Samantha Morales Melchor, Electronic Engineering, Universidad Nacional de Colombia. Course: Electronic Circuits. MIT license, see [LICENSE](./LICENSE).
