import struct, sys
def tokens(b, start=0, limit=None):
    i, end, raw = start, len(b) if limit is None else min(len(b), start + limit), bytearray()
    while i < end:
        L = int.from_bytes(b[i:i+4], 'big') if i + 4 <= len(b) else 0
        s = b[i+4:i+4+L]
        if 2 <= L <= 80 and len(s) == L and all(32 <= c < 127 for c in s):
            if raw: yield ('R', bytes(raw)); raw = bytearray()
            yield ('S', s.decode()); i += 4 + L
        else:
            raw.append(b[i]); i += 1
    if raw: yield ('R', bytes(raw))
def leaves(path, n=40, limit=6000):
    b = open(path, 'rb').read()
    t = list(tokens(b, 0, limit))
    hdr = []; out = []
    for k in range(len(t) - 2):
        if t[k] == ('S', 'OBST') and t[k+1][0] == 'R' and t[k+2] == ('S', 'OBEN'):
            p = t[k+1][1]
            if len(p) == 7: out.append('v%d.%d.%d' % (p[4], p[5], p[6]))
            elif len(p) == 15: out.append('S:%d' % int.from_bytes(p[-2:], 'big'))
            elif len(p) == 21: out.append('A:%g' % struct.unpack('>d', p[-8:])[0])
            else: out.append('?%d:%s' % (len(p), p.hex()[:40]))
    return out[:n]
for p in sys.argv[1:]:
    print(p.split('/')[-1][:8], ' '.join(leaves(p)))
