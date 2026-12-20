# Common issues

The first three sections describe failures that we had on a Windows 11 laptop on 2026-12-19. The other sections come from the upstream documents.

## `git clone` on Windows ends with "unable to checkout working tree" or "invalid path"

**Cause:** The repository has file names that Windows or Git for Windows refuses. The names are `con.rs`, `Con.antt`, and `pushout_iso*.antt`.

**Fix:** Clone into the Linux file system of WSL. Rattle needs Linux, so this is the correct place for all builds.

```bash
cd ~
git clone https://github.com/anthropics/rattle.git
```

**If you also want a copy on Windows to read:** Run these commands in Git Bash, in the folder of the failed clone. They leave out 22 files.

```bash
git config core.longpaths true
git sparse-checkout init --no-cone
printf '%s\n' '/*' '!con.rs' '!Con.antt' \
  '!/antt/port/cubical/overrides/Cubical.Hits.Pushout.Properties/' \
  '!/antt/third_party/cubical/overrides/Cubical.Hits.Pushout.Properties/' \
  > .git/info/sparse-checkout
git -c core.protectNTFS=false reset --hard HEAD
```

> **Warning:** `git reset --hard` deletes local changes. Use it only in a new clone.

`core.protectNTFS=false` turns off a Git safety check for this one command. Do not use it with a repository that you do not trust.

## A source file on Windows contains only a path

**Cause:** The repository has 1,281 symbolic links. With `core.symlinks=false`, Git for Windows writes each link as a text file. For example, `rattle/tests/programs/vec/vec/src/lib.rt` contains only a path to a file under `rattle/third_party`.

**Fix:** Open the file at that path, or read the copy in WSL.

## Downloads in WSL fail with "cannot decrypt peer's message" or "early EOF"

**Cause:** Large downloads were damaged on the WSL network path of this laptop. The same files downloaded correctly on Windows. We did not find the root cause.

**Fix for the repository:** Clone in WSL from the Windows copy. Replace `YOU` with your Windows user name.

```bash
git clone file:///mnt/c/Users/YOU/Downloads/rattle ~/rattle
```

**Fix for the Rust toolchain:** Download the files on Windows, and give `rustup` the local folder.

1. In Git Bash on Windows, download the files.

```bash
mkdir -p ~/Downloads/rust-dist/dist/2026-08-15
cd ~/Downloads/rust-dist/dist/2026-08-15
B=https://static.rust-lang.org/dist/2026-08-15
curl -fO $B/channel-rust-nightly.toml -O $B/channel-rust-nightly.toml.sha256
for c in rustc cargo rust-std clippy rustfmt; do
  curl -fO $B/$c-nightly-x86_64-unknown-linux-gnu.tar.xz
done
```

2. In WSL, install from that folder. Replace `YOU` with your Windows user name. `rustup` checks the hash of each file.

```bash
RUSTUP_DIST_SERVER=file:///mnt/c/Users/YOU/Downloads/rust-dist \
  rustup toolchain install nightly-2026-08-15 --profile minimal -c clippy -c rustfmt
```

A message about a failed `rustup` self-update is harmless. Confirm the toolchain with `rustc --version`.

## `antt` says that a definition does not unfold

**Cause:** AnTT keeps each definition closed, also in its own file.

**Fix:** Add the line `unfolding NAME` below the signature of the theorem.

```antt
total : sum (7 ∷ 8 ∷ 9 ∷ []) ≡ 24
unfolding sum
total = refl
```

## `antt check src/Lib.antt` accepts a project that has errors

**Cause:** A check of one file does not check the child modules that the file does not import.

**Fix:** Check the folder.

```bash
antt check src
```

## The Rattle bootstrap prints nothing for a long time

**Cause:** This is normal. Upstream says that a correct run can be silent for an hour.

**Fix:** Wait. Confirm with `top` that a process uses the CPU. Do not start a second run, because two builds that share a cache overwrite each other's modules.

## The Rattle bootstrap stops for lack of memory

**Cause:** The bootstrap needs 32 GiB. WSL gets half of the computer's memory by default. On this laptop that is 15 GB.

**Fix:** Use a machine with 64 GB. Project P6 in [the project guide](../guides/showcase-projects.md) gives the machine type and the price.

## `x86-run` does not run a program in WSL

**Cause:** User mode needs Linux 6.7 or later and Landlock. The WSL kernel on this laptop is 6.6.87.2.

**Fix:** Use a machine with a newer kernel. Check it with this command:

```bash
uname -r
```

## A contract proves, but the program is wrong

**Cause:** The contract is weaker than you intended. The build gives no warning.

**Fix:** Put a fault in the body. Build again. If the build accepts the fault, make the contract stronger. [The trust chain](../concepts/trust-chain.md) has more checks.
