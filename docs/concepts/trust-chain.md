# The trust chain

A verified build is as strong as its weakest trusted part. This page separates the parts that are proved from the parts that are tested or trusted. The source is [the threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) and [its details](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL_DETAILS.md).

## From source to executable

| Step | Status | What a fault here does |
|---|---|---|
| You write the contract | You review it | The proof is correct, but it proves the wrong statement |
| The front end changes source to MIR | Trusted | The proof is about a different program from the one you wrote |
| The proof generator and borrow checker write proofs | Not trusted | AnTT refuses the bad proof |
| AnTT checks the proofs | Trusted | A false statement can pass |
| The backend changes MIR to x86 | Source proved | The theorem excludes it, for programs without foreign code |
| The `rattle` executable runs the backend | Trusted | The executable has no theorem. It links AnTT and musl |
| The processor and Linux agree with the model | Tested | The theorem does not apply to the real machine |

## What a verified executable guarantees

If the trusted parts are correct, each run:

- Has no undefined behavior, for any input and any thread schedule.
- Meets the contract of `main`.
- Ends, if `main` is total, no thread is starved, and Linux answers the runtime's calls.

A run can still stop because it has no more stack, heap, or threads. The backend theorem permits a stack overflow at any call. Thus a program that always overflows its stack satisfies every contract. You must run the program to know that it makes progress.

## The bootstrap

The Rattle compiler is written in Rattle, so a different program must compile it first.

| Stage | Built by | Result |
|---|---|---|
| 0 | Cargo | AnTT |
| 1 | AnTT | A slow compiler without the prover |
| 2 | Stage 1 | The full compiler |
| 3 | Stage 2 | A dev build that is fast enough to run O3 |
| 4 | Stage 3 | An O3 build |
| 5 | Stage 4 | An O3 build that must be equal to stage 4, byte for byte |

You need no prebuilt Rattle binary. You do trust the Rust toolchain, AnTT, and the reference front end.

The equal bytes of stages 4 and 5 show that the compiler reproduces itself. They do not show that the compiler is correct.

## Known holes

The authors list known holes. These holes affect a user the most:

- **Stale AnTT caches.** AnTT accepted false statements because of old cache files. For a result that matters, use an empty cache folder.
- **Custom axioms.** The authors used a contrived axiom to verify a false contract. Do not add your own axioms.
- **Edits during a build.** The result can describe the earlier text. Build again.
- **Libraries that no program links.** A library can build and still have a false contract. Use its contracts only from a verified program.
- **Front-end bugs.** The front end compiles some programs incorrectly and gives no message. The proof then describes the MIR, not your source.
- **Foreign code.** The contract of each foreign function becomes an axiom. One false axiom removes every guarantee.

AI agents attacked and audited most of the `rattle/` folder. The audit found no miscompilation in the verified backend for programs without foreign code. It found dozens of bugs in the front end, the foreign code support, and the contracts. Some of these bugs are open and not listed.

## What you must not do

- Do not use a Rattle proof as a security control.
- Do not verify code from a person that you do not trust.
- Do not share an AnTT cache or a Bazel cache with people or jobs that you do not trust.

## How to raise your confidence

1. Read `src/` contracts, `specs/`, and `BUILD.bazel`.
2. Put a fault in the code on purpose. Confirm that the build refuses the fault.
3. Read the axioms that the build prints. Expect none, unless the crate asks for excluded middle or choice.
4. Delete the caches. Then build again.
5. For an AnTT theorem, check it again with `antt-core`, which uses a second kernel.
6. Run the executable on real input.
