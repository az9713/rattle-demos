# Rattle: technical documentation

Rattle is a Rust-like language whose compiler builds a program only when a proof checker accepts its contracts. These docs explain the [anthropics/rattle](https://github.com/anthropics/rattle) repository at commit `3237c1496`, and suggest projects that show what it does.

---

| Section | What is inside |
|---|---|
| [What is Rattle?](overview/what-is-rattle.md) | The purpose, the three artifacts, the demos, and the limits |
| [Key concepts](overview/key-concepts.md) | A definition of each term |
| [Quickstart](getting-started/quickstart.md) | Build the AnTT proof checker on a Windows laptop, and check a theorem |
| [The Rattle language](concepts/rattle-language.md) | Contracts, goals, dialects, loops, and the agent loop |
| [AnTT](concepts/antt.md) | The proof assistant, its commands, its tactics, and its kernels |
| [The x86 and Linux model](concepts/x86-model.md) | The processor model, and how to run programs on it |
| [The trust chain](concepts/trust-chain.md) | What is proved, what is tested, and what is trusted |
| [Completed projects](guides/completed-projects.md) | A summary for beginners of the five projects that we completed |
| [RunPod results](guides/runpod-results.md) | P6 to P9 and the backend recheck on a rented CPU: results, cost, and how Claude Code controlled the Pod |
| [Outstanding tasks](guides/outstanding-tasks.md) | The work that is not done yet, with cost and machine |
| [Showcase projects](guides/showcase-projects.md) | 12 projects for the laptop, Colab, and RunPod |
| [Common issues](troubleshooting/common-issues.md) | Windows checkout failures, WSL downloads, and limits |

New to formal verification? Read [What is Rattle?](overview/what-is-rattle.md) first. Then do the [quickstart](getting-started/quickstart.md).

## Maintenance

- These docs track upstream commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`. Compare them again after an upstream change.
- Prices and cloud limits in the showcase guide are from 2026-12-19. Check them before you spend money.
- The `.html` files are generated from the `.md` files. Do not edit the `.html` files. After each Markdown change, run `python ~/.claude/skills/technical-docs-writer/scripts/md_to_html.py docs`.
- Change the docs in the same commit as the demo that they describe.
