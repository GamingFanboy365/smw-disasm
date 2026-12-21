#!/usr/bin/env python3
"""Report what level data never uses: sprite IDs, objects, level modes, tilesets."""
import sys
from collections import Counter, defaultdict
from versions import *
import assets
def scan(v):
    r = load(v); L = lambda a: r[pc(a)] | r[pc(a)+1] << 8 | r[pc(a)+2] << 16
    ptr = [L(0x05e000 + 3*n) for n in range(512)]
    dummy = Counter(ptr).most_common(1)[0][0]
    U = dict(sprite=defaultdict(set), ext=defaultdict(set), std=defaultdict(set), ts=defaultdict(set), mode=defaultdict(set), tileset=defaultdict(set), sprgfx=defaultdict(set), music=defaultdict(set))
    live = [n for n in range(512) if ptr[n] != dummy]
    for n in live:
        l1 = pc(ptr[n]); h = r[l1:l1+5]
        U['mode'][h[1] & 31].add(n); U['sprgfx'][h[2] & 15].add(n); U['music'][h[2] >> 4 & 7].add(n); U['tileset'][h[4] & 15].add(n)
        lay = [l1]; b = L(0x05e600 + 3*n)
        if b >> 16 != 0xff: lay.append(pc(b))
        for o in lay:
            ts = h[4] & 15; o += 5
            while r[o] != 0xff:
                num = (r[o] & 0x60) >> 1 | r[o+1] >> 4
                if num == 0:
                    U['ext'][r[o+2]].add(n); o += 4 if r[o+2] == 0 else 3; continue
                (U['std'] if num < 0x2e else U['ts'])[num if num < 0x2e else (ts, num)].add(n); o += 3
        q = pc(0x05ec00 + 2*n); o = pc(0x070000 | r[q] | r[q+1] << 8) + 1
        while r[o] != 0xff: U['sprite'][r[o+2]].add(n); o += 3
    # entrance scenes and Chocolate Island 2 rooms are reached through other tables
    for st, en, k, lab in assets.find(r):
        if not lab.startswith(('Entrance', 'Dynamic')): continue
        o = st
        if k == 'sprites':
            o += 1
            while r[o] != 0xff: U['sprite'][r[o+2]].add(-1); o += 3
        else:
            ts = r[o+4] & 15; o += 5
            while r[o] != 0xff:
                num = (r[o] & 0x60) >> 1 | r[o+1] >> 4
                if num == 0: U['ext'][r[o+2]].add(-1); o += 4 if r[o+2] == 0 else 3; continue
                (U['std'] if num < 0x2e else U['ts'])[num if num < 0x2e else (ts, num)].add(-1); o += 3
    return r, dummy, live, ptr, U
if __name__ == '__main__':
    v = (sys.argv[1:] or ['U'])[0]; r, dummy, live, ptr, U = scan(v)
    print(f'dummy level data {dummy:06X}: {512-len(live)} slots; {len(live)} live')
    H = lambda k, n: ' '.join(f'{i:02X}' for i in range(n) if i not in U[k])
    print('sprites unused:', H('sprite', 0xf6)); print('extended objects unused:', H('ext', 0x98)); print('standard objects unused:', H('std', 0x2e))
    print('level modes unused:', H('mode', 32)); print('tilesets unused:', H('tileset', 15)); print('sprite GFX sets unused:', H('sprgfx', 16)); print('music unused:', H('music', 8))
    print('used exactly once:', ', '.join(f'{k:02X}@{min(x):03X}' for k, x in sorted(U['sprite'].items()) if len(x) == 1))
