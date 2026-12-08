🌐 [Español](README.md)

# microbitML

Educational [framework](https://en.wikipedia.org/wiki/Software_framework) for group activities with [BBC micro:bit](https://github.com/microbit-foundation/) and [MicroPython](https://python.microbit.org).

Micro:bits communicate via radio and are organized into teams. Within each team, each device takes on a different **role**. The entire classroom shares the same radio channel, which also allows for a teacher node (hub+gateway).

microbitML is fully compatible with [micro:bit Classroom](https://classroom.microbit.org/), the official class management tool for micro:bits.


The framework was designed so that the teacher who creates or applies an activity can focus on Vygotsky's **Zone of Proximal Development** (ZPD) as a pedagogical axis: no device can complete an activity alone — the result emerges from peer interaction — which makes collaboration a technical condition with didactic implications. The teacher, with real-time visibility of each group's status from the interface, can selectively intervene as a *more capable peer* exactly where each team needs it. From Erikson's perspective, the activities are calibrated for the transition between the *Industry* stage (building competence, ~10–12 years) and the *Identity* stage (~12–18 years): each student takes on a concrete, differentiated role within the group, generating a sense of individual competence and collective belonging — conditions that foster meaningful learning at those ages.


---

## Requirements

- **Hardware:** 2 or more BBC micro:bit (V1 or V2)
- **Firmware:** web editor [python.microbit.org](https://python.microbit.org) (to load or edit `.py` code); or pre-compiled `.hex` files for direct loading without installing anything
- **Desktop application** (only for mbClassquiz): Python 3.x — see dependencies in `mbClassquiz/Interface_grafica/requirements.txt`

---

## Activities

The activities included in this repository are **reference demonstrations**. Their purpose is twofold: for teachers to use them directly in class, and to serve as a starting point — or material to dissect and discuss — when designing custom activities with the microbitML framework.

Want to create your own? The repo includes a Claude Code *skill* that guides the design, testing and documentation of a new activity: see [Creating activities with Claude](docs/actividades/creando%20actividades%20con%20Claude.en.md).

---

### mbClassquiz — Interactive voting with ClassQuiz.de

→ [Full documentation](docs/actividades/mbclassquiz/README.en.md)

The most complete activity in the repertoire. It integrates micro:bits with [ClassQuiz](https://classquiz.de/), an open-source interactive quiz platform.


![mbClassquiz|height:300](README.d/custom-microbit-classQuiz.svg)

**What makes it special:**

- The teacher creates **any quiz** they want from the ClassQuiz web interface: multiple choice, true/false, open answer. **No programming required**.
- Students vote with physical micro:bits (individually or in groups), and the teacher sees results in real time in their browser.
- ClassQuiz can be installed locally on the teacher's PC or on the school network: **quizzes work with or without an internet connection**.
- A "hub" micro:bit connected via USB to the teacher's PC acts as a gateway: it receives all student answers over radio and forwards them to the desktop application.
- Although any device compatible with [ClassQuiz.de](https://classquiz.de) can vote, this activity can help reduce the number of phones in the classroom, which are being banned worldwide.

**Minimum setup:** 1 hub micro:bit (connected to the teacher's PC) + 1 micro:bit per student (up to ~30).

---

### mbPerceptron — Artificial Intelligence with micro:bits

→ [Full documentation](mbPerceptron/README.en.md)


![quiz taken from https://classquiz.de/view/af8905ad-cb39-4b31-b1d9-ea71c08ddf7b|height:300](README.d/practica_241029.png)


Three micro:bits form a **distributed perceptron**: several act as inputs (dendrites, roles A, B, C, etc.) and one as output (axon, role Z). Without being told what they have in their hands, students infer through direct interaction and discussion which underlying mathematical operation is at play. Then the teacher introduces Machine Learning terminology (weights, activation function, classification, bias) on top of what the students have already discovered.

This activity inspired the creation of the framework in 2024, and its name `microbitML` reflects that it extends native BLE functionality and was originally conceived for Machine Learning. Based on Prof. Fujio Yamamoto's article: [building a Microbit network emulating a MLP](https://sparse-dense.blogspot.com/2018/06/microbittwo-layer-perceptronxor.html). 山本さん、本当にありがとうございました！


---

### mbContador — Distributed numeral systems

→ [Full documentation](mbContador/README.en.md)

Several micro:bits work together as a single counter in base N (configurable). Each device shows one digit of the total number and they communicate via radio to propagate the "carry" when a digit reaches the base limit. All run the same program; the only difference between them is the assigned role.

---

### mbQbell — The CHSH game: classical versus quantum

→ [Full documentation](mbQbell/README.en.md)

Five micro:bits per group: a referee and two teams playing the same game at once. The referee sends each player one bit, and a team wins if `x AND y == a XOR b`. The classical team chooses its bit with the buttons and cannot go above 75 %. The quantum team uses the buttons to choose the angle at which it measures a (simulated) pair of entangled qubits, and if it finds the strategy it reaches 85 %. It is Bell's inequality turned into a game, and the closing discussion is where the trick in the simulation lies.

---

### mbSnake — Collaborative game

→ [Full documentation](mbSnake/README.en.md)

Classic snake game on the 5×5 LED matrix, written in Python for micro:bit by student Tomate Ruso. Example of using the framework with 2 devices in adversary mode: the apple moves when the adversary shakes their micro:bit (as if shaking the apple tree).

---

### mbTele — A tube TV spread across the classroom

→ [Full documentation](mbTele/README.en.md)

One micro:bit is the station and all the others are TVs: the station chooses with its buttons which image goes on air, and the TVs in the same group (the channel) show it for ten seconds before going back to their static. It opens conversations about addressing, about validating what arrives by radio, and about format clashes between an image and a message.

---

## microbitML API

`microbitml.py` is the library that manages activities, adding group and role functionality on top of the micro:bit's native radio communication. It provides two classes:

- **`Radio`** — Extension of the official [Radio](https://microbit.org/get-started/features/radio-and-pins/) library, which facilitates the exchange of structured messages with automatic filtering by activity and group.
- **`ConfigManager`** — Persistence of configuration in flash memory (survives reboots)

The full API documentation with usage examples is available on the project's Properdocs/MkDocs site:
https://microbitML.readthedocs.org

To generate the site locally:

```bash
pip install -r docs-requirements.txt
properdocs serve -f mkdocs.yml
```

---

## Contributing

Contributions are welcome, differentiated by profile:

- **Teachers:** new classroom activities, improvements to pedagogical documentation, real classroom usage reports
- **Developers:** improvements to the `microbitml.py` framework and to the application: `mbClassquiz/concentrador.py`, `mbClassquiz/Interface_grafica`

See [CONTRIBUTING.en.md](CONTRIBUTING.en.md) for details.

By contributing to this repository you agree to the applicable licenses (see Licenses section). For larger-scale projects, implementing a [Developer Certificate of Origin (DCO)](https://developercertificate.org/) will be evaluated.

---

## Credits


Initial contributors, in alphabetical order:

| Name                                                                                                             | Role                            |
|------------------------------------------------------------------------------------------------------------------|---------------------------------|
| Alarcón Lasagno, Ramiro                                                                                          | Doc, SW                         |
| Batlle, Leandro                                                                                                  | Doc, SW, original idea          |
| Medel, Ricardo                                                                                                   | Licenses Doc, FLOSS, OSHW       |
| Prakoso, Galih Laras | Inspiration for mbQbell (the CHSH game as angles) |
| Ruso, Tomate                                                                                                     | mbSnake (original author)       |
| Yamamoto, Fujio                                                                                                  | Framework inspiration           |


*Did you contribute to the project? Open a PR to add your name and contributions.*

This project uses the [BBC Micro:bit](https://www.microbit.org), developed by the [Micro:bit Educational Foundation](https://github.com/microbit-foundation). The Micro:bit Foundation publishes its hardware specifications, firmware and educational resources under open licenses at [github.com/microbit-foundation](https://github.com/microbit-foundation).



---

## Trademarks

The product names and trademarks mentioned in this repository — including **BBC Micro:bit**, **MicroPython**, **MakeCode** and **ClassQuiz** — are the property of their respective owners and are used solely for identification and descriptive purposes.

---

## Nature of the project

microbitML is an independent software framework for building group educational activities with micro:bits. The project provides original source code (MicroPython firmware and a Python desktop application) and pedagogical documentation.

The project does not modify or redistribute the firmware, the MicroPython runtime, or any software or hardware design of the third-party products it integrates.

---

## Warranties and liability

This project is distributed without warranty of any kind, express or implied. The use and any modification of the software are the sole responsibility of the user. See the licenses cited or included in this repository for full terms.

---

## Licenses

| Component | License |
|------------|----------|
| Source code (`.py`, `.js`, and other software files) | [GPLv3](LICENSE) |
| Documentation (`docs/`, `*.md` files) | [CC BY-SA 4.0](LICENSE-docs) |

- (C) 2024 Leandro Batlle
- (C) 2025–2026 Fundación Sadosky

---

<p align="center">
  <a href="https://www.fundacionsadosky.org.ar">Fundación Sadosky</a>
</p>
