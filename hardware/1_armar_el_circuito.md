# Armar el circuito acondicionador del LVDT en dos protoboards

Versión en texto de `1_armar_el_circuito.pdf`. Los dibujos están en `figuras/`.

Fila a abajo y columna 1 a la izquierda. Rieles: abajo +6 V (afuera) y TIERRA (adentro); arriba −6 V (afuera) y TIERRA (adentro). En los rieles la columna es aproximada: usa el hueco más cercano de esa misma línea. Los puentes B deben quedar uno a cada lado del corte del riel. La fuente va a los rieles de la protoboard 1 (columna 63 o la más cercana).

## Resultado

- Se auditó otra vez el circuito: pines, polaridades, realimentaciones, niveles lógicos y, hueco por hueco, el dibujo anterior contra el circuito simulado. **No se encontró ningún error en el esquemático ni en la lista de huecos.**
- Como no hay mediciones de ese día, no se puede decir cuál fue la falla. Esta guía está hecha para encontrarla.

## Lo que sí estaba mal en la guía anterior (ya corregido)

- **La fase de vd y vs estaba al revés en la prueba 2.** Lo correcto: en +10 mm vd y vs van en **contrafase**; en −10 mm, en **fase**. Un montaje bueno podía parecer malo en esa prueba.
- **La tierra dependía de un solo puente** en el lado contrario a la fuente. Si los rieles de su protoboard están partidos en la mitad, una parte del circuito quedaba sin tierra y ninguna prueba lo mostraba. Ahora hay puentes B en todos los rieles, dos uniones de tierra y una prueba de continuidad.
- R2, R7, RX1 y R21 quedaban paradas y muy juntas: podían tocarse. Ahora todas las resistencias van acostadas.

## Cómo se verificó esta versión

- Un programa comparó las dos protoboards hueco por hueco con el circuito simulado en LTspice: coinciden las 30 conexiones, ningún hueco se repite, ninguna pata descubierta se cruza y cada poste está en su señal. Los esquemas se compararon aparte: 26 de 26.
- Se simularon las pruebas de cada etapa y varias fallas de montaje; de ahí salen los valores de las tablas. **Son simulados o calculados:** los reales pueden variar, sobre todo por el offset de los TL084, que no está en la simulación.

## Revisar las piezas

| Pieza | Cómo se revisa | Debe dar |
|---|---|---|
| Resistencias | Óhmetro, sueltas. Una por una, sobre todo **R11 y R13**: de 10k a 10M solo cambia una banda | 10M ≈ 10 MΩ; 10k ≈ 10 kΩ. Si R11 es 10k, c1 se queda fija |
| R15 y R16; R20 y R21 | Busca parejas lo más parecidas posible | diferencia menor de 1 % |
| D4 y D5 (1N4148) | Modo diodo: rojo en el lado sin franja, negro en la franja; luego al revés | 0.5 a 0.8 V; al revés, abierto |
| M1 (2N7000) | Une las tres patas un momento. Modo diodo: rojo en S, negro en D; luego al revés. Después prueba G con S y G con D | 0.5 a 0.8 V; al revés, abierto. G siempre abierta. Si no, usa otro (compraron 4) |
| RV1 | Entre las patas 1 y 3; y entre 2 y 3 girando el tornillo | ≈ 200 kΩ fijo; de ≈ 0 a 200 kΩ sin saltos |
| Condensadores | Óhmetro, sueltos. Lee el código | ninguno en corto. 104 = 100 nF. El «223» no sirve |
| TL084 (U1 y U2) | Se prueban ya montados: etapas 2, 3, 6 y 7. Si uno falla con todo bien conectado, intercambia U1 y U2: si la falla se mueve con el chip, el chip está dañado | — |
| 4070B (U3) | Se prueba montado: etapa 4. Compraron 2: usa el que no se ha usado | — |
| Sensor | Óhmetro: P-ini con P-fin; A con C; B con C; y P con A | las tres bobinas con unos pocos ohmios; P con A abierto |

## Etapa 1. Alimentación (protoboard 1)

![](figuras/p2_1a.png)
![](figuras/p2_1b.png)
![](figuras/armado_5_alimentacion.png)

