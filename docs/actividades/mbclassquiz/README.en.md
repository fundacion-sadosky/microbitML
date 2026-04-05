---
title: mbClassquiz
description: Interactive classroom voting with micro:bits and ClassQuiz
---

# mbClassquiz — Interactive Voting with micro:bits

Educational activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

---

## What does this activity practice?

Participation in interactive quizzes. Students use micro:bits as physical voting devices to answer questions created by the teacher on the [ClassQuiz](https://classquiz.de/) platform. The teacher sees results in real time in their browser.

---

## How many micro:bits are needed?

**1 hub** (connected via USB to the teacher's PC) and **1 micro:bit per student** (up to ~30).

| Role | Function |
|-----|---------|
| A, B, C, D, E, Z | Student device — navigates and sends answers via radio |


The hub runs a different program (`concentrador.py`). All students run the same program (`classquiz.py`).

---

## How to use the activity

### 1. Load the program

**Student micro:bits:** Load `classquiz.hex` (drag & drop) or load `classquiz.py` together with `microbitml.py` using the [official editor](https://python.microbit.org/v/3).

**Hub micro:bit:** Load `concentrador.hex` or load `concentrador.py` together with `microbitml.py`.

The code is not compatible with MakeCode.

### 2. Configure role and group on each micro:bit

Each student micro:bit needs to know its role and which group it belongs to (to avoid mixing with other activities in the classroom).
This is configured following the `microbitML` library documentation: **To enter configuration mode:** keep Pin1 connected to GND with a cable and press the buttons:

| Action                      | Effect                                        |
|-----------------------------|-----------------------------------------------|
| Pin1 + Button A             | Changes to the next role (A → B → C…)        |
| Pin1 + Button B             | Changes to the next group (1 → 2…9)          |
| Touch the logo (no buttons) | Shows current role and group (A1, B1, etc.)  |

`microbitML` **automatically saves** the configuration and remembers it even if the MB is powered off.

### 3. Prepare the teacher's PC

1. Connect the hub micro:bit via USB to the PC
2. Run the graphical interface (`python main.py` from `Interface_grafica/`)
3. Detect the serial port and connect
4. Open the ClassQuiz app from the window

For detailed instructions see the [Microbit-ClassQuiz installation guide](../../guias/instalacion_microbit_classquiz.md).

### 4. Run the activity

**Student registration:**

- Press Button A on the hub (or from the web interface) to start discovery
- Student micro:bits automatically reply with their ID
- The student sees a ✓ on screen when registered

**During a question:**

- The student's screen shows the current option (A, B, C or D)
- **Button A:** Navigate to the next option
- **Button B:** Select/deselect the current option
- A bright center dot indicates the option is selected
- For single-answer questions, selecting one option automatically deselects the previous one

**Sending the answer:**

- The answer is sent automatically when the hub polls
- The student sees an arrow ← confirming submission

---

## Configurable parameters in the code

At the top of `classquiz.py`:

```python
ACTIVITY = "cqz"    # Activity name (do not modify)
```

Roles and radio channel are defined inside the class:

```python
roles=['A', 'B', 'C', 'D', 'E', 'Z']   # Available roles
channel=0                                  # Radio channel
```

---

## File structure

```
mbClassquiz/
├── classquiz.py          ← Student firmware
├── classquiz.hex         ← Pre-compiled student firmware
├── concentrador.py       ← Hub firmware (USB ↔ radio gateway)
├── concentrador.hex      ← Pre-compiled hub firmware
├── Interface_grafica/    ← PC program (see technical documentation)
│   ├── main.py
│   ├── core/
│   └── apps/
└── README.md

microbitml.py             ← Shared library (loaded together with firmware on the micro:bit)
```
**Both files** (firmware + `microbitml.py`) must be loaded in the [official micro:bit editor](https://python.microbit.org/v/3/project).

---
License GPLv3
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
