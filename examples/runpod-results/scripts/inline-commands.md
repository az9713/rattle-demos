# Commands that were run on the Pod without a script file

All commands ran in `/r/rattle/rattle` (upstream `3237c14`) on Pod `06oyay9n06d7gj`, 2026-12-21 UTC.

## P7

The P7 crate is `tests/p7_transfer` (see `../p7/src/`). The fixed and buggy bodies are `../p7/main-fixed.rt` and `../p7/main-buggy.rt`. `../p7/bug.diff` is the difference.

```bash
# Step 1, proved (memory safety of the upstream Rust-dialect bank): log step1-proved.log, exit 0, 3 tests pass
/usr/bin/time -v -o /r/p7/step1-proved.time bazel test //tests/first_programs/bank:all
cp $(bazel info output_base)/execroot/_main/bazel-out/k8-fastbuild/bin/tests/first_programs/bank/bank /r/p7/bank-proved

# Step 2, first try (main called transfer two times; main's goal failed): step2-try1.log, exit 1
bazel test //tests/p7_transfer:all
# Step 2, fixed body, main does one same-account transfer: step2-fixed.log, exit 0, 3 tests pass
bazel test //tests/p7_transfer:all
# Step 3, buggy body: step3-buggy.log, exit 1. open-goal.txt is lines 16 to "found" of that log.
bazel test //tests/p7_transfer:all
# Fixed body again, with an empty Bazel output base (so empty AnTT caches): fresh.log, exit 0, 3:45 wall
/usr/bin/time -v -o /r/p7/fresh.time bazel --output_base=/r/p7/ob test //tests/p7_transfer:all
cp /r/p7/ob/execroot/_main/bazel-out/k8-fastbuild/bin/tests/p7_transfer/p7_transfer /r/p7/bank-fixed
# The buggy body, built with no proofs, to show the bug at run time: status 180 (100 + 50 + 30)
build/rattle build --unproved --crate-name p7_transfer --output /r/p7/bank-buggy-unproved \
  --library-crates core,os,access,heap,global,alloc,std \
  $(for c in core os access heap global alloc std; do echo $c=$OB/.../library/$c/$c.rti; done) \
  p7_transfer=/r/p7/main-buggy.rt,core,std
```

Receipts:

- `bank-fixed` from the warm output base and from the empty output base have the same SHA-256: `abdb448eeb709658c4136aea1323bdbde214de89964df3c8819dce7789060927`.
- `grep -ci axiom fresh.log` gives 0. `grep -i axiom step2-fixed.log` gives no line. The build prints each axiom that a proof uses, so the proof uses no axiom.

## P8

```bash
# Test files (only their hashes are downloaded, in ../p8/files.sha256)
find /r/rattle -name '*.md' -not -path '*/bazel-*' | sort | xargs cat > text.md   # 6,151,849 bytes
head -c 20000000 /r/rattle/rattle/build/rattle > binary.bin                        # 20,000,000 bytes
head -c 10000000 /dev/urandom > random.bin                                         # 10,000,000 bytes
gcc -O2 -o zlib_c zlib_c.c -lz
gcc -O2 -o deflate_c deflate_c.c -ldeflate
```

The build is `../p8/build.sh`. The timing is `../p8/bench.sh`.

## P9

```bash
cp bazel-bin/examples/ray_tracer/demo/demo /r/p9/demo
/r/p9/demo fast lab_fight 16 9 > /r/p9/lab_fight.ppm 2> /r/p9/lab_fight.err   # exit 1, refused
/usr/bin/time -v -o /r/p9/lab.time /r/p9/demo fast lab 1280 720 > /r/p9/lab.ppm   # exit 0
python3 /r/p9/topng.py /r/p9/lab.ppm /r/p9/lab.png
```

The five upstream scenes are `../p9/scenes.sh`.
