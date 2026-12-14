# Diseño y explicación del circuito acondicionador del LVDT

**Para qué es este documento:** explica cómo funciona el circuito, por qué cada valor, la simulación y las limitaciones. Sirve para estudiar, sustentar y escribir el informe. Para construirlo se usa `1_armar_el_circuito`.

Circuito que convierte la salida alterna del LVDT en una tensión continua con signo: **−2.5 V a +2.5 V para −10 a +10 mm**, con 0 V en el nulo. Sigue la topología de Rerkratn et al., «Position signal detector for linear variable differential transformer», *Energy Reports* 6 (2020) 603–607: amplificador diferencial, detector de fase con comparadores y XOR, convertidor de amplitud a DC y amplificador de ganancia ±1 conmutado. Se adaptó a los valores medidos del sensor y se le hicieron tres mejoras verificadas por simulación (sección 6).

**Nota sobre la fuente:** el PDF del artículo disponible no incluye las figuras (el esquema de la Fig. 3 no está en el archivo). El diseño parte de la descripción del texto: lista de bloques, componentes (LF353, CD4070, 1N4148, C9013) y valores (R = 10 kΩ, R5 = 100 kΩ, C1 = 0.1 µF, VR1 = 100 kΩ, ±6 V).

## 1. Datos de partida (medidos)
| Magnitud | Valor | Origen |
|---|---|---|
| Excitación del primario | 10 kHz, 2 V rms (5.66 V pp) sin carga, generador de 50 Ω | Elegida en el laboratorio (27/11/2026) |
| A–C y B–C | Siempre en fase; entre 230 y 536 mV pp cada uno | Exp. 4, montaje B |
| Referencia de fase A–C + B–C | 752 a 848 mV pp (±6 %) | Exp. 4, montaje B |
| Salida diferencial A–B en +10 / −10 mm | 316 / 292 mV pp | Exp. 4, montaje B |
| Pendiente | ≈ 30 a 36 mV pp/mm | Exp. 4 |
| Nulo | ≈ −1.5 mm de la marca, ≈ 50 mV pp (leído a 100 mV/div) | Exp. 4, montaje A |

## 2. Cómo funciona (cadena de señal)
1. **U1A, amplificador diferencial:** vd = 3.9 · (A − B). Es la salida del LVDT amplificada: su amplitud crece con |x| y su fase cambia 180° al cruzar el nulo.
2. **U1B, sumador inversor:** vs = −(A + B). Su amplitud casi no cambia con x y su fase es fija: es la **referencia de fase**. Corresponde a V_s = 2V_sec2 − V_dif del artículo.
3. **U1C y U1D, comparadores:** convierten vd y vs en ondas cuadradas (c1 y c2), con una histéresis pequeña (≈ ±5 mV) para que el ruido no las haga rebotar.
4. **U3A, XOR (CD4070):** compara c1 y c2. Cuando vd está en fase con A+B, es decir, en contrafase con vs = −(A+B) (x > 0), la salida queda en −6 V; cuando está invertida (x < 0), queda en +6 V.
5. **RX1–CX1 y U3B:** el filtro RC quita los pulsos cortos que aparecen en los cruces por cero. U3B (otra compuerta del 4070 usada como buffer) decide con un umbral de 0 V y entrega +6 V o −6 V limpios a la compuerta de M1.
6. **U2A y U2B, rectificador de precisión de onda completa con filtro promediador:** vr = (R_F / 20 kΩ) · |vd| promediado. Es el «convertidor RMS a DC» del artículo: para una senoide, el promedio es proporcional al valor rms (promedio = 0.9 × rms). La ganancia se ajusta con el trimmer RV1.
7. **U2C con M1 (2N7000), amplificador de ganancia ±1:** con M1 apagado, Vo = +vr; con M1 encendido, Vo = −vr. El resultado es **Vo con signo**: positivo hacia S1 y negativo hacia S2.

<!-- pagebreak -->
## 3. Esquemas

![Etapa de entrada: amplificador diferencial y sumador de referencia {w=11}](figuras/armado_1_entrada.png)

![Detector de fase: comparadores, XOR, filtro y buffer {w=16}](figuras/armado_2_fase.png)

![Rectificador de precisión, ganancia y filtro {w=15.5}](figuras/armado_3_rectificador.png)

![Salida con ganancia ±1 {w=11}](figuras/armado_4_salida.png)

