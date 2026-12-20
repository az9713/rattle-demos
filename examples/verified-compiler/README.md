# A compiler with a proof

A local web page for the verified compiler in the Rattle repository, [`x86-model/x86-demo`](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-demo). You enter a calculation. The page shows the answer, the machine code, and the theorem in plain language.

## Build the compiler

You need Lean 4.33.1, `gcc`'s `binutils` (for `objdump`), and the Rattle clone in `~/rattle`. In the Ubuntu terminal, run:

```bash
cd ~/rattle/x86-model/x86-demo
LEAN_NUM_THREADS=10 lake build
```

On a laptop with 12 threads and 15 GB of memory in WSL, this took 3 minutes 52 seconds. The highest memory in use was 3.6 GB.

## Run the page

```bash
python3 server.py --test
python3 server.py
```

The first command must print `PASS: 5 expressions correct, 6 bad inputs refused.` The second command starts the page at `http://localhost:8765`. Only your computer can open it.

Set `COMPILE` if the compiler is not at `~/rattle/x86-model/x86-demo/.lake/build/bin/compile`.

## Limits

- The page runs each program on your processor. It does not run it on the x86-64 model.
- The proof does not cover `Main.lean`, which reads the text and writes the file. It does not cover this web page.
- `X86Demo/Compiler.lean` has the exact theorem, `CompilerCorrect`, and its assumptions.
