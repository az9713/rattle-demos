# Choose a project that shows Rattle

This guide lists 12 projects, the computer that each one needs, and the evidence for each claim. Prices and limits are from 2026-12-19.

## Recommended order

1. **P1, the buggy transfer.** It runs on the laptop, and it needs one function and one theorem.
2. **P2, the agent proof benchmark.** It runs on the laptop, and it measures the idea behind Rattle: an agent writes, a checker decides.
3. **P6, the compiler build.** Do this once on RunPod. Projects P7, P8, and P9 need its result.

## What decides where a project runs

| Need | Laptop | Colab | RunPod CPU Pod |
|---|---|---|---|
| AnTT alone (upstream: 9 GiB, about 15 minutes) | Yes, in WSL | Check the memory first | Yes |
| Build the Rattle compiler (32 GiB, 4 to 6 hours on 12 cores) | No. The laptop has 31.7 GB in total, and WSL gets 15 GB | Not recommended. Google does not publish fixed limits for memory or session time | Yes, with 64 GB |
| `x86-run` in user mode (Linux 6.7 or later) | No. The WSL kernel is 6.6.87.2 | Check `uname -r` | Check `uname -r` |
| AVX-512, for one zlib variant and one ray tracer kernel | No. The laptop CPU reports no AVX-512 flags | Check `lscpu` | Check `lscpu` |

> **Note:** Rattle and AnTT do not use a GPU. A GPU is useful only in P5 and P11, where it runs a language model that writes proofs. For all other RunPod projects, rent a CPU Pod.

On a new Colab or RunPod machine, run these commands first:

```bash
uname -r
nproc
free -g
lscpu | grep -o -E 'avx2|avx512[a-z_0-9]*' | sort -u
```

## Project list

| ID | Project | Where | Needs the Rattle compiler | Effort |
|---|---|---|---|---|
| P1 | The buggy transfer | Laptop | No | Small |
| P2 | Agent proof benchmark | Laptop | No | Medium |
| P3 | A verified compiler in Lean | Laptop | No | Small |
| P4 | Check a proof in a notebook | Colab | No | Small |
| P5 | A small open model writes proofs | Colab GPU | No | Medium |
| P6 | Build the Rattle compiler | RunPod CPU | It makes the compiler | Small, but 4 to 6 hours of machine time |
| P7 | From Rust to proved, in three steps | RunPod CPU | Yes | Medium |
| P8 | Verified zlib against other libraries | RunPod CPU | Yes | Medium |
| P9 | Verified ray tracer gallery | RunPod CPU | Yes | Medium |
| P10 | Check Mathlib and the GRH proof | RunPod CPU | No | Small |
| P11 | Open models against Claude | RunPod GPU | No | Large |
| P12 | Linux or Doom on the processor model | Boot mode: laptop, Linux done. User mode: a machine with Linux 6.7 or later | No | Small |

## Laptop projects

These projects run in WSL Ubuntu. Complete the [quickstart](../getting-started/quickstart.md) first.

### P1: The buggy transfer

**What it shows.** Unit tests pass, but a proof fails. The bug is a money transfer that reads both balances before it writes them. A transfer from an account to the same account then creates money.

**What you build.**

1. A Python version with the bug, and tests that pass.
2. An AnTT model of the accounts as a list of balances.
3. The theorem: the sum of the balances does not change.
4. The refusal from AnTT for the buggy version.
5. A corrected version that AnTT accepts.

