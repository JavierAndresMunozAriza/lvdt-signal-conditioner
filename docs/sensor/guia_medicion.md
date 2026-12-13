# Guía de medición del LVDT construido (Caso de estudio 3)

Procedimiento exacto para medir el sensor fabricado y compararlo con los valores predichos por la simulación (modelo en Python y circuito en LTspice, calculados con las vueltas y medidas reales del sensor).

## Datos del sensor construido
| Elemento | Valor |
|---|---|
| Alambre | Cobre esmaltado AWG 27 (Ø desnudo 0.361 mm; ≈ 0.39 mm esmaltado) |
| Primario P | 147 vueltas: 3 capas de 49 (≈ 7.5 m de alambre) |
| Secundarios S1 y S2 | 196 vueltas cada uno: 4 capas de 49 (≈ 10.3 m cada uno) |
| Largo de cada bobina / separación | 20.5 mm / 2 mm |
| Soporte | Jeringa de 10 mL: Ø exterior 15 mm, Ø interior ≈ 13 mm |
| Núcleo | Haz de alambre de hierro de Ø 10 mm × 35 mm |
| Excitación | 5 kHz, 2 V rms en circuito abierto, generador con salida de 50 Ω |
| Conexión de los secundarios | S1-ini unido con S2-ini (terminal común C); salida entre S1-fin (A) y S2-fin (B) |

Todos los valores «Predicho» de esta guía salen del modelo. El objetivo de la práctica es medir lo mismo en el sensor real y calcular el error entre ambos (sección 5).

---

## 0. Antes de empezar

### Equipos
| Equipo | Para qué |
|---|---|
| Generador de funciones (salida 50 Ω) | Excitar el sensor a 1, 2, 5 y 10 kHz |
| Osciloscopio de 2 canales, con función MATH (CH1 − CH2), medida de rms y de fase | Medir tensiones y fases |
| 2 puntas de osciloscopio, **en ×1** | Las señales del sensor son de decenas de mV |
| Fuente DC con límite de corriente, y 2 multímetros | Experimento 1 |
| Resistencia shunt (10 Ω, o 2 Ω) | Convertir corriente en tensión |
| Termómetro, regla milimetrada, cinta | Temperatura y posición del núcleo |

### Terminales del sensor
Con S1-ini y S2-ini ya unidos, el sensor tiene **cinco terminales libres**:

| Terminal | Qué es |
|---|---|
| P-ini y P-fin | Extremos del primario |
| A | Extremo libre de S1 (S1-fin) |
| B | Extremo libre de S2 (S2-fin) |
| C | Unión de S1-ini con S2-ini |

Por lo tanto **S1 es la bobina entre C y A**, **S2 es la bobina entre C y B**, y **las dos juntas en serie opuesta son A y B** (C sin conectar). Así se pueden medir las tres bobinas por separado sin desoldar nada.

![Terminales del sensor](figuras/esq_terminales.png)

### Ajustes y registro previo
1. **Generador:** con el osciloscopio en la salida y nada más conectado, ajusta **5 kHz y 2 V rms** (5.66 V pico a pico). Si el generador supone una carga de 50 Ω, pon el modo «High Z». **No lo reajustes durante el barrido.**
2. **Osciloscopio:** puntas en ×1, acoplamiento AC, promedio de 16 capturas, medidas automáticas de rms y de fase. Ambos canales comparten la misma tierra.
3. **Anota:** valor real del shunt (mídelo con el multímetro) R_sh = ____ Ω, temperatura T = ____ °C, vueltas reales de cada bobina, y el diámetro y largo reales del núcleo.
4. **Núcleo:** la posición x = 0 es cuando el **centro del núcleo** coincide con el **centro del primario**. Marca el centro del núcleo en su varilla, y marca una escala en milímetros a lo largo de la jeringa. x es positivo hacia S1.
5. **Orden de trabajo:** Experimento 1 → 2 → 3 → 4. Para el proyecto del acondicionador basta con el Experimento 4. En los experimentos 2 y 3 se mide primero **sin núcleo** y después **con el núcleo centrado**. En el experimento 4 el núcleo se mueve.

---

## 1. Experimento 1: resistencia DC de cada bobina
**Objetivo:** R_p, R_s1 y R_s2. **Equipo:** fuente DC, amperímetro, voltímetro.

