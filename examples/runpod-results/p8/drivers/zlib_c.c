/* zlib_c c|d: system zlib, level 6, stdin to stdout. d needs the size in argv[2]. */
#include "common.h"
#include <zlib.h>
int main(int argc, char **argv) {
  size_t n; unsigned char *in = slurp(&n);
  if (argv[1][0] == 'c') { uLongf m = compressBound(n); unsigned char *o = malloc(m);
    if (compress2(o, &m, in, n, 6) != Z_OK) return 1; fwrite(o, 1, m, stdout); }
  else { uLongf m = strtoull(argv[2], 0, 10); unsigned char *o = malloc(m ? m : 1);
    if (uncompress(o, &m, in, n) != Z_OK) return 1; fwrite(o, 1, m, stdout); }
  return 0;
}
