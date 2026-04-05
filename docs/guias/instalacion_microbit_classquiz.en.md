---
title: Microbit-ClassQuiz Installation
description: Requirements and installation steps for the PC program that connects micro:bits with ClassQuiz
---

# Microbit-ClassQuiz Installation

This guide covers the installation of the necessary environment to work with microbitML: the web editor for programming the micro:bits and the PC program that connects them with the ClassQuiz platform.

---

## Hardware requirements

- **BBC micro:bit V2** (version V1 is not compatible)
- Micro-B USB cable to connect the micro:bit to the PC
- Alligator clip or jumper to connect Pin1 to GND (role/group configuration)

---

## 1. micro:bit web editor

The official MicroPython editor for micro:bit is the main tool for writing and loading code onto the devices.

**Access:** [https://python.microbit.org/v/3](https://python.microbit.org/v/3)

No installation required. Works in any modern browser (Chrome, Firefox, Edge). Chrome is recommended for better WebUSB support.

!!! note
    The web editor allows loading multiple files onto the micro:bit. For microbitML activities, at least two files are always needed: `microbitml.py` and the activity's `main.py`.

---

## 2. Python for PC (graphical interface)

The graphical interface that connects the micro:bits with the ClassQuiz platform requires Python installed on the teacher's PC.

### Requirements

- **Python 3.12 or higher**
- **pip** (included with Python)
- **Tkinter** (included with Python on Windows; on Linux may require separate installation)

### Windows

1. Download Python from [python.org/downloads](https://www.python.org/downloads/)
2. During installation, check **"Add Python to PATH"**
3. Verify the installation:

```powershell
python --version
pip --version
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3.12 python3.12-venv python3-tk
```

### Project installation

```bash
# Clone the repository
git clone https://github.com/fundacion-sadosky/microbitML
cd microbitML/mbClassquiz/Interface_grafica

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Main dependencies

The `requirements.txt` file contains the following libraries:

| Library | Function |
|---|---|
| `pyserial` | USB serial communication with the hub micro:bit |
| `Flask` + `Flask-SocketIO` | Local web server for the interface |
| `python-socketio[client]` | Socket.IO client to connect with ClassQuiz |
| `python-engineio` | Transport engine for Socket.IO |
| `requests` | HTTP requests |
| `websocket-client` | WebSocket transport |

### Run the interface

```bash
# With the virtual environment activated
python main.py
```

The **Microbit Proxy** window will open with USB connection controls and activity selection.

!!! warning
    On Windows, the micro:bit serial port appears as `COMx`. On Linux it appears as `/dev/ttyACMx`. If the port does not appear, verify that the micro:bit is connected and that the USB driver is installed.

---

## Quick verification

Once everything is installed, verify that each component works:

| Component | Verification |
|---|---|
| micro:bit editor | Open [python.microbit.org](https://python.microbit.org/v/3) in the browser |
| Python PC | Run `python main.py` from `Interface_grafica/` |
| Connected micro:bit | The serial port appears in the graphical interface when pressing "Detect" |

!!! tip
    For the self-hosted ClassQuiz server installation, see the [ClassQuiz Installation](instalacion_classquiz.md) guide.
