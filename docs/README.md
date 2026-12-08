---
title: microbitML
description: Framework de comunicación radio y persistencia para BBC micro:bit con MicroPython
---

# microbitML

Framework para actividades educativas grupales con BBC micro:bit V2 y MicroPython.

Los micro:bits se comunican por radio y se agrupan en equipos. Dentro de cada equipo, cada dispositivo asume un rol diferente. Todo el aula comparte el mismo canal de radio, permitiendo también un nodo docente/monitor.

microbitML es completamente compatible con [micro:bit Classroom](https://classroom.microbit.org/), la herramienta oficial de gestión de clase para micro:bits.

---

## Actividades disponibles

| Actividad | Descripción | micro:bits necesarios |
|---|---|---|
| [mbClassquiz](actividades/mbclassquiz/README.md) | Integración con la plataforma ClassQuiz para quizzes interactivos | 1 concentrador + N estudiantes |
| [mbContador](actividades/mbcontador/README.md) | Contador distribuido en base N — práctica de sistemas de numeración | 2 a 26 (uno por dígito) |
| [mbPerceptron](actividades/mbperceptron/README.md) | Perceptrón distribuido — introducción a Machine Learning | 3 (roles A, B, Z) |
| [mbQbell](actividades/mbqbell/README.md) | El juego CHSH: equipo clásico contra equipo cuántico simulado, 75 % contra 85 % | 5 por grupo (árbitro + 2 equipos de 2) |
| [mbSnake](actividades/mbsnake/README.md) | Juego de la viborita en la matriz de LEDs 5×5 | 2 |
| [mbTele](actividades/mbtele/README.md) | Una tele de tubo repartida en el aula: una emisora y muchas teles por radio | 1 emisora + N teles |

---

## Guías

- [Instalación de Microbit-ClassQuiz](guias/instalacion_microbit_classquiz.md) — Editor web + programa PC
- [Instalación de ClassQuiz (servidor)](guias/instalacion_classquiz.md) — Docker self-hosted
- [Gmail SMTP](guias/smtp_gmail.md) — Contraseña de aplicación para emails
- [Configuración de roles y grupos](guias/configuracion.md) — Pin1 + botones físicos
- [Carga de firmware](guias/carga_firmware.md) — Editor web y archivos .hex

---

## Framework

- [Guía de uso de microbitml](framework/guia_microbitml.md) — Radio, mensajes, ConfigManager

---

Licencia GPLv3
(c) 2026 - [Fundación Sadosky](https://fundacionsadosky.org.ar/)