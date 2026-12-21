#!/usr/bin/env python3
"""Work out what small tables hold from the instructions that read them.

A value loaded from a table is followed in a straight line until it is stored. If it ends in the sprite
buffer, a hardware register or a variable named in config/ram.txt, that is what the table holds. The result
is config/inferred.txt, in the format of config/data.txt. If it ends anywhere else, the name says how the value is
used (compared, index, or the RAM address it goes to), which is less but still true.

The ending of a name says what part the value plays: Step is added to the variable again and again, Offset is added
to something else to get the variable, and Limit is what the variable is compared with.
"""
import os
from versions import *
from cpu65816 import OPS
from disasm import CFG, Source
KEEP = {'clc','sec','nop','adc','sbc','and','ora','eor','asl','lsr','ror','rol','phx','phy','plx','ply','ldx','ldy','inx','iny',
        'dex','dey','stx','sty','sep','rep','bra','bcc','bcs','bne','beq','bpl','bmi','tay','tax','cmp','xba','inc','dec','cpx','cpy','txy','tyx','php','plp','stz','bit'}
WORDS = {'PlayerX', 'PlayerY', 'BlockX', 'BlockY', 'Layer1X', 'Layer1Y', 'Layer2X', 'Layer2Y', 'Layer1Ptr', 'Layer2Ptr', 'SpriteDataPtr'}   # two-byte variables
OAM = ('X', 'Y', 'Tile', 'Attributes')

def role(eq, v, mode, name):
    if v is None or mode in ('im', 'ix', 'i8'): return None
    v = v & 0xffff if v >> 16 in (0, 0x7e) else v
    if 0x200 <= v < 0x400: return OAM[v & 3], f'sprite buffer, {("X", "Y", "tile", "attributes")[v & 3]}'
    if 0x420 <= v < 0x4a0: return 'Size', 'sprite buffer, size bit and ninth bit of X'
    n = eq.get(v) or (eq.get(v - 1) if eq.get(v - 1) in WORDS else None)
    if n: return n, n

def weak(lab, op, a, ins):
    """What the code does with the value when it does not end in a named place."""
    nm, md, n, v = op(a)
    if nm == 'cmp': return 'Limit', 'compared with a value'
    if nm == 'bit': return 'Bits', 'tested bit by bit'
    reg = nm[2] if nm in ('ldx', 'ldy') else 'a'; first = None
    for _ in range(16):
        a += n
        if a not in ins: return first
        nm, md, n, v = op(a)
        if nm in ('jsr', 'sta') and (md == 'abs' and nm == 'jsr' and lab.get(a & 0xff0000 | v, '').startswith('ObjStore') or nm == 'sta' and v == 0x6b): return 'Tiles', 'blocks written to the level'
        if nm == 'st' + reg and v is not None:
            if v & 0x7f0000 in (0, 0x7e0000, 0x7f0000) and 0x7f837d <= v <= 0x7f8400: return 'Stripe', 'part of a stripe image'
            if v < 0x10 and md == 'dp': return first or ('Scratch', f'scratch byte ${v:02X}')
            return f'To{v:04X}', f'${v:04X}'
        if reg == 'a' and nm in ('tax', 'tay'): return 'Index', 'index into another table'
        if nm == 'cmp' and reg == 'a': first = first or ('Value', 'compared with other values')
        if nm not in KEEP: return first
        if nm == 'bra': a = a & 0xff0000 | (a + n + (v ^ 0x80) - 0x80) & 0xffff; n = 0
    return first

