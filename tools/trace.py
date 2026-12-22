"""Flow-following code tracer.

Follows every path from the hardware vectors, carrying the M/X register-width
flags.  Subroutines are analysed per entry state so a routine that returns with
different widths is handled.  The game's two "jump through the table after this
call" helpers are recognised by their code, not by address, so the same tracer
works on every version.
"""
from collections import defaultdict
from cpu65816 import OPS, size
from versions import pc as off

SIG16 = bytes.fromhex('84037a8400c23029ff000aa868')   # word table helper
SIG24 = bytes.fromhex('84057a8402c23029ff0085030a6503')  # long table helper
BR = {'bpl','bmi','bvc','bvs','bcc','bcs','bne','beq'}
# Jump tables whose end cannot be inferred, keyed by the bytes just before the table.
SIZES = {bytes.fromhex(k): n for k, n in (('9d641560b5c222', 4), ('60e230ade81d22', 8), ('21f8ca10f26022', 9), ('9c3a4b6203005c', 27))}

class Trace:
    def __init__(s, rom, extra=(), stop=()):
        s.rom = rom
        s.ins = {}                      # addr -> (op, size, m, x)
        s.owner = {}                    # addr -> instruction start covering it
        s.conf = set(); s.bad = set(); s.unres = set()
        s.refs = defaultdict(set)       # data addr -> {instruction}
        s.calls = defaultdict(set); s.jumps = defaultdict(set)
        s.tables = {}                   # addr -> dict(kind, n, fns)
        s.seen = defaultdict(set); s.exits = defaultdict(set); s.callers = defaultdict(set)
        s.work = []; s.pending = {}
        s.h16 = 0x8000 + rom.index(SIG16); s.h24 = 0x8000 + rom.index(SIG24)
        s.stop = set(stop)
        for v in (0x7fea, 0x7fee, 0x7ffc, 0x7ffe):
            a = rom[v] | rom[v+1] << 8
            if 0x8000 <= a < 0xffff and rom[a & 0x7fff] != 0xff: s.enter(a, 1, 1)
        for a, m, x in extra: s.enter(a, m, x)
        s.run()

    def w(s, a): o = off(a); return s.rom[o] | s.rom[o+1] << 8
    def l(s, a): return s.w(a) | s.rom[off(a)+2] << 16
    def enter(s, a, m, x):
        fn = (a, m, x)
        if a not in s.calls: s.calls[a]
        if (a, m, x, ()) not in s.seen[fn]: s.push(fn, a, m, x, ())
        return fn
    def push(s, fn, a, m, x, st):
        k = (a, m, x, st)
        if k not in s.seen[fn]: s.seen[fn].add(k); s.work.append((fn,) + k)

    def call(s, fn, frm, tgt, ret, m, x, st):
        s.calls[tgt].add(frm)
        if tgt & 0xffff < 0x8000 or tgt >> 16 > 0x0f:
            s.push(fn, ret, m, x, st); return
        f2 = s.enter(tgt, m, x)
        s.callers[f2].add((fn, ret, st))
        for em, ex in s.exits[f2]: s.push(fn, ret, em, ex, st)
    def leave(s, fn, m, x):
        if (m, x) in s.exits[fn]: return
        s.exits[fn].add((m, x))
        for f, ret, st in list(s.callers[fn]): s.push(f, ret, m, x, st)

    def table(s, a, kind, fn, m, x, call=None):
        t = s.tables.setdefault(a, dict(kind=kind, n=0, users=set(), done=False))
        u = (fn, m, x, call)
        if u not in t['users']:
            t['users'].add(u)
            for i in range(t['n']): s.tgo(a, t, i, u)
    def tent(s, a, t, i):
        return s.w(a + 2*i) | a & 0xff0000 if t['kind'] == 2 else s.l(a + 3*i)
    def tgo(s, a, t, i, u):
        fn, m, x, call = u; tgt = s.tent(a, t, i)
        if tgt & 0xffff < 0x8000: return
        if call: s.call(fn, call[0], tgt, call[1], m, x, call[2])
        else: s.jumps[tgt].add(a); s.push(fn, tgt, m, x, ())
    def grow(s):
        go = False
        for a, t in list(s.tables.items()):
            if t['done']: continue
            if t['n'] == SIZES.get(s.rom[off(a)-10:off(a)-3]): t['done'] = True; continue
            k = t['kind']; i = t['n']; p = a + k*i
            if s.rom[off(p):off(p)+8] == b'\0\xfc' + b'\xf8'*6: t['done'] = True; continue   # speeds that look like pointers in J
            if s.rom[off(p):off(p)+6] == bytes.fromhex('01ff00ff020e'): t['done'] = True; continue   # Cluster07BobSteps
            if s.rom[off(p):off(p)+6] == bytes.fromhex('60f0001000f0'): t['done'] = True; continue   # a spare RTS, then WallWalkerXSpeeds
            tg = [s.tent(a, t, j) for j in range(i)]
            lim = min([g for g in tg if g >= a + k] + [(a | 0xffff) + 1])
            tgt = s.tent(a, t, i) if p + k <= lim else 0
            ok = p + k <= lim and tgt >> 16 <= 0x0f and not any(q in s.owner for q in range(p, p + k)) \
                and not any(b != a and a < b < p + k for b in s.tables) and i < 256
            z = tgt & 0xffff
            if ok and z < 0x8000 and z != 0: ok = False
            if ok and z >= 0x8000 and (a <= tgt < p + k or (tgt in s.owner and s.owner[tgt] != tgt)): ok = False
            if ok and z >= 0x8000 and s.rom[off(tgt)] in (0x00, 0x02, 0x42, 0xdb, 0xff): ok = False
            if not ok: t['done'] = True; continue
            t['n'] += 1; go = True
            for u in list(t['users']): s.tgo(a, t, i, u)
            s.drain()
        return go

    def run(s):
        while True:
            s.drain()
            if s.grow(): continue
            # callee never returned as far as we can tell: assume widths preserved
            go = False
            for f2 in list(s.callers):
                if not s.exits[f2]:
                    for f, ret, st in list(s.callers[f2]):
                        if (ret, f2[1], f2[2], st) not in s.seen[f] and not f2[0] in s.stop:
                            s.push(f, ret, f2[1], f2[2], st); go = True
            if not go: break

    def drain(s):
        while s.work: s.step(*s.work.pop())

    def step(s, fn, a, m, x, st):
        rom = s.rom; bank = a & 0xff0000
        if a & 0xffff < 0x8000 or a >> 16 > 0x0f: return
        o = off(a); op = rom[o]; name, mode = OPS[op]; n = size(op, m, x)
        if name in ('brk','cop','wdm','stp'): s.bad.add((a, fn[0])); return
        old = s.ins.get(a)
        if old and old[1] != n: s.conf.add(a)
        if not old:
            for q in range(a, a + n):
                if s.owner.get(q, a) != a: s.conf.add(a); return
            for q in range(a, a + n): s.owner[q] = a
            s.ins[a] = (op, n, m, x)
        nx = a + n
        if n == 2: v = rom[o+1]
        elif n == 3: v = rom[o+1] | rom[o+2] << 8
        elif n == 4: v = rom[o+1] | rom[o+2] << 8 | rom[o+3] << 16
        else: v = 0
        go = lambda t, m=m, x=x, st=st: s.push(fn, t, m, x, st)
        if name in BR:
            t = bank | (nx + (v ^ 0x80) - 0x80) & 0xffff; s.jumps[t].add(a); go(t)
            # "ldx #$00 / beq" and friends are unconditional: do not decode past them
            k = s.owner.get(a - 1)
            imm = k is not None and OPS[s.ins[k][0]][1] in ('im','ix') and OPS[s.ins[k][0]][0][:2] == 'ld'
            if imm and a not in s.calls and len(s.jumps[a]) == 0:
                zero = not any(rom[off(k)+1:off(a)])
                if (name == 'beq' and zero) or (name == 'bne' and not zero): return
            go(nx); return
        if name == 'bra' or name == 'brl':
            t = bank | (nx + ((v ^ 0x80) - 0x80 if n == 2 else v)) & 0xffff; s.jumps[t].add(a); go(t); return
        if name == 'jsl' or (name == 'jsr' and mode == 'abs'):
            t = v if name == 'jsl' else bank | v
            if t == s.h16: s.calls[t].add(a); s.table(nx, 2, fn, 1, 1); s.enter(t, m, x); return
            if t == s.h24: s.calls[t].add(a); s.table(nx, 3, fn, 1, 1); s.enter(t, m, x); return
            s.call(fn, a, t, nx, m, x, st); return
        if name == 'jsr': s.table(bank | v, 2, fn, m, x, (a, nx, st)); return
        if name in ('jmp','jml'):
            if mode in ('abs','long'):
                t = v if mode == 'long' else bank | v
                if t in (s.h16, s.h24):     # phk / per *+6 / jml: a hand-made jsl
                    s.calls[t].add(a); s.table(nx, 2 if t == s.h16 else 3, fn, 1, 1); s.enter(t, m, x); return
                if t >= 0x8000 and t & 0xffff >= 0x8000: s.jumps[t].add(a); go(t)
                return
            if mode == 'absxi': s.table(bank | v, 2, fn, m, x); return
            if a not in range(s.h16, s.h16 + 0x40): s.unres.add(a)
            return
        if name in ('rts','rtl'): s.leave(fn, m, x); return
        if name == 'rti': return
        if name == 'rep': m &= ~(v >> 5) & 1; x &= ~(v >> 4) & 1
        elif name == 'sep': m |= v >> 5 & 1; x |= v >> 4 & 1
        elif name == 'php': st = st + ((m, x),) if len(st) < 4 else st
        elif name == 'plp' and st: (m, x), st = st[-1], st[:-1]
        elif mode in ('long','longx') and v & 0xffff >= 0x8000 and v >> 16 & 0x7f <= 0x0f: s.refs[v & 0x7fffff].add(a)
        elif mode in ('abs','absx','absy') and v >= 0x8000 and name != 'pea': s.refs[bank | v].add(a)
        s.push(fn, nx, m, x, st)
