# Contrato de microbitml.py

Todo lo de acá sale de leer `microbitml.py`. Si el módulo cambia, esto queda
viejo: verificá contra el archivo antes de confiar en un detalle fino.

## Radio

```python
radio = mbml.Radio(activity='snake', channel=0)
radio.configure(group=3, role='D', channel=None)
radio.send(nombre, *args, device_id=False, packed=False, CMD=True)
msg = radio.receive(filter=None, full=False)
```

**`__init__(activity, channel=0)`**
- `activity` se trunca a 5 caracteres (`activity[:5]`).
- `device_id` sale de `machine.unique_id()` en hexa: **16 caracteres**.
- Configura la radio con `power=6, length=64, queue=10`.

**`configure(group, role, channel=None)`**
- Guarda los dos como **cadena**, no como número.
- Sólo reconfigura la radio si el canal cambió, así que llamarla seguido es
  barato.

**`send(name, *args, device_id=False, packed=False, CMD=True)`**

Arma, con `CMD=True`:

```
act:NOMBRE_GR:grupo:rol:arg1:arg2          # device_id=False
act:NOMBRE_DGR:devID:grupo:rol:arg1:arg2   # device_id=True
```

- `packed=True` junta todos los args (o una lista/tupla única) en **un solo
  campo** separado por comas. Es lo que conviene cuando son varios valores del
  mismo tipo, porque `receive()` los devuelve ya separados.
- `CMD=False` manda el string crudo, sin encabezado. Es para hablar con una PC
  por la consola serie, como hace el concentrador de mbClassquiz.

**`receive(filter=None, full=False)`** devuelve un `Message`.
- `filter` acepta un nombre o una lista de nombres.
- Descarta otra actividad, **salvo** que este nodo sea `grupo == '0'` y
  `rol == 'A'`: ese es el pasaje para un nodo docente que escucha todo.
- Descarta otro grupo, salvo `full=True`. El grupo `0` pasa siempre.

## Message

```python
msg.valid      # False si no había nada, o si se descartó
msg.act        # la actividad del paquete
msg.name       # el nombre sin el sufijo _GR / _DGR
msg.devID      # sólo si vino con device_id=True
msg.grp        # entero si se pudo convertir
msg.rol        # el rol del emisor: así se discrimina en la convergencia
msg.valores    # SIEMPRE lista de CADENAS
```

## ConfigManager

```python
config = mbml.ConfigManager(config_file='config.cfg', roles=None,
                            grupos_max=9, grupos_min=1, extra_fields=None)
config.load() / config.save()
config.get(clave) / config.set(clave, valor)
config.next_role() / config.next_group()
config.en_config(pin1)
config.config_rg(pin1, button_a, button_b, callback=None, ms=700, rebote=100)
```

- El diccionario interno arranca en `{'role': roles[0], 'grupo': grupos_min}`
  más lo que venga en `extra_fields`.
- `load()` y `save()` leen y escriben un archivo de líneas `clave=valor` en el
  sistema de archivos del micro:bit.
- `en_config(pin1)` dice si el cable de Pin1 está a GND. Lee el pin como
  **digital con pull-up** y vuelve a poner el pull-up en cada lectura. Es la
  única forma de preguntarlo: ver la trampa 11.
- `config_rg()` es el modo configuración: mientras Pin1 esté a GND, la
  pantalla alterna rol y grupo cada `ms`, A avanza el rol y B el grupo (y lo
  nuevo se muestra enseguida), y lo apretado **antes** del cable no cuenta.
  Al sacar el cable, después de `rebote` ms de pin en alto, borra la pantalla,
  **graba una sola vez** si algo cambió y devuelve `True`. Ahí hay que volver
  a llamar a `radio.configure(...)`. El `callback`, si lo hay, se llama
  después de cada cambio; ya no hace falta para mostrar rol y grupo.
  Así desde `microbitml@1.1.0`; en 1.0.0 leía `is_touched()` y grababa con
  cada botón.

## Once trampas

**1. El `Message` es un objeto reusado.** `receive()` devuelve siempre
`self._resultado`. No guardes la referencia entre iteraciones: copiá los
campos que te importen.

**2. `valid=False` es ambiguo.** Significa "no había paquete" y también "había
uno y lo descarté por actividad o grupo ajenos". Drenar con `while msg.valid`
corta al primer paquete de otra mesa y deja los propios en la cola. Drenar
acotado:

```python
for _ in range(PROFUNDIDAD_COLA):      # 10, el queue= de mbml
    m = radio.receive()
    if not m.valid:
        continue                        # continue, NO break
    ...
```

