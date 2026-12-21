# RunPod results: P6, P7, P8, P9 and the backend recheck

This page gives the results of the five Rattle runs on one rented RunPod computer on 2026-12-20 and 2026-12-21 (UTC). It tells how each run uses Rattle, what the run cost, and how Claude Code controlled the computer. It then compares each result with what we expected.

All work uses upstream Rattle commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`. The logs, scripts, code and hashes are in [`examples/runpod-results`](https://github.com/az9713/rattle-demos/tree/main/examples/runpod-results).

| ID | Run | Result | Wall time |
|---|---|---|---|
| P6 | Build the Rattle compiler from source | PASS. Stage 4 and stage 5 are equal byte for byte | 2 h 9 min 34 s |
| P7 | From Rust to proved, in three steps | PASS. The correct transfer is proved. The buggy transfer is refused, with a counterexample | About 27 min, all steps |
| P8 | Verified zlib against other libraries | PASS. All round trips are correct. Rattle compresses 6.5 to 9.3 times faster than zlib 1.3 on our files | 71 s of builds, 37 s of timing |
| P9 | Verified ray tracer gallery | PASS. Our scene renders. Our scene with z-fighting is refused before the render | 28 s build, 2 min 41 s of renders |
| Recheck | Check the backend's proof again with AnTT alone | PASS for the upstream `cat` claim. The full `verified` recheck was not run | 2 min 3 s |

**Total cost: $1.02 for 3 h 4 min 40 s of billed time.**

## For readers new to Rattle: what each run had to show

### Three words first

- A **contract** is a statement that a function must satisfy, for every input. For example: "after a transfer, the total of the two balances is the same as before".
- A **proof** is an argument that the code satisfies its contract. **AnTT**, the proof checker in Rattle, reads the proof and accepts it or refuses it.
- The **Rattle compiler** builds a program only when AnTT accepts every proof. If a proof fails, there is no program. The compiler prints an **open goal**: the part of the contract that it could not prove, often with an input that breaks it (a **counterexample**).

So a test checks some inputs, but a proof covers all inputs. You do not have to trust the person or the AI who wrote the code. You must trust the checker, and you must read the contract.

### P6: Build the Rattle compiler

| | |
|---|---|
| **What had to be shown** | The compiler can be built from its source on a computer that we rent. Rattle's compiler is written in Rattle, so it compiles itself. When a compiler builds itself two times and the two results are equal byte for byte, the build is stable and repeatable. Upstream expects this match after four to six hours on 12 cores with 32 GiB |
| **What is proved here** | Nothing yet. P6 is the step that makes the tool for P7, P8 and P9. The compiler itself is not proved, and its own last message says so |
| **The result** | PASS. The build finished in 2 h 10 min with exit status 0. Stage 4 and stage 5 are equal |
| **The evidence** | The SHA-256 of `build/rattle`, `build/stage4/rattle` and `build/stage5/rattle` is the same: `f33002fb…` (`p6/rattle.sha256`). `cmp` and `diff --recursive` found no difference (`p6/stage4-stage5.txt`). The last line of `p6/build.log` is "Stages 4 and 5 are equal. The compiler is build/rattle, and no theorem covers it." |

### P7: From Rust to proved

| | |
|---|---|
| **What had to be shown** | Rattle can find a real bug in the code that runs, not in a separate model. The function moves money between two accounts. Its contract: **the total of the two balances does not change**. The correct code must be proved. The code with the P1 bug (read both balances, then write both) must be refused |
| **What is proved** | For every pair of balances, every pair of accounts and every amount that the conditions allow, the correct `transfer` keeps the total the same, and no addition overflows 64 bits |
| **The result** | PASS on both sides. The compiler built the correct version: 3 of 3 tests pass, and the proof uses no axiom (no fact assumed without proof). The compiler refused the buggy version with 3 open goals. One goal has the counterexample: move 1 from an account with 1 to the **same** account, and the balance becomes 2. Money was created |
| **The evidence** | `p7/step2-fixed.log` (exit 0, "3 tests pass", no axiom line). `p7/step3-buggy.log` and `p7/open-goal.txt` (exit 1, the 3 goals and their values). `p7/bug.diff` shows the only change: 4 lines of the body. We also ran the buggy version without proofs: it returned 180 instead of 150, so the counterexample is a real fault at run time (`p7/buggy-unproved.status`) |

### P8: Verified zlib against other libraries

| | |
|---|---|
| **What had to be shown** | Verified code can also be fast. Upstream's zlib program is proved to compress and decompress correctly, down to the machine code, also its hand-written AVX-512 assembly. We wanted to see if it can compete with zlib and libdeflate, which are not verified |
| **What is proved** | Upstream proves that the program agrees with a small specification of the zlib format (RFC 1950 and RFC 1951). We did not change this proof. The compiler checked it again when it built the program on the Pod. Our part is the measurement of speed and size |
| **The result** | PASS. Each file came back unchanged after compress and decompress. At level 6, on our three files, Rattle compressed 6.5 to 9.3 times faster than zlib 1.3, and 2.0 to 5.1 times faster than libdeflate 1.19. Its output was at most 0.4% larger than the smallest output, and on the text file it was the smallest |
| **The evidence** | `p8/build.log` (both builds pass). `p8/bench.log` (each round trip "roundtrip-ok", the times of 10 runs, the output sizes). `p8/json/` (the raw `hyperfine` data). The limit: one level and three files is a small test. Upstream's full benchmark is much larger |

### P9: Verified ray tracer gallery

| | |
|---|---|
| **What had to be shown** | A program that draws pictures can have a proof that starts from the physics of light. The renderer is proved to make an image that its specification accepts, and the specification is proved to approach the physics. The physics proof works only for a scene with no z-fighting (two faces of different colors in the same place). So a proved checker must refuse such a scene **before** the render |
| **What is proved** | Upstream proves the renderer and the checker. We did not change the proofs. We added a new scene, and a second scene with z-fighting on purpose |
| **The result** | PASS. Our correct scene rendered in 0.45 s, and the five upstream scenes rendered too. The checker refused our scene with z-fighting, and named the two blocks: "z-fighting between the block from (-6000, 0, 0) to (-4000, 1000, 2000) and the block from (-5000, 0, 0) to (-3000, 1000, 2000)" |
| **The evidence** | `p9/lab.rs` (the new scenes). `p9/lab_fight.err` and `p9/lab_fight.status` (the refusal, exit 1). `p9/*.time` (the render times). The pictures below. The limit: the proof does not say how close one picture is to the physics. It says that the method approaches the physics |

### The backend recheck

| | |
|---|---|
| **What had to be shown** | P6 showed that no theorem covers the compiler. So a bug in the compiler could, in principle, accept a wrong proof. The recheck checks a program's proof again **without the compiler**: AnTT alone checks it, and a small proved part of the compiler (the backend) makes the program again |
| **The result** | PASS for upstream's `cat` program: "/r/recheck/cat meets …/claims/cat.antt", exit 0. We did not run the larger `verified` example, because it needs 33 GB and the Pod had 29.8 GiB |
| **The evidence** | `recheck/run.log` and `recheck/recheck.time` |

### What a reader must still trust

| Run | What you must trust or read |
|---|---|
| P6 | Nothing is proved. The equal stages show a stable build |
| P7, P8, P9 | AnTT, the compiler `build/rattle` (not proved, it links AnTT and musl), and the contract. Read the contract: a proof shows that the code agrees with it, not that it says what you want |
| Recheck | AnTT and the backend's own proof. The compiler is not trusted for `cat` |

### Why the runs were shorter and cheaper than the estimate

Before the runs, we estimated 10 to 16 hours for P6, and $4.55 to $6.80 for all runs.

- We assumed that the build time grows when there are fewer cores. The build used only 4.28 of its 8 vCPUs on average (9.25 CPU-hours in 2 h 10 min). So the speed of one thread sets the time, not the number of cores.
- The Zen 5 CPU is probably faster than the machine that upstream used. Upstream does not name that machine, so we cannot confirm this.
- P7 to P9 were small: the P8 timing took 37 s, and the renders were at 1280x720.
- We used the 8 vCPU price and no volume disk, and we deleted the Pod 9 minutes after the last job.

The [full explanation](#why-the-runs-took-less-time-and-money-than-the-estimate) is near the end of this page.

## The computer

### What we rented

| Item | Value |
|---|---|
| Provider | RunPod, Secure Cloud, data center US-NC-1 |
| Pod type | `cpu3g`, a CPU Pod. No GPU, because Rattle and AnTT do not use one |
| CPU | AMD EPYC 9655 96-Core Processor (Zen 5). The Pod gets **8 vCPUs** of it |
| AVX-512 | Yes: `avx512f`, `avx512_vbmi2`, `avx512_vnni`, `avx512_vpopcntdq` and others. The zlib `assembly` variant needs the last three |
| Memory limit | 32,000,000,000 bytes (29.8 GiB). This is less than the 32 GiB that upstream gives for the build |
| Disk | 80 GB container disk. **No volume disk**, so nothing costs money after the delete |
| Operating system | Image `ubuntu:24.04`, host kernel 6.8.0-147-generic |
| Price | $0.32 per hour ($0.040 for each vCPU-hour) |

The full CPU flags are in [`pod.txt`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/pod.txt).

### Why 8 vCPUs and not 16

The 16 vCPU Pod costs $0.64 per hour and has 64 GB. We started with 8 vCPUs at half the price. The plan was to change to 16 vCPUs only if the build failed from lack of memory. The highest memory use of the build was 21,331,300,352 bytes (21.3 GB), so the 8 vCPU Pod was sufficient.

### The cost

Data from `list-pod-billing` for Pod `06oyay9n06d7gj`, in buckets of one hour:

| Hour (UTC) | Billed time | CPU | Disk (80 GB) | Total |
|---|---|---|---|---|
| 23:00 to 00:00 | 3,218,809 ms | $0.2861 | $0.0102 | $0.2963 |
| 00:00 to 01:00 | 3,601,451 ms | $0.3201 | $0.0111 | $0.3312 |
| 01:00 to 02:00 | 3,596,073 ms | $0.3197 | $0.0111 | $0.3308 |
| 02:00 to 03:00 | 663,364 ms | $0.0590 | $0.0019 | $0.0608 |
| **Total** | **11,079,697 ms (3.08 h)** | **$0.9849** | **$0.0343** | **$1.0191** |

The RunPod balance was $12.57 before the Pod and $11.53 after it.

> **Note:** A billing read soon after the delete showed only two buckets: 2.06 h and $0.68. RunPod adds the buckets some time after each hour. Wait one or two hours after a delete before you read the final cost.

### The timeline

| Time (UTC) | Event |
|---|---|
| 23:02:03 | Pod created |
| 23:02 to 23:03 | Setup: Ubuntu packages, Rattle clone at `3237c14`, rustup, Bazelisk 1.25.0 |
| 23:03:10 to 01:12:53 | P6, the compiler build |
| 01:13 to 01:40 | P7, all steps |
| 01:41:23 to 01:42:34 | P8, builds of the two zlib variants |
| 01:42:49 to 01:43:17 | P9, build of the ray tracer |
| 01:43:24 to 01:44:01 | P8, the timing runs |
| 01:46 to 01:53:25 | P9, the renders |
| 01:54 to 01:58:10 | The backend recheck (the first try failed at 01:54:14, see below) |
| 01:58 to 02:07 | Download of the results, and a hash check of each file |
| 02:07 | Pod deleted |

## How Claude Code and RunPod worked together

No person typed a command on the Pod. An agent in Claude Code, on a Windows laptop, did all the work through the **RunPod MCP server**. This section shows each part of that connection.

### The connection

```
Claude Code (laptop)
   │  MCP tool call, for example exec-pod {podId, command: [...]}
   ▼
RunPod MCP server (from the RunPod plugin for Claude Code)
   │  HTTPS request to the RunPod REST API v2, with the account's API key
   ▼
RunPod: creates the Pod, runs the command in its container, returns stdout, stderr and the exit code
```

- **MCP** (Model Context Protocol) is the protocol that Claude Code uses to call tools in other programs. The RunPod plugin adds a server with tools such as `create-pod`, `exec-pod`, `list-pods`, `list-pod-billing`, `get-balance` and `delete-pod`.
- The API key is in the plugin configuration. It is not in the conversation, and the agent never saw it.
- There was **no SSH** and no open terminal. Each action was one tool call, with one answer.

### The tools that we used

| Tool | What it did here | Number of calls |
|---|---|---|
| Catalog reads | CPU types and prices, before the create | A few |
| `create-pod` | Made the Pod, after the user wrote "go P6 P7 P8 P9" | 1 |
| `exec-pod` | Ran one command in the Pod | About 150 |
| `get-pod`, `list-pods` | Pod state. After the delete, a check that no Rattle Pod was left | A few |
| `list-pod-billing`, `get-balance` | The cost and the balance | A few |
| `delete-pod` | Deleted the Pod. The answer was HTTP 204 | 1 |

### The limits of `exec-pod`, and how we worked with them

| Limit | Effect | What we did |
|---|---|---|
| The command is a list of arguments, with no shell | Pipes, `>`, `&&` and `*` do not work | We put each command in `sh -c "..."` |
| A call waits at most 25 seconds | A build of 2 hours cannot run inside one call | We started each long job in the background with `nohup script > log 2>&1 &`. The call returned at once. Later calls read the log with `tail` and `grep` |
| stdout is cut at 1 MiB | A large file cannot come back in one answer | See "How the files came back" below |
| No file transfer | No tool sends a file to the Pod or gets a file from it | Scripts went up as text inside an `exec-pod` command. Files came back as base64 text |

Each job script wrote a marker line at its end, for example `P6_DONE` or `RECHECK_DONE`, and the exit status of the main command. A poll looked for that marker. Example, from [`p6/p6.sh`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/p6/p6.sh):

```bash
/usr/bin/time -v -o /r/p6/bootstrap.time ./bootstrap.sh > /r/p6/build.log 2>&1
s=$?
echo "bootstrap exit $s at $(date -Is)"
```

The script also logged the memory of the container (the cgroup peak) once a minute, in `p6/mem.log`. With that log, we could stop the build in time if it came near the memory limit.

### How the files came back

1. On the Pod, `tar czf` put the results into one archive: `out.tgz` (838,580 bytes), and later `out2.tgz` (1,485,329 bytes).
2. `split -b 560000` cut each archive into parts of 560,000 bytes. A part is 746,667 characters in base64, so it fits under the 1 MiB limit.
3. One `exec-pod` call ran `base64 -w0` on one part.
4. Claude Code saves a large tool answer to a file in the session's `tool-results` folder. It does not put the answer into the model's context. So the base64 text did not use the model's context.
5. A Python script on the laptop read those files, decoded the base64, and joined the parts.
6. The SHA-256 of each joined archive was compared with `sha256sum` on the Pod: `9f3b7380…` and `0ef1ade4…`. Both were equal.
7. After the unpack, `sha256sum -c` checked each file against a list made on the Pod: 83 files OK and 32 files OK.

Only after step 7 did the agent delete the Pod.

### Safety and money controls

- **Approval.** The agent showed the plan and the price first. It created the Pod only after the user's "go". It changed only the Pod that it had created. A second Pod on the account, from another project, was not touched.
- **A self-stop.** The main process of the container was `sleep 86400`, with restart policy `NEVER` and `terminateOnExit: true`. So the Pod was set to stop itself after 24 hours, which limited the worst cost to $7.68. We did not test this, because we deleted the Pod after 3 hours.
- **Progress.** A background `sleep 3500` command woke the agent about once an hour for a status report. A temporary Claude Code mod showed the elapsed time and the cost above the prompt.

### Problems that we found and fixed

| Problem | Cause | Fix |
|---|---|---|
| Recheck try 1 failed: `env: 'cargo': No such file or directory`, exit 127 | The job did not load the Rust environment | Add `. $HOME/.cargo/env` to the script |
| Upstream `caches.sh` gave only part of the cache list | `ls -d ... compiler/*logic` has no match on a fresh tree, and `set -euo pipefail` stops the script | Use a copy with `\|\| :` after that `ls` ([`recheck/caches.sh`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/recheck/caches.sh)) |
| P7 first try: the build of `main` failed | See P7 below | Change `main` to one transfer |

## P6: Build the Rattle compiler

### What it does, and how it uses Rattle

The Rattle compiler is written in Rattle. `bootstrap.sh` builds it in six stages:

| Stage | What it does |
|---|---|
| 0 | Builds AnTT, the proof checker, with Cargo (9 min 19 s) |
| 1 | Uses AnTT to build a first compiler from the compiler's source |
| 2 to 5 | Each stage builds the compiler again with the compiler of the stage before |
| Check | Compares stage 4 and stage 5 |

If stage 4 and stage 5 are equal byte for byte, the compiler gives the same output when it compiles itself. This is a fixed point, and it is a strong test of the build.

### Result

| Measurement | Value |
|---|---|
| Exit status | 0, at 01:12:53 UTC |
| Wall time | 2:09:34 |
| CPU time | 30,375.95 s user + 2,926.36 s system = 9.25 h |
| Mean CPU use | 428%, so 4.28 of the 8 vCPUs on average |
| Largest process (max RSS) | 7,631,124 KB |
| Highest memory of the container | 21,331,300,352 bytes (21.3 GB), at about 01:13 |
| `build/rattle` | 111,869,920 bytes, SHA-256 `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` |
| Stage 4 against stage 5 | `diff --recursive --brief`: identical. `cmp`: equal. All three files have the SHA-256 above |

The last line of the build is: `Stages 4 and 5 are equal. The compiler is build/rattle, and no theorem covers it.` The build also printed that 11 functions are not compiled, for example `core::num::_::sqrt`. Upstream says that this note is expected.

### Do the results meet the expectations?

**Yes.** Upstream says: four to six hours on 12 cores with 32 GiB, and the last two builds match byte for byte. We got the match in 2 h 10 min on 8 vCPUs, with 21.3 GB at the highest.

**What it does not show.** The build message says it: no theorem covers the compiler itself. Upstream says that `rattle` "is not verified since it links AnTT and musl". The match of stage 4 and stage 5 shows a stable build, not a correct compiler. The recheck below is the upstream way to remove the compiler from the trust.

## P7: From Rust to proved, in three steps

### What it does, and how it uses Rattle

Rattle has two dialects. In the **Rust dialect** (`#![dialect(Rust)]`), the code is close to Rust, and the proof covers memory safety only. In **plain Rattle**, a function has a contract: `requires` (what must be true before the call) and `ensures` (what the function makes true). For a `&mut` argument, `x.old` is the value before the call and `x.new` is the value after it. The compiler builds the program only when AnTT proves every goal.

1. **Step 1.** We built the upstream `bank` program, which is in the Rust dialect. Without proofs (`rattle build --unproved`), its output matched `expected.txt`. With proofs, `bazel test //tests/first_programs/bank:all` passed 3 of 3 tests in 3 min 41 s.
2. **Step 2.** We wrote a new crate, `tests/p7_transfer`, in plain Rattle. It has two accounts and a `transfer` with this contract:

```rattle
#[total]
fn transfer(bank: &mut Bank, from: u8, to: u8, cents: u64)
    requires { (from < 2) × (to < 2) }
    requires { (from ≡ 0 → cents ≤ bank.old.a) × (from ≡ 1 → cents ≤ bank.old.b) }
    requires { bank.old.a + bank.old.b < 18446744073709551616 }
    ensures { bank.new.a + bank.new.b ≡ bank.old.a + bank.old.b }
{
    // Take the money out first.
    if from == 0 { bank.a = bank.a - cents; } else { bank.b = bank.b - cents; }
    // Then read the target balance again, after the write.
    if to == 0 { bank.a = bank.a + cents; } else { bank.b = bank.b + cents; }
}
```

   The `ensures` line says: the total does not change. The proof uses the default tactic `auto`. The build passed 3 of 3 tests. The build log has no axiom line, so the proof uses no axiom.

3. **Step 3.** We put the bug from P1 into the body: read both balances first, then write both ([`bug.diff`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/p7/bug.diff)). The build failed with exit status 1 and 3 open goals.

### The open goals of the buggy version

| Goal | What it says | Counterexample that AnTT found |
|---|---|---|
| `returns` | The total does not change | `from` = 0, `to` = 0, old `a` = 1, `cents` = 1, new `a` = 2. A transfer to the same account creates money |
| `overflow_add-a` | `target + cents` fits in 64 bits | `a` = `cents` = 9,223,372,036,854,775,808 (2^63), with `from` = `to` = 0 |
| `overflow_add-b` | The same for account `b` | The same values, for account `b` |

The two overflow goals are a second effect of the same bug. The buggy code reads `target` before it subtracts `cents`, so `target + cents` can be 2^64. The correct code reads the balance after the subtraction, so the sum is at most the old total, which `requires` keeps below 2^64.

The full message is in [`open-goal.txt`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/p7/open-goal.txt).

### More receipts

- **Run time of the bug.** We built the buggy body with `--unproved` and ran it. `main` starts with 100 and 50 and moves 30 from `a` to `a`. The exit status was 180 (100 + 30 + 50). The correct program gives 150.
- **Empty caches.** We built the correct version again with an empty Bazel output base, so with no saved proof results. It passed in 3 min 45 s. The program has the same SHA-256 as before: `abdb448eeb709658c4136aea1323bdbde214de89964df3c8819dce7789060927`.
- **First try of step 2.** Our first `main` called `transfer` two times. The build refused `main`: after the first call, `main` knows only the `ensures` of `transfer`, so only the total, not each balance. So it could not prove the `requires` of the second call (`cents ≤ bank.old.b`). We changed `main` to one transfer. A stronger `ensures` that gives each balance would also fix it.

### Do the results meet the expectations?

**Yes.** P1 proved a separate AnTT model of a Python function. P7 proves the Rattle code that runs. The bug is not found by a person who reads a model. The compiler refuses to build the code, and gives the input that breaks the contract.

**Differences from the plan.**

- We used a `struct` with two accounts, not the `Vec` of accounts of the upstream `bank` program. With two accounts, the contract is short. A contract for a list of accounts needs a sum over the list.
- The `ensures` gives only the total. This is why `main` could not do two transfers.

**Further experiments.**

1. Write `transfer` for a `Vec` of accounts, with a contract on the sum of the list.
2. Add an `ensures` for each balance, and let `main` do several transfers.
3. Run `antt report` on the proof, to list the trust items, not only to search the log for axioms.

## P8: Verified zlib against other libraries

### What it does, and how it uses Rattle

The zlib example in Rattle compresses and decompresses data in the zlib format (RFC 1950 and RFC 1951). Its theorem says that the program agrees with a small specification of the format. This theorem covers the executable, also its inline assembly. Upstream has three variants that prove the same theorem: `lean-zip`, `faster`, and `assembly`. The `assembly` variant adds six AVX-512 kernels, and each kernel has its own proof.

We built two variants:

```bash
bazel build //examples/zlib:programs --define=variant=faster     # 42.12 s
bazel build //examples/zlib:programs --define=variant=assembly   # 28.79 s
```

Both passed `echo hello | compress | decompress`.

### How we measured

- **Files.** `text.md`: all Markdown files of the Rattle source, 6,151,849 bytes. `binary.bin`: the first 20,000,000 bytes of `build/rattle`. `random.bin`: 10,000,000 random bytes. Their hashes are in [`p8/files.sha256`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/p8/files.sha256).
- **Others.** zlib 1.3 and libdeflate 1.19 from Ubuntu, through two small C programs ([`p8/drivers`](https://github.com/az9713/rattle-demos/tree/main/examples/runpod-results/p8/drivers)). All programs write the zlib format at level 6. Python's `zlib` was timed inside Python with `timeit`.
- **Timing.** `hyperfine -N`, 2 warm-up runs, then 10 runs. The time is for the whole process: start, read stdin, work, write stdout.
- **Check.** Each output was decompressed and compared with `cmp`. All round trips were correct.

### Results: compression, level 6 (milliseconds, 10 runs)

| File | rattle-faster | rattle-assembly | zlib 1.3 | libdeflate 1.19 | Python zlib (in-process) |
|---|---|---|---|---|---|
| text.md | 31.4 to 32.8 | 23.1 to 26.0 | 207.1 to 209.3 | 69.5 to 75.1 | 203.1 to 204.7 |
| binary.bin | 98.9 to 105.5 | 80.5 to 81.6 | 654.8 to 661.8 | 203.5 to 205.6 | 648.3 to 652.7 |
| random.bin | 16.5 to 18.8 | 15.9 to 18.5 | 153.6 to 159.3 | 83.5 to 85.0 | 149.1 to 151.9 |

### Results: decompression (milliseconds, 10 runs)

| File | rattle-faster | rattle-assembly | zlib 1.3 | libdeflate 1.19 | Python zlib (in-process) |
|---|---|---|---|---|---|
| text.md | 4.4 to 8.8 | 4.3 to 7.2 | 16.3 to 18.2 | 6.9 to 8.1 | 16.4 to 17.5 |
| binary.bin | 20.7 to 22.8 | 20.1 to 22.1 | 66.4 to 68.8 | 30.8 to 34.8 | 66.3 to 69.0 |
| random.bin | 3.6 to 4.4 | 3.5 to 5.4 | 6.6 to 8.0 | 4.4 to 5.3 | 5.6 to 5.8 |

### Results: compressed size (bytes)

| File (input size) | rattle-faster | rattle-assembly | zlib 1.3 and Python | libdeflate 1.19 |
|---|---|---|---|---|
| text.md (6,151,849) | 2,044,476 | **2,042,318** | 2,064,288 | 2,064,875 |
| binary.bin (20,000,000) | 8,792,068 | 8,813,531 | 8,828,709 | **8,782,364** |
| random.bin (10,000,000) | **10,000,771** | **10,000,771** | 10,003,061 | 10,000,841 |

### Ratios of the mean times

| Comparison | text.md | binary.bin | random.bin |
|---|---|---|---|
| Compression: zlib time / rattle-faster time | 6.5 | 6.6 | 8.8 |
| Compression: zlib time / rattle-assembly time | 8.8 | 8.1 | 9.3 |
| Compression: libdeflate time / rattle-faster time | 2.2 | 2.0 | 4.8 |
| Compression: libdeflate time / rattle-assembly time | 3.0 | 2.5 | 5.1 |
| Decompression: zlib time / rattle-faster time | 3.3 | 3.2 | 1.8 |
| Decompression: libdeflate time / rattle-faster time | 1.5 | 1.5 | 1.2 |

On `text.md`, both Rattle variants also give the smallest output. On `binary.bin`, libdeflate's output is 9,704 bytes (0.11%) smaller than rattle-faster's.

### AVX-512 use

`objdump` counted 261 instructions on `zmm` registers (AVX-512) in `compress-assembly` and in `decompress-assembly`, and 0 in all other programs. So the `assembly` programs run only on a CPU with AVX-512. The laptop has no AVX-512. The `faster` programs ran on the laptop in WSL.

### Do the results meet the expectations?

**Yes, for the claim that we tested.** Upstream says that the verified code "can be aggressively optimized to achieve high performance". On our three files, at level 6, verified Rattle compressed 2.0 to 5.1 times faster than libdeflate and 6.5 to 9.3 times faster than zlib, with a compressed size within 0.4% of the smallest.

**Limits of this test.**

- Level 6 is not the same algorithm in each library. Upstream says that the faster algorithm works differently from level 6 on. So compare the time and the size together.
- One level and three files is a small sample. Upstream runs every level of seven libraries on the Silesia and Canterbury files, and plots speed against size.
- The time includes the start of each process. Python inside one process and zlib as a separate process took almost the same time (203.1 to 204.7 ms against 207.1 to 209.3 ms on `text.md`). So the start costs only a few milliseconds.
- The Pod shares its host with other users. `hyperfine` printed 4 warnings (outliers, or a slow first run) in the 24 measurements.
- The zlib and libdeflate builds are from Ubuntu. Upstream builds each library with profile-guided optimization.

**Further experiments.**

1. Run the upstream benchmark (`examples/zlib/benchmark`) with a small `FILES` list, on all levels, with zlib-ng, zlib-rs, miniz_oxide and ISA-L.
2. Draw the plot of speed against compressed size.
3. Repeat on a dedicated machine, and on a CPU without AVX-512, to show the `faster` variant alone.

## P9: Verified ray tracer gallery

### What it does, and how it uses Rattle

The ray tracer has two theorems. First, its specification converges to the rendering equation, the physics of light. Second, the `fast` renderer gives an image that the specification accepts, for every scene. The crate is marked `#![total]`, so `render` is also proved to stop and to never panic.

The convergence proof needs a scene that is not degenerate. One condition forbids two faces of different materials in the same place, which causes z-fighting. The demo runs a proved checker before each render. The checker accepts a scene only if the scene satisfies the conditions.

### What we built

We added one file, [`lab.rs`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/p9/lab.rs), and two scene names to the demo: `lab` and `lab_fight`. The scene `lab` has a floor, a mirror ball, a lamp ball, a red ball and a blue pillar. The scene `lab_fight` adds a red block and a blue block whose tops are in the same plane, `y = 1000`, where they overlap. The full change to the upstream tree is [`changes.diff`](https://github.com/az9713/rattle-demos/blob/main/examples/runpod-results/changes.diff): 5 files, 85 lines added.

### Results

`lab_fight` was refused before the render, with exit status 1:

```
the scene is refused: z-fighting between the block from (-6000, 0, 0) to (-4000, 1000, 2000) and the block from (-5000, 0, 0) to (-3000, 1000, 2000)
```

Renders with `demo fast <scene> 1280 720`, one at a time:

| Scene | Wall time | Max RSS | JPEG size |
|---|---|---|---|
| `lab` (ours) | 0.45 s | 104,144 KB | 69,563 bytes (PNG) |
| `stairs` | 1.93 s | 114,276 KB | 113,948 bytes |
| `town` | 4.08 s | 123,292 KB | 199,295 bytes |
| `room` | 39.92 s | 1,187,272 KB | 350,897 bytes |
| `hall` | 1 min 12.05 s | 2,120,952 KB | 386,952 bytes |
| `desk` | 43.15 s | 918,008 KB | 333,128 bytes |

![The lab scene: a floor, a mirror ball, a lamp ball, a red ball and a blue pillar](images/p9/lab.png)

| | |
|---|---|
| ![stairs](images/p9/stairs.jpg) | ![town](images/p9/town.jpg) |
| ![room](images/p9/room.jpg) | ![hall](images/p9/hall.jpg) |
| ![desk](images/p9/desk.jpg) | |

The demo uses the AVX2 kernel by default: 7,936 `ymm` instructions and 0 `zmm` instructions. So it also ran on the laptop in WSL (`lab`, `desk`, and the refusal of `lab_fight`).

### Do the results meet the expectations?

**Yes.** The checker refused the scene with z-fighting, and gave the two blocks. Our correct scene and the five upstream scenes rendered. Upstream reports about 2 minutes on 12 Ice Lake cores for its visualization. Our five scenes took 2 min 41 s together on 8 vCPUs. The two numbers are not a direct comparison, because the upstream figure does not give the scenes and the size.

**What it does not show.** The theorem does not bound the error of one image. It says that the algorithm converges, with a fixed tolerance, four bounces, and 16-bit random numbers.

**Further experiments.**

1. Build with `--define=kernel=avx512`, which the Pod CPU supports, and compare the time with the AVX2 kernel.
2. Render at 1920x1080, as upstream does, and give the median of three runs.
3. Make more scenes that break the other two conditions of a non-degenerate scene, and record each refusal.

## The backend recheck

### What it does, and how it uses Rattle

Normally, the compiler's own binary checks each proof. But P6 showed that no theorem covers the compiler. `recheck.sh` checks a verdict again with AnTT alone. Then the small proved backend compiles the program again. So the program meets its claim even if the compiler that made the proofs was wrong.

We ran it on the upstream claim for `tests/programs/cat`, a small program with an upstream claim:

```bash
RUN_UNDER= JOBS=6 WORK=/r/recheck/work bootstrap/recheck/recheck.sh cat /r/recheck/cat $caches
```

### Result

- Output: `/r/recheck/cat meets /r/rattle/rattle/bootstrap/recheck/claims/cat.antt`. Exit status 0.
- Wall time 2 min 3.48 s. Max RSS 3,597,164 KB.
- `cat` is 32,768 bytes, SHA-256 `0080694689a2e473c71d97c4c2d52a2aa159cec38bc2785989688911513be679`. `echo hello | cat` printed `hello`.

### Do the results meet the expectations?

**Yes, for `cat`.** The executable meets its claim, and the trust no longer includes the compiler for this program.

**Not done: the `verified` recheck.** Upstream's full example rechecks `verified`, a program whose source is proved with all three backends. Upstream says that the last step takes about 35 minutes on 16 cores and 33 GB, or 41 GB with `KERNEL=both`. Our Pod had 29.8 GiB, so we did not try it. Upstream also says that the recheck "doesn't cover stages 2 to 5", which make the compiler.

**Further experiment.** Rent a 16 vCPU Pod with 64 GB ($0.64 per hour) and run the `verified` recheck, also with `KERNEL=both`.

## Why the runs took less time and money than the estimate

Before the runs, we estimated **10 to 16 hours** for P6 and **$4.55 to $6.80** for all runs. The actual figures were **2 h 10 min** for P6 and **$1.02** for all. The cause is in the method of the estimate.

### The estimate for P6

We took the upstream figure, four to six hours on 12 cores. Then we made two assumptions:

1. The time grows in proportion to fewer cores. 12 cores to 8 vCPUs gives 6 to 9 hours.
2. A vCPU is one thread of a core, so it is slower than one core. This gave 10 to 16 hours.

The measurement shows that assumption 1 was wrong for this build. The mean CPU use was 428%. So on average the build used 4.28 of the 8 vCPUs, and more vCPUs would not have made it much faster. The build took 9.25 CPU-hours in total. The wall time is set by the long parts of the build that run on one or a few threads. For those parts, the speed of one thread is what matters, not the number of cores.

The speed of one thread is a probable cause of the rest of the difference. The EPYC 9655 is a Zen 5 server CPU. Upstream does not name the machine for its four to six hours, so we cannot compare the two CPUs. Upstream's own zlib benchmark uses a Zen 5 CPU and its ray tracer benchmark uses an Ice Lake CPU, which is older.

### The estimate for P7, P8 and P9

We estimated some hours for each. The actual time was about 41 minutes for all three and the recheck (01:13 to 01:58), for these reasons:

- **P7.** The proofs of a small program are fast. The full proved build with empty caches took 3 min 45 s.
- **P8.** We did not run the upstream benchmark, which takes about 35 hours of one core. We timed 3 files at one level. The timing took 37 s.
- **P9.** We rendered at 1280x720, not at a larger size. The six renders took 2 min 42 s.

### The price

- We used 8 vCPUs at $0.32 per hour, not 16 vCPUs at $0.64 to $0.736 per hour.
- We had no volume disk. The 80 GB container disk cost $0.034 in total.
- We ran each job directly after the one before, and deleted the Pod 9 minutes after the last job. The 24-hour limit of $7.68 was never near.

## Evidence for this page

| Claim | Evidence in [`examples/runpod-results`](https://github.com/az9713/rattle-demos/tree/main/examples/runpod-results) |
|---|---|
| Pod CPU, memory, disk, kernel | `pod.txt` |
| Setup commands | `scripts/setup.sh`, `scripts/setup.log` |
| P6 time, memory, hashes, stage match | `p6/bootstrap.time`, `p6/mem.log`, `p6/rattle.sha256`, `p6/stage4-stage5.txt`, `p6/build.log` |
| P7 code, logs, open goals | `p7/src/`, `p7/main-fixed.rt`, `p7/main-buggy.rt`, `p7/bug.diff`, `p7/*.log`, `p7/open-goal.txt` |
| P8 scripts and timings | `p8/build.sh`, `p8/bench.sh`, `p8/bench.log`, `p8/json/` |
| P9 scene, logs, times | `p9/lab.rs`, `p9/scenes.sh`, `p9/*.time`, `p9/lab_fight.err` |
| Recheck | `recheck/run.sh`, `recheck/run.log`, `recheck/recheck.time` |
| AVX-512 counts | `avx512.txt`, `avx512-2.txt` |
| Commands with no script | `scripts/inline-commands.md` |
| Cost | `list-pod-billing` and `get-balance`, read on 2026-12-21 |

The compiled programs are not in the repository. `hashes.txt` and `hashes2.txt` list their SHA-256 values, so those lines fail in a `sha256sum -c` of the repository copy.
