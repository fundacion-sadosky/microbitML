🌐 [Español](README.md)

# mbPerceptron — Artificial Intelligence with micro:bits

Educational activity for BBC micro:bit based on the [microbitML](https://github.com/fundacion-sadosky/microbitML) library.


This activity inspired the creation of the framework in 2024. Its name, `microbitML`, reflects that it was originally conceived to explore Machine Learning concepts in the classroom. It complements the features of [Micro:bit CreateAI](https://microbit.org/ai/), and can serve as an introduction to the topic of "ML models" before training models with CreateAI.

---

## What does this activity practice?

A **distributed perceptron**: several micro:bits work together to simulate the simplest artificial neuron in Machine Learning. Without being told what they have in their hands, students infer through direct interaction — and group discussion — which underlying mathematical operation is at play. Then the teacher introduces Machine Learning terminology on top of what the students have already discovered.

---

## How many micro:bits are needed?

**3 per group** (roles A, B and Z). Multiple groups can form simultaneously in the classroom; each works on its own group channel without interfering with the others.

| Role | Function | Possible values |
|------|---------|-----------------|
| A | Input / dendrite — sends a count multiplied by **1** | {0, 1, 2, 3} |
| B | Input / dendrite — sends a count multiplied by **2** | {0, 2, 4, 6} |
| Z | Output / axon — sums A and B and applies a binary activation function (true if sum exceeds 6) | vertical bar on / off |

All micro:bits run the same program (`.hex`). The only differences are the role and group configured on each one.

![](README.d/neuronaMB.png)

---

## How to use the activity

### 1. Load the program

Load `perceptron.hex` (drag & drop) onto each micro:bit, or load `perceptron.py` together with `microbitml.py` using the [official editor](https://python.microbit.org/v/3). The code is not compatible with MakeCode.

### 2. Configure role and group on each micro:bit

**To enter configuration mode:** keep Pin1 connected to GND with a cable and press the buttons:

| Action | Effect |
|--------|--------|
| Pin1 + Button A | Changes to the next role (A → B → Z) |
| Pin1 + Button B | Changes to the next group (1 → 2 … 9) |
| Touch the logo (no buttons) | Shows current role and group (e.g. A1, B2) |

`microbitML` automatically saves the configuration and remembers it even if the device is powered off. Avoid group 0: any node that reboots without prior configuration returns to that group.

![](README.d/config_role_group.png)

### 3. Run the activity

- On micro:bits with role A and B: **Button A** increments the count, **Button B** decrements it.
- The Z micro:bit shows a lit vertical bar when the sum exceeds the threshold; off when it does not.
- Role Z updates its screen automatically every time it receives a message from A or B.

![](README.d/z_binary_output.png)

---

## Suggested classroom dynamics

### Phase 1 — Free exploration

Hand out the micro:bits without explaining what they do. Pose the questions:

1. What **two** mathematical operations govern the vertical bar on Z? *(answer: sums A and B, then compares to 6)*
2. What is the difference between A and B? *(A multiplies its count by 1; B by 2)*

Give each group time to interact with the devices and discuss among themselves until they reach a hypothesis.

### Phase 2 — Introduction to ML vocabulary

Once the groups have inferred the answers, the teacher can introduce the following concepts about what the students have already experienced:

- The micro:bits A, B and Z form a **perceptron**: the basic processing unit in Machine Learning.
- A and B store different **weights**, which constitute an **ML model**.
- Z sums the weighted inputs and applies an **activation function**. Its output can be a final **classification**, or — in a more complex **architecture** — feed forward into another **layer** of perceptrons in an **MLP**. Z can also apply a **bias**, also part of the *model*.
- The weights of A and B are fixed in this demo, but the "Learning" part of **Supervised ML** consists of adjusting them through thousands of cycles of exposure to **labeled samples** (*tagged samples*) that form a **dataset**. Each cycle improves the model by applying small changes to the *weights and bias*. This is called **training**, and continues until some metric is satisfactory for the **data scientists** who designed the **ML pipeline**.
- As part of the pipeline, the model is **validated** against a completely new dataset. If the metrics hold, the model is considered ready for production; otherwise, more *training* is needed.
- **Classroom takeaway:** when consuming devices with built-in ML, always keep in mind that classification errors will occur, especially if the underlying *model* was not trained for the application in question.

![](README.d/practica_241029.png)

---

## Credits

Based on Prof. Fujio Yamamoto's article: [building a Microbit network emulating a MLP](https://sparse-dense.blogspot.com/2018/06/microbittwo-layer-perceptronxor.html). 山本さん、本当にありがとうございました！

---

License GPLv3  
(C) 2024–2025 [Leandro Batlle](https://www.linkedin.com/in/lean-b/) — Educational Science and Technology Innovation Area, [Colegio Nacional de Buenos Aires](https://www.cnba.uba.ar)  
(C) 2026 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
