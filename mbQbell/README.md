🌐 [English](README.en.md)

# mbQbell — El juego CHSH: equipo clásico contra equipo cuántico

Actividad para BBC micro:bit basada en la biblioteca [microbitML](https://github.com/fundacion-sadosky/microbitML).

Juego que demuestra propiedades cuánticas como la no-localidad y el entrelazamiento.
Dos equipos juegan **el mismo juego al mismo tiempo**: uno contesta un bit con los botones, y el otro elige con los botones el ángulo con que mide un par de qubits entrelazados (simulado). Con cientos de rondas aparece una diferencia que ninguna estrategia clásica puede alcanzar: **75 % contra 85 %**. Es una demostración lúdica de la desigualdad de Bell.
Para una explicación sin estudios previos de Mecánica Cuántica se puede [recurrir a este artículo](https://medium.com/@galihlprakoso/quantum-computing-how-to-intuitively-understand-the-chsh-game-a9212ca6893b), y para un apunte detallado, se puede estudiar este [otro de IBM Quantum](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/chsh-game).

---

## ¿Qué práctica aplica esta actividad?

-  **Computación cuántica**: el entrelazamiento, la medición en una base rotada y por qué el par no sirve para mandar mensajes.
- **Lógica booleana**: la regla del juego es `x AND y == a XOR b`.
- **Estrategia y probabilidad**: por qué ninguna estrategia clásica, determinista o al azar, gana más del 75 % de las rondas.
- **Frecuencia y error estadístico**: cuántas rondas hacen falta para distinguir 75 % de 85 %
- **Sistemas distribuidos**: la radio es difusión, y la privacidad de cada jugador la sostiene el código, no el medio.

---

## ¿Cuántos micro:bits se necesitan?

**5 por grupo**. Con 3 se puede jugar con un solo equipo: árbitro + Alicia + Beto, o árbitro + Carla + Daniel.

| Rol | Quién                       | Recibe | Contesta                                                                                        |
| --- | --------------------------- | ------ | ----------------------------------------------------------------------------------------------- |
| R   | **Árbitro**                 | —      | Sortea `x` e `y`, hace de fuente del par entrelazado, puntúa y cuenta todo por la consola serie |
| A   | **Alicia**, equipo cuántico | `x`    | Elige el ángulo de medición: botón A = 0, botón B = π/4. Sacude y mide.       |
| B   | **Beto**, equipo cuántico   | `y`    | Elige el ángulo de medición: botón A = π/8, botón B = −π/8. Sacude y mide                       |
| C   | **Carla**, equipo clásico   | `x`    | Elige el bit: botón A = 0, botón B = 1. Sacude y contesta                                       |
| D   | **Daniel**, equipo clásico  | `y`    | Elige el bit: botón A = 0, botón B = 1. Sacude y contesta                                       |

Todos los micro:bits ejecutan el *mismo programa* (`main.py`). Lo único que los diferencia es el rol configurado en cada uno.



| Opciones para cada integrante | Botón A | Botón B  |
|---|---|---|
| *Alicia* (ángulo en que mide su qubit)| ![](README.d/cuantico-Alicia-botonA.png) | ![](README.d/cuantico-Alicia-botonB.png)  |                  
| *Beto* (ángulo en que mide su qubit)| ![](README.d/cuantico-Beto-botonA.png) | ![](README.d/cuantico-Beto-botonB.png)  |                  
| *Carla* (fija su bit) | 0 | 1 |
| *Daniel* (fija su bit) | 0 | 1 |


---

## Las reglas

1. **Antes del juego**, cada equipo puede ponerse de acuerdo en una estrategia.
2. **En cada ronda** el árbitro sortea dos bits al azar: `x`, que les llega a Alicia y a Carla, e `y`, que les llega a Beto y a Daniel. Desde que llega la pregunta hasta que contestan, **los compañeros no se hablan**.
3. Cada jugador contesta un bit: Alicia `a`, Beto `b`, Carla `c` y Daniel `d`. En el equipo clásico, el bit lo elige el jugador. En el cuántico, el jugador elige el ángulo y el bit sale de medir su qubit.
4. El equipo **gana la ronda** si `x AND y == a XOR b`, o sea:

| x | y | x AND y | ganan si… |
|---|---|---------|-----------|
| 0 | 0 | 0 | contestan **igual** |
| 0 | 1 | 0 | contestan **igual** |
| 1 | 0 | 0 | contestan **igual** |
| 1 | 1 | 1 | contestan **distinto** |

### Estrategias para cada equipo

Contestar siempre lo mismo gana 3 de 4 casos: 75 %. **Ninguna** estrategia clásica gana más. El equipo cuántico llega a cos²(π/8) ≈ 85,4 % si cada uno elige **el botón A cuando su bit es 0 y el B cuando es 1**. Esa estrategia la tienen que encontrar ellos: si eligen sin mirar el bit, ganan menos que el equipo clásico.

---

## Cómo usar la actividad

### 1. Cargar el programa

Cargá [`main.py`](main.py), de esta carpeta, y [`microbitml.py`](../microbitml.py), de la raíz del repo, en el [editor oficial](https://python.microbit.org/v/3) y descargá el `.hex` a cada micro:bit. También es posible bajar a cada micro:bit el [`mbQbell.hex`](mbQbell.hex) ya provisto en esta carpeta.

Si el editor da el error "No hay espacio de almacenamiento", pasá el contenido de `main.py` por un "minificador de código" como https://python-minifier.com/

**El código no es compatible con MakeCode.**

### 2. Configurar rol y grupo en cada micro:bit

Recién cargado, cada micro:bit es árbitro (`R`) del grupo 1. **Para entrar al modo configuración:** conectá el Pin1 a GND con un cable. Mientras el cable esté puesto, la pantalla alterna el rol y el grupo actuales, y los botones los cambian:

| Acción | Efecto |
|--------|--------|
| Pin1 a GND, sin botones | Muestra el rol y el grupo actuales, alternados |
| Pin1 + Botón A | Cambia al siguiente rol (R → A → B → C → D → R) |
| Pin1 + Botón B | Cambia al siguiente grupo (1 → 2 … 9) |
| Sacar el cable | Graba la configuración en el micro:bit, si cambió, y vuelve a la actividad |

Para ver cómo está configurado un micro:bit alcanza con poner el cable y sacarlo sin apretar nada. Esta actividad no usa el logo.

Si dos árbitros quedan en el mismo grupo, al arrancar una ronda el otro muestra una **cara confundida**: hay que reconfigurar uno.

### 3. Jugar

**El árbitro** (conviene que esté conectado por USB a una computadora):

| Acción | Efecto |
|--------|--------|
| Botón A | Una ronda nueva |
| Botón B | Cambia la cadencia: manual → automática lenta (una ronda cada 8 s) → automática rápida (cada 4 s) |
| Sacudir | Pone el puntaje a cero |

Su pantalla muestra **dos barras** que crecen de abajo hacia arriba, de a 10 %: las columnas de la izquierda son el equipo cuántico y las de la derecha, el clásico. **El 85 % llega a la fila de arriba y el 75 % no.** En la columna del medio, el LED de arriba indica la cadencia (apagado manual, tenue lenta, brillante rápida) y el de abajo, que hay una ronda esperando respuestas.

**Los jugadores** ven una **cara dormida** hasta la primera ronda. Después:

1. Ven **brillante** el bit que les tocó.
2. Eligen con los botones, y pueden cambiar de idea. Mientras tanto la pantalla **alterna** su bit con lo elegido: Carla y Daniel ven el 0 o el 1 a media luz, y Alicia y Beto ven el ángulo dibujado.
3. **Sacuden** para mandar. A partir de ahí la elección es firme. Ven **tenue** el bit que contestaron, que en el equipo cuántico es el resultado de la medición.

Los ángulos se dibujan con la columna de la izquierda (o la de la derecha) como eje y una línea como medición:

```
 0            π/8          −π/8         π/4
 #....        #...#        #...#        #....
 #....        #..#.        .#..#        #....
 #....        #.#..        ..#.#        #....
 #....        ##...        ...##        #....
 #....        #....        ....#        #####
```

El dibujo muestra **el doble** del ángulo (0°, 45°, −45° y 90°), como en la esfera de Bloch: dos mediciones ortogonales, que en el plano están a 90°, ahí quedan enfrentadas.

**La consola serie del árbitro** (en el editor web, "Mostrar serie") cuenta cada ronda:

```
ronda 412 : referee_envia(x=1,y=1) -> equipo_cuantico_responde(1,0) -> (gana, eficiencia 87/101 es 86% angulos 45.0 -22.5)
(86, 74)
--------------------------------------------------------------------------------
ronda 412 : referee_envia(x=1,y=1) -> equipo_clasico_responde(0,0) -> (pierde, eficiencia 74/100 es 74%)
(86, 74)
--------------------------------------------------------------------------------
```

Las líneas entre paréntesis son los dos porcentajes. El graficador de [Mu](https://codewith.mu/) las dibuja como dos curvas que se separan, e ignora las demás líneas. El de Thonny no sirve acá: sólo une líneas consecutivas con el mismo texto. Si un equipo deja una ronda a medias, dice `incompleta: no cuenta`.

### Una secuencia posible para la clase

1. **Sólo clásico, en manual.** Carla y Daniel acuerdan una estrategia y juegan unas 20 rondas. ¿Alguien encuentra una que gane siempre?
2. **Prueben todas.** Hay 16 estrategias deterministas (cada jugador elige qué contestar ante 0 y ante 1). Ninguna gana los cuatro casos.
3. **El equipo cuántico, sin pistas.** Alicia y Beto tienen que descubrir qué botón conviene según su bit. ¿Qué pasa si eligen siempre el mismo?
4. **Los dos a la vez, en automática**, para comparar con las mismas preguntas.
5. **Juntar las mesas.** Con 30 rondas por grupo, el error de cada mesa es de unos ±7 %. Sumando los puntajes de todos los grupos del aula, 75 y 85 se separan con claridad.

---

## Qué discutir después

- **¿Por qué ninguna estrategia clásica pasa del 75 %?** Las deterministas son 16 y se pueden revisar todas. Una estrategia al azar es un sorteo entre deterministas, así que tampoco puede superar a la mejor de ellas.
- **¿Alicia se entera del bit de Beto?** No. Alicia sola saca 0 o 1 mitad y mitad, haga Beto lo que haga. Lo que cambia con los ángulos es **cuánto coinciden**, y eso sólo se ve al juntar los dos resultados. Por eso el par no sirve para mandar mensajes.
- **¿Dónde está la trampa de esta simulación?** Para sortear el par, el árbitro necesita **los dos ángulos**: hay un canal oculto entre Alicia y Beto que pasa por él. El teorema de Bell dice que no se puede evitar: **ninguna simulación clásica sin comunicación llega al 85 %**. Un par entrelazado de verdad sí llega, sin ningún canal. Eso es lo que tiene de raro la física cuántica, y es justo lo que un micro:bit no puede imitar.
- **¿Podría el árbitro hacer trampa y darle al equipo cuántico el 100 %?** En el código, sí: conoce `x` e `y`. La física no lo permite, porque el máximo cuántico es cos²(π/8) (la cota de Tsirelson). Que el juego "cuántico" no gane siempre es una pista de que no hay mensajes escondidos.
- **La radio es difusión.** El paquete con el bit de Daniel también le llega al micro:bit de Carla, que lo ignora porque el código se lo indica. ¿Qué pasaría si no lo ignorara? El equipo clásico ganaría siempre, haciendo la misma trampa que hace el árbitro con los ángulos.
- **El par solo no alcanza.** Si Alicia y Beto eligen siempre el botón A, ganan alrededor del 68 %: peor que contestar siempre 0. El entrelazamiento sólo ayuda con la estrategia correcta, que usa el bit para **elegir cómo medir**, no para decidir qué contestar.
- **¿Cuántas rondas hacen falta?** El error de una proporción es más o menos √(p(1−p)/n): con 100 rondas, ±4 %. 75 y 85 recién se distinguen con claridad a partir de unas 100 rondas.
- **Mover los ángulos.** Con `ANGULOS` todos en 0, Alicia y Beto contestan siempre igual y vuelven al 75 %. Un ángulo que no tiene dibujo se muestra como 0 o 1, según el botón. ¿Hay ángulos mejores que los del programa?

---

## Parámetros configurables en el código

Al principio de [`main.py`](main.py).

```python
ANGULOS = {'A': (0.0, 45.0),    # Alicia: ángulo en grados con botón A, con B
           'B': (22.5, -22.5)}  # Beto: con botón A, con B
CADENCIAS = (None, 8000, 4000)  # ms entre rondas automáticas; None = manual
REENVIOS = 3                    # cada mensaje sale 3 veces, por si se pierde
MS_ALTERNA = 600                # el bit y lo elegido se alternan cada 600 ms
BRILLO_ELECCION = 5             # brillo de lo elegido, antes de sacudir
BRILLO_RESPUESTA = 3            # brillo de la respuesta, ya mandada
```

---

## Estructura de archivos

```
mbQbell/
├── main.py                            ← Programa maestro
├── mbQbell.hex                        ← Compilado, listo para bajar a todas las micro:bit
├── notas-de-diseno.md                 ← Por qué está hecho así: mensajes, topología, simulación
├── pantallas.py-main.py               ← Programa accesorio: muestra los dibujos de los ángulos
├── mbQbell-pantallas-classroom.html   ← El mismo programa accesorio, guardado desde micro:bit classroom
└── README.md
```

---

## Créditos

La lectura del juego CHSH como ángulos en un círculo sigue el artículo de Galih Laras Prakoso, [*Quantum Computing: How to Intuitively Understand The CHSH Game*](https://medium.com/@galihlprakoso/quantum-computing-how-to-intuitively-understand-the-chsh-game-a9212ca6893b) (Medium, 2024).

---
Licencia GPLv3
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