- U1 con la **muesca a la izquierda** y el pin 1 en **20e**. **No pongas U3 todavía**: va en la etapa 4.
- CE1 y CE2 tienen polaridad. Los puentes B (B1 a B5) se ponen siempre, estén o no partidos los rieles.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| U1 | TL084 | pin 1 en **20e** | pin 14 en **20f** | muesca a la izquierda |
| CE1 | 10 µF | riel +6 V (col. 59) | riel TIERRA de abajo (col. 59) | **pata larga (+)** → franja (−) |
| CE2 | 10 µF | riel TIERRA de arriba (col. 59) | riel −6 V (col. 59) | **pata larga (+)** → franja (−) |
| C1 | 100 nF | **23d** | **24d** |  |
| C2 | 100 nF | **23i** | **25i** |  |
| C5 | 100 nF | **41j** | riel TIERRA de arriba (col. 41) |  |
| C6 | 100 nF | **47a** | riel TIERRA de abajo (col. 47) |  |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W1 | riel TIERRA de abajo (col. 1) | riel TIERRA de arriba (col. 1) | une los dos rieles de tierra |
| W2 | **23a** | riel +6 V (col. 23) | U1 pin 4 a +6 V |
| W3 | **23j** | riel −6 V (col. 23) | U1 pin 11 a −6 V |
| W4 | **24a** | riel TIERRA de abajo (col. 24) | U1 pin 5 a tierra |
| W5 | **25j** | riel TIERRA de arriba (col. 25) | U1 pin 9 a tierra |
| W6 | **41h** | riel +6 V (col. 39) | U3 pin 14 a +6 V |
| W7 | **47d** | riel −6 V (col. 49) | U3 pin 7 a −6 V |
| W8 | **46b** | **47b** | U3 pin 6 a U3 pin 7 (−6 V) |
| W9 | **42j** | riel −6 V (col. 42) | U3 pin 13 a −6 V |
| W10 | **42h** | **43h** | U3 pin 12 a U3 pin 13 |
| W11 | **47j** | riel −6 V (col. 47) | U3 pin 8 a −6 V |
| W12 | **46h** | **47h** | U3 pin 9 a U3 pin 8 |
| B1 | riel +6 V (col. 28) | riel +6 V (col. 37) | une las dos mitades del riel |
| B2 | riel TIERRA de abajo (col. 28) | riel TIERRA de abajo (col. 37) | une las dos mitades del riel |
| B3 | riel TIERRA de arriba (col. 28) | riel TIERRA de arriba (col. 37) | une las dos mitades del riel |
| B4 | riel −6 V (col. 28) | riel −6 V (col. 37) | une las dos mitades del riel |
| B5 | riel TIERRA de abajo (col. 60) | riel TIERRA de arriba (col. 60) | segunda unión de los rieles de tierra |

| Qué medir | Debe dar | Medido |
|---|---|---|
| Fuente desconectada, multímetro en continuidad: riel TIERRA con **24b, 25g** y las cuatro puntas de los rieles TIERRA (izquierda y derecha, arriba y abajo) | pita en todas |  |
| Continuidad: +6 V con TIERRA, −6 V con TIERRA y +6 V con −6 V | NO pita (un pitido corto es normal) |  |
| Enciende con límite de 50 mA: corriente de cada rama | menos de 15 mA |  |
| **23b** y **41i**, y el riel +6 V en las dos puntas | +6 V |  |
| **23g**, **42i** y **47c**, y el riel −6 V en las dos puntas | −6 V |  |

**Si no sale**

- Corriente en 50 mA: apaga ya. U1 al revés, CE1 o CE2 al revés, o un alambre en el hueco equivocado.
- Una punta del riel sin tensión: falta un puente B.
- Si al conectar la pinza del osciloscopio se va al límite: la fuente tiene un «−» unido a tierra física (lámina del borne verde).

## Etapa 2. Diferencia y suma (protoboard 1)

![](figuras/p2_2.png)
![](figuras/armado_1_entrada.png)

