# Outstanding tasks

This page lists the work that is not done yet in this project, on 2026-12-21. The [project guide](showcase-projects.md) describes each project. The [RunPod results](runpod-results.md) page describes P6 to P9.

| Group | Tasks | Cost |
|---|---|---|
| Small tasks, no machine needed | 2 | None |
| Projects not started | 3 | None to a GPU Pod |
| Unfinished parts of finished projects | 2 | None, or a Pod for P12 |
| Further experiments from the RunPod runs | 4 | A new Pod for each group |
| Checks | 1 | None |

## Small tasks, no machine needed

| ID | Task | Detail |
|---|---|---|
| T1 | Add the RunPod evidence to the local evidence list | Add the RunPod results to `evidence/MANIFEST.md` and `SHA256SUMS` |
| T2 | Finish P5 | Make the plot of the success rate against the number of attempts. Run the cleaned notebook [`colab.ipynb`](https://github.com/az9713/rattle-demos/blob/main/examples/proof-benchmark/colab.ipynb) from start to end |

## Projects not started

| ID | Project | Where | Cost | Detail |
|---|---|---|---|---|
| T3 | P4: Check a proof in a notebook | Colab, free CPU runtime | None | Build AnTT in a notebook. Let a reader edit a theorem and run `antt check` |
| T4 | P10: Check Mathlib and the GRH proof | RunPod CPU Pod | Not estimated | Needs Lean 4.35.0, 26 GiB of memory, 9 GB of disk, and a Lean build of about one hour. The GRH proof has no peer review yet |
| T5 | P11: Open models against Claude | RunPod GPU Pod | A40 (48 GB) $0.59 per hour, RTX 4090 (24 GB) $0.89 per hour | Run the P2 benchmark with several open models. Give each model the same skill text, attempts and theorems |

## Unfinished parts of finished projects

| ID | Project | What is missing | Why |
|---|---|---|---|
| T6 | P2: Agent proof benchmark | 20 to 30 harder theorems | Claude proved all 5 trial theorems in 1 attempt each, so the trial cannot separate strong models |
| T7 | P12: Programs on the processor model | The Doom and Python demos | They need host Linux 6.7 or later. WSL has 6.6.87.2. A Pod uses the kernel of its host, so check `uname -r` and Landlock on the Pod first |

## Further experiments from the RunPod runs

Each group needs a new Pod. A new Pod has no compiler, so it must first do P6 again: about 2 h 10 min on 8 vCPUs.

| ID | Run | Experiment | Machine |
|---|---|---|---|
| T8 | Backend recheck | Recheck the upstream `verified` example, also with `KERNEL=both`. Upstream: about 35 minutes on 16 cores and 33 GB for the last step, 41 GB with `KERNEL=both` | 16 vCPU Pod with 64 GB, $0.64 per hour |
| T9 | P8: zlib | Run the upstream benchmark with a small `FILES` list, on all levels, with zlib-ng, zlib-rs, miniz_oxide and ISA-L. Draw speed against compressed size. Repeat on a dedicated machine, and on a CPU without AVX-512 | CPU Pod |
| T10 | P9: ray tracer | Build with `--define=kernel=avx512` and compare with the AVX2 kernel. Render at 1920x1080 and give the median of 3 runs. Make scenes that break the other two scene conditions | CPU Pod with AVX-512 |
| T11 | P7: transfer | Write `transfer` for a `Vec` of accounts, with a contract on the sum of the list. Add an `ensures` for each balance, so that `main` can do several transfers. Run `antt report` to list the trust items | CPU Pod |

T9, T10 and T11 can share one Pod with one P6 build. T8 needs the larger Pod.

## Checks

| ID | Task | Detail |
|---|---|---|
| T12 | Security review | The automated security review of commit `c5fe9f0` did not complete, because the model was unreachable. Run it again |
