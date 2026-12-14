"""Texts of 1_armar_el_circuito (two breadboards). "@name@" becomes a link with the page number.

Expected values: ../simulation/conditioner/prueba_protos.py (simulated) or calculated; A and B at the sensor are the 27/11/2026 measurements.
"""

REVISION = [
    ("Resultado", [
        "Se auditó otra vez el circuito: pines, polaridades, realimentaciones, niveles lógicos y, hueco por hueco, el dibujo anterior contra el circuito simulado. "
        "<b>No se encontró ningún error en el esquemático ni en la lista de huecos.</b>",
        "Como no hay mediciones de ese día, no se puede decir cuál fue la falla. Esta guía está hecha para encontrarla."]),
    ("Lo que sí estaba mal en la guía anterior (ya corregido)", [
        "<b>La fase de vd y vs estaba al revés en la prueba 2.</b> Lo correcto: en +10 mm vd y vs van en <b>contrafase</b>; en −10 mm, en <b>fase</b>. "
        "Un montaje bueno podía parecer malo en esa prueba.",
        "<b>La tierra dependía de un solo puente</b> en el lado contrario a la fuente. Si los rieles de su protoboard están partidos en la mitad, una parte del circuito quedaba sin tierra "
        "y ninguna prueba lo mostraba. Ahora hay puentes B en todos los rieles, dos uniones de tierra y una prueba de continuidad.",
        "R2, R7, RX1 y R21 quedaban paradas y muy juntas: podían tocarse. Ahora todas las resistencias van acostadas."]),
    ("Cómo se verificó esta versión", [
        "Un programa comparó las dos protoboards hueco por hueco con el circuito simulado en LTspice: coinciden las 30 conexiones, ningún hueco se repite, "
        "ninguna pata descubierta se cruza y cada poste está en su señal. Los esquemas se compararon aparte: 26 de 26.",
        "Se simularon las pruebas de cada etapa y varias fallas de montaje; de ahí salen los valores de las tablas. <b>Son simulados o calculados:</b> los reales pueden variar, sobre todo por el "
        "offset de los TL084, que no está en la simulación."]),
]

REUSE = [
    ["Resistencias", "Óhmetro, sueltas. Una por una, sobre todo <b>R11 y R13</b>: de 10k a 10M solo cambia una banda", "10M ≈ 10 MΩ; 10k ≈ 10 kΩ. Si R11 es 10k, c1 se queda fija"],
    ["R15 y R16; R20 y R21", "Busca parejas lo más parecidas posible", "diferencia menor de 1 %"],
    ["D4 y D5 (1N4148)", "Modo diodo: rojo en el lado sin franja, negro en la franja; luego al revés", "0.5 a 0.8 V; al revés, abierto"],
    ["M1 (2N7000)", "Une las tres patas un momento. Modo diodo: rojo en S, negro en D; luego al revés. Después prueba G con S y G con D", "0.5 a 0.8 V; al revés, abierto. G siempre abierta. Si no, usa otro (compraron 4)"],
    ["RV1", "Entre las patas 1 y 3; y entre 2 y 3 girando el tornillo", "≈ 200 kΩ fijo; de ≈ 0 a 200 kΩ sin saltos"],
    ["Condensadores", "Óhmetro, sueltos. Lee el código", "ninguno en corto. 104 = 100 nF. El «223» no sirve"],
    ["TL084 (U1 y U2)", "Se prueban ya montados: etapas 2, 3, 6 y 7. Si uno falla con todo bien conectado, intercambia U1 y U2: si la falla se mueve con el chip, el chip está dañado", "—"],
    ["4070B (U3)", "Se prueba montado: etapa 4. Compraron 2: usa el que no se ha usado", "—"],
    ["Sensor", "Óhmetro: P-ini con P-fin; A con C; B con C; y P con A", "las tres bobinas con unos pocos ohmios; P con A abierto"],
]

