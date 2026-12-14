# Guía de laboratorio: excitación, núcleo y barrido de posición

**Sesión corta.** Solo lo que falta medir; nada de lo que ya se midió en los Exp. 1 y 2 se repite. Duración: ≈ 25 min de preparación y comprobaciones (marcas y pasos 1 a 3) y ≈ 60 min de barrido (pasos 4 y 5).

**Qué se busca.** En la prueba anterior la salida fue de ≈ 95 mV pp a +8 mm, menos de la mitad de lo predicho. La causa más probable es que el generador estaba en 2 V pp: al primario le llegaba muy poca tensión (sección 1). Hoy se comprueba esa causa, se verifica que el núcleo sirve, se elige la frecuencia (5 o 10 kHz) y se hace el barrido. **La amplitud queda fija en 5.66 V pp todo el día.**

## 1. Por qué la señal salió baja (lectura de 2 minutos)

![El primario y la resistencia interna del generador forman un divisor de tensión {w=8}](figuras/esq_divisor_primario.png)

- El generador tiene **50 Ω internos** en serie con su salida, aunque el conector no lo indique. El menú «Load: 50 Ω / High Z» solo cambia el número que muestra la pantalla, no esa resistencia.
- El primario tiene una impedancia pequeña: ≈ 6 Ω sin núcleo y ≈ 12 a 18 Ω con núcleo, a 5 kHz. Con los 50 Ω forma un divisor: al primario le llega **≈ 1/3 de la tensión del generador** con núcleo y ≈ 1/10 sin él.
- Con el generador en 2 V pp, al primario le llegaban ≈ 0.4 a 0.65 V pp. Eso coincide con los 340 a 600 mV pp que midieron, y con la salida de 95 mV pp.
- Al subir la frecuencia, la reactancia del primario (ωL) **aumenta**, el primario toma más tensión y la salida crece. Por eso a mayor frecuencia se veía mejor.
- Las bobinas ya se verificaron en los Exp. 1 y 2 (resistencias e inductancia sin núcleo dentro de lo esperado), y el imán mostró que el núcleo es de hierro dulce. Lo único que queda por comprobar es **cuánto mejora el núcleo la inductancia** (paso 2).

## 2. Qué llevar
- Sensor, núcleo, varilla para moverlo con el centro del núcleo marcado, calibrador o regla, marcador fino y cinta.
- Esta guía impresa, esfero y celular (fotos).
- Del laboratorio: generador de funciones, osciloscopio de 2 canales, **dos puntas** y cables con caimanes.

## 3. Reglas fijas (toda la sesión)
1. **Puntas en ×1** y cada canal del osciloscopio configurado en ×1.
2. **V_0 = 5.66 V pp** (2 V rms), medido con el osciloscopio **con el generador sin nada conectado**. Después de ajustarlo **no se vuelve a tocar la amplitud**, aunque al conectar el sensor la tensión baje: esa bajada es el divisor de la sección 1 y es normal.
3. Medir **pico a pico con cursores**, con promedio de 16 capturas y acoplamiento AC. La onda debe ocupar al menos 4 divisiones verticales. No usar las medidas automáticas.
4. **Nunca poner una pinza de tierra en P-ini**: las tierras del osciloscopio y del generador están unidas y se haría un cortocircuito.
5. **x es positivo hacia S1.** El núcleo se mueve siempre en el mismo sentido durante un barrido.

![Posición del núcleo y convención de signo {w=13}](figuras/esq_exp4_posicion.png)

### Antes de empezar: núcleo y marcas (10 min)
1. **Mide el núcleo** con el calibrador: largo ℓ = ____ mm y diámetro Ø = ____ mm. Tómale una foto con la regla al lado. Si el largo no está entre 33 y 37 mm, anótalo y sigue igual: los valores esperados de esta guía suponen 35 mm, y con otro largo la salida y el rango lineal cambian.
2. **Marca el centro del núcleo** (ℓ/2) en el propio núcleo o en la varilla que lo empuja.
3. **Marca x = 0 en la jeringa:** es el centro del primario P (la mitad de su largo de 20.5 mm). El núcleo está en x = 0 cuando su centro coincide con esa marca.
4. **Marca la escala** sobre la jeringa o sobre una cinta pegada a ella: de −12 a +12 mm, cada 1 mm. El lado **+** es el de **S1**.
5. Si el núcleo queda flojo dentro de la jeringa, envuélvelo con cinta hasta que se deslice sin bailar ni trabarse (≈ 12 a 12.5 mm de diámetro).