- Prueba **sin sensor**: generador rojo en el poste A (o B), negro en el poste TIERRA, y la otra entrada a tierra con un puente provisional: 6d–9d (B a tierra) o 3d–9b (A a tierra).
- Generador: 10 kHz, **0.32 V pp medidos con el osciloscopio en el poste**, offset 0. CH1 en vd (13e), CH2 en vs (33e).

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| R1 | 10k | **15c** | **21c** |  |
| R2 | 39k | **13d** | **21d** |  |
| R3 | 10k | **17b** | **22b** |  |
| R4 | 39k | **22a** | riel TIERRA de abajo (col. 19) |  |
| R5 | 10k | **25c** | **29c** |  |
| R6 | 10k | **25b** | **31b** |  |
| R7 | 10k | **25d** | **33d** |  |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W13 | **9a** | riel TIERRA de abajo (col. 9) | C del sensor a tierra |
| W14 | **3a** | **17a** | A hacia R3 |
| W15 | **6a** | **15a** | B hacia R1 |
| W16 | **3b** | **29a** | A hacia R5 |
| W17 | **6b** | **31a** | B hacia R6 |
| W18 | **20a** | **13a** | vd: U1 pin 1 a la columna 13 |
| W19 | **26a** | **33a** | vs: U1 pin 7 a la columna 33 |
| W20 | **13b** | **37a** | vd a la columna 37 (salida a la proto 2) |

| Poste o cable | Hueco |
|---|---|
| poste A | **3e** |
| poste B | **6e** |
| poste TIERRA | **9e** |
| poste vd | **13e** |
| poste vs | **33e** |
| poste vd | **37e** |
| cable del sensor A | **3c** |
| cable del sensor B | **6c** |
| cable del sensor C | **9c** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| Generador en A, B a tierra: vd (13e) | ≈ 1.24 V pp |  |
| vs (33e) | ≈ 0.32 V pp |  |
| vd respecto a vs | **contrafase** |  |
| Generador en B, A a tierra: vd y vs | ≈ 1.24 y 0.32 V pp, **en fase** |  |
| Sin generador, A y B a tierra: DC en vd | menos de ±80 mV (los dos puentes puestos) |  |
| DC en vs | menos de ±50 mV |  |

**Si no sale**

- vd ≈ 1.6 V pp con el generador en A: R4 suelta.
- vd enorme o pegada a un riel: R2 suelta.
- vd ≈ 0 o de otro valor: R1, R3, W14, W15, W18 y W20.
- vs mal: R5, R6, R7, W16, W17 y W19.
- vd y vs pegadas a +5 o −5 V: falta +6 V, −6 V o TIERRA en U1; o U1 dañado.

## Etapa 3. Comparadores (protoboard 1)

![](figuras/p2_3.png)
![](figuras/armado_2_fase.png)

- **R11 y R13 son de 10 MΩ.** Mídelas antes. W22 rodea U1 por la derecha.
- Mismo generador de la etapa 2. CH1 en c1 (32f), CH2 en c2 (14f), 2 V/div, acople DC.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| R10 | 10k | **24h** | **30h** |  |
| R11 | 10M | **24g** | **32g** |  |
| R12 | 10k | **16h** | **22h** |  |
| R13 | 10M | **14g** | **22g** |  |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W21 | **37d** | **30f** | vd hacia R10 |
| W22 | **33c** | **21j** | vs a U1 pin 13 |
| W23 | **16j** | riel TIERRA de arriba (col. 16) | R12 a tierra |
| W24 | **26j** | **32j** | c1: U1 pin 8 a la columna 32 |
| W25 | **20j** | **14j** | c2: U1 pin 14 a la columna 14 |

| Poste o cable | Hueco |
|---|---|
| poste c1 | **32f** |
| poste c2 | **14f** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| c1 (32f) y c2 (14f) | cuadradas, ≈ −5 a +5 V, 10 kHz |  |
| Generador en A, B a tierra: c1 y c2 | **en fase** |  |
| Generador en B, A a tierra: c1 y c2 | **contrafase** |  |

**Si no sale**

- c1 fija: R11 no es de 10M, o falta W21, W24, R10 o W5.
- c2 fija: R13 no es de 10M, o falta W22, W23, W25 o R12.
- Cuadrada muy chica o torcida: punta en ×10 con canal en ×1, o alimentación.

## Etapa 4. XOR, filtro y SIGNO (protoboard 1)

![](figuras/p2_4a.png)
![](figuras/p2_4b.png)
![](figuras/armado_2_fase.png)

- **Con la fuente apagada** pon U3: pin 1 en **41e**, muesca a la izquierda. Toca antes un metal con tierra (estática).
- RG no va aquí: va en la protoboard 2.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| U3 | 4070B | pin 1 en **41e** | pin 14 en **41f** | muesca a la izquierda |
| RX1 | 10k | **50d** | **55d** |  |
| CX1 | 100 nF | **55b** | **58b** |  |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W26 | **32i** | **41a** | c1 a U3 pin 1 |
| W27 | **20i** | **42a** | c2 a U3 pin 2 |
| W28 | **43a** | **50a** | XO: U3 pin 3 a la columna 50 |
| W29 | **45a** | **55a** | XF: U3 pin 5 a la columna 55 |
| W30 | **58a** | riel TIERRA de abajo (col. 58) | CX1 a tierra |
| W31 | **44a** | **61a** | SIGNO: U3 pin 4 a la columna 61 |