**Status.** Built and run on the laptop on 2026-12-19. See [`examples/buggy-transfer`](https://github.com/az9713/rattle-demos/tree/main/examples/buggy-transfer).

**Limit.** The proof is about the AnTT model, not about the Python code. P7 removes this limit, because Rattle proves the code itself.

**Source.** The video describes this transfer bug and a rate limiter with an overflow. We searched `rattle/tests` and `rattle/examples` and did not find either demo. The repository has a different [`bank` program](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/first_programs/bank/src/main.rt). It gets the target account again after the withdrawal, so it does not have this bug.

### P2: Agent proof benchmark

**What it shows.** An agent can find a proof by repeated attempts, and the checker gives a result that needs no human judgment.

**What you build.**

1. A folder of 20 to 30 theorems in AnTT, from easy to hard. Examples: list reversal, sort correctness, run-length encoding.
2. A script that gives each theorem to Claude Code with the `antt` skill.
3. A grader that runs `antt check`. Status 0 means that AnTT accepted the file.
4. A check that the agent did not change the theorem statement and did not add an axiom.
5. A dark-mode HTML report: success rate, number of attempts, tokens, and time for each theorem.

**What it measures.** It tests the claim that agents change the cost of proofs. It also needs the rule from the Rattle skill: never get a pass by weakening a contract. Step 4 enforces that rule with code.

**Status.** A trial with 5 theorems ran on the laptop on 2026-12-19. Claude Sonnet proved all 5, each in 1 attempt, so the set needs harder theorems. The model got the skill text in its prompt and had no tools. See [`examples/proof-benchmark`](https://github.com/az9713/rattle-demos/tree/main/examples/proof-benchmark).

**Variation.** Run the benchmark with the `antt` skill and without it. The difference measures the value of the skill.

### P3: A verified compiler in Lean

**What it shows.** The theorem covers the machine code that runs, not only the source.

**What you build.** A small web page. You enter `1 2 add 7 mul neg`. The page shows the bytes, the output `-21`, and the theorem in plain language. The compiler is [`x86-model/x86-demo`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-demo/README.md).

**Needs.** Lean through `elan`. Upstream says that the build needs about 1 GiB for each thread that Lean starts. Our build used 10 threads. It took 3 minutes 52 seconds, and the highest memory in use was 3.6 GB.

**Status.** Built and run on the laptop on 2026-12-19. See [`examples/verified-compiler`](https://github.com/az9713/rattle-demos/tree/main/examples/verified-compiler).

**Limit.** `./program` runs natively on the laptop. The run on the model needs Linux 6.7 or later, and WSL has 6.6.87.2.

## Colab projects

### P4: Check a proof in a notebook

**What it shows.** A reader can check a theorem without an installation on their own computer.

**What you build.**

1. A cell that prints the memory. Stop if less than 9 GiB is free.
2. A cell that installs Rust and builds AnTT.
3. A cell that saves the `antt` binary and the `lib` folder to Google Drive.
4. A cell with an editable theorem, and a button that runs `antt check`.
5. One true theorem and one false theorem, so the reader sees both results.

**Risk.** Third-party sources report about 12.7 GB of memory and 2 virtual CPUs for the free tier. Google does not publish these values and says that they change. With 2 CPUs, expect the build to take longer than the 15 minutes that upstream reports.

### P5: A small open model writes proofs

**What it shows.** A weak model with a strict checker can still give correct results, because the checker refuses every wrong proof.

**What you build.** Use the theorems from P2. Run an open code model on the Colab GPU. Give it the AnTT error after each failure, and let it try again. Plot the success rate against the number of attempts.

**Expected difficulty.** AnTT was published on 2026-12-17, so an older model has seen no AnTT text. Put `skills/antt/SKILL.md` in the prompt. A low success rate is a possible and useful result.

**Status.** Run on a Colab T4 GPU on 2026-12-20. `gpt-oss:20b` proved 1 of 5 theorems, with up to 5 attempts for each. Claude Sonnet proved all 5 in P2. AnTT refused 22 of the 23 proofs, and 13 of these had a syntax error first. The AnTT build took 35 minutes on 2 CPUs. We did not make the plot. See [`examples/proof-benchmark`](https://github.com/az9713/rattle-demos/tree/main/examples/proof-benchmark).

## RunPod projects

Catalog prices on 2026-12-19, for a CPU Pod:

| Type | Price for each vCPU-hour | Memory for each vCPU | 16 vCPU | Maximum container disk for 16 vCPU |
|---|---|---|---|---|
| `cpu5g` | $0.046 | 4 GB | $0.736 per hour, 64 GB | 240 GB |
| `cpu3g` | $0.040 | 4 GB | $0.640 per hour, 64 GB | 160 GB |

> **Warning:** A running Pod costs money until you stop it. Delete the Pod when the work is complete. Save results to another place first.

### P6: Build the Rattle compiler

**What it shows.** A complete toolchain from source, with two final builds that are equal byte for byte.

**What you do.** Use a 16 vCPU Pod with 64 GB. Run the commands in [the build section](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source). Save `rattle/build/rattle` and its hash.

**Cost estimate.** 4 to 6 hours at $0.736 per hour is $2.94 to $4.42. This assumes that 16 vCPUs are as fast as the 12 cores that upstream used. A vCPU is often one thread and not one core, so the time can be longer.

**Status: done on 2026-12-20.** On an 8 vCPU `cpu3g` Pod (AMD EPYC 9655, 29.8 GiB), the build took 2 h 9 min 34 s and at most 21.3 GB. Stage 4 and stage 5 were equal. See [RunPod results](runpod-results.md).

**After the build.** Upstream says that you need 16 GiB of memory to use the compiler. The compiler is statically linked, so a copy can possibly run in WSL. We did not test this. WSL must get more than its current 15 GB first.

### P7: From Rust to proved, in three steps

**What it shows.** The path that a Rust team can follow.

**What you build.** Start from the repository's `bank` program.

1. Build it in the Rust dialect. The proof covers memory safety.
2. Move `transfer` to plain Rattle. Add the contract that the total does not change.
3. Put the bug from P1 in the body. Show the open goal that the build prints.

The proof in this project is about the code that runs. The proof in P1 is about a separate model.

**Status: done on 2026-12-21.** The correct transfer is proved. The buggy transfer gives 3 open goals and a counterexample. See [RunPod results](runpod-results.md).

### P8: Verified zlib against other libraries

**What it shows.** Verified code can compete on speed.

**What you build.** Build the `faster` variant of [the zlib example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/zlib/README.md). Compare it with Python's `zlib` and with libdeflate on your own files. Draw speed against compressed size.

**Limits.**

- The upstream benchmark takes about 35 hours of one core and 25 GB of disk. Use its `FILES` variable to select fewer files.
- The `assembly` variant needs AVX-512 with VBMI2, VNNI, and VPOPCNTDQ.
- A shared Pod gives timings that vary. Repeat each measurement, and report the range.

**Status: done on 2026-12-21, on 3 files at level 6.** The full upstream benchmark was not run. See [RunPod results](runpod-results.md).

### P9: Verified ray tracer gallery

**What it shows.** A picture whose renderer has a proof that starts from the physics.

**What you build.** Render the repository's scenes with [the ray tracer](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md). Then make one scene of your own. Run the scene checker on it before the render. The checker refuses a scene with coincident faces of different materials, a fault that causes z-fighting.

**Limit.** The theorem does not bound the error of one image. It says that the algorithm converges to the rendering equation.

**Status: done on 2026-12-21.** See [RunPod results](runpod-results.md).

### P10: Check Mathlib and the GRH proof

**What it shows.** The checker for your programs also checks research mathematics.

**What you do.** Build AnTT. Run `antt/mathlib/tools/run.sh library - ../work` for Mathlib, which does not need Lean. The GRH target also needs Lean 4.35.0, 26 GiB of memory, 9 GB of disk, and a Lean build of about one hour.

**Limit.** The GRH proof has no peer review yet. Say this in every demonstration.

### P11: Open models against Claude

**What it shows.** Which models can write proofs in a language that is new to them.

**What you build.** Run P2 with several open models on a GPU Pod. An RTX 4090 with 24 GB costs $0.89 per hour on Secure Cloud. An A40 with 48 GB costs $0.59 per hour. Run `antt check` on the CPU of the same Pod.

**Control.** Give each model the same skill text, the same number of attempts, and the same theorems.

## Project for a machine that you must test first

### P12: Linux or Doom on the processor model

**What it shows.** The model that the proofs use is complete enough to run real software.

**What you do.** Use the scripts in [`x86-model/x86-examples`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-examples/README.md). Each script downloads its files, runs, and compares the result with the expected output.

| Demo | Command | Upstream time on a Sapphire Rapids server | Host needs |
|---|---|---|---|
| Linux to a shell | `x86-examples/linux/run.sh shell` | 5 minutes | Boot mode. Upstream gives no minimum host kernel for this mode |
| Doom, 70 frames | `x86-examples/doom/run.sh` | 15 minutes | User mode: Linux 6.7 or later, Landlock, 9 GiB of address space |
| Python and NumPy | `x86-examples/python/run.sh` | 17 minutes | User mode, as above |

**Status: the Linux demo is done.** On 2026-12-20, `x86-examples/linux/run.sh` booted Linux 7.0.0 on four processors of the model. It ran in WSL 2 on the laptop, with host kernel 6.6.87.2. The script exited with status 0 and printed "The output is as expected." We did not run the Doom and Python demos.

| Measurement, one run | Laptop (WSL 2) | Upstream (Sapphire Rapids server) |
|---|---|---|
| Boot to the first shell prompt | 3 minutes 7 seconds | 5 minutes |
| Full `run.sh` after the builds | 5 minutes 54 seconds | 9 minutes |
| Instructions on the model | 52,332,673 | 52 million |
| Peak memory | 836 MiB | Not given |
| Build of `x86-run`, 8 Lean threads | 48 seconds | "A few minutes" |
| Download and build of the Linux kernel, 4 CPUs | 2 minutes 3 seconds | About 1 minute, build only |

The two builds ran at the same time, on different CPUs. The boot ran alone after them. The example uses 1.9 GB of disk space for its work folder and 261 MB for the downloads.

To run it again in Ubuntu 24.04:

1. Install the packages: `sudo apt install flex bison zstd libelf-dev`.
2. Put Lean 4.33.1 on `PATH`.
3. Go to `x86-model/x86-examples/linux` in the Rattle source.
4. Run `./run.sh`. For an interactive shell, run `./run.sh shell`.

**Before you start Doom.** Boot mode does not use the host shim that needs Linux 6.7, but Doom and Python do. A Pod is a container and uses the kernel of its host. Thus check `uname -r` and Landlock on a Pod first.

**Warning about the claim.** A run shows that the model can run the program. It does not show that the program is correct.

## Evidence for this page

| Claim | Evidence |
|---|---|
| Laptop memory, CPU flags, and WSL kernel | Measured on the laptop on 2026-12-19 |
| P1 and P3 run on the laptop | Measured on 2026-12-19 |
| P12 boots Linux on the laptop | Measured on 2026-12-20, one run. Doom and Python were not run |
| AnTT runs on the laptop | Measured. See the [quickstart](../getting-started/quickstart.md) |
| Memory, time, and disk for the other builds | Upstream documents. Not run here |
| RunPod prices | RunPod catalog on 2026-12-19 |
| P6 to P9 results and cost | One `cpu3g` Pod, 2026-12-20 and 2026-12-21. See [RunPod results](runpod-results.md) |
| Colab limits | Third-party reports. Google's [FAQ](https://research.google.com/colaboratory/faq.html) gives no fixed values |
