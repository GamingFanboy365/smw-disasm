#!/usr/bin/env python3
"""List what differs between two versions: every changed instruction and every changed table.

    python3 tools/compare.py J          Japan against the USA version
    python3 tools/compare.py E1 E0      Europe Rev 1 against Europe

Addresses that only moved are left out. "!" marks an address with no counterpart. A few lines remain where the moved
address was used as a number (palette addresses, for example). Jumps that differ only in their target are not listed."""
import bisect, difflib, sys
from cpu65816 import OPS
from disasm import Source
from match import pair
from versions import pc

ROM = ('abs', 'absx', 'absy', 'absxi', 'long', 'longx')

def tokens(s, back):
    """Every instruction in address order, with ROM addresses translated by back()."""
    for a in sorted(s.t.ins):
        op, n = s.t.ins[a][:2]; name, mode = OPS[op]
        v = int.from_bytes(s.rom[pc(a)+1:pc(a)+n], 'little'); short = mode.replace('long', 'abs')
        if mode in ('r8', 'r16'): yield a, (a >> 16, name, 'rel', None)
        elif mode in ROM and v & 0x8000 and v >> 16 & 0x7f < 0x10:
            yield a, (a >> 16, name, short, back(v & 0x7fffff if n == 4 else a & 0xff0000 | v))
        else: yield a, (a >> 16, name, short, v & 0xffff if v >> 16 == 0x7e and v & 0xffff < 0x2000 else v)

def named(s): return {n: a for a, n in s.lab.items() if not n.startswith(('loc_', 'Data_'))}

def pairs(A, B):
    code, data, _ = pair(A.live, B.live); mp = {**data, **code}; la, lb = named(A), named(B)
    for n in la.keys() & lb.keys(): mp.setdefault(la[n], lb[n])
    tb = {x[2]: x[0] for x in B.plain}
    for a, n, nm, _ in A.plain:
        if nm in tb:
            for i in range(n): mp.setdefault(a + i, tb[nm] + i)
    return mp

def show(s, part):
    out = []
    for a, (_, name, mode, t) in part:
        n = s.t.ins[a][1]; v = int.from_bytes(s.rom[pc(a)+1:pc(a)+n], 'little')
        if mode == 'rel' or n == 1: x = ''
        elif mode in ('im', 'ix'): x = f'#${v:0{2*n-2}X}'
        elif mode[:3] == 'abs' and v & 0x8000 and v >> 16 & 0x7f < 0x10:
            q = v & 0x7fffff if n == 4 else a & 0xff0000 | v; x = ('!' if t is None else '') + s.lab.get(q, f'${q:06X}')
        else: x = f'${v:X}'
        out.append((name + ' ' + x + (',' + mode[-1] if mode[-1] in 'xy' and mode != 'ix' else '')).strip())
    return '; '.join(out)

def code(A, B, mp):
    inv = {b: a for a, b in mp.items()}; X, Y = list(tokens(A, lambda q: q)), list(tokens(B, inv.get))
    near = sorted(a for a, n in A.lab.items() if a in A.t.ins and not n.startswith('loc_'))
    for bank in range(16):
        x = [t for t in X if t[0] >> 16 == bank]; y = [t for t in Y if t[0] >> 16 == bank]
        for op, i, j, k, l in difflib.SequenceMatcher(None, [t[1] for t in x], [t[1] for t in y], False).get_opcodes():
            if op == 'equal': continue
            p, q = show(A, x[i:j]), show(B, y[k:l])
            if p.replace('loc_', '') == q or op == 'replace' and [t[1][1] for t in x[i:j]] == [t[1][1] for t in y[k:l]] == ['jmp']: continue
            a = (x[i] if i < len(x) else x[-1])[0]; w = bisect.bisect(near, a) - 1
            yield f'{a:06X} {A.lab[near[w]] if w >= 0 else "?"}: [{p}] -> [{q}]'

def tables(A, B, mp):
    T = {x[2]: x for x in B.plain}
    for a, n, nm, _ in A.plain:
        if nm not in T: yield f'{a:06X} {nm}: only in {A.v}'; continue
        x, y = A.rom[pc(a):pc(a)+n], B.rom[pc(T[nm][0]):pc(T[nm][0])+T[nm][1]]
        def moved(i):
            for o in (i, i - 1):
                if 0 <= o < n - 1:
                    p, q = x[o] | x[o+1] << 8, y[o] | y[o+1] << 8
                    if p & 0x8000 and any(mp.get(b << 16 | p) == b << 16 | q for b in range(16)): return True
        if x == y or len(x) == len(y) and all(moved(i) for i in range(n) if x[i] != y[i]): continue
        yield f'{a:06X} {nm} ({len(x)} -> {len(y)} bytes): {x[:16].hex(" ")} -> {y[:16].hex(" ")}'

if __name__ == '__main__':
    v, ref = sys.argv[1], (sys.argv[2:] or ['U'])[0]; U = Source('U')
    A = U if ref == 'U' else Source(ref, U); B = U if v == 'U' else Source(v, U); mp = pairs(A, B)
    print(f'Code, {ref} -> {v}'); print(*code(A, B, mp), sep='\n'); print(f'\nTables, {ref} -> {v}'); print(*tables(A, B, mp), sep='\n')