![Montaje del Experimento 1](figuras/esq_exp1.png)

### Procedimiento
1. Ajusta la fuente DC con límite de corriente de 50 mA y tensión inferior a 1 V.
2. Conecta la bobina bajo prueba en serie con la fuente y el amperímetro (lazo negro de la figura).
3. Conecta el voltímetro con **puntas propias, directo en los bornes de la bobina**, no en los caimanes de corriente. Así se elimina la resistencia de los cables y de los contactos (medición a 4 hilos).
4. Para cada corriente de 10, 20, 30, 40 y 50 mA, anota el voltaje. Invierte la polaridad de la fuente y vuelve a medir.
5. Repite para las tres bobinas: **P** (P-ini y P-fin), **S1** (C y A) y **S2** (C y B).
6. Mide también **A–B** (S1 y S2 en serie). Debe dar R_s1 + R_s2.

### Datos a registrar
| Bobina | I [mA] | V (+) [mV] | V (−) [mV] | V medio [mV] |
|---|---|---|---|---|
| P | 10 / 20 / 30 / 40 / 50 | | | |
| S1 (C–A) | 10 / 20 / 30 / 40 / 50 | | | |
| S2 (C–B) | 10 / 20 / 30 / 40 / 50 | | | |

### Cálculo
- V medio = (|V(+)| + |V(−)|) / 2. Promediar las dos polaridades cancela la tensión termoeléctrica de los contactos.
- R = pendiente de la recta V medio contra I (regresión), o el promedio de V/I.
- Referir a 20 °C: R_20 = R_T / (1 + 0.00393 · (T − 20)).

### Valores predichos (20 °C)
| Magnitud | Predicho | Observación |
|---|---|---|
| R_p | **1.26 Ω** | 7.5 m de alambre |
| R_s1 = R_s2 | **1.73 Ω** | 10.3 m de alambre cada una |
| R_s1 + R_s2 (entre A y B) | **3.46 Ω** | |

| Corriente | V en P [mV] | V en S1 o S2 [mV] |
|---|---|---|
| 10 mA | 12.6 | 17.3 |
| 20 mA | 25.3 | 34.6 |
| 30 mA | 37.9 | 51.9 |
| 40 mA | 50.6 | 69.2 |
| 50 mA | 63.2 | 86.4 |

**Criterio:** cada R dentro de ±10 % del predicho, y R_s1 con R_s2 con diferencia menor a 3 %. Si R_s1 y R_s2 difieren más, revisa el número de vueltas: de eso depende que el nulo quede centrado.

---

## 2. Experimento 2: inductancia de cada bobina
**Objetivo:** L_p, L_s1, L_s2, el factor de calidad Q y la constante de tiempo del primario τ_p.

![Montaje del Experimento 2](figuras/esq_exp2.png)

### Procedimiento
1. Conecta: generador → bobina bajo prueba → shunt → tierra. Las bobinas que no se miden quedan **abiertas**.
2. **CH1** en la salida del generador; **CH2** sobre el shunt. Con MATH calcula V_L = CH1 − CH2.
3. Mide, para cada frecuencia de **1, 2, 5 y 10 kHz**: V_sh (rms de CH2), V_L (rms de MATH) y la fase de V_L respecto a V_sh.
4. Repite para: **P**, **S1** (generador en C y shunt en A, o al revés), **S2** (C y B) y la pareja **A–B** (S1 y S2 en serie opuesta, C sin conectar).
5. Haz toda la serie **sin núcleo** y después **con el núcleo centrado** (x = 0).

### Datos a registrar (una tabla por bobina y por condición del núcleo)
| f [Hz] | V_sh [V rms] | V_L [V rms] | Fase de V_L respecto a V_sh [°] |
|---|---|---|---|
| 1000 | | | |
| 2000 | | | |
| 5000 | | | |
| 10000 | | | |

### Cálculo
- I = V_sh / R_sh   y   |Z| = V_L / I
- L = |Z| · sen θ / (2π f), con θ la fase medida.
- Q = 2π f L / R, usando la R del Experimento 1.
- τ_p = L_p / R_p.
- **No calcules R con la fase de este experimento:** con Q alto un error de 0.5° en la fase cambia R en más de 8 %. Usa la R del Experimento 1.

### Valores predichos
Las columnas de tensión corresponden a un generador de 2 V rms en circuito abierto y al shunt indicado.

