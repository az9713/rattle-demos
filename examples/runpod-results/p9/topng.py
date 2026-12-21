import sys, zlib, struct
data = open(sys.argv[1], 'rb').read()
head, _, rest = data.partition(b'\n')
magic, w, h, mx = head.split(); w, h = int(w), int(h)
raw = b''.join(b'\x00' + rest[y*w*3:(y+1)*w*3] for y in range(h))
chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open(sys.argv[2], 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
