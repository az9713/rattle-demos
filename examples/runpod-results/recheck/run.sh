#!/bin/bash
# Backend receipt: recheck the upstream claim for tests/programs/cat with AnTT alone. Limit 1 hour.
# caches.sh exits 1 when no compiler/*logic folder exists (set -e and a glob with no match),
# so a copy with "|| :" after that ls lists the caches. try 1 also lacked cargo on PATH.
. $HOME/.cargo/env
cd /r/rattle/rattle
echo start $(date -Is)
cp /r/recheck/caches.sh bootstrap/recheck/caches-p6.sh
caches=$(bash bootstrap/recheck/caches-p6.sh tests/programs/cat); rm bootstrap/recheck/caches-p6.sh
echo "caches: $caches"
RUN_UNDER= JOBS=6 WORK=/r/recheck/work timeout 3600 /usr/bin/time -v -o /r/recheck/recheck.time bootstrap/recheck/recheck.sh cat /r/recheck/cat $caches
echo recheck exit $? $(date -Is)
ls -l /r/recheck/cat && sha256sum /r/recheck/cat && echo hello | /r/recheck/cat
echo RECHECK_DONE
