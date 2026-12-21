"""Locate structured data by parsing it: compressed graphics, levels, sound uploads."""
import os, re, zlib
from versions import pc, snes, ROOT

def lz_len(r, o):
    """Length of an LC_LZ2 stream and its unpacked size."""
    s = o; out = 0
    while r[o] != 0xff:
        c = r[o]; o += 1
        if c & 0xe0 == 0xe0: n = ((c & 3) << 8 | r[o]) + 1; k = c >> 2 & 7; o += 1
        else: n = (c & 31) + 1; k = c >> 5
        o += (n, 1, 2, 1, 2, 2, 2, 2)[k]; out += n
    return o + 1 - s, out

def lz(r, o):
    """Unpack. Japan and Europe Rev 1 store back-reference offsets low byte first;
    their unpacker has one extra XBA (EB) before TAX/PHY/TXY."""
    b = bytearray(); little = b'\xeb\xaa\x5a\x9b' in r[0x3800:0x3a00]
    while r[o] != 0xff:
        c = r[o]; o += 1
        if c & 0xe0 == 0xe0: n = ((c & 3) << 8 | r[o]) + 1; k = c >> 2 & 7; o += 1
        else: n = (c & 31) + 1; k = c >> 5
        if k == 0: b += r[o:o+n]; o += n
        elif k == 1: b += r[o:o+1] * n; o += 1
        elif k == 2: b += (r[o:o+2] * n)[:n]; o += 2
        elif k == 3: b += bytes((r[o] + i) & 255 for i in range(n)); o += 1
        else:
            p = r[o+1] << 8 | r[o] if little else r[o] << 8 | r[o+1]; o += 2
            for i in range(n): b.append(b[p+i])
    return bytes(b)

def layer(r, o):
    """End of an object-format layer (5-byte header, 3/4-byte objects, $FF)."""
    o += 5
    while r[o] != 0xff:
        o += 4 if (r[o] & 0x60) == 0 and (r[o+1] & 0xf0) == 0 and r[o+2] == 0 else 3
    return o + 1
def sprites(r, o):
    o += 1
    while r[o] != 0xff: o += 3
    return o + 1

def stripe_end(r, o):
    """End of a stripe image: 4-byte headers (address, flags, length) with data; a negative byte ends it."""
    while r[o] < 0x80:
        n = ((r[o+2] & 0x3f) << 8 | r[o+3]) + 1; o += 4 + (2 if r[o+2] & 0x40 else n)
    return o + 1
def rle_end(r, o, size=None):
    """End of run-length data. Stops at FF FF, or after `size` output bytes."""
    n = 0
    while (n < size if size else r[o:o+2] != b'\xff\xff'):
        k = (r[o] & 127) + 1; n += k; o += 2 if r[o] & 128 else 1 + k
    return o if size else o + 2

