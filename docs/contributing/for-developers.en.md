---
title: Contributing (for developers)
---

# Contributing (for developers)

## Project stack

| Layer | Technology | Location |
|---|---|---|
| micro:bit firmware | MicroPython | `microbitml.py`, `mb*/` |
| Desktop app | Python + Flask/SocketIO + Tkinter | `mbClassquiz/Interface_grafica/` |
| Documentation | MkDocs Material + `properdocs` | `docs/`, `mkdocs.yml` |

## Development environment

```bash
# Clone the repository
git clone https://github.com/fundacion-sadosky/microbitML
cd microbitML

# Desktop app
cd mbClassquiz/Interface_grafica
pip install -r requirements.txt
python main.py

# Documentation
cd ../..
pip install -r docs-requirements.txt
properdocs serve   # → http://127.0.0.1:8000
```

## Firmware and physical hardware

`microbitml.py` is **MicroPython** that runs on the micro:bit, not on CPython.
This has concrete implications for contributing:

- **There is no automated test suite.** Validation is manual with real hardware.
- **Test on device before opening the PR.** MicroPython errors (memory,
  unavailable imports, radio) only manifest on hardware.
- If the activity uses **sensors or actuators** (servos, external LEDs, I²C/SPI sensors):
  - Document the circuit in the activity README with a diagram or schematic.
  - Indicate the safe voltage/current limits for the school context.
  - Note whether the sensor requires external power (3V vs 5V).
  - Remember that the hardware is handled by students between 10 and 18 years old under
    teacher supervision: avoid designs with sharp parts, hot surfaces or dangerous
    voltages without proper insulation. See [Safeguarding Policy](https://microbit.org/safeguarding/).
- `mkdocstrings` **cannot analyze** `microbitml.py` or any activity firmware:
  they import MicroPython modules (`from microbit import ...`) that do not exist in CPython.
  There is no auto-generated API docs.

## Hardware designs

If you contribute a hardware design (micro:bit shield, expansion module, PCB):

- Use the **CERN-OHL-S v2** license (strong copyleft equivalent to GPLv3 for hardware).
- Include editable source files (KiCad, not just Gerbers).
- Declare it explicitly in the corresponding activity README.

> [!note] Why CERN-OHL-S and not GPLv3 for hardware?
> GPLv3 was designed for software and leaves grey areas when applied to physical designs
> (manufacturing, finished product, attribution on the object). CERN-OHL-S v2 covers
> those cases explicitly. See [cern-ohl.web.cern.ch](https://cern-ohl.web.cern.ch/).

## Adding a new activity

A typical activity has this structure:

```
mbNewActivity/
├── new_activity.py     # Student node firmware (MicroPython)
├── concentrador.py     # Hub firmware, if applicable (MicroPython)
├── new_activity.hex    # Pre-compiled flashable firmware
├── concentrador.hex    # Pre-compiled hub firmware, if applicable
└── README.md           # Pedagogical and technical description
```

If the activity has a desktop interface, follow the
`Registry + MVC` pattern from `mbClassquiz/Interface_grafica/` (see `CLAUDE.md`).

## Adding a documentation page

1. Create the `.md` file in the appropriate subdirectory of `docs/`
2. Add it to the `nav:` section in `mkdocs.yml`
3. Verify with `properdocs serve` that there are no broken links

## Obsidian compatibility

The `docs/` folder is designed to be opened as an Obsidian vault by non-technical
collaborators. Please:

- Do not add files to `docs/` that break the vault structure
- Do not use syntax that only renders in MkDocs but looks broken in Obsidian
- Keep `docs/.obsidian/` in gitignore
- Verify that your changes render correctly in both `properdocs serve` and Obsidian

## Code license

The code in this project is under [GPLv3](../../LICENSE).
By contributing, you agree that your contribution will be published under that license.
