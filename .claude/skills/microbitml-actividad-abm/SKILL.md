---
name: microbitml-actividad-abm
description: Crea y mantiene actividades del framework microbitML (las carpetas mb* de este repo): elige la topología de radio a partir de qué rol le habla a qué rol, escribe el firmware único con capacidades por rol, el planificador cooperativo sin bloqueos, el par minificado que entra en el micro:bit y el banco de pruebas que corre en la PC. Usala siempre que se trabaje sobre una actividad mb* o sobre microbitml.py: al crear una actividad nueva, al agregar, renombrar o quitar roles, al cambiar qué mensajes manda cada rol, al depurar por qué dos micro:bits no se ven, por qué el editor web no genera el .hex, o por qué una pantalla se congela, y al actualizar la documentación de una actividad. Aplicala aunque el pedido no nombre al framework: alcanza con que mencione micro:bit, roles, grupos, radio, acarreo, concentrador, o un nombre tipo mbAlgo.
---

# Actividades microbitML: alta, baja y modificación

## El patrón, en una frase

Todos los micro:bits de una actividad corren **el mismo firmware**. Lo único
que los distingue es el **rol** y el **grupo**, que viven en flash y se
configuran con los botones físicos (Pin1 a GND + A/B). Una actividad es un
programa que se comporta distinto según quién dice ser, y que se coordina por
radio con los otros que dicen ser otra cosa.

Nunca hay "firmware del rol A" y "firmware del rol B". Si te encontrás
escribiendo dos archivos, o un `if` de compilación, volvé acá.

De eso se desprende la restricción pedagógica que le da sentido al framework:
**si un rol solo pudiera completar la actividad, no hay actividad.** La
cooperación no es una virtud que se pide, es la física del programa.

## Lo único que hay que averiguar

No hace falta saber nada de la dinámica para empezar. Alcanza con esto, y si
el pedido no lo trae, preguntalo:

**1. El nombre.** Dos cosas distintas:
- la carpeta, `mb<Algo>` en CamelCase, como `mbSnake`
- el identificador de radio, que mbml **trunca a 5 caracteres** (`activity[:5]`).
  Elegilo de 5 o menos y que sea distinto al de las otras actividades, porque
  es lo único que evita que dos actividades se pisen en el aula: `snake`,
  `cnt`, `mbtml`. Si pasás de 5, dos actividades con el mismo prefijo se
  escuchan entre sí y el bug es desconcertante.

**2. Los roles.** Un carácter cada uno, mayúscula, que se lee de un vistazo en
la matriz de LEDs. Mnemotécnicos antes que alfabéticos: `D`/`I`/`M` dicen más
que `A`/`B`/`C`.

Dos cosas que importan más de lo que parece:
- **El primero de la lista es el que queda después de flashear**, porque
  `ConfigManager` arranca en `roles[0]` y cargar firmware borra la
  configuración. Poné primero el rol que deje al dispositivo haciendo algo
  útil solo, si existe. mbSnake pone `S` (Solitario) primero por esto.
- Un `config.cfg` de **otra** actividad sobrevive en flash y puede traer un
  rol que no existe en esta. Validalo contra la lista y volvé a `roles[0]`, o
  el equipo arranca mudo y nadie entiende por qué.

**3. Las restricciones de pares emisor/receptor.** Esto es lo que más
información da, así que pedilo como una tabla: qué rol manda qué mensaje, y
qué roles lo atienden. Ejemplo del contador:

| emisor | mensaje | lo atiende | efecto |
|---|---|---|---|
| cualquiera | `CARRY` + rol destino | solo el rol nombrado | +1 a su dígito |

Con esa tabla ya se deduce la topología, que es la decisión de diseño grande.

## La topología se deduce de la tabla de pares

Las cinco del repo, con la pregunta que las distingue:

