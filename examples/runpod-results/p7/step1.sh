#!/bin/bash
cd /r/rattle/rattle
echo start $(date -Is)
bazel build --output_groups=code //library/{core,os,access,heap,global,alloc,std} || { echo LIB_FAIL; exit 1; }
echo libs $(date -Is)
build/rattle build --unproved --crate-name bank --output /r/p7/bank-step1 --library-crates core,os,access,heap,global,alloc,std $(for c in core os access heap global alloc std; do echo $c=bazel-bin/library/$c/$c.rti; done) bank=tests/first_programs/bank/src/main.rt,core,std; echo build exit $?
/r/p7/bank-step1 > /r/p7/bank-step1.out; echo run exit $?
cmp /r/p7/bank-step1.out tests/first_programs/bank/expected.txt && echo MATCH
echo STEP1_DONE $(date -Is)
