# AN-01 · Phase-sensitive signal conditioner for a hand-wound LVDT

*Application note · Javier Andrés Muñoz Ariza and Samantha Morales Melchor · Electronic Circuits, Universidad Nacional de Colombia*

This note explains how the sensor and the circuit work, how the component values were chosen, how the board is built, tested and calibrated, and what was measured. The full course report (IEEE format, in Spanish) is [`docs/reports/03_signal_conditioner_report_es.pdf`](../reports/03_signal_conditioner_report_es.pdf).

## 1. Summary

A linear variable differential transformer (LVDT) was wound by hand on a 10 mL syringe and characterized in the lab. An analog conditioner based on Rerkratn et al. [1] turns its 10 kHz output into a signed DC voltage: about +2.5 V at +10 mm and −2.3 to −2.5 V at −10 mm of core travel. The gain was computed from the measured sensor sweep, the circuit was simulated in LTspice with that same data, and the board was built on two breadboards. After calibration the trimmer sat at 80.02 kΩ against the 80.5 kΩ computed.

| | Simulated (LTspice) | Measured |
| :--- | :--- | :--- |
| V<sub>o</sub> at the positive end | 2.49 V at +10 mm | 2.6–2.7 V near +10.5 mm |
| V<sub>o</sub> at the negative end | −2.30 V at −10 mm | −2.3 to −2.5 V near −10.5 mm |
| Slope | 0.24 V/mm (mean) | 0.2–0.3 V/mm |
| Zero crossing | −0.5 mm | ≈ −1.5 mm |
| Rectifier gain G<sub>R</sub> | 6.37 (computed) | 6.35 (from RV1 = 80.02 kΩ) |
| Ripple / settling | ≤ 2.2 mV pp / 58 ms | not measured |

## 2. The LVDT

### 2.1 Principle

An LVDT has one primary coil and two secondaries wound in series opposition around a movable iron core. With the core centred, both secondaries pick up the same voltage and the difference is close to zero (the *null*). As the core moves towards one secondary, that one couples more and the difference grows. The difference is an AC signal: its **amplitude** says how far the core moved, and its **phase** (0° or 180° with respect to the excitation) says to which side. An AC voltmeter reads only the amplitude, so +5 mm and −5 mm look the same. A phase-sensitive conditioner is needed to recover the sign.

### 2.2 The sensor built for this project

Wound with AWG 27 enamelled wire on the cylindrical part of a 10 mL syringe (15 mm diameter): a central primary of 147 turns (3 layers of 49) and two 196-turn secondaries (4 layers of 49). Each coil is 20.5 mm long, with 2 mm gaps between coils. The secondaries are joined at their starts (common terminal C); their ends are terminals A (S1) and B (S2). The core is a bundle of annealed iron wires, 35 mm long, on a non-metallic rod.

![The wound LVDT on its syringe former](../../photos/sensor/04_sensor_bobinado.jpg)

| Quantity | Predicted | Measured |
| :--- | :--- | :--- |
| R<sub>p</sub> (four-wire, 21 °C) | 1.26 Ω | 1.245 Ω |
| R<sub>s1</sub> / R<sub>s2</sub> | 1.73 / 1.73 Ω | 1.711 / 1.572 Ω |
| L<sub>p</sub> without core, 5 kHz | 0.190 mH | 0.167 mH |
| Output at +8 mm, 5 kHz / 10 kHz | — | 180–208 / 260–280 mV pp |
| Null (setup A, 10 kHz) | 0 mm | ≈ −1.5 mm, 50 mV pp |

S2 has about 8 % less wire than S1 (lower resistance), which makes the negative side of the sensor weaker. The output at 10 kHz was about 40 % higher than at 5 kHz, so the conditioner was designed for 10 kHz. Excitation: 10 kHz, 2 V rms (5.66 V pp) without load, from a generator with 50 Ω output.

![Secondary voltages against core position at 10 kHz (setup B)](../img/fig_sensor_secundarios.png)

The position sweep above feeds both the gain calculation and the simulation. The two secondaries stay in phase; what changes with x is which one is larger. The differential output is 316 mV pp at +10 mm and −292 mV pp at −10 mm (slope 33.3 mV pp/mm, zero crossing at −0.5 mm). The sum A + B stays between 752 and 848 mV pp over the whole travel, which makes it a usable phase reference.

