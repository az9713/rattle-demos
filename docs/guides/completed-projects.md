# Completed projects: a summary for beginners

This page explains the nine projects that we completed with Rattle. It assumes that you do not know Rattle or proofs. Each section tells what the project shows, how it uses Rattle, and where it ran.

| ID | Project | Where it ran | Result |
|---|---|---|---|
| P1 | The buggy transfer | Laptop, WSL | A proof found a bug that the unit tests did not find |
| P2 | Agent proof benchmark (trial) | Laptop, WSL, Claude Code | Claude Sonnet proved 5 of 5 theorems |
| P3 | A verified compiler in Lean | Laptop, WSL | A web page for a compiler that has a proof about its machine code |
| P5 | A small open model writes proofs | Google Colab, T4 GPU | `gpt-oss:20b` proved 1 of 5 theorems |
| P12 | Linux on the processor model | Laptop, WSL | Linux 7.0.0 booted on the model, and its output was as expected |
| P6 | Build the Rattle compiler | RunPod CPU Pod | Stage 4 and stage 5 are equal byte for byte, after 2 h 10 min |
| P7 | From Rust to proved, in three steps | RunPod CPU Pod | The compiler proved the correct transfer, and refused the buggy one with a counterexample |
| P8 | Verified zlib against other libraries | RunPod CPU Pod | Verified Rattle compressed 6.5 to 9.3 times faster than zlib 1.3 on 3 files |
| P9 | Verified ray tracer gallery | RunPod CPU Pod | Our scene rendered. Our scene with z-fighting was refused before the render |

