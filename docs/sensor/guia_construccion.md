# Guía de construcción del LVDT (versión jeringa)

Sensor del caso 3: bobinas sobre una **jeringa de 10 mL** (15 mm de diámetro exterior), **alambre de cobre
esmaltado AWG 27** (unos 30 m) y un **núcleo de hierro dulce** hecho con un haz de alambres.
El **primario** lleva **147 vueltas** (3 capas de 49) y cada **secundario 196 vueltas** (4 capas de 49).
Las bobinas miden 20.5 mm. Se excita a **5 kHz**. Los valores esperados salen de la simulación con las
vueltas reales.

## Materiales
| Material | Cantidad | Para qué |
|---|---|---|
| Alambre de cobre esmaltado AWG 27 | 29 a 30 m (se usan ≈ 28.1 m más las puntas) | Las tres bobinas |
| Jeringa de 10 mL, sin aguja ni émbolo, con ≥ 70 mm de tramo cilíndrico | 1 | Carrete |
| Discos de cartulina rígida o plástico, Ø 26 mm, con agujero del diámetro exterior de la jeringa | 4 | Topes de las bobinas |
| Alambre negro recocido (hierro dulce), Ø ≈ 1 mm | ≈ 3 m | Haz del núcleo |
| Cinta de enmascarar, pegamento o barniz | — | Sujetar topes, bobinas y haz |
| Varilla delgada no metálica (madera o plástico) | ≈ 150 mm | Vástago para mover el núcleo |
| Resistencia shunt de 10 Ω (o de 2 Ω), al 1 % | 1 | Medir corriente |
| Calibrador o pie de rey y regla milimetrada | 1 | Medir la jeringa, el alambre y la posición x |

**Herramientas:** cortafrío, lija fina o cautín (para quitar el esmalte), imán, multímetro. Si pueden, un
taladro de mano o una manivela para bobinar y un contador de vueltas.

## Presupuesto de alambre
| Bobina | Vueltas | Alambre |
|---|---|---|
| Primario | 147 | ≈ 7.5 m |
| Secundario 1 | 196 | ≈ 10.3 m |
| Secundario 2 | 196 | ≈ 10.3 m |
| **Total** | 539 | **≈ 28.1 m** |

Hay que sumar ≈ 0.7 m para las puntas (15 cm cada una, 6 en total). Con 30 m el margen es de ≈ 1 m: vigila el
consumo mientras bobinas. **Si el primario gasta más de 7.5 m**, deja el último secundario con una
última capa incompleta, antes que quedarte sin alambre.

## Medidas reales ya tomadas
- 35 vueltas ocupan 14.5 mm, así que el paso es de ≈ 0.417 mm.
- En una bobina de 20.5 mm caben **≈ 49 vueltas por capa** (entre 47 y 50 según cómo queden).
- Anoten las vueltas reales de cada capa y de cada bobina en la bitácora.

## Antes de empezar: medir (4 datos)
1. **Diámetro exterior** de la jeringa: ____ mm (esperado: 15).
2. **Diámetro interior:** ____ mm. El haz del núcleo debe medir **al menos 1 a 1.5 mm menos** que esto, para que
   deslice libre. El diseño usa un haz de 10 mm.
3. **Largo del tramo cilíndrico útil** (desde la pestaña hasta donde empieza el cono): ____ mm. Se necesitan
   **≥ 70 mm** (65.5 mm de bobinas y separaciones más topes en los extremos).
4. **Grosor del alambre esmaltado:** junten 10 vueltas sin dejar huecos y midan: ____ mm / 10. Esperado:
   0.39 a 0.42 mm, que da ≈ 49 vueltas por capa en 20.5 mm.

## Probar el hierro
1. Acerquen un imán a los alambres negros: deben pegarse y **soltarse sin quedar magnetizados**. El núcleo
   no debe ser un imán: debe ser hierro «blando».
2. Descarten los galvanizados brillantes, los inoxidables y los muy duros (resortes, acero templado).

## Cómo bobinar: por capas, una encima de otra
Cada capa es una fila de vueltas **una al lado de la otra**, y la capa siguiente va encima de la anterior.
- **Dentro de cada capa**, las vueltas van pegadas, sin cruzarse ni dejar huecos grandes.
- **Al llegar al tope**, se sube a la capa siguiente **sin cortar el alambre ni cambiar el sentido de giro**, y se
  bobina de regreso hacia el otro tope. La primera vuelta de la capa nueva queda encima de la última de la anterior.
