# The Rattle language

Rattle has the syntax, ownership, and borrowing of Rust. The addition is that each function can have a contract, and the build proves the contract. The full rules are in [the upstream guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md) and [the reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md).

All code on this page is from the repository at commit `3237c1496`. We did not compile it, because the compiler needs a bootstrap of four to six hours.

## Contracts

This function is from [the `Vec` test program](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/third_party/nomicon/tests/programs/vec/vec/src/lib.rt).

```rattle
#[total]
pub fn at(&self, index: usize) -> &T
    requires { index < length self.now }
    ensures { specs.IsAt self.now index result.now }
{
    unsafe { &*self.buffer.as_ptr().add(index) }
}
```

Read the function in this order:

1. `#[total]` says that the function does not panic and that it ends.
2. `requires` says that the caller must prove that `index` is in bounds.
3. `ensures` says that the result is the element at `index`.
4. The body reads memory with no bounds check. The proof makes the check unnecessary.

In Rust, the author of an `unsafe` block writes a comment that explains why the block is safe. In Rattle, the author writes a proof, and the build checks the proof.

## Mathematical values

A clause does not use machine values. It uses mathematical values.

| Code | In a clause |
|---|---|
| `u8` to `u64`, `usize` | A natural number, `ℕ` |
| `i32` and other signed integers | An integer, `ℤ`, with its own operators such as `<ℤ` |
| `Vec<T>`, `[T; N]` | A list |
| `&str`, `String` | The list of its bytes |
| `x: &T` | `x.now` |
| `x: &mut T` | `x.old` and `x.new` |

The symbols are `≡` (equal), `×` (and), `⊎` (or), and `→` (implies).

> **Note:** Subtraction on `ℕ` stops at 0. A clause that contains `a - b` can be true for a reason that you did not intend.

## Operators create goals

Plain Rattle has no run-time check for overflow or for a bad index. Each operator creates a goal instead.

| You write | You prove |
|---|---|
| `a + b`, `a - b`, `a * b` | The result does not overflow. |
| `a / b` | `b` is not zero, and the quotient does not overflow. |
| `a[i]` | `i` is in bounds. |
| `n as u8` | The number fits. |
| Arithmetic on `f64` | The result is not NaN. |

Use `wrapping_add` and similar methods when you want to wrap.

## Two dialects

| | Rust dialect | Plain Rattle |
|---|---|---|
| Selection | `#![dialect(Rust)]` or a `.rs` file | Default for `.rt` files |
| Overflow and bad index | Panic | A goal |
| Contract needed | No | Yes, for a claim about results |
| What a build proves | No undefined behavior | No undefined behavior, and the contract |
| Wrong answer possible | Yes | Only if the contract permits it |

The repository has 26 [first programs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/first_programs/README.md) in the Rust dialect. Their only edit is the first line. They need no contract and no handwritten proof. Six of them end in a panic, which the memory-safety proof permits.

Use the Rust dialect as the first step for existing Rust code. Add contracts later to the functions that matter most.

## Proofs

A crate has this layout:

| Path | Contents | Do you review it? |
|---|---|---|
| `src/` | Code and contracts, in `.rt` files | Yes, the contracts |
| `specs/` | The definitions that contracts use | Yes |
| `lemmas/` | Proofs that other crates can import | Yes, if a specification imports them |
| `proofs/` | The proofs | No. AnTT checks them |
| `BUILD.bazel` | The build rule, and any axioms | Yes |

A loop needs an invariant. In total code, a `while` or `loop` also needs a measure. This pair is from [the Rattle skill](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md). The loop searches a list for `key`.

```rattle
let mut i = 0;
while i < items.len() {
    if items[i] == key {
        return Some(i);
    }
    i += 1;
}
None
```

```antt
abbrev pub find {𝓁} : find-given {𝓁, _}
find = record {
  loop-i = λ now. (j : ℕ) → j < now.i → get_elem? now.items.now j ≢ Some now.key;
  loop-i-measure = λ now. length now.items - now.i;
}
```

The invariant says that no element before position `i` is equal to `key`. The measure says that the number of unread elements decreases.

## The agent loop

The repository tells agents how to work in `skills/rattle/SKILL.md`. The loop is:

1. Write the specification, the code, and the contracts.
2. Run `bazel run //PACKAGE:NAME.dev`.
3. Read each open goal. Copy the names from the output. Do not guess a name.
4. Write the loop invariants first.
5. For each open goal, decide if the goal is true from the printed facts.
6. If the goal is false, make an invariant or a callee's `ensures` stronger.
7. If the goal is true, add a lemma or a proof.
8. Stop when `bazel build` exits with status 0.

The skill forbids four shortcuts unless the user asks for them: a weaker contract, a stronger `requires`, `proved = False` or `unproved`, and a new axiom. This rule is useful for any coding agent, also without Rattle.

## Differences that surprise Rust users

- A type is linear by default. Add `#[derive(Drop)]` to let a value go out of scope.
- A panic stops the process with `SIGILL`. There is no unwinding.
- The compiler can compile a generic function one time and pass the type sizes at run time.
- `println!` needs `#[unconfined]`, and then `main` can have no `ensures`.
- `lock()` and `join()` need no `unwrap()`.

## Contracts that mislead

A contract can be weaker than it looks, and the build gives no warning. `Some LIMIT` in a pattern creates a new variable and accepts any `Some`. Write `result ≡ Some types.LIMIT` instead.

To test a contract, put a fault in the body on purpose. The build must refuse it. If the build accepts the fault, the contract is too weak.