**Primario P, con núcleo centrado**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.718 | 4.68 | 74.3 | 3.6 | 0.152 | 0.326 | 0.175 | 0.075 |
| 2 | 0.702 | 8.91 | 81.8 | 7.0 | 0.288 | 0.323 | 0.330 | 0.074 |
| 5 | 0.659 | 20.75 | 86.5 | 16.4 | 0.642 | 0.309 | 0.726 | 0.070 |
| 10 | 0.622 | 39.09 | 88.1 | 30.9 | 1.076 | 0.275 | 1.184 | 0.061 |

**Primario P, sin núcleo**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.190 | 1.74 | 43.3 | 0.9 | 0.057 | 0.326 | 0.065 | 0.075 |
| 2 | 0.190 | 2.70 | 62.1 | 1.9 | 0.088 | 0.326 | 0.101 | 0.075 |
| 5 | 0.190 | 6.09 | 78.0 | 4.7 | 0.198 | 0.325 | 0.227 | 0.075 |
| 10 | 0.190 | 11.98 | 83.9 | 9.4 | 0.384 | 0.320 | 0.439 | 0.073 |

**Secundario S1 o S2, con núcleo centrado (las dos bobinas son iguales)**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.566 | 3.96 | 64.1 | 2.1 | 0.128 | 0.323 | 0.147 | 0.074 |
| 2 | 0.560 | 7.24 | 76.2 | 4.1 | 0.233 | 0.322 | 0.267 | 0.074 |
| 5 | 0.542 | 17.11 | 84.2 | 9.8 | 0.534 | 0.312 | 0.607 | 0.071 |
| 10 | 0.526 | 33.10 | 87.0 | 19.1 | 0.946 | 0.286 | 1.050 | 0.063 |

**Secundario S1 o S2, sin núcleo**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.345 | 2.77 | 51.4 | 1.3 | 0.090 | 0.324 | 0.103 | 0.074 |
| 2 | 0.345 | 4.67 | 68.3 | 2.5 | 0.151 | 0.323 | 0.173 | 0.074 |
| 5 | 0.345 | 10.98 | 80.9 | 6.3 | 0.350 | 0.319 | 0.401 | 0.073 |
| 10 | 0.345 | 21.75 | 85.4 | 12.5 | 0.665 | 0.306 | 0.751 | 0.069 |

**Pareja A–B (S1 y S2 en serie opuesta), con núcleo centrado**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 1.086 | 7.65 | 63.1 | 2.0 | 0.240 | 0.313 | 0.274 | 0.072 |
| 2 | 1.074 | 13.93 | 75.6 | 3.9 | 0.429 | 0.308 | 0.488 | 0.070 |
| 5 | 1.041 | 32.89 | 84.0 | 9.5 | 0.921 | 0.280 | 1.022 | 0.062 |
| 10 | 1.012 | 63.71 | 86.9 | 18.4 | 1.418 | 0.223 | 1.510 | 0.047 |

**Pareja A–B, sin núcleo**