## 4. Paso 1: ajustar el generador (2 min)
1. Generador: **senoidal, 5 kHz**.
2. Conecta **solo** la punta CH1 a la salida del generador (pinza a la tierra del generador).
3. Ajusta la amplitud hasta leer **5.66 V pp** en el osciloscopio. Anota el número que muestra la pantalla del generador; puede decir 5.66 V pp o 2.83 V pp según el modo «Load». No importa: manda lo que lee el osciloscopio.
4. **Comprobación de las puntas:** si el osciloscopio lee ≈ 0.57 V pp o ≈ 57 V pp, la punta y el canal no coinciden en ×1. Corrígelo antes de seguir.

| Pantalla del generador | V_0 medido en el osciloscopio [V pp] |
|---|---|
| | |

## 5. Paso 2: ¿cuánto mejora el núcleo? (5 min)
Montaje: P-ini al caimán de señal (rojo) del generador y P-fin al caimán de tierra (negro). **CH1 punta en P-ini, pinza en P-fin.** Los secundarios quedan sin conectar (figura de la sección 1). Frecuencia: **5 kHz**.

1. **Sin núcleo** (fuera de la jeringa): anota V_p.
2. **Núcleo centrado** (x = 0): anota V_p.
3. Calcula **K = V_p con núcleo / V_p sin núcleo**.

| | Predicho | Medido |
|---|---|---|
| V_p sin núcleo [V pp] | 0.59 a 0.67 | |
| V_p con núcleo centrado [V pp] | 1.27 (núcleo regular) a 1.87 (núcleo bueno) | |
| K | 1.9 a 3.2 | |

**Qué hacer según K**

| K | Significa | Acción |
|---|---|---|
| ≥ 2.5 | Núcleo bueno | Seguir al paso 3 |
| 1.7 a 2.5 | Núcleo regular (se comporta como una barra maciza) | Seguir al paso 3; el circuito necesitará más ganancia |
| < 1.7 | Núcleo malo | Hacer igual el paso 3: la salida a +8 mm decide (ver «Decisión final del núcleo») |
| V_p sin núcleo > 1.5 V pp | El primario no está conectado (circuito abierto) | Revisar caimanes y soldaduras de P |
| V_p ≈ 0 | Cortocircuito o pinza en P-ini | Revisar la regla 4 |

## 6. Paso 3: elegir la frecuencia (8 min)
Montaje A (sección 7): CH1 en el primario (punta P-ini, pinza P-fin) y CH2 en la salida (**punta en A, pinza en B**, C sin conectar).

1. Núcleo en **x = +8 mm**.
2. A **5 kHz**: anota V_p (CH1) y e_o (CH2).
3. Cambia **solo la frecuencia** a **10 kHz** (la amplitud no se toca) y anota V_p y e_o.

| f | V_p predicho [V pp] | e_o predicho [mV pp] | V_p medido [V pp] | e_o medido [mV pp] |
|---|---|---|---|---|
| 5 kHz | 1.23 a 1.80 | 116 a 234 | | |
| 10 kHz | 2.07 a 3.01 | 168 a 378 | | |

En cada rango, el número menor corresponde a un núcleo regular y el mayor a un núcleo bueno.

**Regla de decisión (sin excepciones):**
- Si **e_o(10 kHz) ≥ 1.2 × e_o(5 kHz)**, se trabaja a **10 kHz**.
- Si no, se trabaja a **5 kHz**.
- No se usan frecuencias mayores a 10 kHz: el detector del proyecto está pensado para 1 a 10 kHz.

**Frecuencia elegida: ______ kHz.** Desde aquí no se cambia.

**Decisión final del núcleo** (con e_o a +8 mm en la frecuencia elegida):

| e_o a +8 mm | Decisión |
|---|---|
| ≥ 100 mV pp | El núcleo sirve. Hacer el barrido |
| 40 a 100 mV pp | Sirve, con más ganancia en el circuito. Hacer el barrido igual |
| < 40 mV pp | Hacer el barrido igual (sirve como dato) y conseguir otro núcleo para la próxima sesión (sección 10) |

