/* deflate_c c|d: libdeflate zlib format, level 6, stdin to stdout. d needs the size in argv[2]. */
#include "common.h"
#include <libdeflate.h>
int main(int argc, char **argv) {
  size_t n; unsigned char *in = slurp(&n);
  if (argv[1][0] == 'c') { struct libdeflate_compressor *c = libdeflate_alloc_compressor(6);
    size_t m = libdeflate_zlib_compress_bound(c, n); unsigned char *o = malloc(m);
    m = libdeflate_zlib_compress(c, in, n, o, m); if (!m) return 1; fwrite(o, 1, m, stdout); }
  else { size_t m = strtoull(argv[2], 0, 10), got; unsigned char *o = malloc(m ? m : 1);
    if (libdeflate_zlib_decompress(libdeflate_alloc_decompressor(), in, n, o, m, &got)) return 1; fwrite(o, 1, got, stdout); }
  return 0;
}
