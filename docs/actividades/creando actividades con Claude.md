---
title: Creando actividades con Claude
description: Cómo usar la skill microbitml-actividad-abm para crear, modificar o dar de baja actividades microbitML con ayuda de Claude Code.
---

# Creando actividades con Claude

Este repositorio incluye una **skill** para [Claude Code](https://claude.com/claude-code): un conjunto de instrucciones que el asistente carga cuando trabaja sobre una actividad. Se llama `microbitml-actividad-abm` (ABM: alta, baja y modificación) y está en [`.claude/skills/microbitml-actividad-abm/`](https://github.com/fundacion-sadosky/microbitML/tree/main/.claude/skills/microbitml-actividad-abm).

La skill reúne lo que se aprendió al escribir las actividades del repo, para que una actividad nueva no repita los mismos errores.

## Cuándo se activa

No hace falta nombrarla. Claude la usa cuando el pedido habla de una actividad `mb*`, de `microbitml.py`, o menciona micro:bit, roles, grupos, radio o un nombre tipo *mbAlgo*. Por ejemplo:

- "Quiero una actividad nueva donde tres micro:bits voten y un cuarto cuente."
- "Agregale un rol observador a mbContador."
- "¿Por qué el editor web no me genera el `.hex` de mbSnake?"

## La idea central

Todos los micro:bits de una actividad corren **el mismo programa**. Lo único que los distingue es el **rol** y el **grupo**, que se configuran con el cable de Pin1 y los botones. De ahí sale la regla pedagógica del framework: si un rol solo pudiera completar la actividad, no hay actividad.

## Qué te va a preguntar

Para crear una actividad, la skill necesita sólo tres cosas:

1. **El nombre**: la carpeta (`mbAlgo`) y un identificador de radio de 5 caracteres como máximo, distinto al de las otras actividades.
2. **Los roles**: una letra cada uno, fácil de leer en la pantalla de LEDs.
3. **Quién le habla a quién**: una tabla con qué rol manda qué mensaje y qué rol lo atiende.

Con esa tabla, Claude deduce la **topología de radio** y explica por qué la eligió. Las cinco del repo son: autoridad + espejo (mbSnake), cadena (mbContador), convergencia (mbPerceptron), difusión (mbTele) y estrella con concentrador (mbClassquiz).

## Qué produce

- Un `main.py` a partir de una plantilla con **planificador cooperativo**: ninguna tarea bloquea, porque un solo `sleep` largo congela todas las pantallas.
- **Validación de todo lo que llega por radio**: en el micro:bit, una excepción sin atender deja el equipo muerto con una cara triste.
- Un **banco de pruebas** que simula varios micro:bits en la PC, con reloj y radio falsos, para probar la dinámica antes de llevarla al aula.
- Una versión **minificada** para el editor web, que tiene unos 30 KB para `main.py` y `microbitml.py` juntos.
- La **documentación**: la skill lista los diez archivos que hay que tocar para que la actividad aparezca en el sitio, en el README y en la guía de configuración.

## Antes de llevarla al aula

La skill termina con una lista de verificación: identificador corto, primer rol útil por sí solo, radio drenada sin bloquear, banco de pruebas aprobado, tamaño dentro del límite y una sección de **qué discutir después**. Una actividad del framework no termina cuando termina la partida.

## Para empezar

Abrí el repositorio con Claude Code y describí la dinámica en lenguaje natural. Si falta alguno de los tres datos, Claude lo pregunta. Para ver todo el detalle técnico, leé el [`SKILL.md`](https://github.com/fundacion-sadosky/microbitML/blob/main/.claude/skills/microbitml-actividad-abm/SKILL.md) y sus referencias.
