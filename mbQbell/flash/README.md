# mbQbell — par listo para flashear

**No edites los archivos de esta carpeta.** Son generados.

Los maestros, con todos los comentarios, son [`../main.py`](../main.py) y
[`../../microbitml.py`](../../microbitml.py). Esta carpeta tiene los mismos
dos programas sin comentarios, sin docstrings y sin líneas en blanco.

## Por qué existe

El editor de [python.microbit.org](https://python.microbit.org) guarda el
**código fuente tal cual** en el sistema de archivos del micro:bit, y hay
unos 30 KB para `main.py` más `microbitml.py` juntos. Los comentarios son la
mitad del valor del repo para quien lee, pero al dispositivo no le sirven y
no entran: con ellos, el editor falla con *"failed to build the HEX file —
there is no space left"*.

| | con comentarios | para flashear |
|---|---|---|
| `microbitml.py` | 9.615 | 7.852 |
| `main.py` | 17.233 | 9.854 |
| **total** | **26.848** | **17.706** |

## Cómo se regenera

Después de editar cualquiera de los dos maestros, desde la raíz del repo:

```
python3 .claude/skills/microbitml-actividad-abm/scripts/generar.py mbQbell
```

Verifica que lo que sale compile antes de escribirlo.

## Cómo se carga

En el editor web, "Proyecto" → "Abrir", eligiendo **estos** dos archivos:
primero `microbitml.py` (confirmar "¿Añadir módulo?") y después `main.py`
(confirmar "sustituir código").
