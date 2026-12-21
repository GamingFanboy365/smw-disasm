"""Pair up addresses of two versions by walking both programs in lockstep.

Starting from the hardware vectors, instructions with the same opcode at paired
addresses are paired, and so are their call targets, branch targets, jump-table
entries and ROM data operands.  Where the programs differ the walk stops and the
spot is recorded, which doubles as a list of real code differences.  Routines the
walk misses are then paired when both programs have the same instructions in the
same order, and the walk goes on from there.
"""
import difflib
from cpu65816 import OPS
from versions import pc as off

def pair(A, B):
    ra, rb = A.rom, B.rom
    m, data, diff = {}, {}, []
    st = []
    def push(a, b):
        if a not in m: m[a] = b; st.append((a, b))
    for v in (0x7fea, 0x7fee, 0x7ffc, 0x7ffe):
        a, b = ra[v] | ra[v+1] << 8, rb[v] | rb[v+1] << 8
        if a in A.ins and b in B.ins: push(a, b)
    tabs = set()
    def tab(a, b):
        if (a, b) in tabs or a not in A.tables or b not in B.tables: return
        tabs.add((a, b)); data.setdefault(a, b)
        ta, tb = A.tables[a], B.tables[b]
        for i in range(min(ta['n'], tb['n'])):
            x, y = A.tent(a, ta, i), B.tent(b, tb, i)
            if x in A.ins and y in B.ins: push(x, y)
    def missed():
        """Unpaired routines with identical opcodes, in address order."""
        done = set(m.values()); key = lambda T, a: tuple(routine(T, a))
        U = [a for a in sorted(A.calls) if a in A.ins and a not in m]; V = [b for b in sorted(B.calls) if b in B.ins and b not in done]
        for i, j, n in difflib.SequenceMatcher(None, [key(A, a) for a in U], [key(B, b) for b in V], False).get_matching_blocks():
            for k in range(n):
                if len(key(A, U[i+k])) > 3 or U[i+k] == V[j+k]: push(U[i+k], V[j+k])
        return bool(st)
    while st or missed():
        a, b = st.pop()
        ia, ib = A.ins.get(a), B.ins.get(b)
        if not ia or not ib or ia[0] != ib[0] or ia[1] != ib[1]:
            # small insertions/deletions: resynchronise on the next few instructions
            r = resync(A, B, a, b)
            diff.append((a, b, r))
            if r: push(*r)
            continue
        n = ia[1]; name, mode = OPS[ia[0]]
        va = int.from_bytes(ra[off(a)+1:off(a)+n], 'little'); vb = int.from_bytes(rb[off(b)+1:off(b)+n], 'little')
        na, nb = a + n, b + n; ba, bb = a & 0xff0000, b & 0xff0000
        if mode == 'r8': push(ba | (na + (va ^ 128) - 128) & 0xffff, bb | (nb + (vb ^ 128) - 128) & 0xffff)
        elif mode == 'r16' and name == 'brl': push(ba | (na + va) & 0xffff, bb | (nb + vb) & 0xffff)
        elif mode in ('long', 'longx') and va & 0x8000 and vb & 0x8000:
            if name in ('jsl', 'jml'): push(va, vb)
            else: data.setdefault(va & 0x7fffff, vb & 0x7fffff)
        elif mode in ('abs', 'absx', 'absy', 'absxi') and va & 0x8000 and vb & 0x8000:
            if name in ('jsr', 'jmp'):
                if mode == 'abs': push(ba | va, bb | vb)
                else: tab(ba | va, bb | vb)
            elif name != 'pea': data.setdefault(ba | va, bb | vb)
        elif mode in ('im', 'ix', 'dp', 'abs', 'long', 'absx', 'longx', 'absy') and va != vb: diff.append((a, b, None))
        if name == 'jsl': tab(na, nb)
        if name not in ('bra','brl','jmp','jml','rts','rtl','rti') and na in A.ins and nb in B.ins: push(na, nb)
    return m, data, diff

def routine(T, a):
    """Opcodes from an address up to the first return."""
    while a in T.ins:
        op, n = T.ins[a][:2]; yield a >> 16, op; a += n
        if OPS[op][0] in ('rts', 'rtl', 'rti', 'jmp', 'jml', 'bra', 'brl'): return

def resync(A, B, a, b, span=24):
    def seq(T, p):
        o = []
        while len(o) < span and p in T.ins: o.append((p, T.ins[p][0])); p += T.ins[p][1]
        return o
    sa, sb = seq(A, a), seq(B, b); best = None
    for i in range(len(sa)):
        for j in range(len(sb)):
            if [x[1] for x in sa[i:i+4]] == [x[1] for x in sb[j:j+4]] and len(sa) - i >= 4 and len(sb) - j >= 4:
                if not best or i + j < best[0]: best = (i + j, sa[i][0], sb[j][0])
    return best[1:] if best else None