| f [kHz] | L [mH] | Z [Ω] | θ [°] | Q | V_L, shunt 10 Ω [V] | V_sh, 10 Ω [V] | V_L, 2 Ω [V] | V_sh, 2 Ω [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.681 | 5.50 | 51.1 | 1.2 | 0.173 | 0.314 | 0.198 | 0.072 |
| 2 | 0.681 | 9.23 | 68.0 | 2.5 | 0.288 | 0.312 | 0.329 | 0.071 |
| 5 | 0.681 | 21.68 | 80.8 | 6.2 | 0.647 | 0.299 | 0.729 | 0.067 |
| 10 | 0.681 | 42.94 | 85.4 | 12.4 | 1.122 | 0.261 | 1.226 | 0.057 |

**Constante de tiempo del primario:** τ_p = L_p / R_p = 0.52 ms (frecuencia de corte ≈ 305 Hz).

**Qué esperar:**
- **Sin núcleo,** L es **constante** con la frecuencia. Con el núcleo es mayor, y **baja al subir la frecuencia** por las corrientes parásitas del hierro.
- Con el núcleo, la fase medida es algo **menor** que la predicha y la resistencia en AC sale **mayor** que la de DC: son las pérdidas del hierro, que el modelo no incluye. Anótalo, forma parte del análisis.
- El núcleo multiplica la inductancia del primario por ≈ 3.5 a 5 kHz (0.19 mH sin núcleo, 0.66 mH con él).
- Si usas el shunt de 2 Ω, la tensión V_sh es de ≈ 70 mV: usa promedio de 16 o 64 capturas en el osciloscopio.

**Criterio:** L dentro de ±15 % del predicho (±10 % si la medición es con medidor LCR).

---

## 3. Experimento 3: inductancia mutua
**Objetivo:** M_1 (P con S1), M_2 (P con S2), M_s12 (S1 con S2) y el coeficiente de acoplamiento k.

### 3.1 Método principal: tensión en circuito abierto

![Montaje del Experimento 3, método de tensión en vacío](figuras/esq_exp3b.png)

1. Excita el primario a **5 kHz**, con el shunt en serie hacia tierra (como en el Experimento 2).
2. **CH1** sobre el shunt: da la corriente del primario, I_p = V_sh / R_sh.
3. **CH2** con la punta en **A** y la pinza en **C**: es la tensión de S1 en circuito abierto (S2 queda libre). Anota V_s1 (rms).
4. Repite con la punta en **B** y la pinza en **C**: es V_s2 (con S1 libre).
5. Cálculo: **M = V_s / (2π f I_p)**.   k = M / √(L_p · L_s1).
6. Haz la medición **sin núcleo** y **con el núcleo centrado**.

| Condición | I_p [mA rms] | V_s1 [mV rms] | V_s2 [mV rms] | M_1 [mH] | M_2 [mH] | k |
|---|---|---|---|---|---|---|
| Sin núcleo | | | | | | |
| Con núcleo centrado | | | | | | |

**Valores predichos a 5 kHz, generador de 2 V rms:**

| Magnitud | Sin núcleo | Con núcleo centrado |
|---|---|---|
| M_1 = M_2 | 0.031 mH | **0.162 mH** |
| k | 0.121 | **0.270** |
| I_p con shunt de 10 Ω | 32.5 mA | 30.9 mA |
| V_sh con shunt de 10 Ω | 0.325 V | 0.309 V |
| V_s con shunt de 10 Ω | 32 mV | **157 mV** |
| I_p con shunt de 2 Ω | 37.3 mA | 35.0 mA |
| V_sh con shunt de 2 Ω | 75 mV | 70 mV |
| V_s con shunt de 2 Ω | 36 mV | **178 mV** |

### 3.2 Tensión de nulo
Con el núcleo centrado, pon la **punta de CH2 en A y la pinza en B** (C sin conectar) y mide la tensión. En teoría es **0 V**, porque M_1 = M_2. Lo que midas es el **voltaje residual de nulo** (suele ser de pocos mV). Fotografía la forma de onda. Si es grande, S1 y S2 tienen vueltas o posiciones distintas.

### 3.3 Método de comprobación: serie aditiva y opuesta

![Montaje del Experimento 3, serie aditiva y opuesta](figuras/esq_exp3a.png)

1. Conecta P en serie con S1 como en la conexión 1 (P-fin a C) y mide L entre P-ini y A, con el procedimiento del Experimento 2 a 5 kHz.
2. Repite con la conexión 2 (P-fin a A) y mide L entre P-ini y C.
3. La conexión con **mayor L** es la serie aditiva (L_ad); la otra es la opuesta (L_op).
4. **M = (L_ad − L_op) / 4.**

| Magnitud | Predicho (con núcleo, 5 kHz) | Medido |
|---|---|---|
| L_ad | 1.524 mH | |
| L_op | 0.878 mH | |
| M = (L_ad − L_op) / 4 | 0.162 mH | |

### 3.4 Inductancia mutua entre secundarios
Con L_s1 y L_s2 del Experimento 2 y L_AB de la pareja A–B: **M_s12 = (L_s1 + L_s2 − L_AB) / 2**. Predicho: **0.0213 mH** con núcleo (0.0044 mH sin él). Es mucho menor que M_1: los secundarios casi no se acoplan entre sí.

**Criterio:** M dentro de ±20 % del predicho. Entre el método B y el de serie aditiva y opuesta, la diferencia debe ser menor a 10 %.

---

<!-- pagebreak -->
## 4. Experimento 4: barrido de posición (la variación del sensor)
**Objetivo:** curva de salida e_o(x), sensibilidad, rango lineal, punto nulo y salto de fase. Además, la tensión de **cada secundario por separado**.

**Para qué sirve en el proyecto.** El circuito acondicionador (detector de fase y convertidor RMS a DC, salida de −2.5 a +2.5 V) se diseña con estos datos:

| Dato del barrido | Uso en el circuito |
|---|---|
| Pendiente real de e_o (mV por mm) | Ganancia: 2.5 V dividido entre la salida a fondo de escala |
| Tensión y posición del nulo | Ajuste de cero |
| Rango lineal real | Hasta cuántos mm llega la escala de ±2.5 V |
| Tensión de A–C y de B–C | Referencia de fase del detector: Vs = V(A–C) + V(B–C) debe ser casi constante y no cambiar de fase |

Por eso el experimento tiene **dos montajes**: el A (salida A–B, con todos los puntos) y el B (cada secundario, con menos puntos).

### Preparación
1. **Núcleo:** anota el largo real ℓ = ____ mm, el diámetro del haz Ø = ____ mm y el número de alambres ____. **Tómale una foto con una regla al lado.**
2. **Marcas:** marca el centro del núcleo en su varilla y una escala en milímetros sobre la jeringa. x = 0 es cuando el centro del núcleo coincide con el centro del primario. **x es positivo hacia S1** (figura siguiente).
3. **Sin shunt:** en este experimento no se mide la corriente. El shunt se retira y **P-fin va directo a tierra**. Con el shunt en serie la salida baja: ≈ −15 % con 10 Ω, ≈ −3 % con 2 Ω.
4. **Generador:** 5 kHz y 2 V rms (5.66 V pico a pico), ajustado en circuito abierto. **No lo reajustes durante el barrido.**
5. **Osciloscopio:** puntas en ×1, acoplamiento AC y promedio de 16 capturas. **Mide con cursores, no con las medidas automáticas.** En el Exp. 2 las medidas automáticas dieron valores falsos con señales de pocos mV. Usa la escala vertical más sensible en la que la onda ocupe al menos 4 divisiones.

![Posición del núcleo y convención de signo](figuras/esq_exp4_posicion.png)

**Tierras.** Las pinzas de tierra de los dos canales están unidas dentro del osciloscopio y conectadas a la tierra del generador. Por eso el terminal donde va una pinza queda a tierra. Esto no afecta a los secundarios, porque no están conectados eléctricamente al primario. **Nunca pongas una pinza en P-ini**: pondrías el generador en cortocircuito.

<!-- pagebreak -->
### 4.1 Montaje A: salida del sensor (A–B)
Secundarios en **serie opuesta**: la salida se toma entre **A y B**, y **C queda sin conectar**.

![Montaje A: salida entre A y B](figuras/esq_exp4a.png)

| Canal | Punta | Pinza de tierra |
|---|---|---|
| CH1 (referencia) | P-ini | P-fin (tierra) |
| CH2 (salida e_o) | A | B |

**Procedimiento**
1. Arma el montaje y dispara (trigger) con **CH1**.
2. Coloca el núcleo en **x = −12 mm** y avanza hasta **+12 mm**: de 1 en 1 mm, y de 0.5 en 0.5 mm entre −2 y +2 mm. Avanza **siempre en el mismo sentido**, para que el juego mecánico no afecte la posición.
3. En cada posición anota:
   - CH1 pico a pico.
   - CH2 pico a pico.
   - Si CH2 está **en fase** o **invertida** respecto a CH1. Si puedes, anota también el desfase con cursores de tiempo: Δt → fase = 360 · f · Δt.
4. **Nulo:** busca con movimientos finos la posición de **mínima salida**. Anota esa posición (x_nulo), la tensión mínima pico a pico y la escala usada (por ejemplo 5 mV/div), y **fotografía la pantalla**. Por la asimetría de S2 se espera un nulo de pocos mV, posiblemente corrido ≈ 1 mm hacia −x.
5. Cruza el centro y verifica que **CH2 se invierte (≈ 180°)**. Justo en el nulo la fase es indefinida: lo que queda es un residuo desfasado ≈ 90° y es normal.

**Datos a registrar y valores predichos (montaje A)**

La fase predicha es respecto a CH1. Según cómo conectes las puntas puede salir con 180° de diferencia: lo que debe cumplirse es que **se invierta al cruzar el centro**. rms = pico a pico / 2.83.

| x [mm] | e_o predicha [mV rms] | e_o predicha [mV pp] | Fase predicha | CH1 medido [V pp] | e_o medida [mV pp] | ¿En fase o invertida? |
|---|---|---|---|---|---|---|
| −12 | 133.6 | 378 | invertida (−176°) | | | |
| −11 | 126.1 | 357 | invertida | | | |
| −10 | 117.4 | 332 | invertida | | | |
| −9 | 107.7 | 304 | invertida | | | |
| −8 | 96.9 | 274 | invertida | | | |
| −7 | 85.4 | 241 | invertida | | | |
| −6 | 73.3 | 207 | invertida | | | |
| −5 | 61.0 | 172 | invertida | | | |
| −4 | 48.5 | 137 | invertida | | | |
| −3 | 36.2 | 102 | invertida | | | |
| −2 | 24.0 | 68 | invertida | | | |
| −1.5 | 18.0 | 51 | invertida | | | |
| −1 | 11.9 | 34 | invertida | | | |
| −0.5 | 6.0 | 17 | invertida | | | |
| 0 | 0.0 | 0 | indefinida | | | |
| +0.5 | 6.0 | 17 | en fase (+4°) | | | |
| +1 | 11.9 | 34 | en fase | | | |
| +1.5 | 18.0 | 51 | en fase | | | |
| +2 | 24.0 | 68 | en fase | | | |
| +3 | 36.2 | 102 | en fase | | | |
| +4 | 48.5 | 137 | en fase | | | |
| +5 | 61.0 | 172 | en fase | | | |
| +6 | 73.3 | 207 | en fase | | | |
| +7 | 85.4 | 241 | en fase | | | |
| +8 | 96.9 | 274 | en fase | | | |
| +9 | 107.7 | 304 | en fase | | | |
| +10 | 117.4 | 332 | en fase | | | |
| +11 | 126.1 | 357 | en fase | | | |
| +12 | 133.6 | 378 | en fase | | | |

CH1 (bornes del primario) predicho: ≈ 2.1 V pp en el centro, bajando a ≈ 1.85 V pp en ±12 mm.

**Nulo:** x_nulo = ____ mm · e_o mínima = ____ mV pp · escala ____ mV/div · foto: ____

<!-- pagebreak -->
### 4.2 Montaje B: cada secundario por separado (A–C y B–C)
Las **dos pinzas van en C**; CH1 mide S1 (A–C) y CH2 mide S2 (B–C). El primario queda igual que en el montaje A, pero sin CH1.

![Montaje B: cada secundario respecto a C](figuras/esq_exp4b.png)

| Canal | Punta | Pinza de tierra |
|---|---|---|
| CH1 (S1) | A | C |
| CH2 (S2) | B | C |

**Procedimiento**
1. Dispara con **CH1**. Basta con los puntos pares: **x = −10, −8, …, +10 mm** (11 posiciones), en el mismo sentido que antes.
2. En cada posición anota CH1 pico a pico, CH2 pico a pico y si están **en fase entre sí** (deben estarlo en todo el recorrido).
3. **Comprobación:** con la función MATH, CH1 − CH2 debe dar lo mismo que e_o en el montaje A, y CH1 + CH2 debe cambiar poco con x. MATH es solo una comprobación: el valor de e_o que vale es el del montaje A.

**Datos a registrar y valores predichos (montaje B)**

Predichos con S1 y S2 iguales. El S2 real tiene ≈ 8 % menos alambre, así que su tensión puede salir ≈ 8 % más baja.

| x [mm] | A–C predicha [mV pp] | B–C predicha [mV pp] | Suma predicha [mV pp] | A–C medida [mV pp] | B–C medida [mV pp] | ¿En fase entre sí? |
|---|---|---|---|---|---|---|
| −10 | 278 | 610 | 887 | | | |
| −8 | 327 | 601 | 928 | | | |
| −6 | 381 | 589 | 970 | | | |
| −4 | 434 | 572 | 1006 | | | |
| −2 | 481 | 549 | 1030 | | | |
| 0 | 519 | 519 | 1039 | | | |
| +2 | 549 | 481 | 1030 | | | |
| +4 | 572 | 434 | 1006 | | | |
| +6 | 589 | 381 | 970 | | | |
| +8 | 601 | 327 | 928 | | | |
| +10 | 610 | 278 | 887 | | | |

<!-- pagebreak -->
### Parámetros que se calculan de la curva
| Magnitud | Predicho | Medido |
|---|---|---|
| Salida a ±8.5 mm | **102 mV rms** (≈ 290 mV pico a pico) | |
| Pendiente del tramo recto | ≈ 12.1 mV rms por mm (≈ 34 mV pp por mm) | |
| Sensibilidad por voltio del generador | 6.07 mV/(V·mm) | |
| Sensibilidad por voltio en el primario | ≈ 16.2 mV/(V·mm) | |
| Rango lineal (error menor a 1 % de la escala) | **±8.5 mm** | |
| No linealidad en ese rango | 0.84 % | |
| Tensión y posición del nulo | ≈ 0 V en x = 0 (real: pocos mV, corrido ≈ 1 mm) | |
| Salto de fase al cruzar el centro | 180° | |
| Variación de A–C + B–C en ±10 mm | ≈ 15 % | |

**Cómo se calculan:**
- **Pendiente:** ajuste lineal de e_o **con signo** contra x en el tramo recto: positivo donde CH2 está en fase y negativo donde está invertida.
- **Sensibilidad:** pendiente dividida entre la amplitud de la excitación. Define si es la del generador (2 V) o la del primario (≈ 0.75 V) y usa la misma en todo el informe.
- **Rango lineal:** el mayor ±x en el que la desviación respecto al ajuste es menor que el 1 % de la salida a escala completa.

**Criterio:** pendiente y sensibilidad dentro de ±20 % del predicho. El rango lineal puede variar ±2 mm.

**Qué entregar:** las dos tablas llenas (vale una foto legible de la hoja), la foto del nulo, la foto del núcleo con regla y una captura del cruce por el centro (una a cada lado). Con eso se fija la ganancia y el ajuste de cero del circuito acondicionador.

---

## 5. Verificación final: predicho contra medido
Error [%] = (medido − predicho) / predicho × 100.

| Parámetro | Predicho | Medido | Error [%] |
|---|---|---|---|
| R_p [Ω] | 1.26 | | |
| R_s1 [Ω] | 1.73 | | |
| R_s2 [Ω] | 1.73 | | |
| L_p sin núcleo, 5 kHz [mH] | 0.190 | | |
| L_p con núcleo, 5 kHz [mH] | 0.659 | | |
| L_s1 con núcleo, 5 kHz [mH] | 0.542 | | |
| M_1 con núcleo [mH] | 0.162 | | |
| k con núcleo | 0.270 | | |
| τ_p [ms] | 0.52 | | |
| Salida a ±8.5 mm [mV rms] | 102 | | |
| Rango lineal [mm] | ±8.5 | | |
| Sensibilidad [mV/(V·mm)] | 6.07 | | |

## 6. Si algo no coincide
| Síntoma | Causa probable | Qué revisar |
|---|---|---|
| R mayor que la predicha | Más alambre del previsto, o contactos | Cuenta de vueltas reales; soldaduras; mide a 4 hilos |
| L menor que la predicha | Menos vueltas, o bobinado flojo | Vueltas por capa; compara L sin núcleo |
| L con núcleo mucho menor | Hierro de mala calidad o núcleo más corto o delgado | Largo y diámetro reales del haz |
| Salida grande en el centro | S1 y S2 distintos, o conexión aditiva | Mide R_s1 y R_s2; comprueba que la unión sea ini con ini |
| Salida más pequeña que la predicha | Generador no está en 2 V en vacío, o el shunt sigue en serie | Reajusta el generador (High Z); quita el shunt |
| Rango lineal corto | Núcleo demasiado largo | Núcleo de 35 mm; con 37 mm o más baja a ≈ ±4 mm |

Para todos los casos, una diferencia de 10 a 20 % entre medido y predicho es normal en un bobinado hecho a mano. Lo importante en el informe es **explicar** cada diferencia con una causa concreta.

## Evidencia que se entrega
- Foto del montaje de cada experimento y de cada pantalla del osciloscopio.
- Video corto de la medición del barrido de posición.
- Las tablas de datos de este documento, completas.
- La tabla de verificación final (sección 5), con el error de cada parámetro.