## 3. How the conditioner works

![Block diagram](../img/fig_bloques.png)

| Signal | What it is |
| :--- | :--- |
| v<sub>d</sub> | Difference of the secondaries, amplified 3.9× by U1A. A 10 kHz sine whose amplitude grows away from the null and whose phase flips when crossing it (≈ 1.2 V pp at +10 mm) |
| v<sub>s</sub> | Inverted sum of the secondaries, from U1B. Nearly constant amplitude and fixed phase: the **phase reference** |
| c<sub>1</sub>, c<sub>2</sub> | Square waves from comparators U1C and U1D with ≈ ±5 mV hysteresis: c<sub>1</sub> from v<sub>d</sub> (non-inverting), c<sub>2</sub> from v<sub>s</sub> (inverting, so in phase with A + B). Only their phase matters |
| XOR | U3A compares c<sub>1</sub> and c<sub>2</sub>: −6 V when they are equal (x > 0), +6 V when opposite (x < 0), with short pulses at the edges |
| SIGN | XOR output after a 1 ms RC filter and the U3B buffer with a 0 V threshold: a clean ±6 V decision that drives the gate of M1 |
| V<sub>A</sub> | U2A, precision half-wave rectifier: −v<sub>d</sub> while v<sub>d</sub> > 0, zero otherwise |
| v<sub>r</sub> | U2B adds v<sub>d</sub> and 2V<sub>A</sub>, which gives the full-wave rectified v<sub>d</sub>; C<sub>F</sub> averages it into a positive DC voltage proportional to the amplitude |
| V<sub>o</sub> | U2C passes v<sub>r</sub> with gain +1 (M1 off, x > 0) or −1 (M1 on, x < 0) |

The XOR does not shift any phase. It only tells whether v<sub>d</sub> is in phase with the reference, and that decision sets the sign of the output stage. The magnitude path (rectifier) and the sign path (comparators and XOR) work independently and meet only at U2C.

![Simulated internal signals at +10 mm (left) and −10 mm (right)](../img/fig_formas_onda.png)

At +10 mm, v<sub>d</sub> and v<sub>s</sub> are in antiphase, c<sub>1</sub> and c<sub>2</sub> are in phase, and SIGN sits at −6 V. At −10 mm everything flips. v<sub>r</sub> is positive on both sides.

## 4. Design

### 4.1 Gain

For a sine wave, the average of the full-wave rectified signal is 2/π of its peak, so

```
|Vo| = G1 · GR · (2/π) · Vdif,peak        G1 = 3.9,   GR = (RF + RV1) / R17
```

At +10 mm the measured sweep gives V<sub>dif</sub> = 316 mV pp (158 mV peak). A full scale of 2.5 V needs G<sub>R</sub> = 6.37, that is R<sub>F</sub> + RV1 = 127.5 kΩ with R17 = 20 kΩ, so RV1 ≈ 80.5 kΩ.

| Parameter | Expression | Value |
| :--- | :--- | :--- |
| Input gain | G<sub>1</sub> = R2/R1 = R4/R3 | 39 k / 10 k = 3.9 |
| Rectifier gain | G<sub>R</sub> = (R<sub>F</sub> + RV1)/R17 | 2.35–12.35 (6.37 for this sensor) |
| Magnitude filter | τ = (R<sub>F</sub> + RV1)·C<sub>F</sub> | 127.5 k × 100 n = 12.7 ms |
| Sign filter | τ = RX1·CX1 | 10 k × 100 n = 1 ms |
| Comparator hysteresis | ±V<sub>sat</sub>·R10/R11 | ≈ ±5 mV (10 k / 10 M) |
| Supply | dual bench supply | ±6 V |

### 4.2 Adapting it to another sensor

With R<sub>F</sub> = 47 kΩ and a 200 kΩ trimmer, G<sub>R</sub> spans 2.35 to 12.35, so the same board calibrates for a sensor from 0.52 to 2.7 times as sensitive as this one without changing parts:

