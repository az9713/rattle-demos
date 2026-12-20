# AnTT, the proof assistant

AnTT checks every contract and proof in Rattle. It also works alone, without the Rattle compiler. It is the part of the repository that needs the least memory and time to build: upstream says about 15 minutes and 9 GiB. Start with [the primer](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer.md) to write AnTT.

## Why the authors made a new proof assistant

Lean, Agda, and Rocq already exist. AnTT makes different choices because agents are its main users:

| Choice | Effect on an agent |
|---|---|
| Inference uses predictable algorithms | The agent writes more annotations, and gets fewer surprising failures |
| A tactic is a term, with no changing goal state | Each step can be read alone |
| Definitions are closed by default | A change in one definition does not slow or break distant proofs |
| The cache works for each declaration | A check after a small edit is fast |
| Messages and reports are available as data (`antt report`) | A program can read the result |

## The theory

AnTT implements Cartesian cubical type theory. The practical points are:

- A proposition is a type, and a proof is a value of that type.
- Equality, `x ≡ y`, is a path from `x` to `y`.
- A data type can have path constructors. They make two values equal.

The `Bag` example shows the third point. `swap` makes two orders of the same numbers equal. A function from `Bag` must then respect `swap`. You cannot write a function that depends on the order, because AnTT refuses it. The full file is [`examples/bag/Lib.antt`](../../examples/bag/Lib.antt).

```antt
data Bag : Type 0 where
  [] : Bag
  ◌∷◌ : ℕ → Bag → Bag
  swap : (x y : ℕ) (xs : Bag) → x ∷ y ∷ xs ≡ y ∷ x ∷ xs
```

## Commands

| Command | Use |
|---|---|
| `antt check --allow-holes FILE` | Work on one file. It prints goals and errors. |
| `antt check src` | Final check. Status 0 means no holes and no errors. |
| `antt info FILE:LINE:COL` | Show the goal of a hole, or the type of a name. |
| `antt type FILE NAME` | Show the type of a definition. |
| `antt nf FILE NAME` | Evaluate a definition. |
| `antt report FILE` | Write the check result as JSON. |
| `antt fmt FILE` | Format a file. |
| `antt lsp` | Start the language server for an editor. |

The exit status is 0 (accepted), 1 (refused), 2 (wrong call), or 3 (a limit was met).

## Tactics

| Tactic | Use |
|---|---|
| `omega` | Linear arithmetic on native numbers |
| `grind` | Equations, cases, and arithmetic together |
| `grind_qf` | Case splits and equations. Upstream suggests it for `Bool`, enums, and `Option` |
| `simp` | Rewriting with a list of facts |
| `rw` | One rewrite with a named fact |

No tactic does induction. Write a recursive function that returns the proof.

## The two kernels

A kernel is the small program that decides if a finished proof term is valid.

| Kernel | Used by | Evidence |
|---|---|---|
| Main kernel, `kernels/judge` | `antt check` | Tests |
| Proved kernel, `kernels/proved` | `antt-core` | A proof in Lean that its rules give no axiom-free proof of false. The authors did not publish this proof. |

To check a theorem with both kernels:

```sh
export ANTT_CACHE_DIR=$(mktemp -d)
antt check src
antt-core --show NAME $ANTT_CACHE_DIR
```

`NAME` is the full name of the definition, such as `std.Nat.add_comm`.

## Scale

- The `mathlib/` folder has all but 88 of 230,940 Mathlib theorems. A cold check takes about 6 minutes on 16 cores (preliminary).
- The GRH target has 1.4 GB of proof terms. On 16 cores it needs about 10 minutes, 26 GiB of memory, and 9 GB of disk. The Lean build before it takes about an hour.

## Limits

- Upstream vouches for results on x86-64 Linux only.
- There is no `sorry`. Use a hole, `?`.
- There is no library search command. Use `rg` on the library folders.
- Both kernels are new. The upstream overview says that they are "only days old".