P1, P2 = "protoboard 1", "protoboard 2"
STAGES = [
    (1, "Alimentación", P1, ["p2_1a.png", "p2_1b.png"], "armado_5_alimentacion.png",
     ["U1 con la <b>muesca a la izquierda</b> y el pin 1 en <b>20e</b>. <b>No pongas U3 todavía</b>: va en la etapa 4.",
      "CE1 y CE2 tienen polaridad. Los puentes B (B1 a B5) se ponen siempre, estén o no partidos los rieles."],
     [("Fuente desconectada, multímetro en continuidad: riel TIERRA con <b>24b, 25g</b> y las cuatro puntas de los rieles TIERRA (izquierda y derecha, arriba y abajo)", "pita en todas"),
      ("Continuidad: +6 V con TIERRA, −6 V con TIERRA y +6 V con −6 V", "NO pita (un pitido corto es normal)"),
      ("Enciende con límite de 50 mA: corriente de cada rama", "menos de 15 mA"),
      ("<b>23b</b> y <b>41i</b>, y el riel +6 V en las dos puntas", "+6 V"),
      ("<b>23g</b>, <b>42i</b> y <b>47c</b>, y el riel −6 V en las dos puntas", "−6 V")],
     ["Corriente en 50 mA: apaga ya. U1 al revés, CE1 o CE2 al revés, o un alambre en el hueco equivocado.", "Una punta del riel sin tensión: falta un puente B.", "Si al conectar la pinza del osciloscopio se va al límite: la fuente tiene un «−» unido a tierra física (lámina del borne verde)."]),
    (2, "Diferencia y suma", P1, ["p2_2.png"], "armado_1_entrada.png",
     ["Prueba <b>sin sensor</b>: generador rojo en el poste A (o B), negro en el poste TIERRA, y la otra entrada a tierra con un puente provisional: 6d–9d (B a tierra) o 3d–9b (A a tierra).",
      "Generador: 10 kHz, <b>0.32 V pp medidos con el osciloscopio en el poste</b>, offset 0. CH1 en vd (13e), CH2 en vs (33e)."],
     [("Generador en A, B a tierra: vd (13e)", "≈ 1.24 V pp"), ("vs (33e)", "≈ 0.32 V pp"), ("vd respecto a vs", "<b>contrafase</b>"),
      ("Generador en B, A a tierra: vd y vs", "≈ 1.24 y 0.32 V pp, <b>en fase</b>"),
      ("Sin generador, A y B a tierra: DC en vd", "menos de ±80 mV (los dos puentes puestos)"), ("DC en vs", "menos de ±50 mV")],
     ["vd ≈ 1.6 V pp con el generador en A: R4 suelta.", "vd enorme o pegada a un riel: R2 suelta.", "vd ≈ 0 o de otro valor: R1, R3, W14, W15, W18 y W20.", "vs mal: R5, R6, R7, W16, W17 y W19.", "vd y vs pegadas a +5 o −5 V: falta +6 V, −6 V o TIERRA en U1; o U1 dañado."]),
    (3, "Comparadores", P1, ["p2_3.png"], "armado_2_fase.png",
     ["<b>R11 y R13 son de 10 MΩ.</b> Mídelas antes. W22 rodea U1 por la derecha.", "Mismo generador de la etapa 2. CH1 en c1 (32f), CH2 en c2 (14f), 2 V/div, acople DC."],
     [("c1 (32f) y c2 (14f)", "cuadradas, ≈ −5 a +5 V, 10 kHz"), ("Generador en A, B a tierra: c1 y c2", "<b>en fase</b>"), ("Generador en B, A a tierra: c1 y c2", "<b>contrafase</b>")],
     ["c1 fija: R11 no es de 10M, o falta W21, W24, R10 o W5.", "c2 fija: R13 no es de 10M, o falta W22, W23, W25 o R12.", "Cuadrada muy chica o torcida: punta en ×10 con canal en ×1, o alimentación."]),
    (4, "XOR, filtro y SIGNO", P1, ["p2_4a.png", "p2_4b.png"], "armado_2_fase.png",
     ["<b>Con la fuente apagada</b> pon U3: pin 1 en <b>41e</b>, muesca a la izquierda. Toca antes un metal con tierra (estática).", "RG no va aquí: va en la protoboard 2."],
     [("U3 pin 14 (41g) / pin 7 (47c)", "+6 V / −6 V"), ("Generador en A, B a tierra: XF (55e), DC", "negativa, de −3 a −6 V"), ("SIGNO (61e), DC", "<b>−6 V</b>"),
      ("Generador en B, A a tierra: XF (55e), DC", "positiva, de +3 a +6 V"), ("SIGNO (61e), DC", "<b>+6 V</b>"), ("XO (50e), osciloscopio", "casi fija, con pulsos angostos")],
     ["XF ≈ 0 V: c1 o c2 fija (vuelve a la etapa 3).", "XO bien y XF mal: RX1, CX1, W29, W30.", "XF bien y SIGNO mal: W8, W31, U3 pin 6 a −6 V.", "Todo conectado y no cambia: usa el otro 4070B."]),
    (5, "Alimentación", P2, ["p2_5a.png", "p2_5b.png"], None,
     ["U2 con la muesca a la izquierda y el pin 1 en <b>20e</b>.", "Los cables X1, X2 y X3 traen +6 V, TIERRA y −6 V desde la protoboard 1. La fuente sigue conectada a la protoboard 1."],
     [("Continuidad, apagado: TIERRA de la proto 1 con <b>9b, 22b, 24b</b> y <b>22i</b> de la proto 2 y las cuatro puntas de sus rieles TIERRA", "pita en todas"), ("+6 V, −6 V y TIERRA entre sí", "NO pita (corto es normal)"),
      ("Encendido: <b>23b</b> y el riel +6 V en las dos puntas", "+6 V"), ("<b>23h</b> y el riel −6 V en las dos puntas", "−6 V"), ("Corriente de cada rama, con las dos protos", "menos de 25 mA")],
     ["Corriente al límite: U2, CE3 o CE4 al revés, o X1, X2 y X3 cruzados.", "Una punta sin tensión: puentes B6 a B10."]),
    (6, "Rectificador, ganancia y filtro", P2, ["p2_6.png"], "armado_3_rectificador.png",
     ["<b>Franja de D4 en 17e y franja de D5 en 21d.</b> RV1: antes de ponerlo, ≈ 80 kΩ entre las patas 2 y 3.", "Prueba <b>sin la señal de la proto 1</b> (X4 y X5 desconectados; la alimentación sigue por X1, X2 y X3): generador rojo en el poste vd (3e), negro en TIERRA (9e). 10 kHz, <b>1.24 V pp medidos en el poste</b>, offset 0."],
     [("vd (3e)", "1.24 V pp"), ("VA (13c), osciloscopio DC", "media onda hacia <b>abajo</b>, ≈ −0.62 V de pico; el resto en 0"), ("vr (41e), DC", "≈ <b>+2.5 V</b>"), ("vr al girar RV1", "cambia entre ≈ 0.9 y 4.5 V"), ("Generador quitado y poste vd unido a 9c: vr, DC", "cerca de 0 (entre ≈ −0.3 y +0.7 V por offset)")],
     ["vr ≈ −2.5 V: D4 y D5 al revés. vr ≈ −1.1 V: solo D4 al revés. vr ≈ +1.1 V: solo D5 al revés.", "vr ≈ +5 V que no baja con RV1: R16 suelta, o falta RF, RV1 o W44.", "vr ≈ 0 con señal en vd: mira VA. Si VA está bien: R18 o W43. Si VA es 0: R15 o W40. Si VA va a ≈ ±0.2 V: W42.", "vr ≈ −0.8 V: D4 suelto. vr ≈ +3.3 V: D5 suelto.", "vr sube y baja varios voltios: CF suelta.", "R17 o W41 sueltas no cambian vr en DC: revísalas por continuidad (3b con 29c, 25c con 29c en ohmios)."]),
    (7, "Salida con signo", P2, ["p2_7.png"], "armado_4_salida.png",
     ["M1: <b>cara plana hacia la fila a</b>. Abre un poco las patas: S en 36h, G en 38h, D en 40h.", "Prueba con <b>X4 y X5 desconectados</b>. Generador igual que en la etapa 6. El SIGNO se pone a mano: alambre de <b>45i</b> al riel −6 V, o de 45i al riel +6 V. <b>Nunca a los dos, y nunca con X5 conectado.</b> Apaga para cambiarlo."],
     [("45i a −6 V: Vo (33f), DC", "≈ <b>+2.5 V</b> (igual a vr)"), ("45i a +6 V: Vo (33f), DC", "≈ <b>−2.5 V</b>"), ("G (38j) en cada caso", "−6 V / +6 V")],
     ["Vo ≈ −1.3 V con 45i a −6 V: <b>M1 al revés</b> (S y D cambiadas).", "Vo siempre positiva: M1, W50, W51 o RG.", "Vo siempre ≈ −2.5 V: M1 en corto, o R19 suelta.", "Vo ≈ +2.5 y 0 V: R20 suelta. Vo pegada a un riel: R21 suelta.", "Los dos valores un poco distintos: R20 y R21 no son iguales.", "<b>Quita el alambre provisional de 45i antes de la etapa 8.</b>"]),
    (8, "Unir las dos protoboards", "protos 1 y 2", ["p2_general.png"], None,
     ["Solo si las etapas 1 a 7 salieron bien. Con la fuente apagada, <b>quita el alambre de 45i</b> y el generador del poste vd; luego pon X4 y X5.", "Prueba primero sin sensor, como en la etapa 2 (generador en A o B, 0.32 V pp, la otra a tierra). <b>Después quita los puentes 6d–9d y 3d–9b</b> y conecta el sensor (@lab@)."],
     [("Generador en A, B a tierra: vd (P2, 3e) / SIGNO (P2, 45h)", "1.24 V pp / −6 V"), ("Vo (33f)", "≈ <b>+2.5 V</b>"), ("Generador en B, A a tierra: SIGNO (45h)", "+6 V"), ("Vo (33f)", "≈ <b>−2.5 V</b>")],
     ["Cada una funciona sola y juntas no: X4, X5 o las tierras (X2). Mide vd y SIGNO en las dos puntas del cable.", "Si vd baja al conectar X4: corto en la columna 3 de la proto 2."]),
]

