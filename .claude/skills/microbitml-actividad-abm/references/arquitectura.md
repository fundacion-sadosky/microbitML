# Las cuatro topologías, con el código

La tabla de pares emisor/receptor decide cuál usar. Lo que sigue es qué hay
que resolver en cada una y cómo se resolvió en el repo.

## Patrones comunes a todas

### Tabla de capacidades por rol

La asimetría entre roles va en **datos**, no desparramada en `if`s por todo el
programa. Así se lee de un vistazo quién puede qué, y agregar un rol es
agregar una fila.

```python
ROLES = ['S', 'D', 'I', 'M']    # el primero es el que queda al flashear

#                autoridad  gira_local  acepta_giros  envia_giros  manzana
CAPACIDADES = {
    'S':        (True,      True,       False,        False,       False),
    'D':        (False,     False,      False,        True,        False),
    'I':        (False,     False,      False,        True,        False),
    'M':        (True,      False,      True,         False,       True),
}
```

Y se vuelca a un diccionario `yo` cuando se aplica la configuración, para que
cambiar de rol en caliente funcione sin reiniciar:

```python
def aplicar_config():
    rol = config.get('role')
    if rol not in ROLES:            # config heredada de otra actividad
        rol = ROLES[0]
        config.set('role', rol)
        config.save()
    (yo['autoridad'], yo['gira_local'], ...) = CAPACIDADES[rol]
    radio.configure(group=config.get('grupo'), role=rol)
```

### Planificador cooperativo multi-tasa

Una tabla de tareas con su período. Ninguna bloquea, así que todas llegan a
horario.

```python
tareas = [[MS_RADIO,    bombear_radio,   0],
          [MS_ENTRADAS, leer_entradas,   0],
          [MS_CONFIG,   atender_config,  0],
          [MS_TURNO,    paso_del_juego,  0],
          [MS_PANTALLA, renderizar,      0]]

while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora        # venía muy atrasada: resincroniza
            tarea[1](juego)
```

Dos detalles que no son cosméticos:

- **`tarea[2] += tarea[0]`, no `= ahora`.** Reasignar acumula deriva y el
  reloj de la actividad se atrasa de a poco. Sumar el período lo mantiene
  honesto. El resincronizado evita que, tras un atraso grande, el planificador
  intente recuperar ejecutando la tarea varias veces seguidas.
- **El orden de la tabla importa.** Drenar radio → leer entradas → simular →
  dibujar, para que un paquete que llegó en esta pasada se vea en esta pasada.

Cadencias razonables: radio 20 ms, entradas 50 ms, configuración 200 ms,
pantalla 100 ms, y el turno de la actividad lo que pida la dinámica.

### Los botones son recurso compartido

Con el cable de Pin1 a GND son configuración; sin cable, son la actividad. El
gate lo pone `config_rg()`, pero la tarea de entradas tiene que abstenerse o
se come el evento antes:

```python
def leer_entradas(j):
    if config.en_config(pin1):
        return          # los botones son de atender_config ahora
```

`config.en_config(pin1)` y no `pin1.is_touched()`: el pin es digital con
pull-up, y `is_touched()` se lo saca (ver la trampa 11 de `api-mbml.md`).

### Devolverle la pantalla a la actividad

`config_rg()` alterna rol y grupo en la pantalla mientras el cable está
puesto, y la borra al salir. Si la actividad dibuja sólo cuando algo cambió,
tiene que invalidar su caché al volver, haya cambiado la configuración o no:

```python
def atender_config(e):
    if not config.en_config(pin1):
        return
    if config.config_rg(pin1, button_a, button_b):
        aplicar_config()
    e['mostrando'] = None       # mbml uso la pantalla
```

Sin eso, al sacar el cable la actividad cree que ya está mostrando lo correcto
y la pantalla queda apagada hasta el próximo cambio.

### Validar lo que llega