<!-- pagebreak -->
## 7. Paso 4: barrido, montaje A (salida A–B) (40 min)

![Montaje A: salida entre A y B {w=8.5}](figuras/esq_exp4a.png)

| Canal | Punta | Pinza de tierra |
|---|---|---|
| CH1 (primario) | P-ini | P-fin |
| CH2 (salida e_o) | A | B |

1. Frecuencia elegida y V_0 = 5.66 V pp (sin tocar). Dispara (trigger) con **CH1**.
2. Empieza en **x = +12 mm** y avanza hacia **−12 mm**: de 1 en 1 mm, y de 0.5 en 0.5 mm entre +2 y −2 mm.
3. En cada posición anota V_p (CH1), e_o (CH2) y si CH2 está **en fase (F)** o **invertida (I)** respecto a CH1.
4. **Nulo:** entre +3 y −3 mm busca con movimientos finos la posición de **mínima** e_o. Anota x_nulo, e_o mínima y la escala; toma foto.
5. **Fotos:** una pantalla en +5 mm y otra en −5 mm, que muestran la inversión de fase.

| x [mm] | V_p [V pp] | e_o [mV pp] | F / I | x [mm] | V_p [V pp] | e_o [mV pp] | F / I |
|---|---|---|---|---|---|---|---|
| +12 | | | | −0.5 | | | |
| +11 | | | | −1 | | | |
| +10 | | | | −1.5 | | | |
| +9 | | | | −2 | | | |
| +8 | | | | −3 | | | |
| +7 | | | | −4 | | | |
| +6 | | | | −5 | | | |
| +5 | | | | −6 | | | |
| +4 | | | | −7 | | | |
| +3 | | | | −8 | | | |
| +2 | | | | −9 | | | |
| +1.5 | | | | −10 | | | |
| +1 | | | | −11 | | | |
| +0.5 | | | | −12 | | | |
| 0 | | | | | | | |

**Nulo:** x_nulo = ____ mm · e_o mínima = ____ mV pp · escala ____ mV/div · foto: ____

**Valores esperados de e_o [mV pp]** (iguales a +x y a −x; el número menor es núcleo regular y el mayor núcleo bueno)

| ±x [mm] | 2 | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| 5 kHz | 29–58 | 58–118 | 88–178 | 116–234 | 140–284 | 158–322 |
| 10 kHz | 42–93 | 85–189 | 128–285 | 168–378 | 203–460 | 231–528 |

Qué es normal:
- Hasta ±8 mm, e_o crece casi en línea recta con |x|; después crece más despacio.
- V_p baja un poco hacia los extremos (≈ 10 % en ±12 mm).
- El nulo no es cero: se esperan unos 20 a 60 mV pp, corrido ≈ 1 a 2 mm hacia **−x** si a S2 le faltan vueltas (Exp. 1: S2 tiene ≈ 8 % menos alambre).
- A un lado del nulo CH2 está en fase y al otro invertida.

## 8. Paso 5: montaje B (A–C y B–C) (15 min)

![Montaje B: cada secundario respecto a C {w=10}](figuras/esq_exp4b.png)

| Canal | Punta | Pinza de tierra |
|---|---|---|
| CH1 (S1) | A | C |
| CH2 (S2) | B | C |

1. Misma frecuencia y amplitud. Dispara con **CH1**. CH1 ya no va al primario.
2. Posiciones pares de **+10 a −10 mm**, en el mismo sentido que antes.
3. Anota los dos pico a pico y si **CH1 y CH2 están en fase entre sí** (S = sí, N = no). Deben estarlo en todo el recorrido.

| x [mm] | A–C [mV pp] | B–C [mV pp] | En fase (S/N) | x [mm] | A–C [mV pp] | B–C [mV pp] | En fase (S/N) |
|---|---|---|---|---|---|---|---|
| +10 | | | | −2 | | | |
| +8 | | | | −4 | | | |
| +6 | | | | −6 | | | |
| +4 | | | | −8 | | | |
| +2 | | | | −10 | | | |
| 0 | | | | | | | |

**Valores esperados [mV pp]** (rango de núcleo regular a núcleo bueno; B–C puede salir ≈ 8 % más bajo por S2)

