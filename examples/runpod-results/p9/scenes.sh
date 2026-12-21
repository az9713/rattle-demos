#!/bin/bash
# P9: render the five upstream scenes, one at a time, 1280 by 720, with the fast renderer.
cd /r/p9
for s in stairs town room hall desk; do
  /usr/bin/time -v -o $s.time ./demo fast $s 1280 720 > $s.ppm 2> $s.err; echo "$s exit $? $(grep Elapsed $s.time)"
  pnmtojpeg --quality=90 $s.ppm > $s.jpg; ls -l $s.jpg
done
pnmtojpeg --quality=90 lab.ppm > lab.jpg
echo SCENES_DONE $(date -Is)