**Alimentación:** fuente doble del laboratorio en **+6 V / −6 V**, la misma del artículo. Tierra común = terminal **C** del sensor. Consumo ≈ 15 mA por rama. En cada integrado, condensador cerámico de 100 nF de cada pin de alimentación a tierra, y un electrolítico de 10 µF por rama a la entrada de la protoboard.

<!-- pagebreak -->
## 4. Ecuaciones de diseño y valores

| Parámetro | Ecuación | Valor |
|---|---|---|
| Ganancia de entrada | G1 = R2/R1 = R4/R3 | 39k/10k = 3.9 |
| Ganancia del rectificador | G_R = (R_F + RV1)/R17 | (47k + 0…200k)/20k = 2.35 a 12.35 |
| Salida | Vo = ± G1 · G_R · (2/π) · V_dif,pico | — |
| Ajuste para el núcleo actual | V_dif,pico (10 mm) = 158 mV → G_R = 6.37 | R_F + RV1 = 127 kΩ (RV1 ≈ 80 kΩ) |
| Rango de calibración | Sensor de 0.52× a 2.7× el actual | Cubre núcleo peor o mejor sin cambiar piezas |
| Filtro de amplitud | τ = (R_F + RV1) · CF | ≈ 13 ms (tiempo de respuesta al 90 % ≈ 28 ms) |
| Filtro del signo | τ = RX1 · CX1 | 1 ms |
| Histéresis de comparadores | ±V_sat · R10/R11 | ≈ ±5 mV |
| Señal máxima en U1A (núcleo 2.7× mejor) | 3.9 × 2.7 × 330 mV pp | 3.5 V pp, sin saturar con ±6 V |

**Por qué estos valores:**
- G1 = 3.9 deja vd en ~1.3 V pp con el núcleo actual: suficiente para los comparadores, con margen para un núcleo hasta 2.7 veces mejor.
- El trimmer en el rectificador permite calibrar sin tocar la etapa ±1. Esa etapa debe quedar en ganancia exacta 1 para que ambos lados sean simétricos.
- 10 kΩ en las entradas carga al sensor menos del 0.3 % (impedancia de cada secundario ≈ 30 Ω a 10 kHz).

## 5. Distribución en los integrados (pines)
| Integrado | Sección | Función | Pines |
|---|---|---|---|
| U1 TL084 | A | Amplificador diferencial | 1 salida (vd), 2 (−), 3 (+) |
| | B | Sumador inversor | 5 (+) a tierra, 6 (−), 7 salida (vs) |
| | C | Comparador de vd | 8 salida (c1), 9 (−) a tierra, 10 (+) |
| | D | Comparador de vs | 12 (+), 13 (−) ← vs, 14 salida (c2) |
| | Alimentación | | 4 a +6 V, 11 a −6 V |
| U2 TL084 | A | Rectificador de media onda | 1 salida (o5), 2 (−), 3 (+) a tierra |
| | B | Sumador y filtro | 5 (+) a tierra, 6 (−), 7 salida (vr) |
| | C | Ganancia ±1 | 8 salida (Vo), 9 (−), 10 (+) ← drenador de M1 |
| | D | Sin usar | 12 (+) a tierra, 13 (−) unido a 14 |
| | Alimentación | | 4 a +6 V, 11 a −6 V |
| U3 CD4070 | A | XOR de fase | 1 ← c1, 2 ← c2, 3 salida → RX1 |
| | B | Buffer | 5 ← nodo RX1–CX1, 6 a −6 V, 4 salida → RG |
| | C y D | Sin usar | 8, 9, 12, 13 a −6 V; 10 y 11 libres |
| | Alimentación | | 14 a +6 V, 7 a −6 V |
| M1 2N7000 | TO-92 | Interruptor de la etapa ±1 | Fuente a tierra, compuerta ← RG, drenador al pin 10 de U2. Hoja de datos onsemi NDS7002A/D: 1 fuente, 2 compuerta, 3 drenador |

## 6. Simulación (LTspice) y mejoras respecto al artículo
Se simuló el circuito completo en LTspice con el modelo ADTL084 (equivalente del TL084), el modelo 1N4148, un 2N7000 y el CD4070 como compuerta ideal. Las señales del sensor son los valores medidos de A–C y B–C (montaje B) a 10 kHz, con la resistencia y la inductancia de cada secundario y un residuo en cuadratura de 5 mV. Se probaron tres casos, cada uno con su ajuste del trimmer: núcleo actual, núcleo 2 veces mejor y núcleo 0.6 veces.

