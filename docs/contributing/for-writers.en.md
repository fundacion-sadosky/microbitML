---
title: Contributing with documentation (for writers)
---

# Contributing with documentation

You do not need to know how to program to contribute to the microbitML documentation.
All you need is [Obsidian](https://obsidian.md) (free) and a GitHub account.

## Setup (one time, ~5 minutes)

1. **Fork** the repository on GitHub
2. **Clone** the repository to your computer
3. Open the `docs/` folder as an **Obsidian vault**
   (`File → Open vault → Open folder as vault → select docs/`)
4. In Obsidian, go to `Settings → Files and links`:
    - **Disable** `Use [[Wikilinks]]` → use standard Markdown links
    - **New link format** → `Relative path to file`

> [!tip] Why disable wikilinks?
> Standard Markdown links (`[text](file.md)`) work everywhere:
> in Obsidian, on GitHub and on the published site.
> Wikilinks (`[[file]]`) only work in Obsidian.

## What can you contribute?

- **New pedagogical activities** — use the template at `docs/_templates/plantilla-readme-actividad.md`
- **Improvements to existing guides** — corrections, clarifications, images, examples
- **Real usage reports** — what worked and what did not in class, with which ages, with which variants
- **Translations** — the documentation is in Spanish; translations into other languages are accepted

## Writing conventions

### What you can use freely

These features work the same in Obsidian and on the published site:

- **Headings** (`# H1` to `#### H4`)
- **Bold**, *italic*, ~~strikethrough~~, ==highlight==
- Standard Markdown links: `[text](another-page.md)`
- Images: `![alt](../assets/image.png)`
- Code blocks with syntax highlighting
- Tables
- Task lists (`- [ ] pending`)
- Mermaid diagrams (inside ` ```mermaid ` blocks)
- Callouts / admonitions:

```text
> [!note] Title here
> Body text here.
>
> Supports **formatting** and `code`.
```

Available callout types: `note`, `tip`, `warning`, `danger`, `example`,
`question`, `quote`, `info`, `bug`, `success`, `failure`, `abstract`.

### What to avoid

| Feature | Why | Alternative |
|---|---|---|
| `[[wikilinks]]` | Not portable | `[text](file.md)` |
| `![[embed]]` | Not portable | Copy the relevant text or link to it |
| `^block-references` | Not portable | Use heading links: `[text](file.md#heading)` |
| Obsidian-only plugins | Do not render on the site | Use standard Markdown |

## How to submit your changes

1. Create a **new branch** for your changes (`docs/descriptive-name`)
2. Write or edit `.md` files inside `docs/`
3. **Commit** and **push** to your fork
4. Open a **Pull Request** on GitHub describing what you changed and why

> [!tip] Preview before submitting
> You can see how the docs will look on the site by asking someone technical to run
> `properdocs serve` locally, or by reviewing the ReadTheDocs preview on the PR.

## Child-appropriate content

microbitML is aimed at students between 10 and 18 years old. All documentation
you contribute must be appropriate for that age range:

- Clear language, without offensive jargon or content inappropriate for minors
- Images and examples suitable for school settings
- If you describe a hardware activity, include relevant safety precautions

This policy is consistent with the [Safeguarding Policy](https://microbit.org/safeguarding/)
of the Micro:bit Educational Foundation.

## License of contributions

The documentation in this project is under [CC BY-SA 4.0](../../LICENSE-docs).
By contributing, you agree that your contribution will be published under that license.