All work uses upstream Rattle commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`. The [project guide](showcase-projects.md) lists all 12 projects, with the ones that are not started.

## Before you start: what Rattle is

### The problem

A unit test checks only the inputs that its author selected. A bug can hide in an input that no test uses.

A **proof** is an argument that a statement is true for **all** inputs. A **proof checker** is a program that reads a proof and accepts it or refuses it. If the checker accepts the proof, you do not need to trust the person or the AI that wrote it. You must only trust the checker, and read the statement.

### The three parts of Rattle

Anthropic published Rattle on 2026-12-17 as a research preview. It has three parts:

| Part | What it is | Used in |
|---|---|---|
| **Rattle**, the language | A language like Rust. The compiler builds a program only when every proof is accepted | P6 builds the compiler. P7, P8, P9 use it |
| **AnTT** (say "ant") | The proof checker. It holds all the contracts and proofs of Rattle, and it also works alone | P1, P2, P5 |
| **x86-model** | A model of the x86-64 processor and of Linux, written in the Lean proof language | P3, P12 |

A **theorem** is a statement with a proof. A **contract** is the statement that a function must satisfy, for example "the total of the balances does not change".

### The main limit

A proof shows that the code agrees with its statement. It does not show that the statement says what you wanted. A person must still read the statement. Each project below gives its own limit.

## The resources that we used

| Resource | What it is | What we used it for |
|---|---|---|
| **WSL 2** | Windows Subsystem for Linux. It runs Ubuntu 24.04 in Windows 11 | P1, P2, P3, P12. Rattle runs only on x86-64 Linux. WSL had 15 GB of memory, 12 CPU threads, and Linux kernel 6.6.87.2 |
| **Google Colab** | Notebooks in a browser on Google computers, with a free GPU for some hours | P5. A free CPU runtime built AnTT, and a free T4 GPU runtime ran the open model |
| **Google Drive** | File storage | P5. It carried the AnTT program from the CPU runtime to the GPU runtime, and kept the results |
| **Ollama** | A program that runs open language models | P5. It ran `gpt-oss:20b` on the T4 GPU |
| **Claude Code** | Anthropic's agent in the terminal | P2 used it to call Claude Sonnet. An agent in Claude Code also wrote the demos and these docs |
| **Lean 4.33.1** | A proof language. The x86-model is written in it | P3, P12 |
| **GitHub and GitHub Pages** | Code storage, and a free host for web pages | The demos are in [`az9713/rattle-demos`](https://github.com/az9713/rattle-demos). Pages serves this site |
| **RunPod** | Rented cloud computers | P6 to P9. One CPU Pod, 8 vCPUs of an AMD EPYC 9655, 3.08 hours, $1.02. Claude Code controlled it through the RunPod MCP server |

### The first step for all laptop projects: build AnTT

The [quickstart](../getting-started/quickstart.md) builds AnTT in WSL from the Rattle source. The build took 18 minutes 55 seconds on the laptop, and the highest memory use was 6.6 GB. P1 and P2 use this build.

## P1: The buggy transfer

**What it shows.** Unit tests pass, but a proof finds the bug.

**The bug.** A Python function moves money from one account to another. It reads both balances first, then writes both balances. Send 50 from an account to the **same** account: the second write replaces the first write, and the balance goes from 100 to 150. The tests pass, because no test uses the same account two times.

**How it uses Rattle.** We wrote a model of the accounts in AnTT, as a list of balances. Then we gave AnTT three statements:

| Statement | AnTT result | What it means |
|---|---|---|
| The corrected transfer does not change the total, also for a transfer to the same account | Accepted | The correction is right for every list and every amount that the conditions allow |
| The buggy transfer changes `[ 100 ]` to a total of 150 | Accepted | A proof that the bug exists |
| The buggy transfer does not change the total | Refused, status 1 | The checker does not accept the false statement |

A refusal alone shows only that one proof does not work. The second statement is the proof that the buggy version is wrong.

**Where it ran.** In WSL, with `bash run.sh`. The last line is `PASS: AnTT accepted the corrected version and refused the buggy version.`

**Limit.** The proof is about the AnTT model, not about the Python code. A person must compare the two. P7 removes this limit, because Rattle proves the code itself.

**Files.** [`examples/buggy-transfer`](https://github.com/az9713/rattle-demos/tree/main/examples/buggy-transfer).

## P2: Agent proof benchmark (trial)

**What it shows.** An AI can write proofs, and the checker grades them. No person judges the result.

**How it uses Rattle.** The script `bench.py` gives a language model one theorem, its definitions, and the AnTT skill text from the Rattle repository. The skill text teaches the AnTT language. The model writes one proof file. AnTT checks it:

1. Status 0 means that AnTT accepted the proof.
2. After a refusal, the model gets its file and the AnTT message, and tries again. The limit is 5 attempts.
3. The theorem statement is in a separate file that the model cannot change. A changed statement, a hole, or an extra axiom is refused. An axiom is a fact that is assumed without proof. `python3 bench.py --test` shows these three refusals.

**Where it ran.** In WSL. The model was Claude Sonnet, called through Claude Code. The model had no tools, only the prompt.

**Result, 2026-12-19.** Claude Sonnet proved 5 of 5 theorems, each in 1 attempt. The run took 66 seconds, with the 5 theorems at the same time. The theorems were list doubling, list reversal two times, fast reversal, run-length encoding, and insertion sort.

**Limit.** These 5 theorems are common textbook theorems and are too easy to separate strong models. One run does not show how much the results vary. The benchmark needs harder theorems.

**Files.** [`examples/proof-benchmark`](https://github.com/az9713/rattle-demos/tree/main/examples/proof-benchmark). The reports are in `results/`.

## P3: A verified compiler in Lean

**What it shows.** A theorem can cover the machine code that runs, not only the source code.

**How it uses Rattle.** The Rattle repository has a small compiler, `x86-model/x86-demo`. It changes a calculation such as `1 2 add 7 mul neg` into an x86-64 program. Its theorem, `CompilerCorrect`, says that the program prints the correct answer, for every calculation. Lean checks this proof when the compiler is built. The theorem is about the x86-model, the formal model of the processor.

We made a local web page for this compiler. You enter a calculation. The page shows the answer (`-21` for the example), the machine code, and the theorem in plain language. Numbers have 64 bits and wrap when they are too large, and the theorem includes this rule.

**Where it ran.** In WSL. The Lean build used 10 threads, took 3 minutes 52 seconds, and used at most 3.6 GB of memory. `python3 server.py --test` printed `PASS: 5 expressions correct, 6 bad inputs refused.` The page is at `http://localhost:8765`, and only your computer can open it.

**Limits.**
- The page runs each program on the laptop processor, not on the x86-model.
- The proof does not cover `Main.lean`, which reads the text and writes the file. It does not cover the web page.

