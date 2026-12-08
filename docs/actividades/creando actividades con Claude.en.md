---
title: Creating activities with Claude
description: How to use the microbitml-actividad-abm skill to create, modify or remove microbitML activities with help from Claude Code.
---

# Creating activities with Claude

This repository includes a **skill** for [Claude Code](https://claude.com/claude-code): a set of instructions the assistant loads when it works on an activity. It is called `microbitml-actividad-abm` (ABM, from the Spanish *alta, baja y modificación*: create, remove and modify) and lives in [`.claude/skills/microbitml-actividad-abm/`](https://github.com/fundacion-sadosky/microbitML/tree/main/.claude/skills/microbitml-actividad-abm).

The skill gathers what was learned while writing the activities in the repo, so that a new activity does not repeat the same mistakes. Its contents are written in Spanish, like the rest of the code.

## When it kicks in

You do not need to name it. Claude uses it when a request is about an `mb*` activity or `microbitml.py`, or mentions micro:bit, roles, groups, radio or a name like *mbSomething*. For example:

- "I want a new activity where three micro:bits vote and a fourth one counts."
- "Add an observer role to mbContador."
- "Why won't the web editor build the `.hex` for mbSnake?"

## The central idea

All the micro:bits in an activity run **the same program**. The only thing that tells them apart is the **role** and the **group**, set with the Pin1 cable and the buttons. That gives the framework its teaching rule: if a single role could complete the activity on its own, there is no activity.

## What it will ask you

To create an activity, the skill needs only three things:

1. **The name**: the folder (`mbSomething`) and a radio identifier of at most 5 characters, different from those of the other activities.
2. **The roles**: one letter each, easy to read on the LED display.
3. **Who talks to whom**: a table of which role sends which message and which role handles it.

From that table, Claude works out the **radio topology** and explains why it chose it. The five in the repo are: authority + mirror (mbSnake), chain (mbContador), convergence (mbPerceptron), broadcast (mbTele) and star with a hub (mbClassquiz).

## What it produces

- A `main.py` built from a template with a **cooperative scheduler**: no task blocks, because a single long `sleep` freezes every display.
- **Validation of everything that arrives by radio**: on the micro:bit, an unhandled exception leaves the device dead with a sad face.
- A **test bench** that simulates several micro:bits on the PC, with a fake clock and fake radio, to try out the dynamics before taking them to the classroom.
- A **minified** version for the web editor, which has about 30 KB for `main.py` and `microbitml.py` together.
- The **documentation**: the skill lists the ten files that must be touched for the activity to show up on the site, in the README and in the configuration guide.

## Before taking it to the classroom

The skill ends with a checklist: short identifier, a first role that is useful on its own, radio drained without blocking, test bench passing, size within the limit, and a **what to discuss afterwards** section. A framework activity does not end when the game ends.

## Getting started

Open the repository with Claude Code and describe the dynamics in plain language. If any of the three pieces of information is missing, Claude will ask for it. For the full technical detail, read [`SKILL.md`](https://github.com/fundacion-sadosky/microbitML/blob/main/.claude/skills/microbitml-actividad-abm/SKILL.md) and its references.