- **Las tres bobinas giran en el mismo sentido.** Antes de empezar, decidan el movimiento (por ejemplo,
  «la jeringa gira hacia mí por arriba») y anótenlo. Es lo único que fija la polaridad.
- Marquen el avance con la cuenta: ≈ 49 vueltas = una capa llena.

**Lo que sí importa**
1. **S1 y S2 deben quedar iguales:** mismas vueltas y misma tensión del alambre. Si un secundario
   queda más flojo, el punto de salida cero se desplaza.
2. **Los topes deben ser rígidos**, para que las vueltas no se deslicen al apretar.
3. **Contar bien las vueltas** y anotar las reales.
4. **No raspar el esmalte** al subir de capa. Una cinta delgada entre capas ayuda, aunque es opcional.

## Pasos
1. **Marcar el carrete.** Tomen como **x = 0 el centro del tramo cilíndrico útil**. Midan hacia cada lado:
   - primario: de −10.25 a +10.25 mm;
   - topes de 2 mm: de ±10.25 a ±12.25 mm;
   - secundarios: de ±12.25 a ±32.75 mm;
   - topes de los extremos: de ±32.75 a ±34.75 mm.

   Peguen los 4 topes en esas posiciones (si no hay discos, sirven anillos hechos con varias vueltas de cinta).
2. **Primario (147 vueltas, 3 capas).** Empiecen en el extremo izquierdo, dejen 15 cm de punta (**P-ini**),
   bobinen 3 capas y terminen en el extremo derecho (**P-fin**), también con 15 cm. Resistencia esperada: **≈ 1.26 Ω**.
3. **Secundario 1 (196 vueltas, 4 capas).** Empiecen en el extremo izquierdo exterior (**S1-ini**), hagan 4 capas
   y terminen en el mismo extremo (**S1-fin**). Con 4 capas el inicio y el final quedan del mismo lado.
   Resistencia esperada: **≈ 1.73 Ω**.
4. **Secundario 2 (196 vueltas, 4 capas).** Empiecen en el extremo derecho exterior (**S2-ini**), hagan 4 capas
   y terminen en el mismo extremo (**S2-fin**). **Giren la jeringa en el mismo sentido que en las otras dos bobinas**,
   aunque avancen en dirección contraria. Resistencia esperada: **≈ 1.73 Ω**, casi igual a la de S1.
5. **Terminales.** Con lija fina o con el cautín quiten el esmalte de las puntas y etiqueten P-ini, P-fin, S1-ini,
   S1-fin, S2-ini y S2-fin. Midan la resistencia de cada bobina.
6. **Unión de los secundarios (serie opuesta).** Una **S1-ini con S2-ini** (trencen las puntas y suelden).
   Ese punto es el terminal común **C**. Los terminales libres son **A = S1-fin** y **B = S2-fin**. La salida del
   sensor es entre A y B. También valdría unir S1-fin con S2-fin; no se debe unir un inicio con un final.
7. **Núcleo.** Corten **≈ 60 a 70 trozos de alambre de hierro de 35 mm** (±1 mm), enderécenlos y únanlos en un
   haz de **10 mm de diámetro** (o el mayor que deslice con holgura, hasta el diámetro interior menos
   1 a 1.5 mm). Sujétenlo con cinta y peguen la varilla delgada en un extremo, como vástago.
   - El largo importa: **35 mm** da un rango lineal de ±8.5 mm. A **37 mm o más** el rango baja a ≈ ±4 mm. Si dudan,
     córtenlo un poco corto, no largo.
   - Con un haz de 8 mm la señal baja ≈ 14 %; con uno de 11 mm sube ≈ 5 %.
8. **Banco de pruebas.** Fijen la jeringa sobre una tabla y la regla milimetrada paralela al vástago, de modo
   que x = 0 corresponda al centro del primario.

## Qué fotografiar y filmar (entregable del caso 3)
- Los materiales comprados, con una regla al lado, y las 4 mediciones previas con el calibrador.
- Cada capa del devanado, y un video corto del bobinado.
- El haz del núcleo antes de atarlo y ya terminado.
- El sensor terminado, el montaje de cada experimento y las pantallas del osciloscopio.

## Seguridad
- No respiren los humos del esmalte al quemarlo: ventilen el lugar.
- Cuidado con las puntas cortadas del alambre de hierro.
- Para medir se usa el generador a baja amplitud (2 V rms); no hay riesgo eléctrico en este montaje.
