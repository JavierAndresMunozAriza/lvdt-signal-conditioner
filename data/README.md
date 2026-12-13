# Measured data

Raw measurements, as recorded in the lab. Column names are in Spanish, as written during the sessions; this page gives their meaning. Do not edit these files to fix a result: the tests and the report recompute every derived number from them.

## `sensor/` — the fabricated LVDT (case study 3, 27/11/2026)

Excitation for both sweeps: lab function generator, 10 kHz, 2 V rms (5.66 V pp) without load, 50 Ω output. Core moved by hand along a scale marked on the syringe.

### `exp4_secundarios.csv` — setup B, each secondary against the common terminal C

| Column | Meaning | Unit |
| --- | --- | --- |
| `x_m` | Core position from the mark on the syringe (+ = towards secondary S1) | m |
| `VAC_Vpp` | Voltage of secondary S1, terminal A against C | V peak-to-peak |
| `VBC_Vpp` | Voltage of secondary S2, terminal B against C | V peak-to-peak |
| `en_fase` | `si` if A–C and B–C were in phase on the oscilloscope | — |

Eleven positions from +10 to −10 mm in 2 mm steps. This sweep feeds the LTspice simulation of the conditioner and its gain calculation.

### `exp4_barrido.csv` — setup A, differential output A–B (positive side only)

| Column | Meaning | Unit |
| --- | --- | --- |
| `x_m` | Core position | m |
| `eex_Vrms` | Voltage at the primary terminals | V rms |
| `eo_Vrms` | Differential output A–B | V rms |
| `fase_deg` | Phase of the output against the excitation | ° |
| `Ip_Arms` | Primary current (not measured) | A rms |

Values were read in V pp on the oscilloscope and stored as V rms (pp / 2√2). In this setup the null was found near x ≈ −1.5 mm, with a residual of about 50 mV pp read at 100 mV/div.

Other sensor measurements (four-wire DC resistance, inductance without core) are in the lab notebook [`docs/sensor/bitacora.md`](../docs/sensor/bitacora.md) and in Table I of the [fabrication report](../docs/reports/02_lvdt_fabrication_report_es.pdf).

## `conditioner/acondicionador_lab.csv` — the working conditioner

The conditioner was measured with the same sensor, core and excitation as the sweeps above. No point-by-point table was recorded during the session: these are the characteristic values of the curve and the range of the readings.

| Column | Meaning |
| --- | --- |
| `magnitud` | Quantity: trimmer RV1 after calibration, Vo at the positive end, Vo at the negative end, zero crossing of Vo, slope of Vo |
| `x_mm` | Core position where it was read [mm] |
| `valor_min`, `valor_max` | Lowest and highest reading |
| `unidad` | Unit of the reading |
| `nota` | Observation made at the bench |
