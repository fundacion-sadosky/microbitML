---
title: Role and Group Configuration
description: How to configure role and group on each micro:bit using the physical buttons
---

# Role and Group Configuration

Each micro:bit needs to know its **role** and which **group** it belongs to. The role determines the device's function within the activity, and the group allows multiple teams to work simultaneously in the classroom without interfering with each other.

---

## Concepts

**Role:** Identifies the micro:bit's function within the activity. For example, in mbContador the roles `A`, `B`, `C` represent the digits of the number. In mbClassquiz the roles identify each student within a group.

**Group:** Identifies the team or work table. Micro:bits in the same group communicate with each other. Group `0` is broadcast (reaches everyone).

---

## Configuration method

Configuration is done exclusively with the micro:bit's **physical buttons**. It is not configured from the PC.

### Requirements

- An alligator clip or jumper cable connecting **Pin1 to GND**

### Steps

1. Connect Pin1 to GND with an alligator clip
2. While Pin1 is connected to GND:

| Action | Effect |
|---|---|
| Press **Button A** | Changes to the next role (A → B → C → ... → A) |
| Press **Button B** | Changes to the next group (1 → 2 → ... → 9 → 1) |

3. Disconnect the Pin1 cable to exit configuration mode

!!! tip
    To view the current configuration without modifying it, touch the **logo** (the golden face between the LEDs) on the micro:bit. The role will be shown first, then the group, on the LED display.

---

## Persistence

The configuration is automatically saved to the micro:bit's flash memory each time a value is modified. This means:

- The configuration **survives** if power is disconnected or the micro:bit is restarted
- The configuration **is lost** if new firmware (a .hex file) is flashed

!!! warning
    Every time new firmware is loaded onto the micro:bit, the role and group must be reconfigured.

---

## Available roles by activity

Roles depend on the activity loaded on the micro:bit:

| Activity | Available roles | Description |
|---|---|---|
| mbClassquiz | A, B, C, D, E, Z | Students (A-E) and hub (Z) |
| mbContador | A, B, C, ... | Each role is a digit of the counter |
| mbPerceptron | Z, A, B | Z is the axon, A and B are inputs |
| mbSnake | A, B | Players |

---

## Groups

The group range is configurable per activity, but defaults to **1 to 9**. The group determines which micro:bits communicate with each other over radio.

!!! note
    Messages sent from group `0` are received by all groups (broadcast). Normal micro:bits should never be configured on group 0.

---

## Practical example

To configure a micro:bit as **Role B, Group 3**:

1. Connect Pin1 to GND with an alligator clip
2. Press **Button A** once (changes from A to B)
3. Press **Button B** three times (changes from 1 to 2, from 2 to 3)
4. Verify by touching the logo: it should show `B` and then `3`
5. Disconnect the Pin1 cable

---

## Troubleshooting

**The micro:bit does not respond to buttons in configuration mode:**
Verify that Pin1 is effectively connected to GND. The contact must be firm. Capacitive mode (touching with a finger) does not work for this operation.

**The role or group reverts to the previous value:**
This should not happen since `config_rg()` saves automatically. If it occurs, verify that the flash memory is not full or corrupted. Re-flash the firmware and reconfigure.

**After flashing, the micro:bit starts with role A group 1:**
This is the expected behavior. Flashing new firmware erases the saved configuration. Reconfigure role and group again.
