#!/usr/bin/env python3
"""Compare what the levels, graphics and other assets contain between two versions, whatever address they sit at.

    python3 tools/compare_assets.py J          Japan against the USA version
    python3 tools/compare_assets.py E1 E0      Europe Rev 1 against Europe

Levels are read through the game's own tables: header, objects, sprites, main and secondary entrances. Graphics are
unpacked and compared 8 x 8 tile by tile."""
import difflib, re, sys
import assets
from versions import load, pc

def levels(r):
    L = lambda a: r[pc(a)] | r[pc(a)+1] << 8 | r[pc(a)+2] << 16
    def layer(a):
        o = pc(a); head = r[o:o+5]; o += 5; out = []; screen = 0
        while r[o] != 0xff:
            n = 4 if not r[o] & 0x60 and not r[o+1] & 0xf0 and r[o+2] == 0 else 3; b = r[o:o+n]; o += n
            screen += b[0] >> 7; num = (b[0] & 0x60) >> 1 | b[1] >> 4
            if num == 0 and b[2] == 1: screen = b[0] & 31
            out.append(f'screen {screen:02X} ' + (f'ext {b[2]:02X}' if num == 0 else f'obj {num:02X} size {b[2]:02X}') + f' x{b[1] & 15:X} y{b[0] & 31:02X}' + (f' exit {b[3]:02X}' if n == 4 else ''))
        return head, out
    for n in range(512):
        h, one = layer(L(0x05e000 + 3*n)); d = {'header': [h.hex(' ')], 'layer 1': one}; p = L(0x05e600 + 3*n)
        if p >> 16 == 0xff: d['layer 2'] = ['background']
        else: h, two = layer(p); d['layer 2'] = [h.hex(' ')] + two
        o = pc(0x070000 | r[pc(0x05ec00 + 2*n)] | r[pc(0x05ec01 + 2*n)] << 8); s = [f'header {r[o]:02X}']; o += 1
        while r[o] != 0xff: s.append(f'sprite {r[o+2]:02X} screen {r[o+1] & 15 | (r[o] & 2) << 3:02X} x{r[o+1] >> 4:X} y{r[o] >> 4 | (r[o] & 1) << 4:02X} extra {r[o] >> 2 & 3}'); o += 3
        d['sprites'] = s
        d['entrance'] = [' '.join(f'{r[pc(b + n)]:02X}' for b in (0x05f000, 0x05f200, 0x05f400, 0x05f600))]
        d['secondary'] = [' '.join(f'{r[pc(b + n)]:02X}' for b in (0x05f800, 0x05fa00, 0x05fc00, 0x05fe00))]
        yield n, d

def unpack(r):
    out = {}
    for s, e, k, lab in assets.find(r):
        lab = re.sub(r'_[0-9A-F]{6}$', '', lab)  # names made from an address: number them in order instead
        n = 1
        while lab + (f'_{n}' if n > 1 else '') in out: n += 1
        out[lab + (f'_{n}' if n > 1 else '')] = k, assets.lz(r, s) if k == 'gfx' else r[s:e]
    return out

if __name__ == '__main__':
    v, ref = sys.argv[1], (sys.argv[2:] or ['U'])[0]; A, B = load(ref), load(v); same = 0
    print(f'Levels, {ref} -> {v}')
    for (n, x), (_, y) in zip(levels(A), levels(B)):
        if x == y: same += 1; continue
        for k in x:
            if x[k] != y[k]:
                d = [l for l in difflib.unified_diff(x[k], y[k], n=0, lineterm='') if l[:2] not in ('--', '++', '@@')]
                print(f'{n:03X} {k}: ' + '; '.join(d))
    print(f'{same} of 512 level slots are the same'); print(f'\nAssets, {ref} -> {v}')
    x, y = unpack(A), unpack(B); n = 0
    for k in x.keys() | y.keys():
        if k not in y or k not in x: continue
        n += x[k] == y[k]
    for k in sorted(x):
        if k not in y: print(f'{k}: only in {ref}, {len(x[k][1])} bytes'); continue
        kind, a = x[k]; b = y[k][1]
        if a == b: continue
        if kind == 'gfx':
            z = 16 if k[3:] in ('28', '29', '2A', '2B') else 24  # two or three bits per pixel
            t = [i for i in range(0, max(len(a), len(b)), z) if a[i:i+z] != b[i:i+z]]
            print(f'{k}: {len(a)} -> {len(b)} bytes unpacked, {len(t)} tiles differ: ' + ' '.join(f'{i // z:02X}' for i in t[:48]))
        else: print(f'{k} ({kind}): {len(a)} -> {len(b)} bytes, {sum(p != q for p, q in zip(a, b))} differ')
    for k in sorted(y.keys() - x.keys()): print(f'{k}: only in {v}, {len(y[k][1])} bytes')
    print(f'{n} assets are the same')