| Si la tabla dice... | la topología es | ejemplo | qué hay que resolver |
|---|---|---|---|
| todos los roles necesitan ver **el mismo estado** | **autoridad + espejo** | mbSnake | un rol calcula y emite el estado; los demás dibujan y mandan intenciones |
| los mensajes van **de un rol al siguiente** | **cadena** | mbContador | cada uno le habla a su sucesor; el destino viaja en el payload |
| **varios mandan a uno** que decide | **convergencia** | mbPerceptron | el receptor discrimina por `mensaje.rol`; los emisores no se escuchan entre sí |
| un rol **difunde** y los demás sólo reciben | **difusión** | mbTele | no hay intenciones de vuelta; si la operación es idempotente, repetir el envío reemplaza al acuse de recibo |
| todos le hablan a un **nodo docente** por USB | **estrella con concentrador** | mbClassquiz | el concentrador usa `receive(full=True)` y habla con la PC por `print()` |

Elegila explícitamente y decí por qué, porque cada una tiene un costo
distinto: la autoridad única necesita un paquete de estado por turno y
detección de autoridad doble; la cadena no necesita nada de eso pero no puede
garantizar que todos vean lo mismo.

Para los detalles de implementación de cada una, con el código:
**`references/arquitectura.md`**.

## Antes de escribir una línea

Leé **`references/api-mbml.md`**. Tiene el contrato exacto de `Radio`,
`ConfigManager` y `Message`, y once trampas que no se ven leyendo el módulo.
Tres que arruinan el día si no las sabés:

- `receive()` devuelve **el mismo objeto** `Message` reusado. No guardes la
  referencia entre iteraciones.
- `receive()` devuelve `valid=False` tanto con la cola vacía como con un
  paquete de otro grupo. Drenar con `while msg.valid` corta al primer paquete
  ajeno y deja los propios adentro: drenar **acotado**, hasta la profundidad
  de la cola.
- El payload entero no puede pasar de **64 bytes**, y con `device_id=True` los
  16 caracteres del ID se comen un cuarto del presupuesto.

## Lo que llega por radio no se le cree

Cualquiera con un micro:bit y el identificador de actividad puede emitir en tu
grupo. Y en este dispositivo **una excepción sin atender deja el equipo muerto
con una cara triste** hasta que alguien lo reinicie: no hay consola donde
mirar, ni forma de recuperarlo en el aula.

Así que todo dato que venga de la radio y vaya a parar a algo que puede
levantar excepción —`Image()`, `int()`, un índice de lista— se valida primero,
y además se envuelve:

```python
def sanitizar(valores):
    if len(valores) != LADO:
        return None
    for fila in valores:
        if len(fila) != LADO:
            return None
        for c in fila:
            if c not in '0123456789':
                return None
    try:
        return Image(':'.join(valores))
    except Exception:
        return None
```

Acordate de que `valores` son **cadenas**, siempre, y que un paquete puede
venir con menos campos de los que esperás. Validar la forma exacta es más
corto que razonar sobre qué puede faltar.

Esto no es paranoia de manual: es la diferencia entre que un chiste de alguien
que emite basura sea una anécdota o apague las veinte pantallas del aula. Y
hacerlo a propósito frente al curso es una de las mejores clases que da el
framework.

## El cable de Pin1: configurar y ver la configuración

Desde `microbitml` 1.1.0, Pin1 se lee como **entrada digital con pull-up**:
suelto lee 1, con el cable a GND lee 0. Mientras el cable está puesto,
`config_rg()` alterna rol y grupo en la pantalla, A y B los cambian, y al
sacarlo graba en flash **una sola vez** (después de 100 ms de pin en alto,
para filtrar el rebote). Para ver cómo está configurado un equipo alcanza con
poner el cable y sacarlo sin apretar nada.

**No uses el logo táctil.** En micro:bits físicas da falsos positivos: en
mbQbell dejaba la pantalla mostrando rol y grupo todo el tiempo, y en el
emulador no pasaba. Y **nunca leas pin1 directamente**: `pin1.is_touched()`
cambia el pin de modo y le saca el pull-up, y desde ahí `read_digital()` lee 0
para siempre y el equipo queda trabado en configuración. Se pregunta siempre
con `config.en_config(pin1)`, que repone el pull-up en cada lectura:

```python
def atender_config(e):
    if not config.en_config(pin1):
        return
    if config.config_rg(pin1, button_a, button_b):
        aplicar_config()        # cambio el rol o el grupo: ya esta en flash
    e['mostrando'] = None       # mbml uso la pantalla: hay que redibujar
```

