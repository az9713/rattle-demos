#include <stdio.h>
#include <stdlib.h>
static unsigned char *slurp(size_t *n) {
  size_t cap = 1 << 20; unsigned char *b = malloc(cap); *n = 0; size_t r;
  while ((r = fread(b + *n, 1, cap - *n, stdin)) > 0) { *n += r; if (*n == cap) b = realloc(b, cap *= 2); }
  return b;
}
