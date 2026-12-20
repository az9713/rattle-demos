# Key concepts

Each term has one meaning in these docs.

## The language

**Contract** — The `requires` and `ensures` clauses of a function. Example: `requires { index < length self.now }`.

**`requires`** — A fact that each verified caller must prove before the call. Nothing checks it at run time.

**`ensures`** — A fact that is true if the function returns.

**Clause** — One `requires`, `ensures`, or similar block. The text in the braces is an AnTT proposition, and it never runs.

**`#[total]`** — An attribute. The function does not panic, and it ends if no thread is starved. Total code does no IO, because a system call can block.

**`#[never_panics]`** — An attribute. The function does not panic, but it can run forever.

**`#[unconfined]`** — An attribute. The function can do any IO and can exit. `println!` needs it.

**Ghost** — Text that exists only for proofs. Ghost fields and ghost members do not exist in the executable.

**Invariant** — A fact that stays true. A loop invariant is true at each iteration. A type invariant is true for every value of the type.

**Measure** — A number that decreases at each iteration. It shows that a loop ends.

**Model** — The mathematical value that represents a Rattle value in a contract. Example: the model of a `Vec<u8>` is a list of natural numbers.

**`now`, `old`, `new`** — The views of a reference. `x.now` is the value behind a `&`. `x.old` and `x.new` are the values behind a `&mut` before and after the borrow.

**Linear type** — A type whose values must be consumed exactly once. This is the default in Rattle. A type that has `Drop` can go out of scope.

**Rust dialect** — A mode that you select with `#![dialect(Rust)]` or with a `.rs` file. Overflows and bad indices panic, as in Rust. The proof then covers memory safety only.

**Dev build and O3 build** — The two kinds of output. An O3 build is optimized.

## Proofs

**AnTT** — The proof assistant. Contracts, specifications, and proofs are AnTT text in `.antt` files.

**Goal** — One fact that needs a proof. The build prints each open goal.

**Tactic** — A procedure that searches for a proof. Examples: `grind` (equations, cases, and arithmetic), `omega` (linear arithmetic), `simp` (rewriting).

**Hole** — A `?` in a proof. AnTT prints the goal and the known facts at that position.

**Axiom** — A fact that a proof assumes. Proofs cannot use an axiom by default. A crate must list each axiom in its Bazel file.

**Twin** — A copy in AnTT of a Rattle function. Contracts cannot call Rattle functions, so they use the twin. The compiler proves that the function and the twin agree, so you do not need to trust the twin.

**Kernel** — The small program in AnTT that checks finished proof terms. The elaborator and the tactics are outside the kernel.

**Elaborator** — The part of AnTT that changes source text into full proof terms.

**Separation logic** — The logic for memory ownership. Code that uses raw pointers needs a handwritten proof in this logic.

**Verdict** — The result of a verified build, and the axioms that the result depends on.

**Cubical type theory** — The mathematical system that AnTT implements. Equality `x ≡ y` is a path from `x` to `y`. You do not need this theory to write Rattle contracts.

## The toolchain

**MIR** — The compiler's intermediate representation. It has exact formal semantics. All proofs about Rattle code are proofs about MIR.

**Front end** — The part that changes source text into MIR. It is trusted.

**Backend** — The part that changes MIR into machine code. Its source is proved.

**Bootstrap** — The procedure that builds the Rattle compiler from source. AnTT runs the first, slow compiler.

**Trusted base** — All the parts that must be correct for a proof to mean what it says.

**Bazel** — The build system that Rattle uses. Install Bazelisk as `bazel`.

## The processor model

**x86-model** — The formal model of x86-64 processors and Linux processes.

**`x86-run`** — The program that executes a real Linux binary, or boots a kernel, on the model.

**User mode and boot mode** — The two modes of `x86-run`. User mode runs one program, and your Linux kernel answers calls about files, sockets, and time. Boot mode runs a full kernel on a modeled machine.