**3. 64 bytes para todo el payload.** Incluye la actividad, el nombre, el
sufijo, el grupo, el rol y los separadores. Con `device_id=True` se van 16
caracteres sólo en el ID. Verificalo en el banco con una aserción, porque el
hardware lo trunca en silencio.

**4. Un paquete por llamada.** `receive()` saca uno solo. Con `queue=10`, si
el loop no drena seguido, se pierden paquetes sin aviso.

**5. `valores` son cadenas.** El `int()` lo hace la actividad.

**6. `config.set()` sólo escribe claves que ya existen.** Todo estado
persistente tiene que declararse en `extra_fields`, como el `{'valor': 0}` del
perceptrón.

**7. El rol heredado de otra actividad.** `config.cfg` sobrevive en flash. Si
viene un rol que esta actividad no tiene, validalo y volvé a `roles[0]`.

**8. Grupo 0 y rol A son especiales.** Es el pasaje del nodo docente. Un
dispositivo normal nunca va en grupo 0.

**9. Los dos puntos son el separador de campos, y se cuelan.** Cualquier
dato que lleve `:` adentro rompe el parseo: mbml hace `payload.split(':')` y
entrega **sólo el primer pedazo**. La que muerde seguro es una cadena de
`Image()`, que separa filas con `:`, y de las cinco filas llega una:

```python
# mal: de 5 filas llega 1
radio.send("IMG", '09090:09090:00000:90009:09990')

# bien: viaja con comas y mbml devuelve las filas ya separadas en valores
radio.send("IMG", imagen.replace(':', ','), packed=True)
```

Es la mejor razón para usar `packed=True`: `receive()` hace el `split(',')`
del otro lado. Si el dato puede traer comas **y** dos puntos, codificalo
(hexa, base64 casero) antes de mandarlo.

**10. `config_rg()` bloquea** mientras el cable de Pin1 esté puesto. Es la
única excepción razonable a la regla de no bloquear: el que configura no está
jugando. Pero si el que configura es la autoridad, congela la actividad de
todos. Y como usa la pantalla, al volver hay que redibujar.

**11. No leas pin1 directamente, ni toques el logo.** `pin1.is_touched()`
cambia el pin a modo táctil y le saca el pull-up: el próximo `read_digital()`
lo configura con `PULL_DOWN` y lee 0 para siempre. Preguntá con
`config.en_config(pin1)`. El logo táctil (`pin_logo`) da falsos positivos en
las micro:bits físicas, aunque en el emulador ande bien: no lo uses.

## Dos convenciones que conviven

El canal de radio y el grupo resuelven lo mismo de dos maneras:

- **`channel=0` y grupo lógico** (mbSnake, mbContador, mbClassquiz): todo el
  aula comparte el canal y mbml filtra por grupo. Permite un nodo docente que
  escucha todo con `full=True`.
- **`channel=grupo`** (mbPerceptron): aislamiento en radiofrecuencia. Menos
  interferencia entre mesas, pero ningún nodo puede escuchar todo.

Elegí la primera salvo que te sobren mesas y te falte aire en el canal.

## Lo que el port de MicroPython para micro:bit NO tiene

Verificado contra la documentación del firmware de python.microbit.org:

- **No hay `machine.Timer`** ni ninguna forma de registrar un callback
  periódico desde Python. `machine` sólo trae `unique_id`, `reset`, `freq`,
  `disable_irq`, `enable_irq`, `time_pulse_us` y `mem8/16/32`.
- **No hay `micropython.schedule()`.**
- **No hay callbacks de botón ni de radio.** Todo es sondeo.
- **No hay hilos.**

Por eso el planificador es cooperativo, y por eso no hace falta sincronizar
nada. Lo que sí hay, y conviene aprovechar, es que el driver de radio encola
en segundo plano (`queue=10`) y que `was_pressed()` y `was_gesture()` latchean
el evento entre sondeos.

Para el reloj, `running_time()` es mejor que `utime.ticks_ms()` en un programa
de enseñanza: devuelve milisegundos desde el encendido como entero de
precisión arbitraria, así que se puede restar directo. `ticks_ms()` da la
vuelta y obliga a `ticks_diff()`.

## Qué bloquea y con qué reemplazarlo

| Bloquea | Cuánto | En su lugar |
|---|---|---|
| `sleep(ms)` | lo que le pidas | una tarea con su cadencia en el planificador |
| `display.scroll(texto)` | segundos | `display.show(Image...)` estático |
| `display.show('AB')` | 400 ms por carácter | una sola `Image`, o `wait=False` |
| `display.show('A')` | 400 ms | una `Image` dibujada a mano |
| `while boton.is_pressed()` | hasta que suelten | latchear con `was_pressed()` |

`display.show(Image)` con **una** imagen no bloquea, y `set_pixel` tampoco.
