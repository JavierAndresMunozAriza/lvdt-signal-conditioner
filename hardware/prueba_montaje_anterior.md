# Prueba del montaje anterior (una protoboard)

**Para qué es:** saber si la falla eran los rieles partidos o en qué parte está el daño, **antes de desarmar**. Se mide por pin, no por coordenada. Toca la **pata del chip**, no el hueco de al lado.

## Paso 1. Todo apagado: rieles y tierras

Multímetro en continuidad. **Mide antes de poner los puentes de la mitad**; si ya los pusiste, quítalos para medir.

| Mide de punta a punta | ¿Pita? (anota) |
|---|---|
| Riel +6 V | |
| Riel TIERRA de abajo | |
| Riel TIERRA de arriba | |
| Riel −6 V | |
| TIERRA de abajo con TIERRA de arriba | |

- **El que no pite está partido:** ponle un puente que una las dos mitades. Las dos TIERRAS deben quedar unidas.
- **Con los puentes puestos**, TIERRA debe pitar con: **U1-5, U1-9, U2-3, U2-5, U2-12, el cable C del sensor y la fuente (S) de M1**.
- +6 V, −6 V y TIERRA **no** deben pitar entre sí (un pitido corto es normal).

## Paso 2. Encender

1. Fuente en ±6.0 V y 50 mA, sin generador. Si llega a 50 mA o algo se calienta, **apaga**.
2. Generador **sin el sensor**: senoidal, 10 kHz, offset 0, **5.66 V pp** medidos con el osciloscopio.
3. Conecta el primario. La tensión baja: es normal, no la subas.
4. Núcleo en **+10 mm** (hacia S1). Osciloscopio en **acople DC**, 20 µs/div, punta y canal en ×1. Multímetro en **voltios DC**. Negro y pinzas en TIERRA.

<!-- pagebreak -->
## Paso 3. Medir en este orden

**La primera fila que no dé señala dónde está el daño.** Anota todo, aunque esté mal.

| # | Mide en | Debe dar en +10 mm | Medido | Si falla, revisa |
|---|---|---|---|---|
| 0 | U1-4, U2-4, U3-14 | **+6 V** | | fuente y riel +6 V |
| 0 | U1-11, U2-11, U3-7 | **−6 V** (con el signo menos) | | fuente y riel −6 V |
| 1 | **A** (unión de R3 y R5) | ≈ 536 mV pp | | sensor, generador, cable A |
| 1 | **B** (unión de R1 y R6) | ≈ 220 mV pp | | sensor, generador, cable B |
| 2 | **vd: U1-1** | ≈ 1.2 V pp | | R1, R2, R3, R4, U1 |
| 2 | **vs: U1-7** | ≈ 0.75 V pp, **contrafase** con vd | | R5, R6, R7, U1 |
| 3 | **c1: U1-8** | cuadrada ≈ −5 a +5 V | | R10, R11 (10M), U1-9 |
| 3 | **c2: U1-14** | cuadrada, **en fase** con c1 | | R12, R13 (10M), U1-13 |
| 4 | **SIGNO: U3-4** | **−6 V** fijos | | U3, RX1, CX1 |
| 5 | **VA** (unión de R16, R18 y D4) | media onda hacia abajo, ≈ −0.6 V | | R15, R16, D4, D5 |
| 5 | **vr: U2-7** | ≈ **+2.5 V** DC | | R18, CF, RF, RV1 |
| 6 | **Vo: U2-8** | ≈ **+2.5 V** DC | | R19, R20, R21, M1 |

En **−10 mm** deben cambiar: vd y vs **en fase**, c1 y c2 en **contrafase**, SIGNO **+6 V** y Vo ≈ **−2.3 V**.

A y B son los valores medidos el 27/11/2026; los demás son simulados o calculados y los reales pueden variar.

<!-- pagebreak -->
## Paso 4. Qué significa

| Lo que pasó | Conclusión |
|---|---|
| Funciona, y un riel no tenía continuidad | Lo más probable es que fuera eso. Para confirmarlo: apaga, quita ese puente, enciende y mira si vuelve a fallar |
| A y B dan 0 | El problema es el sensor o el generador. **Pasar a dos protoboards no lo arregla** |
| A y B bien, vd ≈ 0 | R1 a R4, U1 o su tierra |
| vd bien, vr ≈ 0 y VA bien | R18 |
| vd bien, vr ≈ 0 y VA ≈ 0 | R15 |
| vr ≈ −2.5 V | D4 y D5 al revés |
| vr bien, Vo siempre positiva | M1 no conduce: patas, tierra de S o RG |
| vr bien, Vo ≈ −1.3 V en +10 mm | M1 al revés (S y D cambiadas) |
| Todo conectado y una etapa no da | Con todo apagado, intercambia U1 y U2. Si la falla se va con el chip, el chip está dañado |

**vr y Vo son continuas:** en acople AC o en V~ se ven casi en 0 aunque estén bien.

**Si no funciona:** anota al menos **A, B, vd, VA y vr** antes de desarmar. Después se arma en dos protoboards con `1_armar_el_circuito.pdf`.

**Para apagar:** primero el generador y después la fuente.
