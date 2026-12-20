# The x86 and Linux model

`x86-model/` is a mathematical description of what an x86-64 processor does. The Rattle backend proves its output against the AnTT version. The Lean version is executable, so you can run real programs on it.

## Parts

| Folder | Contents | Versions |
|---|---|---|
| `x86` | Decoder, encoder, instructions, memory order, paging, interrupts, virtual machines | Lean, AnTT |
| `x86-user` | Linux processes on top of the processor | Lean, AnTT |
| `x86-run` | Runs binaries and boots Linux on the model | Lean |
| `x86-examples` | Scripts for Linux, Doom, GCC, Java, nginx, Python, Lean, and KVM | Scripts |
| `x86-demo` | A small verified compiler | Lean |

## Why an executable model matters

A proof about a program is only as good as the model of the machine. If the model says that an instruction does one thing and the chip does another, the proof has no value. The authors run large programs on the model and fuzz it against real chips to find such differences. This is a test, not a proof.

The authors also state how weak the test is. They broke rules in copies of the model on purpose, and many example runs still passed. No example failed when arithmetic never set the parity flag.

## Two ways to run a program

| | User mode | Boot mode |
|---|---|---|
| Command | `x86-run PROGRAM` | `x86-run --boot KERNEL` |
| What the model covers | One process, its memory, threads, and signals | The processor, firmware, kernel, and all programs |
| What your computer supplies | Files, sockets, time | The serial console |
| Host needs | Linux 6.7 or later, Landlock, 9 GiB of address space | x86-64 Linux. [The boot document](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-run/docs/BOOT.md) says that this mode does not use the host shim |
| Examples | `doom`, `gcc`, `java`, `lean`, `nginx`, `python` | `linux`, `kvm` |

> **Warning:** `x86-run` is not a security sandbox. A program in user mode can read any file that your user can read. Run an untrusted program in a virtual machine.

## Speed

User mode runs about 250,000 instructions each second on a Sapphire Rapids server. Upstream measured these times on that server:

| Example | Steps | Minutes |
|---|---|---|
| `nginx` | 43 million | 3 |
| `linux` | 52 million | 9 |
| `java` | 150 million | 11 |
| `gcc` | 230 million | 14 |
| `doom` (70 frames) | 250 million | 15 |
| `kvm` | 48 million | 15 |
| `python` | 340 million | 17 |
| `lean` | 720 million | 50 |

## The verified compiler in Lean

`x86-demo` compiles an expression to a Linux executable. Its theorem, `CompilerCorrect`, says that the executable prints the value of the expression.

```sh
cd x86-model/x86-demo
lake build
.lake/build/bin/compile 1 2 add 7 mul neg > program
chmod +x program
./program
```

The expected output is `-21`. The input is in postfix notation: `-((1 + 2) * 7)`.

This demo needs Lean but does not need AnTT or the Rattle compiler.

## Limits of the model

- The model is known to miss some rare executions.
- The claim about Linux is for the intended behavior of Linux 6.18. Upstream does not claim that any release matches.
- The AnTT and Lean versions are assumed to be equivalent. No proof shows this.