1. Measure the differential output V<sub>dif</sub> (peak) at the positive end of travel.
2. Compute G<sub>R</sub> = V<sub>o,full</sub> / (3.9 · (2/π) · V<sub>dif,peak</sub>).
3. Set RV1 = 20 kΩ · G<sub>R</sub> − 47 kΩ, or simply turn it until V<sub>o</sub> reads the full-scale value with the core at the end.

The simulation checked this with three sensors: the measured one (R<sub>F</sub> + RV1 = 127.5 kΩ), one twice as sensitive (63.7 kΩ) and one 0.6 times as sensitive (212.4 kΩ). Their output curves overlap.

### 4.3 Changes from the reference circuit

The literal circuit of the paper failed in simulation with this sensor's data. Three changes fixed it:

1. **2N7000 MOSFET instead of the C9013 bipolar transistor.** The saturation voltage of the bipolar added to the negative output (4–7 % error); with the MOSFET the error is below 0.7 %.
2. **RC filter after the XOR, then a buffer with a 0 V threshold.** With the filter at the transistor base, the XOR pulses switched it off for an instant and left 1.7 V of ripple on the negative side; now the ripple is below 7 mV.
3. **Small hysteresis (10 MΩ) and the sign decided at 0 V.** With 2.2 MΩ and no buffer, the sign failed 1 mm from the null; with both changes it is right down to 0.5 mm with a 20 mV quadrature residual.

## 5. Schematics

Two TL084 quad op-amps (U1, U2), one CD4070B quad XOR (U3), one 2N7000 (M1) and a 200 kΩ trimmer, on ±6 V. Pin numbers are in red. Bill of materials and IC allocation: [`hardware/README.md`](../../hardware/README.md).

![Input stage: difference amplifier U1A and summer U1B](../img/schematic_1_input.png)

![Phase detector: comparators U1C and U1D, XOR U3A, RC filter and buffer U3B](../img/schematic_2_phase.png)

![Precision rectifier U2A, U2B and output filter](../img/schematic_3_rectifier.png)

![Output stage: U2C with gain ±1 switched by M1](../img/schematic_4_output.png)

![Power distribution and decoupling](../img/schematic_5_power.png)

## 6. Build, test and calibration

The circuit is split over two breadboards: breadboard 1 holds the input stage and the phase detector (U1, U3); breadboard 2 holds the rectifier and the output (U2, M1). One wire per rail, one for v<sub>d</sub> and one for SIGN join them, and every test node has a fixed probe point. The [assembly guide](../../hardware/1_armar_el_circuito.pdf) (in Spanish) builds it in eight stages, with a check at the end of each:

1. Continuity of the ground rails and isolation between rails, before powering.
2. Power-up with a 50 mA current limit; ±6 V on every IC.
3. Input without the sensor: v<sub>d</sub> and v<sub>s</sub> with the generator on A or on B.
4. Comparators: c<sub>1</sub> and c<sub>2</sub> in phase or in antiphase, depending on the input used.
5. XOR and buffer: SIGN at −6 V or +6 V.
6. Rectifier, driven by the generator directly on v<sub>d</sub>: V<sub>A</sub> and v<sub>r</sub>.
7. Output: V<sub>o</sub> with SIGN forced to each rail.
8. Both boards joined: test without the sensor, then with it.

![The two breadboards](../../photos/conditioner/montaje_vista_superior.webp)

| Instrument | Use |
| :--- | :--- |
| Function generator (50 Ω output) | Primary excitation: 10 kHz, 2 V rms (5.66 V pp) without load. Bench tests without the sensor: 0.32 V pp on input A or B |
| Dual bench supply | ±6 V, 50 mA current limit at first power-up |
| Two-channel oscilloscope | v<sub>d</sub>/v<sub>s</sub>, c<sub>1</sub>/c<sub>2</sub>, SIGN; readings taken with cursors |
| Digital multimeters | V<sub>o</sub>, v<sub>r</sub>, supply rails, the trimmer value; four-wire resistance of the coils |

**Calibration.** With the generator at 10 kHz and 5.66 V pp, place the core at +10 mm and turn RV1 until V<sub>o</sub> ≈ 2.5 V. Then move the core from one end to the other and record V<sub>o</sub>, v<sub>r</sub>, the zero crossing and the slope.

![Lab bench: sensor, conditioner, multimeters and probes](../../photos/conditioner/montaje_laboratorio.webp)

