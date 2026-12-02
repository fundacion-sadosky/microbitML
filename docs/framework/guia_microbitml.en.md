---
title: microbitml Usage Guide
description: Radio and memory on micro:bit with MicroPython
---

# microbitml Usage Guide

Radio and memory on micro:bit with MicroPython

## What is microbitml?

microbitml is a library-framework that simplifies radio communication between micro:bits and saving data to flash memory. It consists of two main classes:

```python
from microbitml import Radio, ConfigManager

radio = Radio(activity='my_app')       # communication
config = ConfigManager(roles=['A','B'], grupos_max=4)  # memory
```

---

## Part 1: Radio Communication

All messages share the same structure: a name followed by optional data. The library automatically adds group and role to all messages. The `device_id` is optionally included with `device_id=True`.

### Message Object

`radio.receive()` always returns a `Message` object with the following fields:

| Field     | Type    | Description                                                  |
|-----------|---------|--------------------------------------------------------------|
| `valid`   | bool    | `True` if the message is valid for this device               |
| `act`     | str     | Activity of the received message (up to 5 chars) (prefix before `:`) |
| `name`    | str     | Command name (without `_GR`/`_DGR` suffixes)                |
| `devID`   | str     | Sender device ID (if `device_id=True` was used)             |
| `grp`     | int     | Sender's group                                               |
| `rol`     | str     | Sender's role                                                |
| `valores` | list    | List of strings with additional data. Empty `[]` if no data |

If a message does not include a field, it is `None`. `valores` is always a list (empty if no data).

---

### Case 1 — Simple message (name only)

Useful for commands that need no additional data, such as asking devices to identify themselves.

**SENDER — send()**
```python
# Send only a command name
radio.send("REPORT")
```

**RECEIVER — receive()**
```python
# Receive any message
msg = radio.receive()
if msg.valid:
    print(msg.name)  # 'REPORT'
```

!!! tip
    `radio.receive()` without a filter captures any message. Use `msg.name` to know what arrived.

---

### Case 2 — Message with type filter

When only messages of a specific type are needed, pass the name as a filter. Other messages are ignored.

**SENDER — send()**
```python
# Send a numeric value
radio.send("VALUE", 42)
```

**RECEIVER — receive()**
```python
# Receive only 'VALUE' messages
msg = radio.receive('VALUE')
if msg.valid:
    num = int(msg.valores[0])
    print(num)  # 42
```

!!! tip
    `msg.valores` is a list of strings. Always convert to the needed type: `int()`, `str()`, etc.

The filter also accepts a list to listen for multiple types:
```python
msg = radio.receive(['VALUE', 'REPORT'])
```

---

### Case 3 — Message with device_id (sender identification)

Used when the receiver needs to know exactly which device sent the message, for example to confirm registrations or reply to a specific one.

**SENDER — send()**
```python
# Full identification
radio.send("ID", "cqz", device_id=True)
```

**RECEIVER — receive()**
```python
# Access all fields
msg = radio.receive('ID')
if msg.valid:
    print(msg.devID)       # sender id
    print(msg.grp)         # group
    print(msg.rol)         # role
    print(msg.valores[0])  # 'cqz'
```

!!! tip
    Once Radio is instantiated, the ID is available at `radio.device_id` for comparisons:

    ```python
    radio = Radio(activity='my_app', channel=5)
    print(radio.device_id)  # e.g.: 'a1b2c3d4'
    ```

---

### Case 4 — Message with group and role (always included)

Group and role are always included in all CMD messages. No extra parameter needed. By default `receive()` filters and accepts only messages from the device's own group or from group 0 (broadcast).

**SENDER — send()**
```python
# Group and role are always included
radio.send("VALUE", 7)
```

**RECEIVER — receive()**
```python
# Read group, role and value
msg = radio.receive('VALUE')
if msg.valid:
    print(msg.grp)         # e.g.: 3
    print(msg.rol)         # e.g.: 'A'
    print(msg.valores[0])  # '7'
```

!!! tip
    Group and role live in `ConfigManager` and require that you have called `configure()` first:

    ```python
    # Group and role live in ConfigManager
    config.get('grupo')  # e.g.: 3
    config.get('role')   # e.g.: 'A'

    # Radio also stores them, but only after configure()
    radio.configure(group=config.get('grupo'), role=config.get('role'))
    radio.group  # '3' (string)
    radio.role   # 'A'
    ```