| Poste o cable | Hueco |
|---|---|
| poste XO | **50e** |
| poste XF | **55e** |
| poste TIERRA | **58e** |
| poste SIGNO | **61e** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| U3 pin 14 (41g) / pin 7 (47c) | +6 V / −6 V |  |
| Generador en A, B a tierra: XF (55e), DC | negativa, de −3 a −6 V |  |
| SIGNO (61e), DC | **−6 V** |  |
| Generador en B, A a tierra: XF (55e), DC | positiva, de +3 a +6 V |  |
| SIGNO (61e), DC | **+6 V** |  |
| XO (50e), osciloscopio | casi fija, con pulsos angostos |  |

**Si no sale**

- XF ≈ 0 V: c1 o c2 fija (vuelve a la etapa 3).
- XO bien y XF mal: RX1, CX1, W29, W30.
- XF bien y SIGNO mal: W8, W31, U3 pin 6 a −6 V.
- Todo conectado y no cambia: usa el otro 4070B.

## Etapa 5. Alimentación (protoboard 2)

![](figuras/p2_5a.png)
![](figuras/p2_5b.png)

- U2 con la muesca a la izquierda y el pin 1 en **20e**.
- Los cables X1, X2 y X3 traen +6 V, TIERRA y −6 V desde la protoboard 1. La fuente sigue conectada a la protoboard 1.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| U2 | TL084 | pin 1 en **20e** | pin 14 en **20f** | muesca a la izquierda |
| CE3 | 10 µF | riel +6 V (col. 59) | riel TIERRA de abajo (col. 59) | **pata larga (+)** → franja (−) |
| CE4 | 10 µF | riel TIERRA de arriba (col. 59) | riel −6 V (col. 59) | **pata larga (+)** → franja (−) |
| C3 | 100 nF | **23d** | **24d** |  |
| C4 | 100 nF | **22g** | **23g** |  |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| B6 | riel +6 V (col. 28) | riel +6 V (col. 37) | une las dos mitades del riel |
| B7 | riel TIERRA de abajo (col. 28) | riel TIERRA de abajo (col. 37) | une las dos mitades del riel |
| B8 | riel TIERRA de arriba (col. 28) | riel TIERRA de arriba (col. 37) | une las dos mitades del riel |
| B9 | riel −6 V (col. 28) | riel −6 V (col. 37) | une las dos mitades del riel |
| B10 | riel TIERRA de abajo (col. 60) | riel TIERRA de arriba (col. 60) | segunda unión de los rieles de tierra |
| W32 | riel TIERRA de abajo (col. 1) | riel TIERRA de arriba (col. 1) | une los dos rieles de tierra |
| W33 | **23a** | riel +6 V (col. 23) | U2 pin 4 a +6 V |
| W34 | **23j** | riel −6 V (col. 23) | U2 pin 11 a −6 V |
| W35 | **22a** | riel TIERRA de abajo (col. 22) | U2 pin 3 a tierra |
| W36 | **24a** | riel TIERRA de abajo (col. 24) | U2 pin 5 a tierra |
| W37 | **22j** | riel TIERRA de arriba (col. 22) | U2 pin 12 a tierra |
| W38 | **20h** | **21h** | U2 pin 14 a U2 pin 13 (sin usar) |
| W39 | **9a** | riel TIERRA de abajo (col. 9) | poste de tierra |
| X1 | riel +6 V (col. 62) de la proto 1 | riel +6 V (col. 2) de la proto 2 | +6 V de la proto 1 a la proto 2 |
| X2 | riel TIERRA de abajo (col. 62) de la proto 1 | riel TIERRA de abajo (col. 2) de la proto 2 | TIERRA de la proto 1 a la proto 2 |
| X3 | riel −6 V (col. 62) de la proto 1 | riel −6 V (col. 2) de la proto 2 | −6 V de la proto 1 a la proto 2 |

