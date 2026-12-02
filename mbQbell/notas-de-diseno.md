# mbQbell — notas de diseño

Lo que no entra en el encabezado de `main.py` porque ocupa flash, y que
conviene saber antes de tocar el código.

## La tabla de pares

| emisor | mensaje | valores | lo atiende | efecto |
|---|---|---|---|---|
| R | `IN` | ronda, lado (`X`/`Y`), bit | A y C si el lado es `X`; B y D si es `Y` | abre la ronda y muestra el bit |
| A, B (al sacudir) | `MED` | ronda, ángulo en grados | sólo R | lo guarda; con los dos ángulos, sortea el par |
| R | `OUT` | ronda, rol (`A`/`B`), bit | sólo el rol nombrado, y sólo si es cuántico | el resultado de su medición, que contesta |
| C, D (al sacudir); A, B (al llegar su `OUT`) | `RES` | ronda, bit | sólo R | lo registra; con el equipo completo, puntúa e imprime |

Las celdas que dicen "no", y dónde se impiden:

- **C y D no miden** (`cuantico = False` en `CAPACIDADES`): sus botones eligen
  un bit, nunca mandan `MED`, ignoran `OUT`, y el árbitro tampoco acepta un
  `MED` que no venga de A o B.
- **A y B no eligen el bit** (`cuantico = True`): sus botones eligen un
  ángulo, y el bit que contestan es el del `OUT`. Un `OUT` que llega antes de
  que sacudan se ignora.
- **Nada sale antes de sacudir, y nada cambia después**: los botones mueven
  `eleccion` mientras `enviado` es falso, y sacudir sin haber elegido no
  manda nada.
- **Nadie más que R pregunta ni entrega qubits**: los jugadores descartan
  todo `IN`/`OUT` cuyo `m.rol` no sea `R`.
- **Sólo los jugadores contestan**: el árbitro acepta `RES` sólo de A, B, C y D.

El banco tiene una verificación por cada una (sección 6 de `prueba.py`).

## La topología: convergencia, con preguntas dirigidas

Es **convergencia** (como mbPerceptron): los cuatro jugadores le hablan al
árbitro, que discrimina por `m.rol`, y los jugadores no se escuchan entre sí.
La bajada, en cambio, viaja **dirigida en el payload** (como el acarreo de
mbContador): `IN` lleva el lado y `OUT` el rol destino, y cada receptor decide
si es para él.

Por eso no hace falta un paquete de estado por turno como en mbSnake: nadie
necesita ver lo que ven los demás. Al contrario, la gracia es que **no** lo
vean.

## Por qué el árbitro hace de fuente del par

Un par entrelazado da resultados correlacionados según la diferencia de
ángulos, P(a = b) = cos²(α − β), sin que ninguna de las dos mitades sepa nada
de la otra. Ninguna simulación clásica puede hacer eso sin comunicación (es
el teorema de Bell), así que algún dispositivo tiene que ver **los dos
ángulos**. Las alternativas que se consideraron:

- **Un quinto rol "fuente".** Hace visible el canal oculto como una caja
  aparte, pero suma un micro:bit por mesa.
- **Alicia "colapsa" y le avisa a Beto.** Es una comunicación directa entre
  compañeros, justo lo que el juego prohíbe.
- **El árbitro**, que es lo que se eligió. Ya conoce `x` e `y`, así que no
  aprende nada nuevo al ver los ángulos, y la discusión "¿podría el árbitro
  hacer trampa?" sale sola.

El sorteo (`sortear_par`) primero tira el resultado de Alicia al 50 % y
después el de Beto, condicionado con cos²(α − β). Las marginales quedan al
50 % hagan lo que hagan los ángulos: no hay señalización, y el banco lo
verifica (sección 4).

A y B le **contestan** al árbitro con `RES` el bit que les dio, aunque el
árbitro ya lo sepa. Así el árbitro puntúa a los dos equipos exactamente de la
misma manera, por lo que dicen los jugadores, y un firmware de Alicia
modificado podría contestar otra cosa, como cualquier jugador.

## Elegir y sacudir

Los botones **eligen** y el sacudón **manda**. Separar las dos cosas permite
arrepentirse, y hace del envío un gesto deliberado: con el botón solo, un
dedo que se apoya mal contesta.

Mientras el jugador elige, la pantalla alterna cada `MS_ALTERNA` su bit con
lo elegido, para que no lo olvide: el clásico ve el dígito a `BRILLO_ELECCION`,
el cuántico ve el ángulo dibujado. Después de sacudir, todo tenue.

Los dibujos muestran **el doble** del ángulo de medición: 0, π/8, −π/8 y π/4
se ven a 0°, 45°, −45° y 90° del eje. Es la convención de la esfera de Bloch,
donde dos mediciones ortogonales (90° en el plano) quedan opuestas, y por eso
"medir a π/4" se ve como un ángulo recto. Vale como pregunta para la clase.
`DIBUJOS` está indexado por el ángulo en grados: si se cambia `ANGULOS` por
uno que no tiene dibujo, la pantalla muestra 0 o 1 según el botón.