---

### Case 5 — Send list of values (packed=True)

`packed=True` converts a list into a comma-separated field so it does not collide with metadata fields (devID, group, role). The receiver splits it automatically, so `valores[]` is indexable normally.

**SENDER — send()**
```python
# Send list as a single field
options = ['A', 'C']
radio.send("ANSWER", options, device_id=True, packed=True)
```

**RECEIVER — receive()**
```python
# Receive and split
msg = radio.receive('ANSWER')
if msg.valid:
    msg.valores[0]  # 'A'
    msg.valores[1]  # 'C'
```

!!! tip
    Without `packed`, passing `['A','C']` as a direct argument also works, but with `device_id=True` the parser would confuse them with metadata fields.

---

### Case 6 — Message directed to a specific device

To send a command to a single device, send the device id as a message. The receiver can verify that the message's device_id matches its own.

**SENDER — send()**
```python
# Send target ID as argument
target_id = 'abc123'
radio.send("ACK", target_id)
```

**RECEIVER — receive()**
```python
# Verify it's for me
msg = radio.receive('ACK')
if msg.valid:
    if msg.valores[0] == radio.device_id:
        print('That is me!')
```

!!! tip
    `radio.device_id` contains the unique ID of the current device, generated from hardware.

---

### Case 7 — Receive messages from all groups (full=True)

Used by the hub to listen to messages from any group, without filtering by own group.

**RECEIVER — receive()**
```python
# Hub listens to all groups
msg = radio.receive(full=True)
if msg.valid:
    print(msg.name)
    print(msg.grp)   # sender's group (any)
    print(msg.rol)
```

!!! tip
    By default `receive()` discards messages from other groups. `full=True` disables that filter.

---

### Case 8 — Send raw message without CMD structure

`CMD=False` allows sending a raw string directly over radio, without the activity prefix or suffix structure.

**SENDER — send()**
```python
# Send a raw payload
radio.send("my_custom_payload", CMD=False)
```

!!! tip
    Useful for interoperating with other firmwares or protocols that do not use the microbitml format.

---

### Case 9 — Direct access to the radio module

The Radio instance exposes the MicroPython radio module directly through `self.radio`. This allows using native module functions when the framework is not sufficient.

```python
from microbitml import Radio

r = Radio(activity='pct')
r.radio.config(channel=0, power=6)
```

!!! tip
    Useful for reconfiguring radio parameters that `configure()` does not expose, such as `length`, `queue` or `power`.

---

### Case 10 — Activity filter bypass (generic hub)

By default, `receive()` discards messages whose activity does not match the receiver's. However, if the device is configured with **group 0 and role A**, the activity filter is disabled. This allows building a generic hub that receives messages from any activity.

**RECEIVER — receive()**
```python
# Generic hub: group 0, role A
radio = Radio(activity='con', channel=0)
# Do not call configure() — group 0 and role A are the defaults

msg = radio.receive(full=True)
if msg.valid:
    print(msg.act)   # sender's activity (e.g.: 'cqz', 'cnt', 'pct')
    print(msg.name)  # command name
    print(msg.grp)   # sender's group
```

!!! tip
    Combine with `full=True` to also accept messages from any group. The `msg.act` field tells you which activity the received message came from.

