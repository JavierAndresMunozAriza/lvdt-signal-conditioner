# Conditioner hardware

Phase-sensitive conditioner built on two solderless breadboards, powered from a ±6 V bench supply. The documents in this folder are in Spanish; this page summarizes them in English.

| File | Contents |
| --- | --- |
| [`1_armar_el_circuito.pdf`](1_armar_el_circuito.pdf) (`.md`) | Step-by-step assembly guide: 8 stages, hole-by-hole breadboard drawings, a test at the end of each stage, power-up order, fault diagnosis and calibration |
| [`2_diseno_y_explicacion.pdf`](2_diseno_y_explicacion.pdf) (`.md`) | Design note: signal chain, equations, component values and shopping list |
| [`prueba_montaje_anterior.pdf`](prueba_montaje_anterior.pdf) (`.md`) | Diagnostic procedure for the first, single-breadboard build (which gave v_r = V_o ≈ 0): split rails or a faulty stage, checked pin by pin before taking it apart |
| `figuras/` | Schematics per stage (`armado_*.png`), breadboard drawings (`p2_*`, `pb_*`) and the IC pinout |
| `protoboard.py` | Hole-by-hole layout of both breadboards; checks that its connectivity equals the simulated netlist |
| `esquemas_armado.py` | Schematics per stage with pin numbers; also checks them against the netlist. `REPORT=1` drops the hole numbers |
| `figuras_montaje.py`, `armar_guia.py`, `guia_textos.py` | Remaining drawings and the PDF of the assembly guide |

Regenerate the guide (needs `matplotlib`, `schemdraw` and `reportlab`):

```bash
python protoboard.py figuras
python esquemas_armado.py figuras
python figuras_montaje.py figuras
python armar_guia.py
```

## Bill of materials

| Part | Value / type | Qty |
| --- | --- | --- |
| U1, U2 | TL084 quad JFET op-amp | 2 |
| U3 | CD4070B quad XOR (two gates used) | 1 |
| M1 | 2N7000 N-channel MOSFET | 1 |
| D4, D5 | 1N4148 | 2 |
| RV1 | 200 kΩ multi-turn trimmer | 1 |
| Resistors, metal film 1 % | 10 kΩ ×16, 39 kΩ ×2, 20 kΩ ×1, 47 kΩ ×1, 1 kΩ ×1, 10 MΩ ×2 | 23 |
| CF, CX1 | 100 nF polyester film | 2 |
| C1–C6 | 100 nF ceramic, one per supply pin of each IC | 6 |
| CE1–CE4 | 10 µF electrolytic, one per rail on each breadboard | 4 |
| — | Two breadboards and jumper wire | — |

R1–R4 set the gain and the common-mode rejection, and R20–R21 the symmetry of the ±1 stage: measure the 10 kΩ resistors and pair the closest values there.

## IC allocation

| IC | Section: function | Pins |
| --- | --- | --- |
| U1 TL084 | A: difference amplifier (v_d) | 1, 2, 3 |
| | B: inverting summer (v_s) | 5, 6, 7 |
| | C: comparator of v_d (c_1) | 8, 9, 10 |
| | D: comparator of v_s (c_2) | 12, 13, 14 |
| U2 TL084 | A: precision half-wave rectifier | 1, 2, 3 |
| | B: summer and averaging filter (v_r) | 5, 6, 7 |
| | C: ±1 gain stage (V_o) | 8, 9, 10 |
| | D: unused | 12 to ground, 13–14 |
| U3 4070B | A: phase XOR | 1, 2, 3 |
| | B: sign buffer (other input at −6 V) | 4, 5, 6 |
| M1 2N7000 | switch of the ±1 stage | S to ground, G, D |

Breadboard 1 holds U1 and U3 (input and phase detector); breadboard 2 holds U2 and M1 (rectifier and output). They are joined by one wire per rail (+6 V, ground, −6 V), one for v_d and one for SIGN. Circuit ground, the sensor's common terminal C and the supply common are the same node.