Cualquiera puede emitir en tu grupo, y una excepción sin atender deja el
micro:bit muerto con una cara triste hasta que lo reinicien. Todo dato de la
radio que vaya a algo que pueda levantar excepción se valida y se envuelve:
está en el SKILL.md con el ejemplo completo, y en mbTele resuelto en
`sanitizar()`.

---

## Autoridad + espejo

*Cuando todos los roles necesitan ver el mismo estado.* Ejemplo: mbSnake.

Un rol **calcula** la actividad y emite el estado cada turno; los demás sólo
dibujan lo que reciben y mandan **intenciones**. Es la respuesta distribuida a
la exclusión mutua: en vez de lockear estado compartido, hay un único dueño
que puede mutarlo y el resto manda pedidos.

**Tres cosas hay que resolver:**

**1. Codificar el estado compacto.** 64 bytes es poco. Un tablero de 5×5 cabe
como 25 bits en 7 caracteres hexa:

```python
bits = 0
for (x, y) in cuerpo:
    bits |= 1 << (y * LADO + x)
radio.send("EST", '{:07x}'.format(bits), cabeza, manzana, estado, packed=True)
```

El que dibuja no necesita el orden de la cola, sólo qué celdas están
encendidas: un bitmap alcanza y es mucho más chico que una lista de pares.

**2. Intenciones idempotentes.** Un paquete de intención que se pierde es un
giro que no pasó, y en una actividad de 750 ms por turno eso se nota. La
solución no es acuse de recibo, es **repetir con un contador**:

```python
# el emisor, al detectar la pulsación
j['contador'] = (j['contador'] + 1) % 100
j['reenvios'] = REENVIOS            # 3

# en cada pasada de la tarea de entradas
if j['reenvios'] > 0:
    j['reenvios'] -= 1
    radio.send("GIR", j['contador'])

# la autoridad, al recibir
if j['vistos'].get(m.rol) != m.valores[0]:
    j['vistos'][m.rol] = m.valores[0]
    aplicar_la_intencion(j, m.rol)
```

Si se pierde uno llega el siguiente; si llegan los tres, se aplica una sola
vez. Dos pulsaciones genuinas llevan contadores distintos y se aplican las
dos.

**3. Detectar autoridad doble.** Con firmware único, dos dispositivos pueden
quedar configurados en el mismo rol de autoridad y simular los dos. Un mutex
no ayuda: hay que detectarlo y avisar.

```python
if m.name == 'EST':
    if yo['autoridad']:
        j['conflicto'] = True       # otro se cree autoridad en mi grupo
```

Y que se vea en pantalla (`Image.CONFUSED`), porque si no, los síntomas son
una actividad que parpadea sin explicación.

**Un detalle del espejo:** el que no es autoridad no debe inventar nada. Que
arranque con el estado en `None` y muestre `Image.ASLEEP` hasta que llegue el
primer paquete, en vez de dibujar un estado inicial propio que después salte.

---

## Cadena

*Cuando los mensajes van de un rol al siguiente.* Ejemplo: mbContador.

El destino viaja en el payload y cada receptor decide si el mensaje es para
él. No hace falta estado compartido ni autoridad.

```python
def send_carry(self):
    if self.role_next:
        self.radio.send("CARRY", self.role_next)

def handle_radio_messages(self):
    message = self.radio.receive()
    if message.valid and message.name == 'CARRY':
        if message.valores and message.valores[0] == self.config.get('role'):
            self.increment_count()
```

El sucesor se calcula del índice en `config.roles`, y el último de la cadena
no tiene sucesor: ahí termina (o desborda, que en un contador es la decisión
de diseño interesante).

Lo bueno: es la topología más simple y la más robusta a la pérdida de
paquetes... salvo que la pérdida de un acarreo es un error silencioso de
cuenta. Si eso importa, agregale el contador idempotente de la autoridad.

---

## Convergencia

*Cuando varios mandan a uno que decide.* Ejemplo: mbPerceptron.