class Infer:
    def __init__(s, src):
        s.s = src; s.t = src.t; s.rom = src.rom
        s.tables(); s.owners()
    def op(s, a):
        op, n, m, x = s.t.ins[a]; o = pc(a); v = int.from_bytes(s.rom[o+1:o+n], 'little') if n > 1 else None
        return OPS[op][0], OPS[op][1], n, v
    def tables(s):
        """Regions of referenced data: (offset, size), split at every referenced address."""
        s.reg = []; k = s.s.kind; o = 0
        while o < 0x80000:
            if k[o] != 5: o += 1; continue
            e = o + 1
            while e < 0x80000 and k[e] == 5 and e & 0x7fff and e not in s.s.refs: e += 1
            s.reg.append((o, e - o)); o = e
    def owners(s):
        """Which named routine each instruction belongs to, following branches but not calls."""
        lab = s.s.lab; ins = s.t.ins; auto = ('loc_', 'Data_', 'JumpTable_')
        ent = [a for a in ins if a in lab and not lab[a].startswith(auto)]
        s.own = {}; E = set(ent)
        for e in sorted(ent):
            w = [e]
            while w:
                a = w.pop()
                if a in s.own or a not in ins or (a in E and a != e): continue
                s.own[a] = e; nm, md, n, v = s.op(a); nx = a + n; b = a & 0xff0000
                if md == 'r8': w.append(b | (nx + (v ^ 0x80) - 0x80) & 0xffff)
                elif md == 'r16': w.append(b | (nx + v) & 0xffff)
                elif nm in ('jmp', 'jml') and md in ('abs', 'long'): w.append(v if md == 'long' else b | v)
                if nm in ('bra', 'brl', 'jmp', 'jml', 'rts', 'rtl', 'rti'): continue
                if nx in s.t.tables:
                    T = s.t.tables[nx]; w += [s.t.tent(nx, T, i) for i in range(T['n'])]
                else: w.append(nx)
    def follow(s, a, depth=0, reg='a'):
        """Where the value read at a goes."""
        nm, md, n, v = s.op(a)
        if nm in ('ldx', 'ldy'): reg = nm[2]
        a += n; temp = None
        for _ in range(16):
            if a not in s.t.ins: return None
            nm, md, n, v = s.op(a)
            if nm == 'st' + reg:
                r = role(s.s.eq, v, md, nm)
                if r: return r
                if v is not None and v < 0x10 and md == 'dp' and depth < 2: temp = v; at = a + n; break
                return None
            if reg != 'a' and nm in ('ld' + reg, 'ta' + reg, 'in' + reg, 'de' + reg, 'pl' + reg): return None
            if nm not in KEEP and not (reg != 'a' and nm in ('lda', 'sta')): return None
            if nm in ('bra',): a = a & 0xff0000 | (a + n + (v ^ 0x80) - 0x80) & 0xffff; continue
            a += n
        if temp is None: return None
        a = at
        for _ in range(40):         # kept in a scratch byte first: find where that is used
            if a not in s.t.ins: return None
            nm, md, n, v = s.op(a)
            if md == 'dp' and v == temp:
                if nm in ('adc', 'lda', 'ora', 'eor'): return s.follow(a, depth + 1)
                return None
            if nm in ('jsr', 'jsl', 'rts', 'rtl', 'jmp', 'bra'): return None
            a += n
    def before(s, a):
        """The variable already in the accumulator when the instruction at a runs: (name, words for the comment)."""
        for _ in range(8):
            p = [a - k for k in (1, 2, 3, 4) if a - k in s.t.ins and s.t.ins[a - k][1] == k]
            if not p: return None
            a = p[0]; nm, md, n, v = s.op(a)
            if nm in ('lda', 'sta'): return s.var(md, v)
            if nm not in ('clc', 'sec', 'sep', 'rep', 'ldx', 'ldy', 'tay', 'tax', 'php', 'pha', 'adc', 'cmp', 'beq', 'bne', 'bmi', 'bpl', 'iny', 'inx'): return None
    def var(s, md, v):
        if v is None or md in ('im', 'ix', 'i8') or v & 0x8000 or md == 'dp' and v < 0x10: return None
        r = role(s.s.eq, v, md, '')
        return r if r else (f'Var{v & 0xffff:04X}', f'${v & 0xffff:04X}')
    def part(s, i, r):
        """Refine (name, use) for the table read at i."""
        nm, md, n, v = s.op(i); name, use = r
        if nm == 'cmp':
            b = s.before(i)
            return (b[0] + 'Limit', f'compared with {b[1]}') if b else r
        if name in ('Tile', 'Attributes', 'Size', 'Index', 'Stripe', 'Tiles', 'Bits', 'Limit'): return r
        if nm in ('adc', 'sbc'): b = s.before(i); known = True
        elif nm == 'lda':       # table first, then something added to it
            b = None; known = False; a = i + n
            for _ in range(6):
                if a not in s.t.ins: break
                q, qm, k, w = s.op(a)
                if q in ('adc', 'sbc') and qm not in ('im', 'i8'): known = True; b = s.var(qm, w); break
                if q not in ('clc', 'sec', 'phx', 'plx', 'ldx', 'ldy', 'tax'): break
                a += k
        else: return r
        if not known: return r
        if name in ('Scratch', 'Value'): return (b[0] + 'Offset', f'added to {b[1]}') if b and b[0] not in OAM else r
        if b and b[0] == name.replace('To', 'Var', 1) or b and b[0] == name: return name + 'Step', f'added to {use} each time'
        return name + 'Offset', f'added to something else to give {use}'
    def run(s):
        out = []; prev = None; used = set(s.s.lab.values())
        for o, z in s.reg:
            a = snes(o); R = set(); own = set()
            for i in sorted(s.t.refs.get(a, ())):
                nm, md, n, v = s.op(i)
                if i in s.own: own.add(s.own[i])
                R.add(s.follow(i) if nm in ('lda', 'ldx', 'ldy', 'adc', 'ora', 'eor', 'sbc', 'and') else None)
            R.discard(None)
            if not R:       # second choice: say how the value is used
                R = {weak(s.s.lab, s.op, i, s.t.ins) for i in sorted(s.t.refs.get(a, ()))} - {None}
                if len(R) > 1: R = {min(R, key=lambda x: (x[0] in ('Scratch', 'Value', 'Index', 'Limit'), x))}
            if len(R) == 1:
                P = {s.part(i, next(iter(R))) for i in s.t.refs.get(a, ()) if i in s.own}
                fine = next(iter(P)) if len(P) == 1 else next(iter(R))
            else: fine = None
            out.append([o, z, R, own, fine])
        # tables read as x, x+1, x+2, ... are one table of records
        grp = []
        for r in out:
            p = grp[-1] if grp else None
            if p and p[-1][0] + p[-1][1] == r[0] and p[-1][1] <= 2 and p[-1][3] & r[3] and p[-1][1] == p[0][1]: p.append(r)
            else: grp.append([r])
        res = []
        for g in grp:
            same = len({frozenset(r[2]) for r in g}) == 1
            if len(g) > 1 and not (len(g) in (2, 4) and g[-1][1] > g[0][1] and (g[0][1] == 1 or same)):
                parts = [[r] for r in g]
            else: parts = [g]
            for p in parts:
                if any(len(r[2]) != 1 for r in p) or not p[0][3]: continue
                R = [r[4] for r in p]; w = s.s.lab[min(p[0][3])]
                base = f'{w}_{"".join(x[0] for x in R)}'; nm = base; i = 2
                while nm in used: nm = f'{base}{i}'; i += 1
                used.add(nm); u = sorted(s.s.lab[q] for r in p[:1] for q in r[3])
                c = 'Use: ' + '; '.join(dict.fromkeys(x[1] for x in R)) + '.' + (f' Also read by {", ".join(x for x in u if x != w)}.' if len(u) > 1 else '')
                res.append((p[0][0], sum(r[1] for r in p), nm, c))
        return res

def main():
    s = Source('U', inferred=False); r = Infer(s).run()
    with open(os.path.join(CFG, 'inferred.txt'), 'w') as f:
        f.write('# Written by tools/infer.py: what a table holds, from the code that reads it. Do not edit; put corrections in data.txt.\n')
        for o, z, n, c in r: f.write(f'{snes(o):06X} {z} {n} {c}\n')
    print(len(r), 'tables,', sum(x[1] for x in r), 'bytes')
if __name__ == '__main__': main()
