# El banco de pruebas

Una actividad que no se probó en la PC no está lista para un aula: en el aula
el síntoma es "no funciona" dicho por veinte personas a la vez, y no hay
depurador.

El banco simula `microbit`, `radio` y `machine`, corre varios dispositivos en
un mismo proceso con un **reloj falso**, y los hace hablar por un bus de radio
falso. Eso lo hace determinista y rapidísimo: 400 turnos de actividad tardan
milisegundos.

## Cómo se arma

Copiá `assets/banco/` a `<actividad>/banco/`. Los tres simuladores
(`microbit.py`, `radio.py`, `machine.py`) sirven **tal cual** para cualquier
actividad. `dispositivos.py` toma el nombre de la carpeta de la actividad de
una constante al principio: cambiala y listo.

Después escribí `prueba.py` con las verificaciones de tu dinámica. El patrón:

```python
ok(cond, 'qué se verificó, con el valor medido')
```

Imprimir el valor medido en el mensaje, no sólo si pasó, hace que una falla te
diga qué pasó en vez de obligarte a instrumentar de nuevo.

`prueba.py` devuelve 0 si todo pasa y 1 si algo falla, así que sirve para CI.

## Correrlo en los dos modos

```
python3 <actividad>/banco/prueba.py            # los fuentes maestros
python3 <actividad>/banco/prueba.py --flash    # el par minificado de flash/
```

Son **dos archivos distintos** y el que llega al micro:bit es el segundo. Un
recortador de comentarios puede romper código (docstrings que eran la única
sentencia de una función, por ejemplo), así que vale la pena verificar los dos.

## Cómo funciona el truco

El banco **corta el `while True:` final** de `main.py` y ejecuta el resto en
un diccionario propio por dispositivo, con `exec`. Así conviven varios en un
proceso, cada uno con su estado, y el banco les corre el planificador él
mismo.

Eso tiene un precio que hay que tener presente: **la cuenta del planificador
está duplicada** en `correr()`. Si cambia en `main.py`, hay que cambiarla acá.
`dispositivos.py` aborta con un mensaje claro si no reconoce el loop, para que
el error no sea silencioso.

## Lo que el arnés te da

- `preparar(usar_flash)` carga el fuente y deja los simuladores en su lugar.
- `crear(cabeza, nombre, rol, grupo=1, **ajustes)` arma un dispositivo.
  En `ajustes` van constantes del módulo a pisar, que es lo que hace posible
  barrer configuraciones sin editar `main.py`.
- `correr(devs, ms)` adelanta el reloj y les corre el planificador.
- `reiniciar_bus()` deja reloj y buzones limpios para el próximo escenario.

Y de los simuladores, lo que no existe en el hardware y usás para provocar:

- `button_a.apretar(dev, en=None)`, `button_b.apretar(dev, en=None)`: `en`
  programa la pulsación para un momento del reloj, que es la única forma de
  apretar mientras `config_rg()` bloquea
- `accelerometer.sacudir(dev)`
- `pin1.tocar(dev, desde=None, hasta=None)` / `pin1.soltar(dev)`: el cable a
  GND como intervalo del reloj. Dos intervalos con un hueco corto simulan un
  rebote. El pin imita al hardware: `is_touched()` le saca el pull-up, y un
  `read_digital()` sin `set_pull()` lee 0
- `display.cuadro(dev)` devuelve `(pixeles, imagen)` de ese dispositivo, y
  `display.historial[dev]` todo lo que mostró, con su hora

## Qué verificar en cualquier topología

- **El presupuesto de radio.** Que ningún payload pase de 64 bytes. El
  simulador de radio ya lo afirma solo; alcanza con reportar el máximo visto.
- **Que la cola no desborde.** El simulador afirma que ningún buzón pase de 10
  mensajes sin leer. Si falla, el loop no está drenando a tiempo.
- **Que cada rol sólo pueda lo suyo.** Por cada celda de la tabla de pares que
  dice "no": apretar ese botón o mandar ese mensaje y verificar que **no** pasa
  nada. Es la mitad de las verificaciones y la que más bugs encuentra.
