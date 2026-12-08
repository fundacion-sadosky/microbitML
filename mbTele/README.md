🌐 [English](README.en.md)

# mbTele

Una tele de tubo repartida en el aula.

# Descripción

Un micro:bit es la **emisora** y todos los demás son **teles**. La emisora
elige con los botones qué sale al aire y lo difunde por radio; las teles lo
muestran diez segundos y vuelven a su estática.

El **grupo es el canal**: pueden convivir varias emisoras en el aula, y cada
tele sintoniza la suya. Dos emisoras en el mismo canal se pisan, y la
actividad lo detecta y lo avisa en pantalla.

| Rol | Función |
|-----|---------|
| `R` | Receptor: la tele. Es el rol por defecto después de flashear |
| `E` | Emisor: la emisora. Decide qué sale al aire |

Todos los micro:bits ejecutan **el mismo programa**. Lo único que los
diferencia es el rol y el grupo configurados en cada uno.

# Cómo jugar

1. Configurá un micro:bit como `E` y el resto como `R`, todos en el mismo
   grupo (ver [configuración de roles y grupos](../docs/guias/configuracion.md)).
2. Las teles arrancan con estática: no hay señal.
3. En la emisora, apretá **A**, **B**, o **los dos a la vez**: cada
   combinación pone una imagen distinta al aire.
4. Todas las teles del canal la muestran a la vez, durante diez segundos.

# Qué se puede discutir después

La actividad es chica a propósito: lo interesante está en lo que deja ver.

**Nadie recibe lo que no está sintonizado.** Cambiá el grupo de una tele
mientras la emisora transmite y preguntá por qué dejó de ver. Es la primera
intuición de direccionamiento, y se ve con el cuerpo en vez de con un
diagrama.

**Lo que llega por radio no se le cree.** La tele no le pasa directamente al
display lo que recibió: primero verifica que sean cinco filas de cinco
dígitos. Si no, lo descarta y sigue con su estática. Probá emitir basura a
propósito desde otra micro:bit y mostrá que la tele no se cuelga. De ahí sale
la conversación sobre validar entradas, que es el hábito de seguridad más
básico que existe.

**El `:` que no se puede usar.** Las cadenas de `Image()` separan filas con
`:`, y `microbitml` usa `:` para separar los campos de un mensaje. Mandar la
imagen tal cual hace que del otro lado llegue **una sola fila**. La actividad
lo resuelve mandándola con comas. Es un choque de formatos de los que
aparecen todo el tiempo y casi nunca se explican.

**La estática no es aleatoria.** Son seis cuadros dibujados a mano que se
ciclan, porque sortear 25 píxeles por cuadro gastaría CPU para siempre en un
dispositivo que además tiene que atender la radio. Preguntá si se nota, y
cuánto habría que agregar para que no se note.

# Parámetros configurables en el código

```python
MS_PERSISTENCIA = 10000   # cuánto dura en pantalla lo que se recibe
MS_ANTIRREBOTE = 250      # tras emitir, ignora los botones un rato
MS_PANTALLA = 120         # el cuadro de la estática
AL_AIRE = {...}           # las tres imágenes, como cadenas de Image()
ESTATICA = (...)          # los cuadros prehechos de la estática
```

# Instalación

**Rápida:** copiar `microbitml.py` y `main.py` al editor de
[python.microbit.org](https://python.microbit.org) y bajar el `.hex` a cada
micro:bit.

También es posible  bajar el `.hex` ya provisto en el repo, a cada
micro:bit.

# Estructura de archivos

```
mbTele/
├── main.py          ← el programa (maestro, con comentarios)
└── README.md
microbitml.py        ← la biblioteca compartida, en la raíz del repo
```

# Licencia

[GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
