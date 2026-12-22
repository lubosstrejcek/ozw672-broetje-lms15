import re, sys
def dump(path, start, n):
    b = open(path, 'rb').read()
    i, end, out, raw = start, min(len(b), start + n), [], bytearray()
    def flush():
        if raw:
            out.append('  hex[%d]: %s' % (len(raw), raw.hex(' ')))
            raw.clear()
    while i < end:
        if i + 4 <= len(b):
            L = int.from_bytes(b[i:i+4], 'big')
            s = b[i+4:i+4+L]
            if 2 <= L <= 80 and len(s) == L and all(32 <= c < 127 for c in s):
                flush(); out.append('STR %r' % s.decode()); i += 4 + L; continue
        raw.append(b[i]); i += 1
    flush()
    return '\n'.join(out)
for p in sys.argv[3:]:
    print('=====', p.split('/')[-1]); print(dump(p, int(sys.argv[1], 0), int(sys.argv[2])))