!!! warning
    This bypass only activates when `group == '0'` and `role == 'A'` (Radio's default values). If `configure()` is called with a different group or role, the activity filter becomes active again.

### Radio protocol (wire format)

When `send()` is used with `CMD=True` (default), the message transmitted over radio has this format:

```
activity:NAME_SUFFIX:field1:field2:...:data
```

The **suffix** determines which metadata fields are included:

| Suffix | Over-the-air structure | Generated with |
|---|---|---|
| `_GR` | `act:NAME_GR:group:role:data` | `send("NAME", data)` |
| `_DGR` | `act:NAME_DGR:devID:group:role:data` | `send("NAME", data, device_id=True)` |
| (no suffix) | `act:NAME:data` | Internal messages without group/role |

**Real examples:**

```
cqz:ID_DGR:a1b2c3d4:3:A:cqz       ← send("ID", "cqz", device_id=True)
cqz:REPORT_GR:0:est                ← send("REPORT") from group 0, role "est"
cnt:CARRY_GR:1:A:B                  ← send("CARRY", "B") from group 1, role A
pct:VALUE_GR:2:A:7                  ← send("VALUE", 7) from group 2, role A
```

With `packed=True`, the list of values is packed with commas into a single field:

```
cqz:ANSWER_DGR:a1b2c3d4:3:A:A,C    ← send("ANSWER", ['A','C'], device_id=True, packed=True)
```

With `CMD=False`, the string is sent as-is, without activity prefix or suffixes:

```
my_custom_payload                    ← send("my_custom_payload", CMD=False)
```

!!! tip
    For debugging, connect a sniffer micro:bit on the same channel using native `radio.receive()` and `print()` the raw message. The `RAW:` field printed by `_read()` on the serial console shows exactly what arrives over the air.

---

### Radio Constructor

```python
radio = Radio(activity='my_app', channel=0)
```

| Parameter  | Type | Default  | Description                                      |
|------------|------|----------|--------------------------------------------------|
| `activity` | str  | `'mbtml'`| Activity prefix (max 5 chars, truncated if longer) |
| `channel`  | int  | `0`      | Radio channel (0-83)                             |

On instantiation, radio is enabled with `power=6`, `length=64`, `queue=10`.

---

### configure()

```python
radio.configure(group, role, channel=None)
```

Assigns group, role and optionally changes the radio channel.

| Parameter | Type     | Description                                          |
|-----------|----------|------------------------------------------------------|
| `group`   | int/str  | Group number                                         |
| `role`    | str      | Device role                                          |
| `channel` | int/None | If provided, reconfigures the radio channel          |

---

### send()

```python
radio.send(name, *args, device_id=False, packed=False, CMD=True)
```

| Parameter   | Type | Default | Description                                  |
|-------------|------|---------|----------------------------------------------|
| `name`      | str  | —       | Command name                                 |
| `*args`     | —    | —       | Additional data                              |
| `device_id` | bool | `False` | Include device ID in the message             |
| `packed`    | bool | `False` | Pack list of args as a single field          |
| `CMD`       | bool | `True`  | `False` sends the raw string without structure |

---

### receive()

```python
msg = radio.receive(filter=None, full=False)
```

| Parameter | Type           | Default | Description                                         |
|-----------|----------------|---------|-----------------------------------------------------|
| `filter`  | str/list/None  | `None`  | Filter by command name(s)                           |
| `full`    | bool           | `False` | `True` accepts messages from any group              |

Always returns a `Message` object. Check `msg.valid` before using the fields.

---

## Part 2: Memory with ConfigManager

ConfigManager saves data to the micro:bit's flash memory. Data survives reboots and disconnections. Uses a plain text file with `key=value` format.

### Constructor

```python
config = ConfigManager(
    config_file='config.cfg',
    roles=['A', 'B', 'Z'],
    grupos_max=9,
    grupos_min=1,
    extra_fields={'valor': 0, 'score': 0}
)
```

| Parameter      | Type  | Default        | Description                                    |
|----------------|-------|----------------|------------------------------------------------|
| `config_file`  | str   | `'config.cfg'` | File name in flash                             |
| `roles`        | list  | `['A','B','Z']`| List of possible roles                         |
| `grupos_max`   | int   | `9`            | Maximum group                                  |
| `grupos_min`   | int   | `1`            | Minimum group                                  |
| `extra_fields` | dict  | `None`         | Additional custom fields to persist            |

!!! tip
    `extra_fields` allows adding any extra data that the app needs to persist.

---

### Saving, reading and modifying data

```python
# Load from flash (on startup)
loaded = config.load()  # returns True if data was already saved

# Read a value
group = config.get('grupo')   # returns the value or None
role = config.get('role')
value = config.get('valor')   # extra field

# Modify a value
config.set('valor', 5)  # only modifies in RAM

# Save to flash
config.save()  # persist all changes
```

!!! warning
    `set()` only modifies in memory. Always call `save()` afterwards for the change to survive a reboot.

!!! note
    If the key **does not exist** in `self.config`, `set()` silently ignores it. Only works with keys declared in `__init__` or `extra_fields`.

---

### Cycling values: next_role() and next_group()

```python
# Advance to the next role in the list (cyclic)
new_role = config.next_role()    # A -> B -> Z -> A ...

# Advance to the next group (cyclic between grupos_min and grupos_max)
new_group = config.next_group()  # 1 -> 2 -> ... -> 9 -> 1
```

!!! tip
    These methods only modify in RAM. Call `config.save()` afterwards if you want to persist.

---

### Typical usage pattern

In almost all apps the flow is: load on startup → read to configure radio → modify if something changes → save.

```python
from microbitml import Radio, ConfigManager

config = ConfigManager(roles=['A','B'], grupos_max=4, grupos_min=1)
config.load()  # recover previous data

radio = Radio(activity='my_app', channel=0)
radio.configure(
    group=config.get('grupo'),
    role=config.get('role')
)

# ... during the app, if the user changes something:
config.set('valor', new_value)
config.save()
```

---

### Interactive configuration mode — config_rg()

Allows the student to change group and role using physical buttons while pin1 is connected to GND with a cable. Very useful for configuring devices without connecting to a PC.

Since version 1.1.0, while the cable is connected the display **alternates role and group** (every `ms` milliseconds), and the configuration is **saved only once, when the cable is removed**, if something changed. Pin1 is read as a **digital input with pull-up** (disconnected 1, to GND 0), not with the touch sensor, which gives false positives on the hardware. To exit, the pin must stay high for `rebote` milliseconds in a row: a loose contact does not end configuration.

```python
# In the activity's configuration task:
if config.en_config(pin1):
    if config.config_rg(pin1, button_a, button_b):
        # Something changed, update radio
        radio.configure(
            group=config.get('grupo'),
            role=config.get('role')
        )
    # config_rg used the display: the activity has to redraw
```

!!! tip
    `config_rg()` blocks while the cable is connected (whoever configures is not using the activity) and returns `True` if something was modified. Presses made **before** connecting the cable do not count.

!!! warning "Do not read pin1 directly"
    To know whether the cable is connected, use `config.en_config(pin1)` and not `pin1.is_touched()` or `pin1.read_digital()`. `is_touched()` changes the pin mode and removes the pull-up; `en_config()` restores it on every read.

**Signature:**
```python
config.en_config(pin)
config.config_rg(pin, button_a, button_b, callback=None, ms=700, rebote=100)
```

| Parameter  | Description                                      |
|------------|--------------------------------------------------|
| `pin`      | Pin that activates config mode (e.g. `pin1`), to GND with a cable |
| `button_a` | Button to cycle role                             |
| `button_b` | Button to cycle group                            |
| `callback` | Optional function to run after each change (no longer needed to show role and group) |
| `ms`       | How often role and group alternate on the display |
| `rebote`   | Milliseconds of pin high to consider the cable removed |

---

### Accessing the role list

`config.roles` contains the original list of roles defined when creating the ConfigManager. Useful for calculating positions or delays.

```python
# Example: calculate a delay proportional to role
config = ConfigManager(roles=['A','B','C','D'], grupos_max=9)
current_role = config.get('role')          # e.g.: 'B'
index = config.roles.index(current_role)   # e.g.: 1
delay = index * 500                        # 0ms, 500ms, 1000ms...
sleep(delay)
radio.send("ID", device_id=True)
```

---

## Quick Reference

| Method | When to use it |
|--------|----------------|
| `radio.send(name)` | Command without extra data |
| `radio.send(name, value)` | Send a numeric or text value |
| `radio.send(..., device_id=True)` | Receiver needs to know the device_id |
| `radio.send(..., packed=True)` | Send a list of values |
| `radio.send(..., CMD=False)` | Send raw string without CMD structure |
| `radio.receive()` | Listen for any message |
| `radio.receive('TYPE')` | Listen for one specific message type |
| `radio.receive(['T1','T2'])` | Listen for multiple message types |
| `radio.receive('TYPE', full=True)` | Hub: listens to all groups |
| `config.load()` | On startup: recover saved data |
| `config.get('key')` | Read a configuration value |
| `config.set('key', value)` | Modify a value in RAM |
| `config.save()` | Persist to flash after a `set()` |
| `config.next_role()` | Advance to the next role (cyclic) |
| `config.next_group()` | Advance to the next group (cyclic) |
| `config.en_config(pin1)` | Is the configuration cable connected? |
| `config.config_rg(...)` | Allow group/role change with buttons |
