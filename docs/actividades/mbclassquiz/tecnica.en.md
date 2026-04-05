---
title: mbClassquiz — Technical Documentation
description: Architecture, protocols and internal components of the mbClassquiz system
---

# mbClassquiz — Technical Documentation

Internal system documentation. For the classroom usage guide, see the [activity README](README.md).

---

## Architecture

```
TEACHER (ClassQuiz web)
    ↕ Socket.IO
GRAPHICAL INTERFACE (PC, Python/Flask)
    ↕ USB Serial (115200 baud)
HUB (micro:bit V2)
    ↕ Radio 2.4GHz (channel 0)
STUDENTS (micro:bits V2, up to ~30)
```

---

## Student firmware — classquiz.py

Activity: `cqz` | Channel: 0 | Roles: A, B, C, D, E, Z

### Message protocol

| Message | Direction | Description |
|---|---|---|
| `REPORT` | Hub → Students | Requests identification |
| `ID` | Student → Hub | Response with device_id (includes anti-collision delay) |
| `ACK` | Hub → Student | Registration confirmation |
| `CHECK_REG` | Student → Hub | Checks if already registered (on startup or reconnect) |
| `REG_STATUS` | Hub → Student | Response: OK, NO or CONFLICT |
| `QPARAMS` | Hub → Students | Question type and number of options |
| `POLL` | Hub → Student | Requests answer from a specific student |
| `ANSWER` | Student → Hub | Selected options (packed) |
| `PING` / `PONG` | Bidirectional | Connectivity check |

### Discovery delay

To avoid collisions when all devices respond to `REPORT`, each device calculates a delay based on its group and role:

```python
slot = (group - 1) * len(roles) + role_index
delay = int((slot * 5750) / 53)  # ms
```

### Question types

- `unica`: Selecting one option automatically deselects the others
- `multiple`: Allows selecting multiple options simultaneously

---

## Hub firmware — concentrador.py

Activity: `con` | Channel: 0 | UART: 115200 baud | Group: 0 | Role: A

Generic gateway with no business logic. Translates between radio and USB serial. Operating in group 0 and role A, the hub accepts messages from **any activity and any group** (bypasses microbitml filters).

### Radio → USB

Receives a `Message` object via radio and serializes it to minimal JSON. Includes the `act` field with the source activity of the message:

```json
{"name":"ID","act":"cqz","devID":"a1b2c3d4","grp":3,"rol":"A","valores":["cqz"]}
```

### USB → Radio

Reads JSON from the PC, extracts fields and builds the radio payload with `send(CMD=False)`. Uses the `act` field from the received JSON as the activity prefix in the radio payload. If `act` is not present, uses the hub's own activity (`con`) as fallback.

```json
{"name":"REG_STATUS","act":"cqz","devID":"a1b2c3d4","grp":3,"rol":"C","valores":["OK"]}
```

Is converted into the radio payload:

```
cqz:REG_STATUS_DGR:a1b2c3d4:3:C:OK
```

!!! warning
    The graphical interface (PC) **must include the `act` field** in all JSON messages it sends over serial to the hub. Without this field, the hub re-sends with its own activity (`con`) and the destination devices discard it because it does not match their activity.

### Button events

The hub's physical buttons generate JSON events towards the PC:

```json
{"event":"button_a"}
{"event":"button_b"}
{"event":"logo_touch"}
```

On startup it sends `{"event":"gateway_ready"}`.

!!! warning
    JSON sent over serial must use `separators=(',',':')` without spaces. The hub's parser fails with spaces after the colon.

---

## Graphical interface — Interface_grafica/

Python 3.12+ | Flask + Tkinter | localhost:5000

### Components

| File | Function |
|---|---|
| `main.py` | Entry point, creates Tkinter window |
| `core/app_controller.py` | Main controller, manages apps and serial |
| `core/serial_manager.py` | USB serial with automatic reconnection (10 retries) |
| `core/server.py` | Flask + SocketIO |
| `apps/classquiz/app.py` | Business logic: discovery, polling, answers |
| `apps/classquiz/socketio_manager.py` | Socket.IO clients towards ClassQuiz |
| `apps/monitor/app.py` | Raw USB monitor |

### The `act` field in serial messages

All messages the graphical interface sends over serial to the hub must include the `act` field with the destination activity. This allows the hub to be generic and re-send over radio with the correct activity:

```python
# Example: send REPORT with activity cqz
serial_manager.enviar({
    'name': 'REPORT', 'act': 'cqz',
    'grp': 0, 'rol': 'est', 'valores': []
})
```

In `app.py` and `socketio_manager.py` the activity is defined as the constant `ACTIVITY = 'cqz'` and included in all `serial_manager.enviar()` calls.

### Question flow

1. ClassQuiz emits `set_question_number` via Socket.IO
2. The interface sends `QPARAMS` (with `act: cqz`) over serial to the hub
3. The hub broadcasts over radio to all students with prefix `cqz`
4. Students select options with the buttons
5. The interface starts sequential polling: `POLL` (with `act: cqz`) to each registered device_id
6. Each student replies `ANSWER` with their options
7. The hub re-sends over USB (JSON with `act` from the original message)
8. The interface maps device_id → username and sends to ClassQuiz via Socket.IO

### Dependencies

```
pyserial>=3.5
Flask==3.1.3
Flask-SocketIO==5.3.6
python-socketio[client]==5.11.2
python-engineio==4.9.0
requests>=2.31.0
websocket-client>=1.6.0
```