Que el equipo cuántico tenga que **elegir** el ángulo hace que la estrategia
sea de los jugadores, igual que en el clásico. El entrelazamiento no gana
solo: eligiendo siempre el botón A, sin mirar el bit, el equipo gana
0,75·cos²(π/8) + 0,25·sin²(π/8) ≈ 68 %, menos que la estrategia clásica
constante.

## Detalles que no se ven leyendo el código

**`packed=True` en todos los envíos.** Sin `packed`, mbml separa los
argumentos con `:` y `receive()` entrega **sólo el primero**: `ronda`. Con
`packed=True` viajan separados con comas y llegan como lista.

**Los ángulos viajan en grados como texto** (`'22.5'`, `'-22.5'`). `float()`
acepta `'nan'` y `'inf'`; el `-360 <= v <= 360` los descarta a los dos, porque
`nan` no pasa ninguna comparación.

**La ronda arranca al azar en el árbitro.** Los jugadores ignoran un `IN` con
el número de la ronda que ya tienen (así los tres reenvíos se atienden una
vez). Si el árbitro se reiniciara y volviera a contar desde el mismo número,
los jugadores ignorarían su primera ronda. Los jugadores arrancan en −1, que
no es ninguna ronda.

**Idempotencia en lugar de acuse de recibo.** Cada mensaje sale `REENVIOS`
veces con el mismo número de ronda, y cada receptor lo atiende una sola vez.
Con un 30 % de paquetes perdidos, cada equipo cierra igual alrededor del
80 % de las rondas (banco, sección 16).

**Una ronda nueva descarta la anterior.** Si un equipo había contestado a
medias, se avisa por la consola serie y no cuenta. Un equipo que no llegó a
sacudir ninguno de los dos no aparece: puede ser que no esté jugando.

**Las cadencias son para personas.** Leer el bit, elegir y sacudir lleva
unos segundos: la automática rápida es de 4 s, y por debajo de eso se apura a
los jugadores. Con rondas humanas, una mesa junta pocas rondas por clase, y
30 rondas tienen un error de ±7 %. Por eso el README propone sumar los
puntajes de todas las mesas.

**Sin logo: la configuración se ve con el cable.** Una primera versión
mostraba rol y grupo al tocar el logo. En las micro:bits físicas el logo
táctil daba falsos positivos y la pantalla quedaba mostrando rol y grupo todo
el tiempo (en el emulador no pasaba). Se sacó `pin_logo` por completo y el
framework (`microbitml` 1.1.0) pasó a leer Pin1 como entrada **digital con
pull-up**: mientras el cable a GND está puesto, `config_rg()` alterna rol y
grupo en la pantalla, A y B los cambian, y al sacarlo graba en flash una sola
vez, después de 100 ms de pin en alto para filtrar el rebote del contacto.

`main.py` nunca lee el pin directamente: pregunta `config.en_config(pin1)`.
Si alguna parte del programa llamara `pin1.is_touched()`, el pin cambiaría de
modo, perdería el pull-up y `read_digital()` leería 0 para siempre: el equipo
quedaría trabado en configuración. `en_config()` vuelve a poner el pull-up en
cada lectura.

Como `config_rg()` usa la pantalla, `atender_config()` invalida
`e['mostrando']` al volver, haya cambiado algo o no: si no, la pantalla
quedaría apagada hasta el próximo cambio de la actividad.

**El graficador es el de Mu, no el de Thonny.** Cada novedad imprime la
línea de la ronda, la tupla `(cuantico, clasico)` y una raya. Mu dibuja sólo
las tuplas e ignora el resto. Thonny, en cambio, une un punto con el
siguiente sólo si las dos líneas son **consecutivas** y tienen el mismo texto
fuera de los números (`extract_series_segments` en `thonny/shell.py`). Con la
línea de la ronda en el medio no dibuja nada: se probó pasando la consola del
banco por su código, y dio 0 segmentos. Para usar Thonny habría que imprimir
sólo la línea de porcentajes, y se perdería el relato de la ronda.

**Dos árbitros en un grupo.** Se detectan cuando uno oye un `IN` u `OUT` de
otro `R` de su grupo, o sea al arrancar una ronda: recién cargados, cinco
árbitros quietos no se ven entre sí.

## Lo que midió el banco

Con la semilla del banco, jugadores simulados que eligen según su bit y
1500 rondas:

| caso | gana |
|---|---|
| total | ≈ 86 % (teórico 85,4 %, ±2,7 a 3σ) |
| cada uno de los cuatro (x, y) | entre 84 % y 88 % |
| siempre botón A, sin mirar el bit | ≈ 64 % de 800 (teórico 67,7 %) |
| `ANGULOS` todos en 0 | ≈ 73 % de 800, el 75 % clásico |
| clásico, siempre 0 | ≈ 77 % de 400 |

Con un 30 % de paquetes perdidos, de 100 rondas cierran unas 80 del equipo
cuántico y 90 del clásico: el cuántico necesita tres idas y vueltas (`MED`,
`OUT`, `RES`) y el clásico una.