El `mostrando = None` va **haya cambiado algo o no**: `config_rg()` borra la
pantalla al salir, y si la actividad dibuja sólo cuando algo cambió, se queda
apagada.

## El esqueleto

`assets/plantilla-main.py` es un `main.py` que ya trae resuelto todo lo que no
depende de la dinámica: la tabla de capacidades por rol, el planificador
cooperativo, el drenaje acotado, la validación de la config heredada y el
estado en un diccionario que se pasa por parámetro. Copialo a la carpeta de la
actividad y llená los `TODO`.

Dos invariantes del esqueleto que conviene no romper:

**Nada bloquea.** No hay interrupciones a nivel Python en este port: no existe
`machine.Timer` ni `micropython.schedule`, así que la única forma de hacer
varias cosas a la vez es un planificador cooperativo que mire
`running_time()`. Un solo `sleep` largo, un `display.scroll`, o un
`display.show` con una cadena de más de un carácter, y se rompen **todas** las
cadencias, no solo la suya. La contracara es buena: con un solo hilo y sin
interrupciones, nada puede interrumpir una función a mitad de camino, así que
no hay sección crítica ni nada que sincronizar.

**Ninguna función declara `global`.** El estado va en un diccionario que las
funciones reciben como parámetro, y lo que el dispositivo puede hacer va en
otro. Mutar claves no es reasignar el nombre, y esa diferencia es material
didáctico de la actividad misma.

## Verificar antes de entregar

Una actividad que no se probó en la PC no está lista para un aula. El banco de
pruebas simula `microbit`, `radio` y `machine`, corre varios dispositivos en
un proceso con un reloj falso, y encuentra cosas que no se ven leyendo:
código muerto, off-by-ones, desbordes de la cola de radio y payloads que se
pasan de 64 bytes.

`assets/banco/` trae los tres simuladores (sirven tal cual para cualquier
actividad) y el arnés. Cómo armar las verificaciones y qué conviene verificar
en cada topología: **`references/banco.md`**.

Y antes de dar por buena la entrega, correr esto:

```
python3 <actividad>/banco/prueba.py            # los fuentes maestros
python3 <actividad>/banco/prueba.py --flash    # el par minificado
python3 .claude/skills/microbitml-actividad-abm/scripts/generar.py <actividad>
```

## El límite de tamaño, que aparece tarde y de golpe

El editor de python.microbit.org guarda el **fuente tal cual** en el
micro:bit, comentarios incluidos, y hay unos 30 KB para `main.py` **más**
`microbitml.py` juntos. Si te pasás, el editor falla con *"failed to build the
HEX file — there is no space left"* y el mensaje no dice nada de tamaños.

`scripts/generar.py <actividad>` genera en `<actividad>/flash/` el par sin
comentarios ni docstrings, que es el que se sube. Los maestros comentados
quedan intactos, porque los comentarios son la mitad del valor del repo para
quien lo lee y al dispositivo no le sirven.

Si el encabezado didáctico es largo, llevalo a un `notas-de-diseno.md` de la
actividad en vez de recortarlo: ese texto es para el docente, no para el
dispositivo.

**Y si agregás algo a `microbitml.py`, el costo lo pagan todas las
actividades.** El par que se flashea es `main.py` **más** `microbitml.py`, así
que crecer la biblioteca empuja a cada actividad contra el techo a la vez.
Después de tocar el framework, regenerá y mirá los totales de todas: pasar
`config_rg()` a pin digital con pantalla ciclando sumó ~650 bytes al par
flasheado de cada actividad.

## ABM

### Alta de una actividad

1. Averiguá las tres cosas de arriba. Preguntá sólo esas.
2. Elegí la topología de la tabla y decilo en voz alta.
3. `assets/plantilla-main.py` → `<actividad>/main.py`, llená los `TODO`.
4. `assets/banco/` → `<actividad>/banco/`, escribí las verificaciones.
5. `scripts/generar.py <actividad>` y corré el banco en los dos modos.
6. Documentación: **`references/documentacion.md`** lista los **diez**
   archivos que hay que tocar para que una actividad exista para alguien que
   no seas vos.

