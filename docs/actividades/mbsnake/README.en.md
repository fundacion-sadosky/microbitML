---
title: mbSnake
description: Snake game on the micro:bit 5×5 LED matrix
---

# mbSnake — Collaborative Game

Activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

Originally written in Python by student **Tomate Ruso**, during the [Robotics course](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica). Example of an activity where the framework connects two micro:bits in adversary mode.

---

## What does this activity practice?

Python programming with micro:bit, computational thinking and game logic. Classic snake game (or the "lightcycles" from [TRON](https://en.wikipedia.org/wiki/Tron)) on the 5×5 LED matrix.

---

## How many micro:bits are needed?

**2 per game** — one per player.

| Role | Function |
|-----|---------|
| A | Player 1 |
| B | Player 2 |

---

## How to use the activity

### 1. Load the program

Copy the code from `main.py` and load it together with `microbitml.py` in the [official editor](https://python.microbit.org/v/3). The code is not compatible with MakeCode.

!!! note
    The web editor emulation makes playing tedious because the buttons are difficult to press. Physical hardware is recommended.

### 2. Configure role and group

**To enter configuration mode:** keep Pin1 connected to GND with a cable and press the buttons:

| Action | Effect |
|--------|--------|
| Pin1 + Button A | Changes to the next role (A → B) |
| Pin1 + Button B | Changes to the next group (1 → 2 … 9) |
| Touch the logo (no buttons) | Shows current role and group |

### 3. Play

Press the buttons to control the snake's direction. The goal is not to collide with the walls or your own tail.

---

## File structure

```
mbSnake/
├── main.py        ← Source code (MicroPython)
└── README.md

microbitml.py      ← Shared library (load together with main.py)
```

---

License GPL v2  
(C) Tomate Ruso  
(C) [Robotics - AITEC - CNBA](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica)  
(C) 2025 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