![Salida simulada contra la ideal escalada de los datos medidos {w=14}](../simulation/conditioner/fig_salida_vs_x.png)

| x [mm] | +10 | +8 | +6 | +4 | +2 | 0 | −2 | −4 | −6 | −8 | −10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vo simulada [V] | 2.49 | 2.15 | 1.77 | 1.23 | 1.08 | 0.38 | −1.04 | −1.17 | −1.66 | −2.02 | −2.30 |
| Rizado [mV pp] | 2.2 | 1.9 | 1.6 | 1.1 | 1.0 | 0.4 | 0.9 | 1.0 | 1.5 | 1.8 | 2.0 |

- La salida sigue a la ideal con error menor que 0.5 % de la escala (2.5 V) en los tres casos, medido después de que la salida se estabiliza (190 a 200 ms). Las irregularidades de la curva vienen de los datos medidos, no del circuito.
- El valor en x = 0 (0.38 V) sale de los datos del montaje B, cuyo nulo interpolado está cerca de −0.5 mm de la marca (en el montaje A se midió en ≈ −1.5 mm).
- El lado negativo llega a −2.30 V porque el sensor da ≈ 8 % menos de ese lado, no por el circuito.

**Tres cambios respecto al artículo, todos justificados por la simulación:**
1. **2N7000 (MOSFET) en lugar del transistor bipolar C9013.** Con el bipolar, su tensión de saturación se sumaba a la salida negativa y daba un error de 4 a 7 %. Con el MOSFET, menos de 0.7 %.
2. **Filtro RC en la salida de la XOR y buffer con umbral en 0 V.** Con el filtro en la base del transistor, los pulsos de la XOR lo apagaban un instante y aparecía un rizado de 1.7 V del lado negativo. Con el filtro antes del buffer, el rizado baja a menos de 7 mV.
3. **Histéresis pequeña (10 MΩ) y decisión de signo en 0 V (U3B).** Se probaron por separado, con 20 mV de residuo. Con 2.2 MΩ y sin U3B el signo falla en −1 mm; con 2.2 MΩ y U3B acierta en −1 mm y falla en −0.5 mm; con 10 MΩ y sin U3B acierta en −1 mm pero con 27 % de error; solo con las dos mejoras acierta en −0.5 mm. En −0.25 mm falla en todos los casos.

**Comportamiento cerca del nulo.** Todo LVDT real tiene en el nulo un pequeño residuo desfasado 90°. Este tipo de detector mide la amplitud, así que no puede bajar de ese residuo: alrededor del nulo la salida tiene un «piso».

![Simulación cerca del nulo con residuos de 5 y 20 mV pico {w=11}](../simulation/conditioner/fig_nulo.png)

| Residuo en cuadratura | Piso de salida en el nulo | Zona con signo dudoso |
|---|---|---|
| 5 mV pico | 0.07 V (≈ 0.3 mm) | Falla en −0.25 mm, acierta en −0.5 mm |
| 20 mV pico | 0.31 V (≈ 1.2 mm) | Falla en −0.25 mm, acierta en −0.5 mm |

El residuo real del sensor no se ha medido con precisión: el nulo se leyó a 100 mV/div. Es lo primero que hay que medir al montar el circuito (etapa 2 de `1_armar_el_circuito`).

## 7. Calibración (parámetros abiertos)
El circuito no se recalcula si cambian el núcleo o el sensor: solo se recalibra.
1. Excitación de 10 kHz y 5.66 V pp sin carga.
2. Busca el nulo moviendo el núcleo hasta que vr (U2 pin 7) sea mínimo, y **define ahí x = 0** (cero mecánico). Así la escala queda centrada en el nulo real.
3. Lleva el núcleo a **+10 mm** desde ese cero y gira RV1 hasta leer **Vo = +2.50 V** en el multímetro.
4. Verifica en **−10 mm**: debe dar entre −2.3 y −2.5 V. La diferencia es la asimetría del sensor.
5. Mide Vo en 0, ±4, ±8 y ±10 mm y anótalo: es la curva de calibración.

**Con un núcleo mejor** (más grande o de ferrita), la salida pasa de 2.5 V con el trimmer anterior. Se repiten los pasos 2 a 5 y RV1 queda en un valor menor. La escala sigue siendo ±2.5 V para ±10 mm, pero la medición mejora: menos ruido y un piso del nulo menor en proporción.

## 8. Montaje y pruebas
Los dibujos de la protoboard, la lista de huecos, la prueba de cada etapa y la calibración están en `1_armar_el_circuito`.