| Poste o cable | Hueco |
|---|---|
| poste TIERRA | **9e** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| Continuidad, apagado: TIERRA de la proto 1 con **9b, 22b, 24b** y **22i** de la proto 2 y las cuatro puntas de sus rieles TIERRA | pita en todas |  |
| +6 V, −6 V y TIERRA entre sí | NO pita (corto es normal) |  |
| Encendido: **23b** y el riel +6 V en las dos puntas | +6 V |  |
| **23h** y el riel −6 V en las dos puntas | −6 V |  |
| Corriente de cada rama, con las dos protos | menos de 25 mA |  |

**Si no sale**

- Corriente al límite: U2, CE3 o CE4 al revés, o X1, X2 y X3 cruzados.
- Una punta sin tensión: puentes B6 a B10.

## Etapa 6. Rectificador, ganancia y filtro (protoboard 2)

![](figuras/p2_6.png)
![](figuras/armado_3_rectificador.png)

- **Franja de D4 en 17e y franja de D5 en 21d.** RV1: antes de ponerlo, ≈ 80 kΩ entre las patas 2 y 3.
- Prueba **sin la señal de la proto 1** (X4 y X5 desconectados; la alimentación sigue por X1, X2 y X3): generador rojo en el poste vd (3e), negro en TIERRA (9e). 10 kHz, **1.24 V pp medidos en el poste**, offset 0.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| R15 | 10k | **15c** | **21c** |  |
| D5 | 1N4148 | **17d** | **21d** | ánodo → **franja** |
| R16 | 10k | **13b** | **21b** |  |
| D4 | 1N4148 | **13e** | **17e** | ánodo → **franja** |
| R17 | 20k | **25c** | **29c** |  |
| R18 | 10k | **25b** | **32b** |  |
| RF | 47k | **38c** | **44c** |  |
| CF | 100 nF | **38b** | **41b** |  |
| RV1 | 200k | pata 3 en **44e** | patas 2 y 1 en **45e** y **46e** | en ≈ 80 kΩ entre 2 y 3 |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W40 | **3a** | **15a** | vd hacia R15 |
| W41 | **3b** | **29a** | vd hacia R17 |
| W42 | **20a** | **17a** | o5: U2 pin 1 a la columna 17 |
| W43 | **13a** | **32a** | VA hacia R18 |
| W44 | **25a** | **38a** | U2 pin 6 a la columna 38 (RF y CF) |
| W45 | **26a** | **41a** | vr: U2 pin 7 a la columna 41 |
| W46 | **41d** | **46b** | vr a RV1 |
| W47 | **45c** | **46c** | une las patas 2 y 1 de RV1 |

| Poste o cable | Hueco |
|---|---|
| poste vd | **3e** |
| poste VA | **13c** |
| poste vr | **41e** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| vd (3e) | 1.24 V pp |  |
| VA (13c), osciloscopio DC | media onda hacia **abajo**, ≈ −0.62 V de pico; el resto en 0 |  |
| vr (41e), DC | ≈ **+2.5 V** |  |
| vr al girar RV1 | cambia entre ≈ 0.9 y 4.5 V |  |
| Generador quitado y poste vd unido a 9c: vr, DC | cerca de 0 (entre ≈ −0.3 y +0.7 V por offset) |  |

**Si no sale**

- vr ≈ −2.5 V: D4 y D5 al revés. vr ≈ −1.1 V: solo D4 al revés. vr ≈ +1.1 V: solo D5 al revés.
- vr ≈ +5 V que no baja con RV1: R16 suelta, o falta RF, RV1 o W44.
- vr ≈ 0 con señal en vd: mira VA. Si VA está bien: R18 o W43. Si VA es 0: R15 o W40. Si VA va a ≈ ±0.2 V: W42.
- vr ≈ −0.8 V: D4 suelto. vr ≈ +3.3 V: D5 suelto.
- vr sube y baja varios voltios: CF suelta.
- R17 o W41 sueltas no cambian vr en DC: revísalas por continuidad (3b con 29c, 25c con 29c en ohmios).

## Etapa 7. Salida con signo (protoboard 2)

![](figuras/p2_7.png)
![](figuras/armado_4_salida.png)

- M1: **cara plana hacia la fila a**. Abre un poco las patas: S en 36h, G en 38h, D en 40h.
- Prueba con **X4 y X5 desconectados**. Generador igual que en la etapa 6. El SIGNO se pone a mano: alambre de **45i** al riel −6 V, o de 45i al riel +6 V. **Nunca a los dos, y nunca con X5 conectado.** Apaga para cambiarlo.

