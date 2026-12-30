"""Stops when a compiled map holds models of the bought game (copied in by the compiler) instead of only their names. Usage: python3 check_maps.py <game/base> <map> ..."""
import sys, os, struct, zipfile
B = sys.argv[1]; bad = 0; GAME = set()          # pictures that the models of the game wear
for i in range(4):
    with zipfile.ZipFile(B+'/assets%d.pk3' % i) as z:
        for n in z.namelist():
            if not n.lower().endswith('.md3'): continue
            d = z.read(n)
            if d[:4] != b'IDP3': continue
            o, k = struct.unpack_from('<i', d, 100)[0], struct.unpack_from('<i', d, 84)[0]
            for _ in range(k):
                a, c, s = struct.unpack_from('<i', d, o+76)[0], struct.unpack_from('<i', d, o+92)[0], struct.unpack_from('<i', d, o+104)[0]
                for j in range(a): GAME.add(os.path.splitext(d[o+c+68*j:o+c+68*j+64].split(b'\0')[0].decode('latin1').lower().replace('\\', '/'))[0])
                o += s
own = lambda s: any(os.path.exists('%s/%s%s' % (B, s, e)) for e in ('.jpg', '.png', '.tga'))
for m in sys.argv[2:]:
    d = open('%s/maps/%s.bsp' % (B, m), 'rb').read(); lump = lambda i: struct.unpack_from('<2i', d, 8+8*i); found = {}
    o, n = lump(1); names = [d[o+72*i:o+72*i+64].split(b'\0')[0].decode('latin1').lower() for i in range(n//72)]
    o, n = lump(13)
    for i in range(n//148):
        s, _, kind = struct.unpack_from('<3i', d, o+148*i); t = struct.unpack_from('<i', d, o+148*i+24)[0]//3
        if kind == 3 and names[s] in GAME and not own(names[s]): found[names[s]] = found.get(names[s], 0)+t
    if found: bad = 1; print('STOP: the map', m, 'holds', sum(found.values()), 'triangles of models of the bought game:', ', '.join(sorted(found)[:5]))
print('maps: no model of the bought game inside' if not bad else 'Rebuild them (tools/kit.py, BAKE_GAME)'); sys.exit(bad)