LAB = [
    ("l1", "L1. Mapa de conexiones", [
        ("t", [["Equipo", "Cable", "Va a"],
               ["<b>Fuente</b>", "+6 V / COM / −6 V", "rieles +6 V / TIERRA / −6 V de la <b>proto 1</b>"],
               ["<b>Sensor</b>", "A / B / C", "proto 1: <b>3c</b> / <b>6c</b> / <b>9c</b>"],
               ["<b>Generador</b>", "rojo / negro", "P-ini / P-fin del sensor (<b>no</b> va a las protoboards)"],
               ["<b>Osciloscopio</b>", "pinzas CH1 y CH2", "postes TIERRA (proto 1: 9e o 58e; proto 2: 9e). Puntas y canales en ×1"],
               ["<b>Multímetro 1</b>", "rojo / negro", "<b>Vo: 33f de la proto 2</b> / TIERRA. Voltios DC, 20 V"],
               ["<b>Multímetro 2</b>", "rojo / negro", "<b>vr: 41e de la proto 2</b> / TIERRA. Voltios DC, 20 V"]], (3, 4, 10)),
        ("u", ["Se conecta en el orden de L4. <b>Antes, revisa que no queden puentes de prueba: 45i, 6d–9d, 3d–9b.</b>", "Fuente: cada canal en <b>6.0 V y 50 mA</b>. COM = − del canal 1 unido al + del canal 2. <b>No uses el borne verde.</b> Dibujo: @leer@ y siguientes.",
               "Las pinzas del osciloscopio van <b>solo a TIERRA</b>. Nunca a P-ini."])]),
    ("l2", "L2. Postes de medida: protoboard 1", [("i", "p2_puntos1.png", "A 3e · B 6e · TIERRA 9e · vd 13e y 37e · vs 33e · c1 32f · c2 14f · XO 50e · XF 55e · TIERRA 58e · SIGNO 61e")]),
    ("l3", "L3. Postes de medida: protoboard 2", [("i", "p2_puntos2.png", "vd 3e · TIERRA 9e · VA 13c · SIGNO 45h · G 38j. <b>Rosado:</b> los multímetros, en vr 41e y Vo 33f")]),
    ("l4", "L4. Encender en este orden", [
        ("n", ["<b>Apagado:</b> continuidad entre +6 V, −6 V y TIERRA: no deben estar unidos. TIERRA de la proto 1 con TIERRA de la proto 2: <b>sí</b>.",
               "Sin sensor ni generador, enciende la fuente. Cada rama: <b>menos de 25 mA</b>. Si llega a 50 mA o algo se calienta, <b>apaga</b>: @e1@.",
               "Mide en las patas: U1-4, U2-4 y U3-14 = <b>+6 V</b>; U1-11, U2-11 y U3-7 = <b>−6 V</b>.",
               "Apaga, conecta A, B y C del sensor y vuelve a encender.",
               "Generador <b>sin el sensor</b>: senoidal, 10 kHz, offset 0, <b>5.66 V pp</b> medidos con el osciloscopio.",
               "Conecta el primario. La tensión <b>baja bastante</b>: es normal, no la subas.",
               "Para apagar: primero el generador y después la fuente."])]),
    ("l5", "L5. Prueba rápida: ¿funciona?", [
        ("p", "Mira los dos multímetros y mueve el núcleo despacio, de un lado al otro."),
        ("t", [["Núcleo", "Multímetro 1: Vo (33f)", "Multímetro 2: vr (41e)"], ["<b>+10 mm</b> (hacia S1)", "≈ <b>+2.5 V</b>", "≈ 2.5 V"], ["acercándose al nulo", "positivo, bajando", "bajando"],
               ["<b>nulo</b> (en sus medidas, entre −0.5 y −1.5 mm)", "mínimo; el signo puede saltar", "<b>mínimo</b>, no llega a 0"], ["pasando hacia S2", "<b>negativo</b>, creciendo", "subiendo otra vez"],
               ["<b>−10 mm</b> (hacia S2)", "≈ <b>−2.3 V</b>", "≈ 2.3 V"]], (6, 6, 6)),
        ("u", ["Funciona si <b>Vo cambia de signo al pasar el nulo y crece hacia los dos lados</b>, aunque el número sea otro. Sigue en @l9@.", "Si no: L6. <b>Anota los valores</b> aunque estén mal."])]),
    ("l6", "L6. ¿En cuál protoboard está el daño?", [
        ("p", "<b>Apaga.</b> Desconecta el sensor, <b>X4 y X5</b>. Deja X1, X2 y X3. Prueba cada protoboard sola:"),
        ("t", [["", "Protoboard 1 sola", "Protoboard 2 sola"],
               ["Señal", "Quita el sensor. Generador 10 kHz, <b>0.32 V pp</b>, negro a TIERRA", "Generador 10 kHz, <b>1.24 V pp</b>, rojo a vd (3e), negro a TIERRA (9e)"],
               ["Prueba +", "Rojo en A (3e) y puente 6d–9d → SIGNO (61e) = <b>−6 V</b>; vd (37e) = <b>1.24 V pp</b>", "Alambre de 45i a <b>−6 V</b> → Vo (33f) ≈ <b>+2.5 V</b>"],
               ["Prueba −", "<b>Quita 6d–9d</b> y pon 3d–9b. Rojo en B (6e) → SIGNO (61e) = <b>+6 V</b>; vd (37e) = <b>1.24 V pp</b>", "Alambre de 45i a <b>+6 V</b> → Vo (33f) ≈ <b>−2.5 V</b>"],
               ["Si falla", "Repite las pruebas: @e2@, @e3@ y @e4@", "Repite las pruebas: @e6@ y @e7@"]], (2, 8, 8)),
        ("u", ["<b>Las dos bien:</b> el daño está en el sensor, en X4, X5 o en las tierras.", "<b>Apaga la fuente. Quita el alambre de 45i, 6d–9d y 3d–9b. Reconecta X4, X5 y el sensor.</b> Con X5 puesto y 45i a un riel se daña U3."])]),
    ("l7", "L7. ¿En qué etapa está el daño?", [
        ("p", "Todo unido y con el sensor, sin puentes de prueba (45i, 6d–9d, 3d–9b). Osciloscopio en DC, 20 µs/div. <b>La primera fila que no dé señala la etapa:</b> para ahí."),
        ("t", [["", "Poste", "Escala", "En +10 mm", "En −10 mm", "Si no da"],
               ["1", "<b>A (3e)</b> y <b>B (6e)</b>", "100 mV/div", "A ≈ 536 mV pp<br/>B ≈ 220 mV pp", "A ≈ 230 mV pp<br/>B ≈ 522 mV pp", "sensor y generador"],
               ["2", "<b>vd (13e)</b> y <b>vs (33e)</b>", "200 mV/div", "1.2 y 0.75 V pp, <b>contrafase</b>", "1.1 y 0.75 V pp, <b>en fase</b>", "@e2@"],
               ["3", "<b>c1 (32f)</b> y <b>c2 (14f)</b>", "2 V/div", "cuadradas ≈ ±5 V, <b>en fase</b>", "cuadradas, <b>contrafase</b>", "@e3@"],
               ["4", "<b>XF (55e)</b> y <b>SIGNO (61e)</b>", "2 V/div", "≈ −5.8 V y <b>−6 V</b>", "≈ +5.8 V y <b>+6 V</b>", "@e4@"],
               ["5", "<b>VA (13c)</b> y <b>vr (41e)</b>", "500 mV y 1 V/div", "media onda hacia abajo; ≈ +2.5 V", "igual; ≈ +2.3 V", "@e6@"],
               ["6", "<b>Vo (33f)</b>", "multímetro", "≈ +2.5 V", "≈ −2.3 V", "@e7@"]], (.7, 4.3, 3, 4.8, 4.7, 3.6), 14.5)]),
    ("l8", "L8. Qué falla es, según lo que se ve", [
        ("t", [["Lo que ves", "Causa probable"],
               ["Vo ≈ −1.3 V en +10 mm y ≈ −2.3 V en −10 mm", "<b>M1 al revés</b> (S y D cambiadas)"],
               ["Vo ≈ +2.3 V en −10 mm (nunca negativa)", "M1, W50, W51, RG o X5. Mira SIGNO en 45h"],
               ["Vo siempre negativa, del tamaño de vr", "M1 en corto, o SIGNO siempre en +6 V"],
               ["c1 fija y XF ≈ 0 V", "R11 de 10k en vez de 10M; o R10, W21, W5"],
               ["c2 fija y XF ≈ 0 V", "R13 de 10k en vez de 10M; o R12, W22, W23"],
               ["vr ≈ −2.5 V / ≈ −1.1 V / ≈ +1.1 V", "D4 y D5 al revés / solo D4 / solo D5"],
               ["vr ≈ +5 V que no baja con RV1", "R16 suelta; o RF, RV1, W44"],
               ["vr ≈ 0 con vd bien", "X4, R15, R18, W40, W42 o W43"],
               ["vd ≈ 1.75 V pp y vr ≈ 3.5 V en +10", "R4 suelta"],
               ["vd de varios voltios", "R2 suelta"],
               ["Todo cerca de 0 o pegado a un riel", "Falta TIERRA, +6 V o −6 V: continuidad de la @e1@"],
               ["Signo al revés en todo el recorrido", "Intercambia A y B (3c y 6c)"]], (8, 9), 14.5)]),
    ("l9", "L9. Si funciona: calibrar", [
        ("n", ["Mueve el núcleo hasta que <b>vr sea mínima</b>. Marca ahí <b>x = 0</b>.", "vd (13e), acople AC, 10 mV/div: anota el mínimo (residuo del nulo).",
               "Núcleo a <b>+10 mm</b>: gira RV1 hasta <b>Vo = +2.50 V</b>.", "Núcleo a <b>−10 mm</b>: anota Vo (se espera entre −2.3 y −2.5 V; RV1 no corrige esa diferencia).",
               "Llena la tabla moviendo siempre en el mismo sentido."]),
        ("t", [["x [mm]", "−10", "−8", "−6", "−4", "−2", "0", "+2", "+4", "+6", "+8", "+10"], ["Vo [V]"] + [""] * 11], (2.6,) + (1.3,) * 11),
        ("u", ["Si no llega a 2.5 V con RV1: pon los segundos 47k en serie: RF de 38c a 43c, y los otros 47k parados de 43b a 44b. <b>No cambies solo R17.</b> Si se pasa con RV1 al mínimo: cambia RF por el 20k de repuesto."])]),
    ("l10", "L10. Comparar núcleos", [
        ("p", "Compara en <b>vd (13e)</b>, que está antes de RV1. No toques el generador. Con cada núcleo:"),
        ("n", ["Busca el nulo y anota vd mínima (AC, 10 mV/div).", "Anota vd en +10 mm y en −10 mm desde ese nulo.", "Es mejor el que dé <b>más vd</b>, <b>los dos lados más parecidos</b> y <b>menos residuo</b>."]),
        ("t", [["Núcleo (material, largo y Ø)", "vd nulo [mV pp]", "vd +10 [V pp]", "vd −10 [V pp]"], ["actual", "", "", ""], ["2", "", "", ""], ["3", "", "", ""]], (7, 4, 4, 4)),
        ("u", ["Por cálculo, RV1 admite vd en +10 mm entre ≈ <b>0.65 y 3.3 V pp</b>. Con el núcleo elegido repite L9."])]),
]