def structured(r, add, taken):
    """Tilemaps, backgrounds and tile definitions, found through the tables the game uses."""
    w = lambda o: r[o] | r[o+1] << 8
    L = lambda o: w(o) | r[o+2] << 16
    def new(s, e, kind, label):
        # skip what is already covered, such as a one-byte stripe that shares another's terminator
        if e - s > 1 and not any(s < v[0] and a < e for a, v in taken.items()): add(s, e, kind, label)
    e = lz_len(r, pc(0x088000))[0] + pc(0x088000); new(pc(0x088000), e, 'gfx', 'GFX32')
    # stripe images: lda table,y / sta $00, +1 / $01, +2 / $02 near the uploader
    m = re.search(rb'\xb9(..)\x85\x00\xb9..\x85\x01\xb9..\x85\x02', r[0x400:0x800], re.S); t = w(m.start(1) + 0x400) & 0x7fff; n = 0
    while t + 3*n < 0x400 + m.start() - 2:
        a = L(t + 3*n)
        if a & 0x8000 and a >> 16 < 16: new(pc(a), stripe_end(r, pc(a)), 'tilemap', f'Stripe{n:02X}')
        n += 1
    t = pc(0x059000); lim = 1 << 24; n = 0
    while t + 3*n < lim: a = pc(L(t + 3*n)); lim = min(lim, a); new(a, stripe_end(r, a), 'tilemap', f'Layer3Tilemap{n:02X}'); n += 1
    # layer 2 backgrounds: levels whose second pointer has bank $FF use run-length data in bank 0C
    for n in range(512):
        a = L(pc(0x05e600) + 3*n)
        if a >> 16 == 0xff: a = pc(0x0c0000 | a & 0xffff); new(a, rle_end(r, a), 'background', f'Background_{snes(a):06X}')
    # the enemy cast at the end uses 13 short level layers
    m = re.search(rb'\xb9(..)\x85\x65\xb9(..)\x85\x68', r[pc(0x0cac00):pc(0x0cb000)], re.S); t = pc(0x0cac00) + m.start(1)
    a, b = (pc(0x0c0000 | w(x)) for x in (t, t + 5))
    for i in range(13):
        x = pc(0x0c0000 | w(a + 2*i)); new(x, layer(r, x), 'level', f'Cast{i:02}_Layer1')
        x = pc(0x0c0000 | w(b + 2*i))
        if i < 12: new(x, rle_end(r, x), 'background', f'Background_{snes(x):06X}')
    # 16x16 tile definitions, eight bytes each. A bit list says which are shared by all tilesets
    m = re.search(rb'\xa9(..)\x85\x0d\x64\x04\x64\x09', r[0x28000:0x28800], re.S); bits = pc(0x050000 | w(m.start(1) + 0x28000)); one = sum(bin(x).count('1') for x in r[bits:bits+64])
    new(pc(0x0d8000), pc(0x0d8000) + 8*one, 'tiles', 'TileDefs_Shared')
    new(pc(0x0d8a70), pc(0x0d8a70) + 64, 'tiles', 'TileDefs_Sets07Extra')
    for i in range(15):
        a = pc(0x0d0000 | w(pc(0x058000) + 2*i)); new(a, a + 8*(512 - one), 'tiles', f'TileDefs_Set{i:X}')
    new(pc(0x0d9100), pc(0x0d9100) + 0x1000, 'tiles', 'TileDefs_Background')
    new(pc(0x05d000), pc(0x05d000) + 8*193, 'tiles', 'TileDefs_Map')
    # the map: layer 1 grid, layer 2 (tiles, then attributes), and the pieces that events draw
    new(pc(0x0cf7df), pc(0x0cf7df) + 0x800, 'map', 'MapLayer1')
    for a, lab in ((0x04a533, 'MapLayer2_Tiles'), (0x04c02b, 'MapLayer2_Attributes')): new(pc(a), rle_end(r, pc(a), 0x2000), 'map', lab)
    new(pc(0x0c8000), pc(0x0c8d00), 'map', 'MapEvent_Tiles'); new(pc(0x0c8d00), rle_end(r, pc(0x0c8d00)), 'map', 'MapEvent_Attributes')

