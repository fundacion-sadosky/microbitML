🌐 [Español](README.md)

# mbContador — Distributed Counter in Base N

Educational activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

---

## What does this activity practice?

We will practice numeral systems.

Several micro:bits work **together** as a single counter. Each device shows one digit of the total number, and they communicate with each other via radio when they need to "notify" the next one to advance.

The counting base is configurable. The default is **base 5** (digits 0 to 4), with a **3-digit** number distributed across 3 micro:bits.

### What does counting in base N mean?

In everyday life we count in base 10: when a digit exceeds 9, it resets to 0 and the one to the left increases by 1. In base 5, the same happens at 5. In base 4, at 4.
Examples of quantities (base 10) written in other bases:

| Quantity  | Base 4 | Base 5 | Hexadecimal | Binary    |
|-----------|--------|--------|-------------|-----------|
| 0         | 0      | 0      | 0x0         | 0b0       |
| 1         | 1      | 1      | 0x1         | 0b1       |
| 3         | 3      | 3      | 0x3         | 0b11      |
| 4         | 10     | 4      | 0x4         | 0b100     |
| 5         | 11     | 10     | 0x5         | 0b101     |
| 8         | 20     | 13     | 0x8         | 0b1000    |
| 15        | 33     | 30     | 0xF         | 0b1111    |

---

## How many micro:bits are needed?

There is no fixed number. It is declared with the `numberLength` parameter defined in `main.py` (default: **3**). Each one takes on a **role**:

| Role | Digit it represents       |
|------|---------------------------|
| A    | Units (the smallest)      |
| B    | Next position             |
| C    | Next position             |
| D    | ... and so on             |

All micro:bits **run the same program** (`main.py`). The only difference between them is the role configured on each one.

---

## How to use the activity

### 1. Load the program

You can try the pre-compiled activity by loading the `mbContador.hex` file onto several micro:bits, or use the official editor: [python.microbit.org](https://python.microbit.org). The **same program** runs on all classroom micro:bits (roles and groups are configured at runtime).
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

### 3. Operate the counter

- **Only the micro:bit with role A** responds to the buttons.
- Press **button A** or **button B** to increment the counter by 1.
- When a digit reaches the configured base, it resets to 0 and sends a radio message to the micro:bit with the next role to increment by 1 (carry).
- Each micro:bit shows its current digit on screen at all times.
- To read the full number, look at the screens from right to left: **A** is the least significant digit, **B** is the next, etc.

---

## Configurable parameters in the code

At the top of `main.py` you will find these two variables that can be modified:

```python
base = 5          # Each digit counts from 0 to (base-1)
numberLength = 3  # Number of micro:bits / counter digits
```

If you change `base = 4`, the counter will be in base 4. If you change `numberLength = 4`, you need 4 micro:bits with roles A, B, C and D.

---

## The microbitML library

[microbitML](https://github.com/fundacion-sadosky/microbitML) (`microbitml.py`) is the library that enables communication between micro:bits and the management of group activities. It provides two main classes:

### `Radio` — Communication between devices

Handles sending and receiving messages over radio in a structured way, automatically filtering messages that do not belong to this activity or group.

**How it is used in mbContador:**

```python
self.radio = mbml.Radio(activity="cnt", channel=0)
self.radio.configure(group=group, role=role)

# Send a "carry notification" to the next digit:
self.radio.send("CARRY", next_role)

# Receive messages:
message = self.radio.receive()
if message.valid and message.name == 'CARRY':
    # process the carry
```

Each message travels with the activity name, group and sender role, which allows multiple groups to work in the classroom simultaneously without interfering with each other.

**Fields of the `Message` object returned by `receive()`:**

| Field        | Content                                         |
|--------------|-------------------------------------------------|
| `valid`      | `True` if the message is valid for this device  |
| `name`       | Name of the received command (e.g. `"CARRY"`)  |
| `grp`        | Sender's group                                  |
| `rol`        | Sender's role                                   |
| `valores`    | List of additional message parameters           |

### `ConfigManager` — Configuration persistence

Saves and retrieves the role and group of each micro:bit in an internal file (`config.cfg`), so the configuration survives reboots.

**How it is used in mbContador:**

```python
self.config = mbml.ConfigManager(
    roles=roles,      # List of possible roles, e.g. ('A', 'B', 'C')
    grupos_max=9,
    grupos_min=1
)
self.config.load()           # Load saved config
self.config.get('role')      # Get current role
self.config.get('grupo')     # Get current group
self.config.save()           # Save config
```

The `config_rg(pin1, button_a, button_b, callback)` method manages configuration mode: it detects whether the logo is being touched and, if so, interprets the buttons as role or group changes instead of game actions.

---

## File structure

```
mbContador/
└── main.py          ← Main program (this file)

microbitml.py        ← Shared library (load together with main.py onto the micro:bit)
```
**Both files** must be loaded in the [official micro:bit editor](https://python.microbit.org/v/3/project).

---
License GPLv3  
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
