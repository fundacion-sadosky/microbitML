---
title: Firmware Loading
description: How to load activity programs onto micro:bits using the web editor or .hex files
---

# Firmware Loading

There are two methods for loading activity firmware onto a micro:bit V2: using the MicroPython **web editor** or with **pre-generated .hex files**.

!!! warning
    microbitML requires **BBC micro:bit V2**. Version V1 is not compatible.

---

## Required files

Each activity requires **two files** loaded onto the micro:bit:

| File | Description |
|---|---|
| `microbitml.py` | Radio communication and persistence framework (common to all activities) |
| `main.py` | Activity-specific program (e.g.: `classquiz.py`, `perceptron.py`) |

!!! note
    Some activities name their main file differently from `main.py` (for example `classquiz.py` or `perceptron.py`). When loading it onto the micro:bit, it should be renamed to `main.py` or kept with the original name as indicated in each activity's documentation.

---

## Method 1: Web editor (recommended)

The official MicroPython editor allows writing, editing and loading code directly from the browser.

### Steps

1. Open [python.microbit.org/v/3](https://python.microbit.org/v/3) in the browser (Chrome is recommended)

2. Connect the micro:bit V2 to the PC with the USB cable

3. In the editor, click **"Project"** (left panel) to see the project files

4. Add `microbitml.py`:
    - Click **"Add file"** or drag the file to the project panel
    - Verify it appears listed as `microbitml.py`

5. Replace the contents of `main.py` with the activity code:
    - Open `main.py` in the editor
    - Paste the activity file contents

6. Connect the micro:bit to the editor:
    - Click the three dots **"..."** next to the "Send to micro:bit" button
    - Select **"Connect"**
    - Choose the micro:bit in the browser dialog

7. Click **"Send to micro:bit"** to flash

!!! tip
    If the browser does not detect the micro:bit, verify that Chrome is being used and that the micro:bit is connected with a USB cable that supports data (not charge-only).

---

## Method 2: Pre-generated .hex files

For each activity there is a ready-to-use `.hex` file that includes both `microbitml.py` and the activity program.

### Steps

1. Download the `.hex` file for the activity:

    | Activity | File |
    |---|---|
    | mbClassquiz (student) | `classquiz.hex` |
    | mbClassquiz (hub) | `concentrador.hex` |
    | mbContador | `mbContador.hex` |
    | mbPerceptron | `perceptron.hex` |

2. Connect the micro:bit V2 to the PC with the USB cable

3. The micro:bit appears as a USB drive (like a flash drive) named **MICROBIT**

4. Drag the `.hex` file to the **MICROBIT** drive

5. The micro:bit's yellow LED will blink during loading. When it stops, loading is complete

!!! warning
    Do not disconnect the micro:bit while the yellow LED is blinking. Interrupting the load can leave the device in an inconsistent state (resolved by re-flashing).

---

## After loading

Once the firmware is loaded:

1. The micro:bit restarts automatically
2. The activity name is briefly shown on the LEDs (e.g.: `cqz`, `cnt`, `pct`)
3. The role and group configuration is lost and resets to default values (Role A, Group 1)
4. [Configure the role and group](configuracion.md) again

---

## Troubleshooting

**The micro:bit does not appear as a USB drive:**
Try a different USB cable. Many cables are charge-only and do not transmit data. The cable must be micro-B with data support.

**Error flashing from the web editor:**
Verify that Chrome is being used. Firefox and Safari do not fully support WebUSB. Also verify that no other program is using the micro:bit's serial port (such as an open serial terminal).

**The micro:bit shows a sad face after flashing:**
This indicates a code error. Connect a serial terminal at 115200 baud to see the error message. Common causes are: missing `microbitml.py` file, syntax error in `main.py`, or use of micro:bit V1 (incompatible).

**The micro:bit does not respond after flashing:**
Hold the reset button (on the back of the micro:bit) for 5 seconds. If that does not work, re-flash the firmware.