### 6.1 Expected readings and fault signatures

Before building, the bench tests and the most likely faults were simulated. Each fault leaves a different signature:

| Case | SIGN [V] | v<sub>r</sub> [V] | V<sub>o</sub> [V] |
| :--- | ---: | ---: | ---: |
| Sensor at +10 mm | −6.00 | 2.47 | 2.47 |
| Sensor at −10 mm | +6.00 | 2.28 | −2.28 |
| No sensor, generator on A / on B | −6.00 / +6.00 | 2.50 | 2.50 / −2.50 |
| M1 reversed, +10 mm | −6.00 | 2.47 | −1.32 |
| M1 missing, −10 mm | +6.00 | 2.28 | 2.28 |
| R11 = 10 kΩ instead of 10 MΩ | −0.10 | 2.47 | 0.00 |
| D4 and D5 reversed | −6.00 | −2.47 | 1.32 |
| R18 open | −6.00 | 0.00 | 0.00 |
| R16 open | −6.00 | 5.67 | 4.79 |

The sources in this table have 50 Ω output resistance, so the values at ±10 mm differ slightly from the main simulation. A fault in the comparators, U3 or M1 never zeroes v<sub>r</sub>; only a break in the signal path from A and B to the rectifier does.

## 7. Results

![Output voltage against core position: LTspice for three sensors, ideal curve and lab readings](../img/fig_vo_vs_x.png)

The conditioner works: V<sub>o</sub> changes sign as the core crosses the null, while v<sub>r</sub> gives only the magnitude. The negative side is smaller because S2 has less wire than S1; the simulation fed with the measured sweep shows the same asymmetry (2.30/2.49 = 0.92), so it comes from the sensor, not from the circuit. The measured zero crossing (≈ −1.5 mm) matches the null of the other sweep of the sensor (setup A); the difference with setup B reflects how precisely the core can be placed by hand. The largest gap between the simulated and the ideal output is 7 mV, under 0.5 % of 2.5 V; the irregularities of the curve come from the measured sensor data.

![Simulated output from power-up at +10 mm and −10 mm](../img/fig_arranque.png)

From power-up the output settles to 1 % in 58 ms, about 4.6 time constants of the magnitude filter. Near the null, a real LVDT leaves a residual in quadrature (90°) that the comparators cannot cancel; in simulation it sets an output floor of 0.07 V with a 5 mV residual and 0.31 V with 20 mV.

![Output near the null with two quadrature residuals](../img/fig_nulo.png)

**Limits.** No point-by-point table of V<sub>o</sub> against x was recorded in the lab, only the characteristic values and the range of the readings, so no experimental linearity error is given. The null residual was read at 100 mV/div, and the op-amp offsets are not in the simulation.

## 8. Lessons learned

- **The first build failed and its cause was never found.** On a single breadboard, ±6 V reached every IC but v<sub>r</sub> and V<sub>o</sub> stayed near zero. By the fault table above, only a break in the signal path to the rectifier can do that; no measurements were taken that day.
- **Review of the first guide found three weak points**, fixed in the two-board version: the expected phase of v<sub>d</sub> and v<sub>s</sub> in one test was reversed; ground depended on a single jumper, which fails silently on breadboards with rails split in the middle; and several upright resistors could touch each other. The second build, with separate stages and fixed probe points, worked.
- **Design from measured data.** The calibrated trimmer landed within 0.3 % of the value computed from the measured sweep.
- **The sensor sets the limits.** The side asymmetry, the null position and the irregular curve come from the hand-wound sensor and the hand-positioned core. In use, define the zero at the real null (minimum v<sub>r</sub>), not at the mark on the syringe.
- **Next time:** record V<sub>o</sub> against x with a graduated positioner, read the null residual at a finer vertical scale, and try a core of higher permeability.

## References

1. A. Rerkratn, A. Luangpol, W. Petchmaneelumka and V. Riewruja, "Position signal detector for linear variable differential transformer," *Energy Reports*, vol. 6, pp. 603–607, 2020. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2352484720316061)
2. E. O. Doebelin, *Measurement Systems: Application and Design*, 5th ed. McGraw-Hill, 2004, ch. 4.
