#!/bin/bash
cd /r/rattle/rattle
for v in faster assembly; do
  echo "== $v start $(date -Is)"
  /usr/bin/time -v -o /r/p8/build-$v.time bazel build //examples/zlib:programs --define=variant=$v; s=$?
  echo "== $v exit $s $(date -Is)"
  [ $s = 0 ] || continue
  mkdir -p /r/p8/$v; cp bazel-bin/examples/zlib/compress/compress bazel-bin/examples/zlib/decompress/decompress /r/p8/$v/
  echo hello | /r/p8/$v/compress | /r/p8/$v/decompress
done
echo P8_BUILD_DONE