Los emisores no se escuchan entre sí; el receptor discrimina **por el rol del
emisor**, que mbml ya trae en el mensaje:

```python
mensaje = self.radio.receive('VALUE')       # filtrado por nombre
if mensaje.valid:
    if mensaje.rol == 'A':
        self.entradas['A'] = int(mensaje.valores[0])
    elif mensaje.rol == 'B':
        self.entradas['B'] = int(mensaje.valores[0])
```

Dos decisiones propias de esta topología:

- **Qué hacer con entradas incompletas.** El receptor no sabe si faltan
  mensajes o si el emisor no cambió. Guardar el último valor de cada rol y
  recalcular con lo que haya es lo más simple y lo más legible para los
  estudiantes.
- **Estado persistente por dispositivo.** Un peso, un umbral. Va en
  `extra_fields` de `ConfigManager`, como `{'valor': 0}`, y se accede con
  `get`/`set`.

---

## Difusión

*Cuando un rol difunde y los demás sólo reciben.* Ejemplo: mbTele.

Es la autoridad + espejo sin camino de vuelta, y por eso es la más económica
de todas: no hay intenciones, no hay contador de idempotencia, y no hace falta
un paquete de estado por turno — alcanza con emitir cuando algo cambia.

```python
# el emisor, al cambiar lo que difunde
e['pendiente'] = carga
e['reenvios'] = REENVIOS

# en cada pasada, mientras queden reenvios
if e['reenvios'] > 0 and e['pendiente']:
    e['reenvios'] -= 1
    radio.send("IMG", e['pendiente'], packed=True)
```

**Contra la pérdida de paquetes, repetir y nada más.** No hace falta el
contador de mbSnake porque la operación es **idempotente por naturaleza**:
recibir dos veces la misma carga y mostrarla dos veces no cambia nada. Antes
de agregar un contador, preguntate si tu operación ya lo es.

Tres cosas propias de esta topología:

- **El receptor necesita un estado de respaldo** para cuando no hay señal, y
  conviene que sea evidente: en mbTele es la estática, que se lee como "no hay
  nada en este canal". Un receptor que muestra la pantalla en blanco parece
  roto.
- **Lo recibido debería caducar.** Si no, una emisión vieja queda para
  siempre y nadie sabe si el emisor sigue vivo. Un vencimiento por reloj
  (`vence = running_time() + MS_PERSISTENCIA`) resuelve eso sin bloquear.
- **Validar es obligatorio**, porque el receptor recibe de afuera por
  definición. Ver la sección de validación.

Dos emisores en el mismo grupo es menos grave que dos autoridades (no hay
estado que diverja, gana el último que emitió), pero igual confunde: detectarlo
con el mismo truco, un emisor que escucha una emisión ajena de su propio
grupo.

---

## Estrella con concentrador

*Cuando todos le hablan a un nodo docente conectado por USB.* Ejemplo:
mbClassquiz.

El concentrador escucha **todos** los grupos y traduce a la consola serie:

```python
self.radio = Radio(activity=ACTIVITY, channel=CHANNEL)
msg = self.radio.receive(full=True)         # full: todos los grupos
...
print(msg)                                   # a la PC por USB
self.radio.send(payload, CMD=False)          # de la PC a la radio, crudo
```

Tres cosas particulares:

- `full=True` es imprescindible, o el concentrador sólo oye su propio grupo.
- Los estudiantes mandan con `device_id=True`, porque la PC necesita
  identificar al dispositivo, no al rol. Acordate del presupuesto: 16
  caracteres del ID.
- `CMD=False` para retransmitir lo que viene de la PC sin reencabezarlo.

Del lado de la PC hace falta una aplicación que lea la consola serie. La de
mbClassquiz vive en `mbClassquiz/Interface_grafica/` y es una referencia, no un
requisito: un script que lea el puerto serie alcanza para empezar.