- **Que grupos distintos no se pisen.** Dos dispositivos en grupos distintos,
  correr, y verificar que ninguno vio nada del otro.
- **Config heredada de otra actividad.** Poner un rol que no existe y verificar
  que vuelve a `roles[0]` en vez de quedar mudo.
- **El cable de Pin1.** Programar el cable y las pulsaciones con el reloj y
  verificar con `display.historial` que rol y grupo se alternen, que A y B los
  cambien, que un rebote corto no corte, que se grabe **una** vez al soltar, y
  que la actividad **recupere** la pantalla. Lo último es lo que se rompe si
  te olvidás de invalidar el caché de dibujo. mbQbell tiene la prueba entera
  (sección 12 de su `prueba.py`).
- **Una corrida larga al azar.** Cientos de turnos apretando botones al azar,
  con aserciones de invariantes (rangos, no negativos). Busca cuelgues,
  excepciones y desbordes, no comportamiento.

## Qué verificar según la topología

**Autoridad + espejo:** que los estados coincidan en todos los dispositivos;
que una intención repetida N veces se aplique **una**; que el final llegue por
radio y se vea; que dos autoridades en el mismo grupo se detecten.

**Cadena:** que el acarreo lo atienda **sólo** el rol nombrado; que el último
de la cadena haga lo que tenga que hacer al no tener sucesor.

**Convergencia:** que el receptor discrimine bien por `mensaje.rol`; qué pasa
con entradas incompletas; que el estado persistente sobreviva un cambio de
configuración.

**Difusión:** que todos los receptores terminen mostrando lo mismo; que lo
recibido caduque cuando tiene que caducar; que el receptor vuelva a su estado
de respaldo; y **una batería de basura** contra el validador: filas de más, de
menos, cortas, largas, con letras, con espacios, con el separador adentro, y
vacío. Esa batería es la que más vale en esta topología.

**Estrella con concentrador:** que el concentrador oiga **todos** los grupos
(`full=True`); que lo que escribe a la consola serie sea parseable del otro
lado.

## Barridos de balance, si la actividad los pide

Si la actividad tiene tensión entre roles y constantes que la gobiernan, el
banco también puede **medir** en vez de opinar: correr N partidas con
jugadores simulados por cada combinación de constantes y ver quién gana.

`assets/banco/dispositivos.py` trae `crear(..., CONSTANTE=valor)` para pisar
constantes del módulo sin editar el archivo, que es lo que hace posible el
barrido.

Dos cosas que aprendimos haciendo esto en mbSnake:

- **Un paso del bucle de simulación tiene que valer un turno de la actividad**,
  tomando la duración del propio `main.py`. Si se desfasa, el jugador simulado
  aprieta botones a destiempo y el balance medido no es el del juego.
- **Los jugadores simulados ven todo**, incluso lo que un jugador humano no
  vería. Si la actividad esconde información a un rol, el balance medido lo
  favorece más de lo que se verá en el aula. Decilo cuando reportes números.

## Lo que el banco encontró en mbSnake

Para que se entienda qué clase de cosas aparecen, y por qué conviene armarlo
antes de ir al aula:

- Una victoria que era **código muerto**: la función que buscaba una celda
  libre se llamaba cuando la cola todavía no había crecido, así que nunca
  devolvía "no hay lugar".
- Un rol que **no podía ganar**: 0 de 120 partidas. El mecanismo que lo
  arreglaba no se le ocurre a nadie leyendo el código.
- Un **off-by-one**: el turno en que comía también contaba como turno sin
  comer.
- Dos constantes que **se multiplicaban** sin que ninguna de las dos pareciera
  sospechosa por separado: el destello del puntaje tapaba un tercio de la
  partida.

Y confirmó una afirmación que estaba escrita como corazonada en un comentario.
Esa clase de verificación es barata y evita que el repo acumule folklore.
