# Bitácora — Fabricación del LVDT (Caso de estudio 3)

Entregables: videos y fotos del proceso, esta bitácora, la verificación final del modelo circuital
del elemento fabricado y la sustentación. Guías: `guia_construccion.md` (armado) y `guia_medicion.md`
(experimentos).

## Registro de actividades
| Fecha | Integrante(s) | Actividad | Resultado / observación | Evidencia (foto/video) |
|---|---|---|---|---|
| | | Compra de materiales (alambre AWG 27, jeringa de 10 mL, alambre negro recocido, cinta, resistencia shunt) | | |
| | | Mediciones previas con calibrador (jeringa y alambre) | 35 vueltas en 14.5 mm: paso ≈ 0.417 mm | |
| | | Prueba de los alambres de hierro con imán | | |
| | | Armado del carrete (marcas y topes) | Límites de las bobinas marcados en la jeringa; topes con anillos de cinta | `01_carrete_marcado.jpg` |
| | | Devanado del primario (N_p = ___ vueltas reales) | Por capas, vueltas contiguas | `02_primario_primera_capa.jpg` |
| | | Devanado de S1 y S2 (N_s = ___ / ___) | Bobinas cubiertas con cinta | `03_bobina_terminada.jpg`, `04a_devanado_en_proceso.jpg`, `04_sensor_bobinado.jpg` |
| | | Unión de S1-ini con S2-ini (terminal común C) | Unión soldada; terminales rotulados con cinta | `05_sensor_terminales.jpg` |
| | | Armado del núcleo (___ alambres, Ø ___ mm, ℓ = ___ mm) | | (falta foto) |
| 18/11/2026 | | Exp. 1: resistencia DC a 4 hilos, 21 °C | R_p = 1.245 Ω (−1.2 %), R_s1 = 1.711 Ω (−1.1 %), R_s2 = 1.572 Ω (−9.1 %), R_AB = 3.270 Ω. S2 tiene 8 % menos de alambre que S1 | `06_banco_instrumentos.jpg`, `07_voltimetro_4_hilos.jpg` (UT60F en rango 200 mV) |
| 18/11/2026 | | Exp. 2 sin núcleo (parcial) | L_p = 0.167 mH a 5 kHz del generador (−12 %); ΔT de S1 = 23.6 µs (predicho 23.7 µs). El contador del osciloscopio marcaba ≈ 4.6 kHz; con esa f, L_p = 0.168 mH (diferencia < 1 %). Las medidas automáticas del osciloscopio no son confiables: se usan cursores | `08_montaje_exp2_superior.jpg`, `09_montaje_exp2_lateral.jpg`, capturas en el informe |
| 27/11/2026 | | Diagnóstico de excitación y núcleo (`guia_lab_nucleo`) | Generador 2 V rms (5.66 V pp) sin carga. V_p sin núcleo 0.72 V pp, con núcleo centrado 1.25 V pp: K ≈ 1.7 (núcleo regular). A +8 mm: e_o = 180–208 mV pp a 5 kHz y 260–280 mV pp a 10 kHz → se elige 10 kHz | `guia_lab_nucleo_con_medidas.pdf` |
| 27/11/2026 | | Exp. 4 barrido a 10 kHz, 5.66 V pp (montajes A y B) | Montaje A solo lado positivo: e_o de 50 mV pp (x = 0) a 348 mV pp (+12 mm); nulo en x ≈ −1.5 mm (50 mV pp, leído a 100 mV/div). Montaje B (+10 a −10 mm): A–C y B–C siempre en fase; A–C + B–C entre 752 y 848 mV pp. Pendiente ≈ 30–36 mV pp/mm | `datos_medidos/exp4_barrido.csv`, `datos_medidos/exp4_secundarios.csv` |
| | | Exp. 2 con núcleo y Exp. 3 | | |
| | | Barrido de posición (ver `data/sensor/`) | | |

## Datos reales del dispositivo fabricado
Actualizar `simulation/lvdt-model/parametros.py` con estos valores y volver a ejecutar los scripts.

| Magnitud | Diseño | Real |
|---|---|---|
| Alambre (AWG / diámetro desnudo / esmaltado) | AWG 27 / 0.361 mm / ≈ 0.39 mm | |
| Jeringa: diámetro exterior / interior [mm] | 15 / ≈ 13 | |
| Largo útil del tramo cilíndrico [mm] | ≥ 70 | |
| Vueltas por capa | 49 (35 vueltas en 14.5 mm) | |
| N_p / N_s | 147 (3 capas) / 196 (4 capas) | |
| Largo de cada bobina / separación [mm] | 20.5 / 2 | |
| Núcleo: nº de alambres, Ø del haz, ℓ [mm] | ≈ 60 a 70, 10, 35 | |
| Frecuencia de excitación | 5 kHz | |
| Shunt utilizado | 10 Ω (o 2 Ω) | |

## Verificación final del modelo circuital
| Parámetro | Predicho | Medido ± U | Error [%] |
|---|---|---|---|
| R_p [Ω] | 1.26 | 1.245 ± 0.004 | −1.2 |
| R_s1 / R_s2 [Ω] | 1.73 | 1.711 / 1.572 | −1.1 / −9.1 |
| L_p con núcleo [mH] (a 5 kHz) | 0.66 (sin núcleo: 0.19) | sin núcleo: 0.167 | sin núcleo: −12 |
| L_s1 / L_s2 con núcleo [mH] | 0.54 (sin núcleo: 0.35) | | |
| M_1 / M_2 (x = 0) [mH] | 0.162 (0.031 sin núcleo) | | |
| k | 0.270 | | |
| τ_p [ms] | 0.52 | | |
| Sensibilidad S [mV/(V·mm)], por voltio del generador | 6.07 | | |
| Rango lineal [mm] | ±8.5 | | |
| Salida a ±8.5 mm [mV rms] (generador de 2 V rms) | 102 | | |
