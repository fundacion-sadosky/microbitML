# Los diez archivos que hacen existir a una actividad

Una actividad que sólo tiene código existe para quien la escribió. Para
cualquier otro docente, existe cuando aparece en estos diez lugares. La lista
sirve leída al revés para dar de baja una actividad.

Ejemplo con `mbSnake`. Ojo que la carpeta del repo es **CamelCase**
(`mbSnake/`) y la de la documentación es **minúscula**
(`docs/actividades/mbsnake/`).

| # | archivo | qué lleva |
|---|---|---|
| 1 | `mbSnake/README.md` | el README de la carpeta: qué es, cómo se instala, cómo se juega, licencia y autoría |
| 2 | `mbSnake/README.en.md` | su traducción; arranca con `🌐 [English](README.en.md)` cruzado |
| 3 | `docs/actividades/mbsnake/README.md` | la página del sitio, con frontmatter `title:` y `description:` |
| 4 | `docs/actividades/mbsnake/README.en.md` | su traducción |
| 5 | `docs/guias/configuracion.md` | **la tabla de roles por actividad**, cerca del final |
| 6 | `docs/README.md` | la tabla "Actividades disponibles": nombre, una línea, cuántos micro:bits |
| 7 | `docs/README.en.md` | su traducción |
| 8 | `README.md` (raíz) | la sección de la actividad en "Actividades", con imagen si hay, y la **tabla de créditos** si hay autoría estudiantil |
| 9 | `README.en.md` (raíz) | su traducción |
| 10 | `mkdocs.yml` | la entrada en `nav:`, bajo `Actividades:` |

## Y un onceavo, si tocaste el framework

`docs/framework/guia_microbitml.md` documenta la API de `microbitml.py`. Si
agregaste o cambiaste algo ahí, va en esa guía además de los diez de arriba, y
conviene **buscar primero si la documentación ya lo prometía**: mostrar rol y
grupo con el logo estaba en `docs/guias/configuracion.md` para todas las
actividades mucho antes de que el framework lo hiciera. Una promesa incumplida
en la documentación es una funcionalidad pedida por alguien que ya la
necesitaba. Y si cambiás cómo se configura, `docs/guias/configuracion.md` es
el segundo lugar a tocar, porque es lo que lee el docente con el cable en la
mano.

Acordate también de la versión del módulo en el encabezado
(`# microbit-module: microbitml@X.Y.Z`): sumar una capacidad sube la minor.

## Empezá por la plantilla, no por cero

`docs/_templates/plantilla-readme-actividad.md` y su `.en.md` ya traen la
estructura que usan las cuatro actividades: qué práctica aplica, cuántos
micro:bits y con qué rol, cómo cargar el programa, cómo configurar rol y
grupo, cómo usarla, estructura de archivos, licencia. Copiala y reemplazá
`mbNombreActividad`.

## Lo que más se olvida

**La tabla de roles de `docs/guias/configuracion.md`.** Es la que lee el
docente con el cable cocodrilo en la mano, y es la que queda mintiendo cuando
una actividad cambia de roles. Si agregaste o renombraste roles y no tocaste
esa tabla, la actividad quedó indocumentada donde más importa.

**El `nav:` de `mkdocs.yml`.** Si queda apuntando a un archivo que no existe,
**rompe el build de la documentación**, no sólo deja un hueco.

**El `.hex` precompilado**, si la actividad versiona uno. La "instalación
rápida" de los README dice copiarlo al micro:bit, así que un `.hex` viejo es
peor que ninguno: carga una versión que no es la del repo y nadie sospecha del
archivo binario.

## Qué decir en el README de la actividad

Lo que un docente necesita antes de pararse frente al curso, en este orden:

1. **Cuántos micro:bits y qué rol cumple cada uno.** Es lo primero que se
   pregunta y lo que decide si la actividad entra en su clase.
2. **Las reglas completas**, sin agujeros. Si una regla quedó a medio escribir,
   alguien va a implementar otra cosa.
3. **Cómo se configura cada dispositivo**, o un enlace a
   `docs/guias/configuracion.md`.
4. **Qué se discute después.** Una actividad del framework no termina cuando
   termina la partida: el framework existe para que el docente intervenga como
   par más capaz. Decí qué preguntar.

Si la explicación del diseño es larga, va en un `notas-de-diseno.md` de la
actividad, no en el encabezado del `main.py`: ese texto ocupa flash en el
micro:bit y no le sirve.

## Dos cosas sobre autoría

Varias actividades del repo salieron de trabajos de estudiantes. **El crédito
se conserva en el refactor**, en el encabezado del fuente y en la tabla de
créditos del README raíz.

Y si una actividad hereda licencia del trabajo original, se respeta: no la
cambies al unificar. Hoy conviven GPL v2 y v3 en el repo por este motivo, y
está bien así hasta que los autores digan otra cosa.