| Pieza | Valor | Un extremo | Otro extremo | Nota |
|---|---|---|---|---|
| R20 | 10k | **25g** | **31g** |  |
| R21 | 10k | **25h** | **33h** |  |
| R19 | 10k | **24i** | **31i** |  |
| RG | 1k | **38f** | **45f** |  |
| M1 | 2N7000 | S **36h**, G **38h** | D **40h** | cara plana hacia la fila a |

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| W48 | **26d** | **31f** | vr hacia R19 y R20 |
| W49 | **26j** | **33j** | Vo: U2 pin 8 a la columna 33 |
| W50 | **24j** | **40j** | drenador de M1 a U2 pin 10 |
| W51 | **36j** | riel TIERRA de arriba (col. 36) | fuente de M1 a tierra |

| Poste o cable | Hueco |
|---|---|
| poste Vo | **33f** |
| poste SIGNO | **45h** |
| poste G | **38j** |

| Qué medir | Debe dar | Medido |
|---|---|---|
| 45i a −6 V: Vo (33f), DC | ≈ **+2.5 V** (igual a vr) |  |
| 45i a +6 V: Vo (33f), DC | ≈ **−2.5 V** |  |
| G (38j) en cada caso | −6 V / +6 V |  |

**Si no sale**

- Vo ≈ −1.3 V con 45i a −6 V: **M1 al revés** (S y D cambiadas).
- Vo siempre positiva: M1, W50, W51 o RG.
- Vo siempre ≈ −2.5 V: M1 en corto, o R19 suelta.
- Vo ≈ +2.5 y 0 V: R20 suelta. Vo pegada a un riel: R21 suelta.
- Los dos valores un poco distintos: R20 y R21 no son iguales.
- **Quita el alambre provisional de 45i antes de la etapa 8.**

## Etapa 8. Unir las dos protoboards (protos 1 y 2)

![](figuras/p2_general.png)

- Solo si las etapas 1 a 7 salieron bien. Con la fuente apagada, **quita el alambre de 45i** y el generador del poste vd; luego pon X4 y X5.
- Prueba primero sin sensor, como en la etapa 2 (generador en A o B, 0.32 V pp, la otra a tierra). **Después quita los puentes 6d–9d y 3d–9b** y conecta el sensor (pág. 37).

| Alambre | Desde | Hasta | Qué une |
|---|---|---|---|
| X4 | **37c** de la proto 1 | **3c** de la proto 2 | vd de la proto 1 a la proto 2 |
| X5 | **61c** de la proto 1 | **45j** de la proto 2 | SIGNO de la proto 1 a la proto 2 |

| Qué medir | Debe dar | Medido |
|---|---|---|
| Generador en A, B a tierra: vd (P2, 3e) / SIGNO (P2, 45h) | 1.24 V pp / −6 V |  |
| Vo (33f) | ≈ **+2.5 V** |  |
| Generador en B, A a tierra: SIGNO (45h) | +6 V |  |
| Vo (33f) | ≈ **−2.5 V** |  |

**Si no sale**

- Cada una funciona sola y juntas no: X4, X5 o las tierras (X2). Mide vd y SIGNO en las dos puntas del cable.
- Si vd baja al conectar X4: corto en la columna 3 de la proto 2.

# Guía de laboratorio

## L1. Mapa de conexiones

| Equipo | Cable | Va a |
|---|---|---|
| **Fuente** | +6 V / COM / −6 V | rieles +6 V / TIERRA / −6 V de la **proto 1** |
| **Sensor** | A / B / C | proto 1: **3c** / **6c** / **9c** |
| **Generador** | rojo / negro | P-ini / P-fin del sensor (**no** va a las protoboards) |
| **Osciloscopio** | pinzas CH1 y CH2 | postes TIERRA (proto 1: 9e o 58e; proto 2: 9e). Puntas y canales en ×1 |
| **Multímetro 1** | rojo / negro | **Vo: 33f de la proto 2** / TIERRA. Voltios DC, 20 V |
| **Multímetro 2** | rojo / negro | **vr: 41e de la proto 2** / TIERRA. Voltios DC, 20 V |

- Se conecta en el orden de L4. **Antes, revisa que no queden puentes de prueba: 45i, 6d–9d, 3d–9b.**
- Fuente: cada canal en **6.0 V y 50 mA**. COM = − del canal 1 unido al + del canal 2. **No uses el borne verde.** Dibujo: pág. 5 y siguientes.
- Las pinzas del osciloscopio van **solo a TIERRA**. Nunca a P-ini.

