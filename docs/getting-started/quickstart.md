# Quickstart: check a theorem on a Windows laptop

Build AnTT, the proof checker of Rattle, and check one true theorem and one false theorem. The build took 19 minutes on our laptop.

We ran each step below on 2026-12-19, except the plain clone in step 1 and the toolchain download in step 2. Those two downloads failed on our network, and we used the fixes in [common issues](../troubleshooting/common-issues.md).

> **Note:** This quickstart does not build the Rattle compiler. The compiler build needs 32 GiB of memory and four to six hours. Project P6 in [the project guide](../guides/showcase-projects.md) covers it.

## Prerequisites

| Need | Check | Measured on this laptop |
|---|---|---|
| WSL 2 with Ubuntu | `wsl -l -v` in PowerShell | Ubuntu 24.04.2 |
| `rustup` in WSL | `rustup --version` | Installed. If not, see [rustup.rs](https://rustup.rs) |
| A C compiler in WSL | `gcc --version` | Installed. If not, run `sudo apt install build-essential` |
| 9 GiB of memory in WSL (upstream figure) | `free -g` | 15 GB in total. The highest use that we saw was 6.6 GB |
| Disk | `df -h ~` | The build folder uses 603 MB. The clone and the toolchain need more |

## Steps

Run all commands in the Ubuntu terminal.

### Step 1

Clone the repository into the Linux file system.

```bash
cd ~
git clone https://github.com/anthropics/rattle.git
```

### Step 2

Build AnTT. `rustup` downloads the pinned Rust version first.

```bash
cd ~/rattle/antt
cargo build --release -p antt -p antt-core
```

Expected last line. Our build took 18 minutes 55 seconds on a laptop CPU with 12 threads:

```text
Finished `release` profile [optimized] target(s) in 18m 55s
```

### Step 3

Make a project folder.

```bash
mkdir -p ~/rattle-scratch/bag
cd ~/rattle-scratch/bag
echo "{\"name\": \"bag\", \"src\": \".\", \"mounts\": {\"std\": \"$HOME/rattle/antt/lib\"}}" > antt-project.json
```

### Step 4

Write the theorem file. This text is the example from the AnTT README.

```bash
cat > Lib.antt <<'EOF'
from std.Nat use add_left_comm, zero, ℕ, ◌+◌
from std.Path use refl, ◌≡◌

infixr 5 ◌∷◌
data Bag : Type 0 where
  [] : Bag
  ◌∷◌ : ℕ → Bag → Bag
  swap : (x y : ℕ) (xs : Bag) → x ∷ y ∷ xs ≡ y ∷ x ∷ xs

sum : Bag → ℕ
sum [] = zero
sum (x ∷ xs) = x + sum xs
sum (swap x y xs i) = add_left_comm x y (sum xs) i

total : sum (7 ∷ 8 ∷ 9 ∷ []) ≡ 24
unfolding sum
total = refl
EOF
```

### Step 5

Check the file.

```bash
~/rattle/antt/target/release/antt check Lib.antt
echo "exit $?"
```

Expected output. Our first check took 0.4 seconds:

```text
Lib.antt: 3 declaration(s) admitted, 0 rejected, 0 with holes; nothing from the cache (7 imported module(s) elaborated)
exit 0
```

### Step 6

Change the theorem to a false statement.

```bash
sed -i 's/≡ 24/≡ 25/' Lib.antt
```

### Step 7

Check the file again.

```bash
~/rattle/antt/target/release/antt check Lib.antt
echo "exit $?"
```

AnTT refuses the theorem. The important lines are:

```text
TypeMismatch: in `total`: expected type `sum (7 ∷ 8 ∷ 9 ∷ []) ≡ 25`, but this has type `sum (7 ∷ 8 ∷ 9 ∷ []) ≡ sum (7 ∷ 8 ∷ 9 ∷ [])`
  computed as far as they go, the two types are `Path ℕ 24 25` (expected) and `Path ℕ 24 24` (found)
exit 1
```

## What happened

`Bag` is a collection that has no order. The `swap` constructor makes two orders of the same numbers equal. The third line of `sum` proves that the sum does not depend on the order. `total` is a theorem, and `refl` is its proof: both sides compute to the same number.

AnTT accepted 24 and refused 25. A Rattle build uses the same checker for each contract.

> **Note:** A second check of the same file uses the cache. The output then says "ON TRUST". For a result that matters, add `--no-cache`.

## Next steps

- Read [AnTT](../concepts/antt.md) for the commands and tactics.
- Read [the Rattle language](../concepts/rattle-language.md) for contracts on real code.
- Choose a project from [the project guide](../guides/showcase-projects.md).