### Modificación

El orden importa, porque cada paso invalida al siguiente:

1. Si cambian los roles o los mensajes, **actualizá primero la tabla de
   pares** y revisá si la topología sigue siendo la adecuada.
2. Tocá `main.py`, y la tabla de capacidades antes que el cuerpo de las
   funciones.
3. Corré el banco. Si una verificación falla, averiguá si falla el código o la
   prueba antes de tocar ninguno de los dos: las dos veces que pasó en mbSnake
   era el código.
4. Regenerá el par de `flash/`.
5. Actualizá los diez archivos de documentación, más el `.hex` si está
   versionado.

Si cambiaste el planificador, el banco tiene una copia de esa cuenta en su
`correr()`: hay que cambiarla también. Es la única lógica duplicada y está
marcada.

### Baja

Quitar una actividad es sacarla de los diez archivos, no sólo borrar la
carpeta. `references/documentacion.md` sirve igual para esto, leído al revés.
Lo que más se olvida: la tabla de roles de `docs/guias/configuracion.md` y el
`nav:` de `mkdocs.yml`, que rompe el build de la documentación si queda
apuntando a un archivo que no está.

## Convenciones del repo que conviene respetar

- Todo en **castellano**: nombres de variables, comentarios, documentación. El
  inglés va en los `README.en.md`, que son traducciones.
- Los fuentes que van al micro:bit, **sin acentos ni eñes**: el editor web y
  la consola serie no siempre los tratan bien, y el repo ya es consistente en
  eso. La documentación sí lleva acentos.
- La **autoría original se conserva**. Varias actividades vienen de trabajos de
  estudiantes y el encabezado los nombra; al refactorizar, el crédito queda.

## Antes de decir que está lista

Un repaso rápido de las cosas que, cuando faltan, se descubren tarde: en el
aula, o cuando el editor se niega a generar el `.hex` frente a treinta
personas.

**El firmware**

- [ ] El identificador de radio tiene **5 caracteres o menos** y no se repite
      con otra actividad.
- [ ] `roles[0]` deja al dispositivo haciendo algo sensato **solo**, porque es
      el rol que queda al flashear.
- [ ] Un rol inválido heredado de otra actividad vuelve a `roles[0]`.
- [ ] La radio se drena **acotado** (`for _ in range(...)`, con `continue`),
      no con `while msg.valid`.
- [ ] Ningún dato que viaje lleva `:` adentro.
- [ ] Todo lo que llega de la radio se **valida** antes de usarlo, y lo que
      pueda levantar excepción va en `try/except`.
- [ ] Ninguna tarea bloquea: ni `sleep` largo, ni `scroll`, ni `show` de
      cadenas de más de un carácter.
- [ ] Ningún `pin1.is_touched()` ni `pin_logo`: el cable se pregunta con
      `config.en_config(pin1)`, y al volver de `config_rg()` se redibuja.
- [ ] Cada celda de la tabla de pares que dice "no" está impedida en la tabla
      de capacidades, no en un `if` perdido.

**La verificación**

- [ ] `prueba.py` pasa, y `prueba.py --flash` también.
- [ ] Hay una verificación por cada "no" de la tabla de pares.
- [ ] Hay una verificación de que grupos distintos no se pisan.
- [ ] Hay una corrida larga al azar con invariantes.
- [ ] Si tocaste el planificador, `correr()` del banco está igual.

**El tamaño**

- [ ] `scripts/generar.py <actividad>` corrido después del último cambio.
- [ ] Si tocaste `microbitml.py`, **regeneraste todas** las actividades y
      mirás los totales de todas.

**La documentación**

- [ ] Los diez archivos de `references/documentacion.md`, más el onceavo si
      tocaste el framework.
- [ ] La tabla de roles de `docs/guias/configuracion.md` dice los roles que
      el código tiene hoy.
- [ ] El `nav:` de `mkdocs.yml` apunta a archivos que existen.
- [ ] El README de la actividad dice **qué discutir después**: una actividad
      del framework no termina cuando termina la partida.