## L2. Postes de medida: protoboard 1

![](figuras/p2_puntos1.png)

A 3e · B 6e · TIERRA 9e · vd 13e y 37e · vs 33e · c1 32f · c2 14f · XO 50e · XF 55e · TIERRA 58e · SIGNO 61e

## L3. Postes de medida: protoboard 2

![](figuras/p2_puntos2.png)

vd 3e · TIERRA 9e · VA 13c · SIGNO 45h · G 38j. **Rosado:** los multímetros, en vr 41e y Vo 33f

## L4. Encender en este orden

1. **Apagado:** continuidad entre +6 V, −6 V y TIERRA: no deben estar unidos. TIERRA de la proto 1 con TIERRA de la proto 2: **sí**.
2. Sin sensor ni generador, enciende la fuente. Cada rama: **menos de 25 mA**. Si llega a 50 mA o algo se calienta, **apaga**: etapa 1, pág. 8.
3. Mide en las patas: U1-4, U2-4 y U3-14 = **+6 V**; U1-11, U2-11 y U3-7 = **−6 V**.
4. Apaga, conecta A, B y C del sensor y vuelve a encender.
5. Generador **sin el sensor**: senoidal, 10 kHz, offset 0, **5.66 V pp** medidos con el osciloscopio.
6. Conecta el primario. La tensión **baja bastante**: es normal, no la subas.
7. Para apagar: primero el generador y después la fuente.

## L5. Prueba rápida: ¿funciona?

Mira los dos multímetros y mueve el núcleo despacio, de un lado al otro.

| Núcleo | Multímetro 1: Vo (33f) | Multímetro 2: vr (41e) |
|---|---|---|
| **+10 mm** (hacia S1) | ≈ **+2.5 V** | ≈ 2.5 V |
| acercándose al nulo | positivo, bajando | bajando |
| **nulo** (en sus medidas, entre −0.5 y −1.5 mm) | mínimo; el signo puede saltar | **mínimo**, no llega a 0 |
| pasando hacia S2 | **negativo**, creciendo | subiendo otra vez |
| **−10 mm** (hacia S2) | ≈ **−2.3 V** | ≈ 2.3 V |

- Funciona si **Vo cambia de signo al pasar el nulo y crece hacia los dos lados**, aunque el número sea otro. Sigue en pág. 45.
- Si no: L6. **Anota los valores** aunque estén mal.

## L6. ¿En cuál protoboard está el daño?

**Apaga.** Desconecta el sensor, **X4 y X5**. Deja X1, X2 y X3. Prueba cada protoboard sola:

|  | Protoboard 1 sola | Protoboard 2 sola |
|---|---|---|
| Señal | Quita el sensor. Generador 10 kHz, **0.32 V pp**, negro a TIERRA | Generador 10 kHz, **1.24 V pp**, rojo a vd (3e), negro a TIERRA (9e) |
| Prueba + | Rojo en A (3e) y puente 6d–9d → SIGNO (61e) = **−6 V**; vd (37e) = **1.24 V pp** | Alambre de 45i a **−6 V** → Vo (33f) ≈ **+2.5 V** |
| Prueba − | **Quita 6d–9d** y pon 3d–9b. Rojo en B (6e) → SIGNO (61e) = **+6 V**; vd (37e) = **1.24 V pp** | Alambre de 45i a **+6 V** → Vo (33f) ≈ **−2.5 V** |
| Si falla | Repite las pruebas: etapa 2, pág. 12, etapa 3, pág. 15 y etapa 4, pág. 18 | Repite las pruebas: etapa 6, pág. 26 y etapa 7, pág. 29 |

- **Las dos bien:** el daño está en el sensor, en X4, X5 o en las tierras.
- **Apaga la fuente. Quita el alambre de 45i, 6d–9d y 3d–9b. Reconecta X4, X5 y el sensor.** Con X5 puesto y 45i a un riel se daña U3.

## L7. ¿En qué etapa está el daño?

Todo unido y con el sensor, sin puentes de prueba (45i, 6d–9d, 3d–9b). Osciloscopio en DC, 20 µs/div. **La primera fila que no dé señala la etapa:** para ahí.

