#!/bin/bash
# P6: wait for setup, then bootstrap the compiler and record the receipts.
while ! grep -q SETUP_DONE /r/setup.log; do grep -q '^+ .*' /r/setup.log && pgrep -f setup.sh >/dev/null || { echo SETUP_FAILED; exit 1; }; sleep 5; done
. $HOME/.cargo/env
cd /r/rattle/rattle
echo "start $(date -Is)"
(cd ../antt && rustup target add x86_64-unknown-linux-musl) || exit 1
/usr/bin/time -v -o /r/p6/bootstrap.time ./bootstrap.sh > /r/p6/build.log 2>&1
s=$?
echo "bootstrap exit $s at $(date -Is)"
[ $s = 0 ] || exit $s
sha256sum build/rattle build/stage4/rattle build/stage5/rattle > /r/p6/rattle.sha256
diff --recursive --brief build/stage4 build/stage5 && echo 'stage4 and stage5: identical (diff --recursive --brief)' > /r/p6/stage4-stage5.txt
cmp build/stage4/rattle build/stage5/rattle && echo 'cmp stage4/rattle stage5/rattle: equal' >> /r/p6/stage4-stage5.txt
ls -l build/rattle >> /r/p6/stage4-stage5.txt
echo P6_DONE
