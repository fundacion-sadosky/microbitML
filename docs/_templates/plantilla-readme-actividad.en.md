🌐 [Español](plantilla-readme-actividad.md)

---
title: mbActivityName
description: One-line brief description
---

# mbActivityName — Descriptive Title

!!! note "Template for new activities"
    Replace all values in parentheses and the names `mbActivityName` / `mbName` before using.

Educational activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

---

## What does this activity practice?

(Describe the topic or concept worked on with this activity)

---

## How many micro:bits are needed?

(Quantity and the role each one plays)

| Role | Function |
|------|---------|
| A    |         |
| B    |         |

All micro:bits run the same program (`main.py`). The only difference between them is the role configured on each one.

---

## How to use the activity

### 1. Load the program

You can try the pre-compiled activity by loading the `mbName.hex` file onto several micro:bits, or use the official editor: [python.microbit.org](https://python.microbit.org). The **same program** runs on all classroom micro:bits (roles and groups are configured at runtime).
To edit, load `main.py` together with `microbitml.py` using the official editor: [python.microbit.org](https://python.microbit.org). The code is not compatible with MakeCode.

### 2. Configure role and group on each micro:bit

Each micro:bit needs to know its role and which group it belongs to (to avoid mixing with other activities in the classroom).
This is configured following the `microbitML` library documentation: **To enter configuration mode:** keep Pin1 connected to GND with a cable and press the buttons:

| Action                       | Effect                                         |
|------------------------------|------------------------------------------------|
| Pin1 + Button A              | Changes to the next role (A → B → C…)         |
| Pin1 + Button B              | Changes to the next group (1 → 2…9)           |
| Touch the logo (no buttons)  | Shows current role and group (A1, B1, etc.)   |

`microbitML` **automatically saves** the configuration and remembers it even if the MB is powered off.

### 3. Run the activity

(Describe how to use it: what the buttons do, what appears on screen, how the micro:bits interact)

---

## Configurable parameters in the code

(If applicable, list the variables that can be modified at the top of `main.py`)

```python
# example:
# variable = value   # Description
```

---

## File structure

```
mbActivityName/
├── main.py              ← Main program
├── mbName.hex           ← Pre-compiled firmware
└── README.md

microbitml.py            ← Shared library (load together with main.py onto the micro:bit)
```
**Both files** must be loaded in the [official micro:bit editor](https://python.microbit.org/v/3/project).

---
License GPLv3
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
