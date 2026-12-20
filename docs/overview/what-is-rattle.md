# What is Rattle?

Rattle is a Rust-like programming language whose compiler refuses to build a program until a proof checker accepts its correctness proofs. Anthropic published it on 2026-12-17 as a research preview under Apache-2.0. The authors do not maintain it and do not accept contributions.

## The problem that Rattle addresses

A unit test checks the inputs that its author selected. An input that no test covers can still cause an overflow, an out-of-bounds read, or a wrong result.

A proof covers every input that the contract allows. The cost was always the human work to write the proof. Rattle assumes that AI agents write most of the code and most of the proofs. A person then reads the contract, and a program checks the proof.

The result is a change in what you review:

| | Tests | Rattle |
|---|---|---|
| Inputs covered | The inputs in the test files | All inputs that satisfy `requires` |
| What a person reviews | The code and the tests | The contracts, the `specs/` folder, and the build file |
| What a wrong implementation does | Passes if no test covers the fault | Does not build |
| What a wrong specification does | Passes | Also passes. No tool finds this fault for you |

The last row is the main limit. A proof shows that the code agrees with the contract. It does not show that the contract says what you wanted.

## The three artifacts

| Folder | What it is | Written in |
|---|---|---|
| [`rattle/`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) | The language: compiler, program logic, standard library, examples | Rattle and AnTT |
| [`antt/`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/README.md) | AnTT (say "ant"): the proof assistant that holds all contracts and proofs | Rust |
| [`x86-model/`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/README.md) | A formal model of x86-64 processors and of Linux processes | Lean and AnTT |

Two small folders support agents: `skills/rattle` and `skills/antt`. They use the Agent Skills format, so Claude Code can load them.

## How the artifacts connect

```text
 your program (.rt)          your contracts (requires / ensures)
        |                                |
        v                                v
 front end (TRUSTED)  ----------->  proof obligations over MIR
        |                                |
        v                                v
      MIR                      AnTT checks each proof (TRUSTED)
        |
        v
 backend (source PROVED to keep the meaning of MIR)
        |
        v
 x86-64 Linux executable  -----> meets its contract on the x86-model
                                 (model match to real chips: TESTED)
```

MIR is the compiler's intermediate representation. It is a simple form of the program, between the source text and the machine code. Rattle defines the exact meaning of MIR, and all proofs are about MIR.

## A typical flow

1. You write a function and its contract.
2. The compiler changes the function and the contract into a list of goals. A goal is one fact that needs a proof.
3. The borrow checker's result answers the routine memory goals.
4. A default tactic tries the other goals. A tactic is a procedure that searches for a proof.
5. The build prints each goal that stays open, with the facts that the proof can use.
6. You or an agent write a proof for each open goal.
7. The build makes an executable only when no goal is open.

Read [the Rattle language](../concepts/rattle-language.md) for this flow with real code.

## What the demos show

All performance figures below are the authors' own figures. They mark the performance figures as preliminary. We did not reproduce them.

| Demo | Claim |
|---|---|
| [`exprc`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc/README.md) | A compiler for arithmetic expressions. Its theorem: the executable prints what the interpreter returns. |
| [`zlib`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/zlib/README.md) | Decompresses whole files about 1.5x as fast as libdeflate. Three implementations meet one 500-line specification. One of them uses inline AVX-512 assembly. |
| [`ray_tracer`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md) | Takes 0.9x to 1.0x the time of an Intel Embree renderer on scenes with millions of shapes, and 1.2x to 1.6x on small scenes. |
| [`rounding`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/rounding/README.md) | Seventeen `f32` functions return the nearest `f32` for every argument. |
| [`antt/mathlib`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/mathlib/README.md) | All but 88 of 230,940 Mathlib theorems, translated and checked in about 6 minutes on 16 cores. |
| [GRH](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/mathlib/README.md) | An existing Lean proof of the Generalized Riemann Hypothesis, translated into 1.4 GB of proof terms. That proof has no peer review yet. |
| [`x86-examples`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-examples/README.md) | Linux, GCC, Python, Java, nginx, and Doom run on the processor model. |

## What Rattle is not

- **Not for production.** The README says that Rattle is not security audited, and that you must not use it for untrusted or malicious code.
- **Not portable.** The only target is x86-64 Linux, without glibc. There is no native Windows, macOS, or ARM version.
- **Not a GPU language.** We found no GPU target in the repository documents. A GPU does not make a build or a proof faster.
- **Not a Rust replacement.** There are no procedural macros, no build scripts, no package registry, and no `union`.
- **Not a guarantee about time, memory, or side channels.** A verified program can still stop because it has no more stack or heap.

## Next steps

- [Key concepts](key-concepts.md) defines each term.
- [The trust chain](../concepts/trust-chain.md) shows exactly which parts are proved, tested, or trusted.
- [Quickstart](../getting-started/quickstart.md) builds the proof checker on a Windows laptop.
