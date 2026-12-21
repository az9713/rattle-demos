#!/bin/bash
# P8: time compress and decompress of each file, level 6, 10 runs each after 2 warm-up runs.
while ! grep -q 'build exit' /r/p9/build.log; do sleep 10; done
echo "bench start $(date -Is)"
D=/r/p8/drivers; cd /r/p8/files; mkdir -p /r/p8/out /r/p8/json
for f in text.md binary.bin random.bin; do
  n=$(stat -c%s $f)
  declare -A C=( [rattle-faster]="/r/p8/faster/compress 6" [rattle-assembly]="/r/p8/assembly/compress 6" [zlib-1.3]="$D/zlib_c c" [libdeflate-1.19]="$D/deflate_c c" )
  declare -A X=( [rattle-faster]="/r/p8/faster/decompress" [rattle-assembly]="/r/p8/assembly/decompress" [zlib-1.3]="$D/zlib_c d $n" [libdeflate-1.19]="$D/deflate_c d $n" )
  for k in rattle-faster rattle-assembly zlib-1.3 libdeflate-1.19; do
    ${C[$k]} < $f > /r/p8/out/$f.$k.z
    ${X[$k]} < /r/p8/out/$f.$k.z | cmp - $f && ok=roundtrip-ok || ok=ROUNDTRIP-FAIL
    echo "$f $k input=$n output=$(stat -c%s /r/p8/out/$f.$k.z) $ok"
    hyperfine -N --warmup 2 --runs 10 --input $f --output null --export-json /r/p8/json/$f.$k.c.json "${C[$k]}" | grep -E 'Time|Range'
    hyperfine -N --warmup 2 --runs 10 --input /r/p8/out/$f.$k.z --output null --export-json /r/p8/json/$f.$k.d.json "${X[$k]}" | grep -E 'Time|Range'
  done
  python3 -c "import zlib,timeit,sys; d=open('$f','rb').read(); z=zlib.compress(d,6); c=timeit.repeat(lambda: zlib.compress(d,6),number=1,repeat=10); u=timeit.repeat(lambda: zlib.decompress(z),number=1,repeat=10); print('$f python-zlib in-process output=%d compress ms min %.1f max %.1f, decompress ms min %.1f max %.1f' % (len(z),min(c)*1e3,max(c)*1e3,min(u)*1e3,max(u)*1e3))"
done
echo "BENCH_DONE $(date -Is)"
