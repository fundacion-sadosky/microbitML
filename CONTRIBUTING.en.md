🌐 [Español](CONTRIBUTING.md)

# Contributing to microbitML

Thank you for your interest! microbitML welcomes contributions from people with very different profiles.

For detailed guides, see the [contribution documentation](docs/contributing/).

---

## Contribution profiles

| Your profile | What you can contribute |
|---|---|
| **Teacher / writer / domain expert** | New pedagogical activities, documentation improvements, real classroom usage reports |
| **Python developer** | New firmware activities, improvements to the `microbitml.py` framework, improvements to the desktop app |
| **Hardware designer** | Shields, expansion modules or other complementary physical designs for micro:bit |

## Process

1. **Fork** the repository
2. Create a descriptive **branch** (`feat/new-activity`, `fix/serial-timeout`, `docs/sensor-guide`)
3. Open a **Pull Request** describing what changes and why

## Firmware and physical hardware

microbitML generates activities that involve real hardware: sensors, actuators and the micro:bit board itself. Before opening a PR with firmware changes:

- **Test on real hardware.** There is no automated test suite; validation is manual.
- If the activity uses additional peripherals (sensors, servos, displays), document the circuit in the activity README.
- If you contribute a **hardware design** (PCB, schematic, KiCad files), the CERN-OHL-S v2 license applies (see license table below).

## Licenses

By contributing you agree that your contribution falls under the applicable licenses:

| Contribution type | License |
|---|---|
| Source code (`.py`, `.js`, etc.) | [GPLv3](LICENSE) |
| Documentation (`.md` files, guides) | [CC BY-SA 4.0](LICENSE-docs) |
| Hardware designs (PCB, KiCad, schematics) | CERN-OHL-S v2 |

At the current scale of the project, license is assumed by act of contribution (no CLA/DCO).
If the project grows, implementing a [DCO](https://developercertificate.org/) will be evaluated.

## Code of conduct and child safeguarding

This project follows the [Code of Conduct](CODE_OF_CONDUCT.en.md) based on
Contributor Covenant 2.1. By participating, you commit to respecting it.

microbitML is used in educational environments with underage students. The child
protection principles are consistent with the
[Safeguarding Policy](https://microbit.org/safeguarding/) of the Micro:bit Educational
Foundation. In particular:

- Project spaces must be appropriate for minors
- In online channels, prefer public communication; avoid unsolicited direct messages.
- Safeguarding incidents can be reported to [safeguarding@microbit.org](mailto:safeguarding@microbit.org).

Firmware contributions that use sensors, actuators or other physical peripherals
in school contexts must document the relevant safety precautions in the activity README.
