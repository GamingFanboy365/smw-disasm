#!/usr/bin/env python3
"""Print the game's text: credits, cast names, map level names, message boxes.

usage: text.py [versions...] [--diff]      --diff compares each version with U"""
import re, sys, difflib
from versions import TREES, load, pc

CREDITS, CAST, MSG = 0x0c95c7, 0x0df300, 0x05a5d9


def small(b):
    if 10 <= b < 36: return chr(b + 55)
    if b < 10: return str(b)
    if 0xc0 <= b < 0xd0: return chr(b - 0xc0 + 97)
    if 0xe0 <= b < 0xea: return chr(b - 0xe0 + 113)
    return {0xfc: ' ', 0x24: '.', 0x27: '-', 0x85: "'"}.get(b, f'<{b:02x}>')


def big(b):
    """Message box font."""
    if b < 26: return chr(b + 65)
    if 0x40 <= b < 0x5a: return chr(b - 0x40 + 97)
    if 0x64 <= b < 0x6b: return str(b - 0x63)
    if 0x32 <= b < 0x38: return (' I', 'L', 'L', 'U', 'S', 'I')[b - 0x32]    # narrow lettering
    if 0x38 <= b < 0x3d: return ('YE', 'L', 'L', 'O', 'W')[b - 0x38]
    return {0x1a: '!', 0x1b: '.', 0x1c: '-', 0x1d: ',', 0x1e: '?', 0x1f: ' ',
            0x5a: '#', 0x5d: "'", 0x6b: '0'}.get(b, f'<{b:02x}>')


def credits(r):
    """Rows of (column, length-1, tile/attribute pairs). A name takes two rows, the
    second being the lower half of the letters ($10 added), so it is skipped."""
    i = pc(CREDITS); out = []
    while True:
        if r[i] == 0xff: i += 1; continue
        if r[i] > 31 or not r[i + 1] & 1 or r[i + 1] > 63: return out
        n = r[i + 1] + 1; t = r[i + 2:i + 2 + n:2]
        if n == 0 or not any(t): return out
        if not any(0xd0 <= b < 0xe0 or 0xf0 <= b < 0xfa for b in t):
            out.append(f'{r[i]:2} ' + ''.join(map(small, t)))
        i += 2 + n


def cast(r):
    """VRAM stripes; the names are the ones that use text attribute $38."""
    i = pc(CAST); out = []; page = 0; end = pc(0x0dff00)
    while i < end:
        if r[i] == 0xff:
            page += 1; i += 1
            if r[i] == 0xff: break
            continue
        h = r[i:i + 4]; n = ((h[2] & 0x3f) << 8 | h[3]) + 1; rle = h[2] & 0x40
        d = r[i + 4:i + 4 + n]
        if not rle and d[1] == 0x38:
            out.append(f'{page:2} ' + ''.join(map(small, d[::2])))
        i += 4 + (2 if rle else n)
    return out


def messages(r):
    out = []; w = lambda a: r[pc(a)] | r[pc(a) + 1] << 8
    for m in range(25):
        i = pc(MSG) + w(0x05a5a7 + 2 * m)
        s = r[pc(0x05a590) + m] if m < 23 else 0
        out.append(f'-- message {m:02x} (level byte {s:02x})')
        for _ in range(8):
            t = ''
            while len(t) < 18:
                b = r[i]; i += 1; t += big(b & 0x7f)
                if b & 0x80: break
            out.append(t.rstrip())
    return out


def regions(r, japanese):
    """-> (start, end, label) file offsets of the text this script understands."""
    i = a = pc(CREDITS)
    while r[i] == 0xff or (r[i] < 32 and r[i + 1] & 1 and r[i + 1] < 64 and any(r[i + 2:i + 3 + r[i + 1]])):
        i += 1 if r[i] == 0xff else 3 + r[i + 1]
    out = [(a, i, 'Text_Credits')]
    i = a = pc(CAST)
    while r[i:i + 2] != b'\xff\xff':
        i += 1 if r[i] == 0xff else 4 + (2 if r[i + 2] & 0x40 else ((r[i + 2] & 0x3f) << 8 | r[i + 3]) + 1)
    out.append((a, i + 1, 'Text_Cast'))
    if not japanese:
        end = 0
        for m in range(25):
            i = pc(MSG) + (r[pc(0x05a5a7) + 2 * m] | r[pc(0x05a5a7) + 2 * m + 1] << 8)
            for _ in range(8):
                n = 0
                while n < 18:
                    n += 1; i += 1
                    if r[i - 1] & 0x80: break
            end = max(end, i)
        out.append((pc(MSG), end, 'Text_Messages'))
    return out


def map_names(r):
    """Up to three pieces per name. The tables are found from the code that reads them."""
    bank = r[pc(0x048000):pc(0x048000) + 0x8000]; w = lambda a: bank[a - 0x8000] | bank[a - 0x7fff] << 8
    m = re.search(rb'\xbd(..)\x85\x00\x20(..)', bank, re.S)
    ids, sub = (int.from_bytes(g, 'little') for g in m.groups())
    tabs = [int.from_bytes(t, 'little') for t in
            re.findall(rb'\xb9(..)\xa8', bank[sub - 0x8000:sub - 0x7f00], re.S)][:3]
    text = int.from_bytes(re.search(rb'\xe2\x20\xb9(..)', bank[sub - 0x8000:], re.S)[1], 'little')
    def piece(t, i):
        a = text + w(t + 2 * i); o = []
        while True:
            b = bank[a - 0x8000]; o.append(big(b & 0x7f)); a += 1
            if b & 0x80: return o
    out = []
    for lv in range(0x5d):
        v = w(ids + 2 * lv); a, b, c = v >> 8 & 0x7f, v >> 4 & 15, v & 15
        name = ''.join((piece(tabs[0], a) + piece(tabs[1], b) + piece(tabs[2], c))[:19])   # 19 tiles
        out.append(f'map level {lv:02x}: {name.strip()}')
    return out


def everything(v):
    r = load(v)
    o = ['== credits'] + credits(r) + ['== cast'] + cast(r)
    if v != 'J':    # Japanese text is kana, which this script has no table for
        o += ['== map level names'] + map_names(r) + ['== messages'] + messages(r)
    return o


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--diff']; vs = args or list(TREES)
    if '--diff' in sys.argv:
        base = everything('U')
        for v in vs:
            if v == 'U': continue
            print(f'===== U -> {v}')
            b = base if v != 'J' else base[:base.index('== map level names')]
            print('\n'.join(difflib.unified_diff(b, everything(v), 'U', v, lineterm='', n=1)))
    else:
        for v in vs: print(f'===== {v}'); print('\n'.join(everything(v)))
