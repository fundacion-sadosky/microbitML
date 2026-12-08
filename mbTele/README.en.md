🌐 [Español](README.md)

# mbTele

A tube TV spread across the classroom.

# Description

One micro:bit is the **station** and all the others are **TVs**. The station
chooses with its buttons what goes on air and broadcasts it by radio; the TVs
show it for ten seconds and go back to their static.

The **group is the channel**: several stations can coexist in the classroom,
and each TV tunes in to its own. Two stations on the same channel step on
each other, and the activity detects it and shows a warning on the display.

| Role | Function |
|------|----------|
| `R` | Receiver ("Receptor"): the TV. It is the default role after flashing |
| `E` | Transmitter ("Emisor"): the station. It decides what goes on air |

All micro:bits run **the same program**. The only difference between them is
the role and group configured on each one.

# How to play

1. Configure one micro:bit as `E` and the rest as `R`, all in the same
   group (see [role and group configuration](../docs/guias/configuracion.en.md)).
2. The TVs start with static: there is no signal.
3. On the station, press **A**, **B**, or **both at once**: each
   combination puts a different image on air.
4. Every TV on the channel shows it at the same time, for ten seconds.

# What to discuss afterwards

The activity is small on purpose: what is interesting is what it lets you see.

**Nobody receives what they are not tuned to.** Change a TV's group while the
station is transmitting and ask why it stopped seeing it. It is the first
intuition of addressing, and it is felt with the body instead of read from a
diagram.

**What arrives by radio is not trusted.** The TV does not hand what it
received straight to the display: first it checks that it is five rows of
five digits. If not, it discards it and carries on with its static. Try
deliberately broadcasting garbage from another micro:bit and show that the TV
does not hang. That opens the conversation about validating input, the most
basic security habit there is.

**The `:` that cannot be used.** `Image()` strings separate rows with `:`,
and `microbitml` uses `:` to separate the fields of a message. Sending the
image as is means **a single row** arrives on the other side. The activity
solves it by sending it with commas. It is one of those format clashes that
show up all the time and are hardly ever explained.

**The static is not random.** It is six hand-drawn frames that cycle,
because drawing 25 random pixels per frame would burn CPU forever on a device
that also has to attend to the radio. Ask whether it shows, and how much
would have to be added for it not to.

# Configurable parameters in the code

```python
MS_PERSISTENCIA = 10000   # how long what is received stays on the display
MS_ANTIRREBOTE = 250      # after transmitting, ignores the buttons for a while
MS_PANTALLA = 120         # the static frame
AL_AIRE = {...}           # the three images, as Image() strings
ESTATICA = (...)          # the pre-drawn static frames
```

# Installation

**Quick:** copy `microbitml.py` and `main.py` into the editor at
[python.microbit.org](https://python.microbit.org) and download the `.hex` to
each micro:bit.

You can also download the `.hex` already provided in the repo to each
micro:bit.

# File structure

```
mbTele/
├── main.py          ← the program (master, with comments)
└── README.md
microbitml.py        ← the shared library, at the root of the repo
```

# License

[GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