def find(r):
    """-> list of (start, end, kind, label), file offsets, sorted, non-overlapping."""
    L = lambda a: r[pc(a)] | r[pc(a)+1] << 8 | r[pc(a)+2] << 16
    out = {}
    def add(s, e, kind, label): out.setdefault(s, (e, kind, label))
    # graphics: three parallel byte tables read by the file loader
    # (lda lo,y / sta $8a / lda hi,y / sta $8b / lda bank,y / sta $8c)
    i = next(i for i in range(0x3000, 0x4000) if r[i] == 0xb9 and r[i+3:i+6] == b'\x85\x8a\xb9' and r[i+8:i+11] == b'\x85\x8b\xb9' and r[i+13:i+15] == b'\x85\x8c')
    lo, hi, bk = (r[i+k] | r[i+k+1] << 8 for k in (1, 6, 11))
    for n in range(hi - lo):
        a = r[pc(lo+n)] | r[pc(hi+n)] << 8 | r[pc(bk+n)] << 16
        if a & 0x8000: add(pc(a), pc(a) + lz_len(r, pc(a))[0], 'gfx', f'GFX{n:02X}')
    # the two graphics files unpacked by a dedicated routine (ldy #lo / sty $8a / lda #bank / sta $8c)
    for sig, nm in ((b'\x84\x8a\xa9', None),):
        k = 0x3000
        while (k := r.find(sig, k, 0x4000)) >= 0:
            if r[k+4:k+6] == b'\x85\x8c' and r[k-3] == 0xa0:
                a = r[k-2] | r[k-1] << 8 | r[k+3] << 16
                if pc(a) not in out: add(pc(a), pc(a) + lz_len(r, pc(a))[0], 'gfx', f'GFX_{a:06X}')
            k += 1
    # levels
    for n in range(512):
        a = L(0x05e000 + 3*n); add(pc(a), layer(r, pc(a)), 'level', f'Level{n:03X}_Layer1')
    for n in range(512):
        a = L(0x05e600 + 3*n)
        if a >> 16 != 0xff: add(pc(a), layer(r, pc(a)), 'level', f'Level{n:03X}_Layer2')
    for n in range(512):
        q = pc(0x05ec00 + 2*n); a = 0x070000 | r[q] | r[q+1] << 8
        add(pc(a), sprites(r, pc(a)), 'sprites', f'Level{n:03X}_Sprites')
    # level data nothing points to (found by parsing the gaps in the USA version)
    for ln in open(os.path.join(ROOT, 'config', 'orphans.txt')):
        if ln[0] == '#': continue
        a, n, crc, fmt, st = ln.split(); n = int(n)
        for d in sorted(range(-64, 65), key=abs):
            o = pc(int(a, 16)) + d
            if zlib.crc32(r[o:o+n]) == int(crc, 16): add(o, o + n, 'orphan' if st == 'orphan' else fmt.replace('layer', 'level'), f'{st.capitalize()}{fmt.capitalize()}_{a}'); break
    # text
    import text
    # (the message table sits elsewhere in the Japanese version, whose text format differs)
    for s, e, lab in text.regions(r, r[pc(0x05a5a7):pc(0x05a5a7)+4] != b'\x8d\x00\x8d\x00'): add(s, e, 'text', lab)
    # sound: pointer set-ups for SPC700 uploads (lda #n / sta $00, #n / $01, #n / $02)
    st = rb'\xa9(.)(?:\x85%s|\x8d%s\x00)'
    pat = b''.join(st % ((re.escape(bytes([k])),) * 2) for k in range(3))
    for m in re.finditer(pat, r[:0x400], re.S):
        a = m[1][0] | m[2][0] << 8 | m[3][0] << 16; o = pc(a)
        if not 0x8000 <= a & 0xffff: continue
        while r[o] | r[o+1]:
            n = r[o] | r[o+1] << 8; d = r[o+2] | r[o+3] << 8
            what = {0x500: 'SPC_Engine', 0x5570: 'SPC_SoundEffects', 0x1360: 'SPC_Music', 0x8000: 'SPC_SampleTable', 0x8100: 'SPC_Samples'}.get(d, 'SPC_Block')
            add(o, o + 4 + n, 'sound', f'{what}_{snes(o):06X}'); o += 4 + n
        add(o, o + 4, 'sound', f'SPC_Start_{snes(o):06X}')
    structured(r, add, out)
    res, e = [], 0
    for s in sorted(out):
        en, kind, lab = out[s]
        if s < e: raise SystemExit(f'overlapping assets at {snes(s):06x}: {lab}')
        res.append((s, en, kind, lab)); e = en
    return res