| | x = +10 | x = 0 | x = −10 |
|---|---|---|---|
| A–C a 5 kHz | 319–536 | 282–461 | 179–253 |
| B–C a 5 kHz | 179–253 | 282–461 | 319–536 |
| A–C a 10 kHz | 512–889 | 457–754 | 309–429 |
| B–C a 10 kHz | 309–429 | 457–754 | 512–889 |

Comprobación: A–C menos B–C debe dar aproximadamente el e_o del montaje A en la misma posición.

<!-- pagebreak -->
## 9. Si algo sale mal (sin detenerse)

| Lo que ves | Causa probable | Qué hacer |
|---|---|---|
| Todo sale 10 veces mayor o menor que lo esperado | Punta en ×10 y canal en ×1, o al revés | Igualar punta y canal en ×1 y repetir |
| Al conectar el sensor, la tensión del generador baja | Divisor con los 50 Ω internos (normal) | No reajustar. Anotar V_p |
| V_p ≈ V_0 (5.66 V pp) | Primario abierto o caimán suelto | Revisar conexiones de P |
| V_p ≈ 0, o el generador se apaga o protege | Pinza en P-ini o cortocircuito | Retirar la pinza de P-ini; revisar la regla 4 |
| e_o no cambia al mover el núcleo | El núcleo no entra en las bobinas, o la punta no está en A | Verificar posición, marcas y conexión de CH2 |
| e_o igual a ambos lados, pero CH2 no se invierte | Se está mirando el residuo del nulo, o el trigger no es CH1 | Trigger en CH1; comparar en ±5 mm, no cerca del centro |
| No hay mínimo entre +3 y −3 mm | El centro marcado del núcleo no es el real, o el nulo está corrido | Seguir hasta encontrar el mínimo (puede estar en −4 mm) y anotarlo |
| Un lado da más que el otro (hasta ≈ 15 %) | Asimetría de S2 (ya conocida) | Normal. Anotar y seguir |
| La onda se ve gruesa o ruidosa | Ruido de 60 Hz o señal muy pequeña | Promedio 16 o más, límite de ancho de banda 20 MHz, escala más sensible |
| La onda sale recortada (plana arriba) | Escala vertical demasiado sensible | Subir V/div hasta ver la onda completa |
| A 10 kHz sale menos que a 5 kHz | El núcleo pierde mucho por corrientes de Foucault | Trabajar a 5 kHz (regla del paso 3) |
| e_o a +8 mm < 40 mV pp | Núcleo malo o mal colocado | Revisar que el núcleo esté dentro; si sigue igual, hacer el barrido y cambiar núcleo después (sección 10) |
| A–C y B–C no están en fase entre sí | Un secundario conectado al revés en las puntas | Verificar puntas en A y B y pinzas en C |

## 10. Si el núcleo no sirve (para la próxima sesión)
1. **Varilla de ferrita** de antena de radio AM, de 8 a 10 mm (tiendas de electrónica). Cortarla a **35 mm** marcándola alrededor con una lima y partiéndola. Es la mejor opción a 5–10 kHz.
2. **Alambre negro recocido** (de amarrar varilla, en ferretería), calibre 18 (≈ 1.2 mm) o más delgado: trozos rectos de **35 mm**, haz de 8 a 10 mm sin apretar, envuelto en cinta.
3. **No usar** tornillos, puntillas, varilla corrugada, barras macizas ni acero inoxidable.

Con el núcleo nuevo se repiten solo los pasos 2 a 5.

## 11. Qué traer de vuelta
- V_0 y la pantalla del generador (paso 1).
- V_p sin y con núcleo, y K (paso 2).
- V_p y e_o a +8 mm a 5 y 10 kHz, y la frecuencia elegida (paso 3).
- Tablas de los montajes A y B, x_nulo con su foto, y fotos en ±5 mm.
- Largo, diámetro y material del núcleo, y foto con regla.

<!-- pagebreak -->
## Anexo: resumen técnico para quien continúe el análisis
Este resumen es para que otra persona (o un asistente de IA en otra máquina) entienda el estado sin suponer nada. **«Medido» son datos reales; «predicho» son resultados de un modelo con supuestos no verificados.**

