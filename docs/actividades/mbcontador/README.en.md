---
title: mbContador
description: Distributed counter in base N with micro:bits — numeral systems practice
---

# mbContador — Distributed Counter in Base N

Educational activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

---

## What does this activity practice?

Numeral systems. Several micro:bits work **together** as a single counter: each device shows one digit of the total number and communicate with each other via radio to propagate the "carry" when a digit reaches the base limit.

The counting base is configurable. The default is **base 5** with **3 digits** distributed across 3 micro:bits.

### What does counting in base N mean?

In everyday life we count in base 10: when a digit exceeds 9, it resets to 0 and the one to the left increases by 1. In base 5, the same happens at 5; in base 2 (binary), at 2.

| Quantity | Base 4 | Base 5 | Hexadecimal | Binary |
|----------|--------|--------|-------------|--------|
| 0 | 0 | 0 | 0x0 | 0b0 |
| 4 | 10 | 4 | 0x4 | 0b100 |
| 5 | 11 | 10 | 0x5 | 0b101 |
| 15 | 33 | 30 | 0xF | 0b1111 |

---

## How many micro:bits are needed?

There is no fixed number. It is declared with the `numberLength` parameter in `main.py` (default: **3**). Each one takes on a role:

| Role | Digit it represents |
|-----|-----------------------|
| A | Units (least significant) |
| B | Next position |
| C | Next position |
| D | … and so on |

All micro:bits **run the same program** (`main.py`). The only difference between them is the role configured on each one.

---

## How to use the activity

### 1. Load the program

Load `mbContador.hex` (drag & drop) or load `main.py` together with `microbitml.py` using the [official editor](https://python.microbit.org/v/3). The code is not compatible with MakeCode.

### 2. Configure role and group on each micro:bit

**To enter configuration mode:** keep Pin1 connected to GND with a cable and press the buttons:

| Action | Effect |
|--------|--------|
| Pin1 + Button A | Changes to the next role (A → B → C…) |
| Pin1 + Button B | Changes to the next group (1 → 2 … 9) |
| Touch the logo (no buttons) | Shows current role and group (e.g. A1, B3) |

`microbitML` automatically saves the configuration. Avoid group 0.

### 3. Operate the counter

- **Only the micro:bit with role A** responds to the buttons.
- **Button A** or **Button B** increments the counter by 1.
- When a digit reaches the configured base, it resets to 0 and sends a radio message to the next role to add 1 (carry).
- Each micro:bit shows its current digit at all times.

!!! tip
    To read the full number, look at the screens from right to left: **A** is the least significant digit, **B** is the next, etc.

---

## Configurable parameters in the code

At the top of `main.py`:

```python
base = 5          # Each digit counts from 0 to (base-1)
numberLength = 3  # Number of micro:bits / counter digits
```

If `base = 2` is set, the counter will be binary. If `numberLength = 4` is set, 4 micro:bits with roles A, B, C and D are needed.

---

## File structure

```
mbContador/
├── main.py          ← Main program
├── mbContador.hex   ← Pre-compiled firmware
└── README.md

microbitml.py        ← Shared library (load together with main.py)
```

---

License GPLv3  
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