**Files.** [`examples/verified-compiler`](https://github.com/az9713/rattle-demos/tree/main/examples/verified-compiler).

## P5: A small open model writes proofs

**What it shows.** A weak model with a strict checker gives no wrong results, because the checker refuses every wrong proof. The cost is a low success rate.

**How it uses Rattle.** P5 runs the P2 benchmark again, with the same 5 theorems, the same AnTT checks, and the same limit of 5 attempts. The model is `gpt-oss:20b`, an open model that you can run on your own GPU. AnTT is new, so the model saw no AnTT text in its training. It got the AnTT skill text in its prompt.

**How Colab and Google Drive were used.** The notebook [`colab.ipynb`](https://github.com/az9713/rattle-demos/blob/main/examples/proof-benchmark/colab.ipynb) has two parts:

1. **Part 1, CPU runtime.** Build AnTT. This took 35 minutes on 2 CPUs and used at most 7.3 GB of memory. Save the `antt` program to Google Drive. This step uses no GPU time.
2. **Part 2, T4 GPU runtime.** Get the full Rattle source, and take only the `antt` program from Drive. Start Ollama with a context limit of 24,576 tokens. Run the benchmark, one theorem at a time. Save the results to Drive, then release the GPU.

**Result, 2026-12-20.** `gpt-oss:20b` proved 1 of 5 theorems (list doubling, in 3 attempts). The model time was 73 minutes. AnTT refused 22 of the 23 proofs:
- 13 had a syntax error first. In 7 of them, the model used the word `lemma`, which is not an AnTT keyword.
- 8 had a scope or type error first.
- 1 was empty, because the reply reached the context limit. This attempt is not a fair test of the model.

**Limits.** This is one run, so it does not give a reliable success rate. We did not make the plot of the success rate against the number of attempts. The cleaned notebook was not run from start to end.

## P12: Linux on the processor model

**What it shows.** The x86-model, which the proofs use, is complete enough to run real software.

**How it uses Rattle.** The proofs of Rattle say what a program does on the x86-model, not on a real processor. The program `x86-run` runs software on that model, one instruction at a time. The script `x86-examples/linux/run.sh` does these steps:

1. It downloads Linux 7.0 and BusyBox from Ubuntu, and checks their hashes.
2. It builds a small Linux kernel, and builds `x86-run` with Lean.
3. It boots Linux on four processors of the model, to a BusyBox shell.
4. It types the commands in the file `session`, and compares the output with the file `expected`.

**Where it ran.** In WSL, on 2026-12-20. We installed four Ubuntu packages first: `sudo apt install flex bison zstd libelf-dev`.

| Measurement, one run | Laptop (WSL 2) | Upstream server |
|---|---|---|
| Boot to the first shell prompt | 3 minutes 7 seconds | 5 minutes |
| Full session | 5 minutes 54 seconds | 9 minutes |
| Instructions on the model | 52,332,673 | 52 million |
| Peak memory | 836 MiB | Not given |

The script exited with status 0 and printed `The output is as expected.` Each of the four processors reported the name "Lean model of Sapphire Rapids".

**Limits.**
- A run shows that the model can run Linux. It does not show that Linux is correct.
- We did not run the Doom and Python demos. They need host Linux 6.7 or later, and WSL has 6.6.87.2.

## What the projects show together

| Project | What a person must trust or read |
|---|---|
| P1 | The AnTT checker, and that the model is the same as the Python code |
| P2, P5 | The AnTT checker, and the theorem statements in `tasks/` |
| P3 | Lean, the `CompilerCorrect` statement, and the parts outside the proof |
| P12 | Nothing is proved. The run is a test of the model |
| P7, P8, P9 | The compiler `build/rattle`, which links AnTT and musl, and the contracts. The recheck removes the compiler for one program |

## P6 to P9: the Rattle compiler on RunPod

The first five projects did not use the Rattle compiler, because its build needs 32 GiB of memory. The laptop gives WSL only 15 GB. So we rented a CPU computer from RunPod for 3.08 hours, for $1.02 in total.

- **P6** built the compiler from its source. The compiler compiled itself, and the last two builds were equal byte for byte. No theorem covers the compiler itself.
- **P7** wrote a money transfer in plain Rattle, with the contract "the total does not change". The compiler proved it. With the P1 bug in the body, the compiler refused to build it, and gave the input that breaks the contract: a transfer of 1 from an account with 1 to the same account gives 2. Unlike P1, this proof is about the code that runs.
- **P8** timed the verified zlib program against zlib 1.3 and libdeflate 1.19. On our three files at level 6, Rattle compressed 6.5 to 9.3 times faster than zlib and 2.0 to 5.1 times faster than libdeflate.
- **P9** rendered pictures with the verified ray tracer. Its proved scene checker refused our scene with two faces in the same place.
- **The backend recheck** checked the upstream `cat` program again with AnTT alone, so the compiler is not trusted for that program.

The [RunPod results page](runpod-results.md) gives all numbers, the limits, the further experiments, and how Claude Code controlled the Pod. See the [project guide](showcase-projects.md) for the projects that are not started.
