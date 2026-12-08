🌐 [Español](README.md)

# mbQbell — The CHSH game: classical team versus quantum team

Activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.

A game that demonstrates quantum properties such as non-locality and entanglement.
Two teams play **the same game at the same time**: one answers a bit with the buttons, the other uses the buttons to choose the angle at which they measure a pair of (simulated) entangled qubits. After hundreds of rounds a gap appears that no classical strategy can reach: **75 % versus 85 %**. It is a playful demonstration of Bell's inequality.
For an explanation that needs no prior study of Quantum Mechanics, see [this article](https://medium.com/@galihlprakoso/quantum-computing-how-to-intuitively-understand-the-chsh-game-a9212ca6893b), and for detailed notes, study [this one from IBM Quantum](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/chsh-game).

---

## What practice does this activity apply?

- **Quantum computing**: entanglement, measuring in a rotated basis, and why the pair cannot be used to send messages.
- **Boolean logic**: the rule of the game is `x AND y == a XOR b`.
- **Strategy and probability**: why no classical strategy, deterministic or random, wins more than 75 % of the rounds.
- **Frequency and statistical error**: how many rounds it takes to tell 75 % from 85 %.
- **Distributed systems**: radio is broadcast, and each player's privacy is upheld by the code, not by the medium.

---

## How many micro:bits are needed?

**5 per group**. With 3 you can play with a single team: referee + Alice + Bob, or referee + Carla + Daniel.

| Role | Who | Receives | Answers |
|------|-----|----------|---------|
| R | **Referee** | — | Draws `x` and `y`, acts as the source of the entangled pair, scores and reports everything over the serial console |
| A | **Alice** ("Alicia"), quantum team | `x` | Chooses the measurement angle: button A = 0, button B = π/4. Shakes to measure |
| B | **Bob** ("Beto"), quantum team | `y` | Chooses the measurement angle: button A = π/8, button B = −π/8. Shakes to measure |
| C | **Carla**, classical team | `x` | Chooses the bit: button A = 0, button B = 1. Shakes to answer |
| D | **Daniel**, classical team | `y` | Chooses the bit: button A = 0, button B = 1. Shakes to answer |

All micro:bits run the *same program* (`main.py`). The only difference between them is the configured role.

| Options for each member | Button A | Button B |
|---|---|---|
| *Alice* (angle at which their qubit is measured) | ![](README.d/cuantico-Alicia-botonA.png) | ![](README.d/cuantico-Alicia-botonB.png) |
| *Bob* (angle at which their qubit is measured) | ![](README.d/cuantico-Beto-botonA.png) | ![](README.d/cuantico-Beto-botonB.png) |
| *Carla* (sets their bit) | 0 | 1 |
| *Daniel* (sets their bit) | 0 | 1 |

---

## The rules

1. **Before the game**, each team may agree on a strategy.
2. **In each round** the referee draws two random bits: `x`, which goes to Alice and Carla, and `y`, which goes to Bob and Daniel. From the moment the question arrives until they answer, **teammates do not talk**.
3. Each player answers one bit: Alice `a`, Bob `b`, Carla `c` and Daniel `d`. On the classical team, the player chooses the bit. On the quantum team, the player chooses the angle and the bit comes from measuring their qubit.
4. The team **wins the round** if `x AND y == a XOR b`, that is:

| x | y | x AND y | they win if… |
|---|---|---------|--------------|
| 0 | 0 | 0 | they answer **the same** |
| 0 | 1 | 0 | they answer **the same** |
| 1 | 0 | 0 | they answer **the same** |
| 1 | 1 | 1 | they answer **differently** |

### Strategies for each team

Always answering the same wins 3 out of 4 cases: 75 %. **No** classical strategy does better. The quantum team reaches cos²(π/8) ≈ 85.4 % if each player chooses **button A when their bit is 0 and B when it is 1**. They have to find that strategy themselves: choosing without looking at the bit, they win less than the classical team.

---

## How to use the activity

### 1. Load the program

Load [`main.py`](main.py), from this folder, and [`microbitml.py`](../microbitml.py), from the root of the repo, into the [official editor](https://python.microbit.org/v/3) and download the `.hex` to each micro:bit. You can also download to each micro:bit the [`mbQbell.hex`](mbQbell.hex) already provided in this folder.

If the editor gives the error "No storage space", run the contents of `main.py` through a "code minifier" such as https://python-minifier.com/

**The code is not compatible with MakeCode.**

### 2. Configure role and group on each micro:bit

Freshly loaded, every micro:bit is a referee (`R`) in group 1. **To enter configuration mode:** connect Pin1 to GND with a wire. While the cable is connected, the display alternates the current role and group, and the buttons change them:

| Action | Effect |
|--------|--------|
| Pin1 to GND, no buttons | Shows the current role and group, alternating |
| Pin1 + Button A | Next role (R → A → B → C → D → R) |
| Pin1 + Button B | Next group (1 → 2 … 9) |
| Remove the cable | Saves the configuration on the micro:bit, if it changed, and returns to the activity |

To see how a micro:bit is configured, just connect the cable and remove it without pressing anything. This activity does not use the logo.

If two referees end up in the same group, when a round starts the other one shows a **confused face**: reconfigure one of them.

### 3. Play

**The referee** (best connected by USB to a computer):

| Action | Effect |
|--------|--------|
| Button A | A new round |
| Button B | Changes the pace: manual → slow automatic (a round every 8 s) → fast automatic (every 4 s) |
| Shake | Resets the score |

Its display shows **two bars** growing from bottom to top, 10 % at a time: the left columns are the quantum team and the right ones the classical team. **85 % reaches the top row and 75 % does not.** In the middle column, the top LED shows the pace (off manual, dim slow, bright fast) and the bottom one that a round is waiting for answers.

**The players** see a **sleeping face** until the first round. Then:

1. They see **bright** the bit they were given.
2. They choose with the buttons, and may change their mind. Meanwhile the display **alternates** their bit with what they chose: Carla and Daniel see the 0 or 1 at half brightness, and Alice and Bob see the angle drawn.
3. They **shake** to send. From then on the choice is final. They see **dim** the bit they answered, which on the quantum team is the measurement result.

The angles are drawn with the left (or right) column as the axis and a line as the measurement:

```
 0            π/8          −π/8         π/4
 #....        #...#        #...#        #....
 #....        #..#.        .#..#        #....
 #....        #.#..        ..#.#        #....
 #....        ##...        ...##        #....
 #....        #....        ....#        #####
```

The drawing shows **twice** the angle (0°, 45°, −45° and 90°), as on the Bloch sphere: two orthogonal measurements, 90° apart in the plane, face each other there.

**The referee's serial console** (in the web editor, "Show serial") reports each round:

```
ronda 412 : referee_envia(x=1,y=1) -> equipo_cuantico_responde(1,0) -> (gana, eficiencia 87/101 es 86% angulos 45.0 -22.5)
(86, 74)
--------------------------------------------------------------------------------
ronda 412 : referee_envia(x=1,y=1) -> equipo_clasico_responde(0,0) -> (pierde, eficiencia 74/100 es 74%)
(86, 74)
--------------------------------------------------------------------------------
```

(`ronda` = round, `referee_envia` = referee sends, `equipo_…_responde` = team … answers, `gana`/`pierde` = wins/loses, `eficiencia … es` = efficiency … is, `angulos` = angles.) The lines in parentheses are the two percentages; the [Mu](https://codewith.mu/) plotter draws them as two curves pulling apart and ignores the other lines. Thonny's plotter does not work here: it only joins consecutive lines with the same text. If a team leaves a round half answered, it says `incompleta: no cuenta` (incomplete: not counted).

### A possible class sequence

1. **Classical only, manual.** Carla and Daniel agree on a strategy and play about 20 rounds. Does anyone find one that always wins?
2. **Try them all.** There are 16 deterministic strategies (each player chooses what to answer to 0 and to 1). None wins all four cases.
3. **The quantum team, with no hints.** Alice and Bob have to discover which button to use depending on their bit. What happens if they always choose the same one?
4. **Both at once, automatic**, to compare with the same questions.
5. **Pool the tables.** With 30 rounds per group, each table's error is about ±7 %. Adding up the scores of every group in the classroom, 75 and 85 separate clearly.

---

## What to discuss afterwards

- **Why does no classical strategy beat 75 %?** There are 16 deterministic ones and they can all be checked. A random strategy is a draw among deterministic ones, so it cannot beat the best of them either.
- **Does Alice learn Bob's bit?** No. Alice on her own gets 0 or 1 half the time each, whatever Bob does. What the angles change is **how often they agree**, and that is only visible when both results are put together. That is why the pair cannot be used to send messages.
- **Where is the trick in this simulation?** To draw the pair, the referee needs **both angles**: there is a hidden channel between Alice and Bob that goes through it. Bell's theorem says this cannot be avoided: **no classical simulation without communication reaches 85 %**. A real entangled pair does, with no channel at all. That is what is strange about quantum physics, and it is exactly what a micro:bit cannot imitate.
- **Could the referee cheat and give the quantum team 100 %?** In the code, yes: it knows `x` and `y`. Physics does not allow it, because the quantum maximum is cos²(π/8) (Tsirelson's bound). The "quantum" team not always winning is a hint that no messages are hidden.
- **Radio is broadcast.** The packet with Daniel's bit also reaches Carla's micro:bit, which ignores it because the code tells it to. What if it did not? The classical team would always win, by doing the same trick the referee does with the angles.
- **The pair alone is not enough.** If Alice and Bob always choose button A, they win about 68 %: worse than always answering 0. Entanglement only helps with the right strategy, which uses the bit to **choose how to measure**, not to decide what to answer.
- **How many rounds are needed?** The error of a proportion is roughly √(p(1−p)/n): with 100 rounds, ±4 %. 75 and 85 only separate clearly from about 100 rounds on.
- **Moving the angles.** With all `ANGULOS` at 0, Alice and Bob always answer the same and fall back to 75 %. An angle with no drawing is shown as 0 or 1, depending on the button. Are there better angles than the ones in the program?

---

## Configurable parameters in the code

At the top of [`main.py`](main.py).

```python
ANGULOS = {'A': (0.0, 45.0),    # Alice: angle in degrees with button A, with B
           'B': (22.5, -22.5)}  # Bob: with button A, with B
CADENCIAS = (None, 8000, 4000)  # ms between automatic rounds; None = manual
REENVIOS = 3                    # each message goes out 3 times, in case one is lost
MS_ALTERNA = 600                # the bit and the choice alternate every 600 ms
BRILLO_ELECCION = 5             # brightness of the choice, before shaking
BRILLO_RESPUESTA = 3            # brightness of the answer, once sent
```

---

## File structure

```
mbQbell/
├── main.py                            ← Master program
├── mbQbell.hex                        ← Compiled, ready to download to every micro:bit
├── notas-de-diseno.md                 ← Why it is built this way: messages, topology, simulation (in Spanish)
├── pantallas.py-main.py               ← Accessory program: shows the angle drawings
├── mbQbell-pantallas-classroom.html   ← The same accessory program, saved from micro:bit classroom
└── README.md
```

---

## Credits

Reading the CHSH game as angles on a circle follows Galih Laras Prakoso's article [*Quantum Computing: How to Intuitively Understand The CHSH Game*](https://medium.com/@galihlprakoso/quantum-computing-how-to-intuitively-understand-the-chsh-game-a9212ca6893b) (Medium, 2024).

---
GPLv3 License
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
