# Simulation

Two independent parts. Both write their results next to the scripts, and the results are committed, so nothing has to be run to read them.

Requirements: Python 3.10+ with `numpy`, `scipy` and `matplotlib`; for the conditioner, [LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html) (Windows default install path, or set the `LTSPICE` environment variable to the executable).

```bash
pip install numpy scipy matplotlib
```

## `lvdt-model/` — the sensor (case study 2)

Predicts the winding parameters and the output of the LVDT before it was built.

| Script | What it does |
| --- | --- |
| `parametros.py` | Single table of the sensor geometry and measured values; every other script imports it |
| `modelo_bobinado.py` | Resistance, self and mutual inductance, coupling and time constant of each coil |
| `lvdt_doebelin.py` | Doebelin's circuit model: output against core position and frequency → `figures/` |
| `experimentos_virtuales.py` | Monte Carlo check of the measurement methods used in the lab |
| `generar_ltspice.py` | Writes `lvdt.cir`, an LTspice model of the sensor |
| `femm_lvdt.py` | Optional magnetostatic model (needs FEMM 4.2 and `pyfemm`); it was not run |

Run order: `modelo_bobinado.py`, `lvdt_doebelin.py`, `experimentos_virtuales.py`, `generar_ltspice.py`. Numeric results go to `resultados_modelo.json` and `resultados_experimentos.json`.

## `conditioner/` — the signal conditioner (LTspice)

The sensor is replaced by two in-phase 10 kHz sources whose amplitudes are the measured sweep [`data/sensor/exp4_secundarios.csv`](../data/sensor/exp4_secundarios.csv), each with the resistance and inductance of its winding, plus a 5 mV quadrature residual that models the imperfect null.

| Script | What it does | Output |
| --- | --- | --- |
| `simular.py` | Builds the netlist, steps 11 positions × 3 sensors (measured core, 2× better, 0.6×), each with its own gain setting | `conditioner.cir`, `conditioner.log`, `resultados.csv`, `fig_salida_vs_x.png` |
| `nulo.py` | Fine sweep within ±1 mm of the null with 5 and 20 mV quadrature residuals | `nulo.cir`, `nulo.log`, `fig_nulo.png` |
| `prueba_protos.py` | Expected values of each bench test and the signature of common build faults | printed; copy in `prueba_protos_salida.txt` |
| `ltraw.py` | Reader for LTspice `.raw` files | — |

Run order: `simular.py`, `nulo.py`, `prueba_protos.py`. Each takes from a few seconds to a few minutes.

Models: TL084 → `ADTL084` from Analog Devices (ships with LTspice in `lib/sub`, so it is not copied here); 1N4148 and a VDMOS 2N7000 are defined inside the netlist; the two CD4070 gates are behavioural sources with ±6 V outputs and 200 Ω output resistance.
