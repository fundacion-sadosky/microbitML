---
title: microbitML
description: Radio communication and persistence framework for BBC micro:bit with MicroPython
---

# microbitML

Framework for group educational activities with BBC micro:bit V2 and MicroPython.

Micro:bits communicate via radio and are organized into teams. Within each team, each device takes on a different role. The entire classroom shares the same radio channel, which also allows for a teacher/monitor node.

microbitML is fully compatible with [micro:bit Classroom](https://classroom.microbit.org/), the official class management tool for micro:bits.

---

## Available Activities

| Activity | Description | micro:bits required |
|---|---|---|
| [mbClassquiz](actividades/mbclassquiz/README.md) | Integration with the ClassQuiz platform for interactive quizzes | 1 hub + N students |
| [mbContador](actividades/mbcontador/README.md) | Distributed counter in base N — numeral systems practice | 2 to 26 (one per digit) |
| [mbPerceptron](actividades/mbperceptron/README.md) | Distributed perceptron — introduction to Machine Learning | 3 (roles A, B, Z) |
| [mbQbell](actividades/mbqbell/README.md) | The CHSH game: classical team versus simulated quantum team, 75 % versus 85 % | 5 per group (referee + 2 teams of 2) |
| [mbSnake](actividades/mbsnake/README.md) | Snake game on the 5×5 LED matrix | 2 |
| [mbTele](actividades/mbtele/README.md) | A tube TV spread across the classroom: one station and many TVs by radio | 1 station + N TVs |

---

## Guides

- [Microbit-ClassQuiz Installation](guias/instalacion_microbit_classquiz.md) — Web editor + PC program
- [ClassQuiz Installation (server)](guias/instalacion_classquiz.md) — Docker self-hosted
- [Gmail SMTP](guias/smtp_gmail.md) — App password for emails
- [Role and Group Configuration](guias/configuracion.md) — Pin1 + physical buttons
- [Firmware Loading](guias/carga_firmware.md) — Web editor and .hex files

---

## Framework

- [microbitml Usage Guide](framework/guia_microbitml.md) — Radio, messages, ConfigManager

---

License GPLv3
(c) 2026 - [Fundación Sadosky](https://fundacionsadosky.org.ar/)