|  | Poste | Escala | En +10 mm | En −10 mm | Si no da |
|---|---|---|---|---|---|
| 1 | **A (3e)** y **B (6e)** | 100 mV/div | A ≈ 536 mV pp; B ≈ 220 mV pp | A ≈ 230 mV pp; B ≈ 522 mV pp | sensor y generador |
| 2 | **vd (13e)** y **vs (33e)** | 200 mV/div | 1.2 y 0.75 V pp, **contrafase** | 1.1 y 0.75 V pp, **en fase** | etapa 2, pág. 12 |
| 3 | **c1 (32f)** y **c2 (14f)** | 2 V/div | cuadradas ≈ ±5 V, **en fase** | cuadradas, **contrafase** | etapa 3, pág. 15 |
| 4 | **XF (55e)** y **SIGNO (61e)** | 2 V/div | ≈ −5.8 V y **−6 V** | ≈ +5.8 V y **+6 V** | etapa 4, pág. 18 |
| 5 | **VA (13c)** y **vr (41e)** | 500 mV y 1 V/div | media onda hacia abajo; ≈ +2.5 V | igual; ≈ +2.3 V | etapa 6, pág. 26 |
| 6 | **Vo (33f)** | multímetro | ≈ +2.5 V | ≈ −2.3 V | etapa 7, pág. 29 |

## L8. Qué falla es, según lo que se ve

| Lo que ves | Causa probable |
|---|---|
| Vo ≈ −1.3 V en +10 mm y ≈ −2.3 V en −10 mm | **M1 al revés** (S y D cambiadas) |
| Vo ≈ +2.3 V en −10 mm (nunca negativa) | M1, W50, W51, RG o X5. Mira SIGNO en 45h |
| Vo siempre negativa, del tamaño de vr | M1 en corto, o SIGNO siempre en +6 V |
| c1 fija y XF ≈ 0 V | R11 de 10k en vez de 10M; o R10, W21, W5 |
| c2 fija y XF ≈ 0 V | R13 de 10k en vez de 10M; o R12, W22, W23 |
| vr ≈ −2.5 V / ≈ −1.1 V / ≈ +1.1 V | D4 y D5 al revés / solo D4 / solo D5 |
| vr ≈ +5 V que no baja con RV1 | R16 suelta; o RF, RV1, W44 |
| vr ≈ 0 con vd bien | X4, R15, R18, W40, W42 o W43 |
| vd ≈ 1.75 V pp y vr ≈ 3.5 V en +10 | R4 suelta |
| vd de varios voltios | R2 suelta |
| Todo cerca de 0 o pegado a un riel | Falta TIERRA, +6 V o −6 V: continuidad de la etapa 1, pág. 8 |
| Signo al revés en todo el recorrido | Intercambia A y B (3c y 6c) |

## L9. Si funciona: calibrar

1. Mueve el núcleo hasta que **vr sea mínima**. Marca ahí **x = 0**.
2. vd (13e), acople AC, 10 mV/div: anota el mínimo (residuo del nulo).
3. Núcleo a **+10 mm**: gira RV1 hasta **Vo = +2.50 V**.
4. Núcleo a **−10 mm**: anota Vo (se espera entre −2.3 y −2.5 V; RV1 no corrige esa diferencia).
5. Llena la tabla moviendo siempre en el mismo sentido.

| x [mm] | −10 | −8 | −6 | −4 | −2 | 0 | +2 | +4 | +6 | +8 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vo [V] |  |  |  |  |  |  |  |  |  |  |  |

- Si no llega a 2.5 V con RV1: pon los segundos 47k en serie: RF de 38c a 43c, y los otros 47k parados de 43b a 44b. **No cambies solo R17.** Si se pasa con RV1 al mínimo: cambia RF por el 20k de repuesto.

## L10. Comparar núcleos

Compara en **vd (13e)**, que está antes de RV1. No toques el generador. Con cada núcleo:

1. Busca el nulo y anota vd mínima (AC, 10 mV/div).
2. Anota vd en +10 mm y en −10 mm desde ese nulo.
3. Es mejor el que dé **más vd**, **los dos lados más parecidos** y **menos residuo**.

| Núcleo (material, largo y Ø) | vd nulo [mV pp] | vd +10 [V pp] | vd −10 [V pp] |
|---|---|---|---|
| actual |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |

- Por cálculo, RV1 admite vd en +10 mm entre ≈ **0.65 y 3.3 V pp**. Con el núcleo elegido repite L9.