<!-- pagebreak -->
## 9. Lista de materiales (Electrónicos Caldas)
Precios consultados el 27/11/2026 en electronicoscaldas.com; todos los artículos figuraban «en stock». Verifiquen precio y existencias al comprar.

| Componente | Referencia en la tienda | Cantidad | Precio unitario (COP) | Subtotal (COP) |
|---|---|---|---|---|
| Amplificador operacional cuádruple | [TL084](https://www.electronicoscaldas.com/es/amplificadores-operacionales/39-amplificador-operacional-tl084.html) | 2 | 2,650 | 5,300 |
| Compuerta XOR CMOS | [4070B](https://www.electronicoscaldas.com/es/circuitos-digitales-4000-series/1223-compuerta-xor-cmos-4070b.html) | 1 | 2,600 | 2,600 |
| MOSFET canal N | [2N7000](https://www.electronicoscaldas.com/es/transistores-mosfet/624-transistor-mosfet-2n7000.html) | 2 (1 de repuesto) | 650 | 1,300 |
| Diodo de señal | [1N4148](https://www.electronicoscaldas.com/es/diodos-y-puentes/208-diodo-1n4148.html) | 4 (2 de repuesto) | 81 | 324 |
| Trimmer multivuelta 200 kΩ | [Trimmer resistivo cuadrado multivuelta](https://www.electronicoscaldas.com/es/resistencias-fijas-variables/309-trimmer-trimpot-potenciometro-ajustable-cuadrado.html), valor 200k | 2 (1 de repuesto) | 700 | 1,400 |
| Resistencias de película metálica 1 % | [Resistencias MF 1 %](https://www.electronicoscaldas.com/es/resistencias-fijas-variables/295-resistencias-de-precision-mf-tolerancia-1.html): 10k ×16, 39k ×2, 20k ×1, 47k ×1, 1k ×1, 10M ×2 | 23 | 190 | 4,370 |
| Condensador de poliéster 100 nF | [Capacitores película de poliéster](https://www.electronicoscaldas.com/es/capacitores-condensadores/69-capacitor-pelicula-de-poliester.html), 100 nF (CF y CX1) | 2 | 450 | 900 |
| Condensador cerámico 100 nF | [Capacitores cerámicos](https://www.electronicoscaldas.com/es/capacitores-condensadores/137-capacitores-ceramicos.html), 100 nF (desacople) | 6 | 50 | 300 |
| Condensador electrolítico 10 µF, 25 V o más | [Capacitores electrolíticos](https://www.electronicoscaldas.com/es/capacitores-condensadores/77-capacitor-electrolitico.html), 10 µF | 2 | 86 | 172 |
| Alambre para puentes | [Alambre aislado AWG 23 por metro](https://www.electronicoscaldas.com/es/cables-alambres/444-alambre-telefonico-aislado-para-puentes-y-conexiones.html) | 3 m | 253 | 759 |
| **Total sin protoboard** | | | | **17,425** |
| Protoboard (si no tienen) | [WB-102](https://www.electronicoscaldas.com/es/otros-productos-electronicos/142-protoboard-wb-102.html) | 1 | 16,400 | 16,400 |

- **Alternativa al TL084:** 4 × [LF353](https://www.electronicoscaldas.com/es/amplificadores-operacionales/352-amplificador-operacional-lf353.html) (2,200 c/u), el operacional del artículo, que tiene 2 amplificadores por integrado. Hay que reasignar los pines.
- **Resistencias críticas:** R1 a R4 (ganancia y rechazo del modo común) y R20–R21 (simetría ±1). Al comprar las 16 de 10 kΩ, midan y emparejen las más parecidas para R20–R21.
- **No se necesita** ningún componente fuera de esta tienda.
- **Al pedir:** en las páginas de resistencias, trimmers y condensadores hay que elegir el **valor** en la lista desplegable de cada producto antes de añadirlo al carrito.

## 10. Archivos del diseño
- `simulation/conditioner/simular.py`: genera la netlist de LTspice desde los datos medidos, simula los tres casos y produce la gráfica y `resultados.csv`.
- `simulation/conditioner/nulo.py`: simulación cerca del nulo.
- `protoboard.py`: distribución hueco por hueco y su verificación. `esquemas_armado.py`: esquemas con pines. `armar_guia.py`: arma `1_armar_el_circuito.pdf`.
- Datos medidos: `data/sensor/exp4_barrido.csv` y `exp4_secundarios.csv`.