**Proyecto.** Sensor LVDT construido a mano (Casos de estudio 2 y 3, Circuitos Electrónicos). El siguiente entregable es un **circuito acondicionador** basado en Rerkratn et al., «Position signal detector for linear variable differential transformer», *Energy Reports* 6 (2020) 603–607. Ese circuito tiene un amplificador diferencial, comparadores, un detector de fase con XOR (CD4070), un convertidor RMS a DC y un amplificador de ganancia ±1 conmutado. Usa operacionales LF353 a ±6 V. El artículo excita su LVDT con 2 V pp a 5 kHz. Decisión del grupo: **salida DC de −2.5 a +2.5 V con 0 V en el nulo**, leída con multímetro (curva) y osciloscopio (formas de onda). Extra opcional: Arduino con ADC y desplazamiento a 0–5 V. Pendiente: confirmar con el docente si la salida debe llegar a 2–2.5 V.

**Sensor (construido).**
- Jeringa de 10 mL (Ø ext. 15 mm, Ø int. ≈ 13 mm). Alambre AWG 27.
- Primario P: 147 vueltas (3 capas). S1 y S2: 196 vueltas cada uno (4 capas).
- Bobinas de 20.5 mm, separadas 2 mm, orden S2–P–S1. Largo total 65.5 mm.
- S1-ini unido a S2-ini (terminal C); A = S1-fin, B = S2-fin. Salida en serie opuesta: A–B.
- Núcleo de diseño: haz de alambre de hierro de 10 × 35 mm. **Núcleo real: ≈ 8 mm de diámetro**, de hierro de ferretería (se imanta y se suelta); 35 mm de largo según el diseño, sin confirmar.

**Medido hasta ahora.**
- Exp. 1 (resistencia DC a 4 hilos, referida a 20 °C): R_p = 1.245 Ω (−1.2 %), R_s1 = 1.711 Ω (−1.1 %), R_s2 = 1.572 Ω (−9.1 %), R_AB = 3.270 Ω. S2 tiene ≈ 8 % menos alambre.
- Exp. 2 (sin núcleo, 5.011 kHz, shunt): L_p = 0.167 mH (predicho 0.190, −12 %). Retardo en S1: 23.6 µs (predicho 23.7 µs).
- Barrido rápido previo (generador ajustado en ≈ 2 V pp sin carga, ≈ 5 kHz, núcleo de 8 mm): e_o ≈ 95 mV pp a +8 mm y 120 a 130 mV pp a +12 mm. V_p entre 340 y 600 mV pp, variando con la posición. Mejoraba al subir la frecuencia.

**Interpretación actual (hipótesis, pendiente de confirmar con esta guía).** La señal baja se explica por la excitación: con 2 V pp sin carga y 50 Ω internos, al primario le llegan ≈ 0.45 a 0.65 V pp. El modelo, con V_0 = 2 V pp, predice ≈ 83 mV pp a +8 mm con núcleo bueno, frente a los 95 medidos. No hay evidencia todavía de que el núcleo sea malo.

**Supuestos del modelo** (simulación en Python, carpeta `simulation/lvdt-model/`): hierro con μ_r = 200 y ρ = 1.4×10⁻⁷ Ω·m; «núcleo bueno» = haz de alambres de 1 mm con 60 % de hierro; «núcleo regular» = barra maciza de 8 mm. Las corrientes de Foucault se modelan con la permeabilidad compleja de un cilindro (solo la parte real); la resistencia del generador es 50 Ω y los secundarios están en circuito abierto. **La permeabilidad real del núcleo no se ha medido**: los rangos «regular–bueno» de esta guía son la incertidumbre del modelo, no tolerancias.

**Qué se calcula con los datos de esta sesión.**
- Sensibilidad real S = pendiente de e_o(x) con signo en el tramo recto [mV pp/mm], a la frecuencia elegida y V_0 = 5.66 V pp.
- Rango lineal real (desviación < 1 % del fondo de escala).
- Ganancia del acondicionador: G ≈ 2.5 V / (e_o rms en el extremo del rango), con e_o rms = e_o pp / 2.83. Ejemplo: 234 mV pp a 8 mm → 82.7 mV rms → G ≈ 30.
- Ajuste de cero, con x_nulo y e_o mínima.
- Referencia de fase del detector: V_s = V(A–C) + V(B–C) debe ser casi constante y sin cambio de fase en todo el recorrido (montaje B).

**Reglas para el análisis.** No inventar mediciones ni completar tablas vacías con valores predichos. Si un dato falta, decirlo. Las decisiones de esta guía (frecuencia y núcleo) se toman con las reglas numéricas de los pasos 2 y 3.
