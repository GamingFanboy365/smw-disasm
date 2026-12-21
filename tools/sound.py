#!/usr/bin/env python3
"""Disassemble the sound program into src/sound/, and describe the music and effect data.

  sound.py            write both programs to src/sound/ and check that they reassemble exactly
  sound.py U          report songs, commands, effects and unreferenced data
Two programs exist: "japan" (Japan and the prototype) and "world" (the others)."""
import os, re, sys, difflib
from versions import *
import spc700 as spc
CFG = os.path.join(ROOT, 'config', 'sound.txt'); OUT = os.path.join(ROOT, 'src', 'sound')
KIND = dict(byte=1, word=2, code=2)

def block(r, a):
    """(destination, data) of the upload block at a ROM address."""
    o = pc(a); n = r[o] | r[o+1] << 8
    return r[o+2] | r[o+3] << 8, bytes(r[o+4:o+4+n])
def program(r): return 'japan' if len(block(r, 0x0e8000)[1]) == 0xe56 else 'world'

def config():
    names, tables, ram = {}, [], {}
    for ln in open(CFG):
        if not ln.strip() or ln[0] == '#': continue
        p = ln.split()
        if p[0] == 'ram': ram[int(p[1], 16)] = p[2]
        elif p[0] == 'table': tables.append((int(p[1], 16), p[2], int(p[3]), p[4]))
        elif p[0] == 'base': continue
        else: q = ln.split(None, 2); names[int(p[0], 16)] = (p[1], q[2].strip() if len(q) > 2 else '')
    return names, tables, ram

class Program:
    def __init__(s, r, ref=None):
        s.map = None; s.base, d = block(r, 0x0e8000); s.end = s.base + len(d); s.mem = bytearray(0x10000); s.mem[s.base:s.end] = d
        names, tables, s.ram = config(); s.ins = {}; s.trace([s.base])
        if ref: s.map = m = ref.pair(s); names = {m[a]: v for a, v in names.items() if a in m}; tables = [(m[a], *t) for a, *t in tables]
        s.tab = {a: (k, n, l) for a, k, n, l in tables}
        s.jumps()
        if ref:     # the command table leads to code that the first pass could not see
            s.map = m = ref.pair(s); names = {m[a]: v for a, v in config()[0].items() if a in m}
        s.live = set(s.ins); s.trace([a for a, v in names.items() if v[0].startswith('Dead_')])
        s.names = names; s.lab = {a: l for a, (_, _, l) in s.tab.items()}
        s.lab.update({a: v[0] for a, v in names.items()})
        for a, (n, mn, ar, v) in s.ins.items():
            t = v.get('r', v.get('@') if mn in ('call', 'jmp') and '[' not in ar else None)
            if t is not None and s.base <= t < s.end: s.lab.setdefault(t, f'{"Sub" if mn == "call" else "loc"}_{t:04X}')
    def jumps(s):
        for a, (k, n, _) in s.tab.items():
            if k == 'code': s.trace([t for i in range(n) if (t := s.word(a + 2*i))])
    def word(s, a): return s.mem[a] | s.mem[a+1] << 8
    def trace(s, todo):
        while todo:
            a = todo.pop()
            while a not in s.ins and s.base <= a < s.end:
                n, mn, ar, v = s.ins[a] = spc.decode(s.mem, a)
                if 'r' in v: todo.append(v['r'])
                if mn == 'call': todo.append(v['@'])
                if mn == 'jmp' and '[' not in ar: todo.append(v['@'])
                if mn in ('ret', 'reti', 'jmp', 'bra', 'stop'): break
                a += n
    def pair(s, o):
        """Match instructions of two programs; addresses in their operands match too."""
        A, B = sorted(s.ins), sorted(o.ins); key = lambda p, a: (p.mem[a], tuple(x for k, x in p.ins[a][3].items() if k in 'dsi'))
        m = {}
        for i, j, n in difflib.SequenceMatcher(None, [key(s, a) for a in A], [key(o, a) for a in B], False).get_matching_blocks():
            for k in range(n):
                a, b = A[i+k], B[j+k]; m[a] = b; x, y = s.ins[a][3], o.ins[b][3]
                for q in '@r':
                    if q in x and s.base <= x[q] < s.end: m.setdefault(x[q], y[q])
        for t, kind, n, _ in config()[1]:        # tables are read at a fixed offset from the operand
            if t in m: continue
            q = max((x for x in m if x < t), default=None)
            m[t] = m[q] + t - q
        for t, kind, n, _ in config()[1]:
            if kind == 'code' and len(s.tab):
                for i in range(n):
                    if s.word(t + 2*i): m[s.word(t + 2*i)] = o.word(m[t] + 2*i)
        # unreached code sits right after its predecessor
        for a, v in config()[0].items():
            if a not in m: q = max(x for x in m if x < a and x in s.ins); m[a] = m[q] + a - q
        return m
    def addr(s, v):
        for ln in open(CFG):
            if ln.startswith('base '):
                _, b, e = ln.split(); b = int(b, 16)
                if v == (s.map.get(b) if s.map else b): return e
        if s.base <= v < s.end:
            q = max(a for a in s.lab if a <= v) if v not in s.lab else v
            # tables indexed from below: prefer the table that follows closely
            up = [a for a in s.tab if v < a and a - v in (1, 2)]
            if v not in s.lab and v not in s.owner: return f'{s.lab[q]}+{v-q}'
            if v not in s.lab: return f'{s.lab[up[0]]}-{up[0]-v}' if up else f'${v:04X}'
            return s.lab[v]
        if v in s.ram: return s.ram[v]
        for d in (-1, 1, 2):
            if v + d in s.ram and v >= 0x100: return f'{s.ram[v+d]}{"-" if d > 0 else "+"}{abs(d)}'
        return f'${v:04X}'
    def text(s, title):
        s.owner = {a + i for a, x in s.ins.items() for i in range(x[0])}
        w = {f'{n} = ${a:0{2 if a < 256 else 4}X}' for a, n in s.ram.items()}
        o = [f'; Sound program, {title}. SPC700 code, loaded at ${s.base:04X}.',
             '; Generated by tools/sound.py; edit config/sound.txt and regenerate. Assembled by tools/spc700.py.', '', *sorted(w, key=lambda x: int(x.split('$')[1], 16))]
        a = s.base; page = False
        while a < s.end:
            if a in s.lab:
                if not s.lab[a].startswith('loc_'): o.append('')
                if a in s.names and s.names[a][1]: o.append('; ' + s.names[a][1])
                o.append(s.lab[a] + ':')
            if a in s.ins:
                n, mn, ar, v = s.ins[a]
                def sub(m):
                    k = m[1]; x = v[k]
                    if k == 'i': return f'#${x:02X}'
                    if k == '@': return '!' + s.addr(x)
                    if k == 'r': return s.lab[x]
                    if k in 'ds' and not page:
                        if x in s.ram: return s.ram[x]
                        if x - 1 in s.ram: return s.ram[x-1] + '+1'
                    return f'${x:02X}'
                t = spc.TOK.sub(sub, ar); o.append(f'  {mn} {t}'.rstrip())
                if mn == 'setp': page = True
                if mn == 'clrp': page = False
                if mn in ('ret', 'jmp'): o.append('')
                a += n
            elif a in s.tab:
                k, n, _ = s.tab[a]
                if k == 'code':
                    for i in range(n): x = s.word(a + 2*i); o.append(f'  .word {s.lab[x] if x else 0}  ; ${0xda+i:02X}')
                elif k == 'word': o.append('  .word ' + ','.join(f'${s.word(a+2*i):04X}' for i in range(n)))
                else: o.append('  .byte ' + ','.join(f'${x:02X}' for x in s.mem[a:a+n]))
                a += n * KIND[k]
            else:
                e = a + 1
                while e < s.end and e not in s.ins and e not in s.lab: e += 1
                o.append('  .byte ' + ','.join(f'${x:02X}' for x in s.mem[a:e]) + '  ; not reached or read'); a = e
        return '\n'.join(o) + '\n'

def assemble(which): return spc.Assembler().run(open(os.path.join(OUT, which + '.asm')).read(), 0x500)
def generate():
    os.makedirs(OUT, exist_ok=True); us = Program(load('U'))
    for which, v, t in (('world', 'U', 'USA, Europe and Nintendo Super System'), ('japan', 'J', 'Japan and the US prototype')):
        if not have(v): continue
        p = us if v == 'U' else Program(load(v), us)
        open(os.path.join(OUT, which + '.asm'), 'w').write(p.text(t))
        ok = assemble(which) == bytes(p.mem[p.base:p.end])
        print(f'sound program, {which}: {"identical when assembled" if ok else "MISMATCH"}')
    return us

# ---- music and effects ----
LEN = [2, 2, 3, 4, 4, 1, 2, 3, 2, 3, 2, 4, 1, 2, 3, 4, 2, 4, 4, 1, 2, 4, 1, 4, 4]
class Music:
    """One music bank, parsed the way the program reads it."""
    def __init__(s, r, a):
        s.base, d = block(r, a); s.mem = bytes(s.base) + d; s.end = s.base + len(d); s.seen = set(); s.cmds = {}; s.songs = []; s.instr = set(); s.tracks = set(); s.bad = []
        w = lambda a: s.mem[a] | s.mem[a+1] << 8
        first = 0xffff; a = s.base
        while a < min(first, s.end): p = w(a); s.songs.append(p); first = min([first] + ([p] if p > a else [])); a += 2
        s.mark(s.base, a)
        for p in s.songs: s.phrases(p, w)
    def mark(s, a, b): s.seen.update(range(a, b))
    def phrases(s, p, w):
        while s.base <= p < s.end and p not in s.seen:
            s.mark(p, p + 2); x = w(p); p += 2
            if x == 0: return
            if x < 0x100: s.mark(p, p + 2); s.phrases(w(p), w); p += 2; continue
            if not s.base <= x < s.end: s.bad.append(p - 2); return
            s.mark(x, x + 16)
            for i in range(8):
                if (t := w(x + 2*i)) >= 0x100: s.track(t)
    def track(s, a):
        if a in s.tracks: return
        s.tracks.add(a)
        while a < s.end:
            c = s.mem[a]; n = 1
            if c >= 0xda:
                if c - 0xda >= len(LEN): s.bad.append(a); return
                n = LEN[c - 0xda]; s.cmds[c] = s.cmds.get(c, 0) + (a not in s.seen)
                if c == 0xda: s.instr.add(s.mem[a+1])
                if c == 0xe9: s.track(s.mem[a+1] | s.mem[a+2] << 8)
            s.mark(a, a + n); a += n
            if c == 0: return
    def gaps(s): return runs(s.base, s.end, s.seen)
def runs(a, end, seen):
    out = []
    while a < end:
        if a in seen: a += 1; continue
        b = a
        while b < end and b not in seen: b += 1
        out.append((a, b)); a = b
    return out

class Effects:
    def __init__(s, r):
        s.base, d = block(r, sfx_address(r)); s.mem = bytes(s.base) + d; s.end = s.base + len(d); s.seen = set(range(s.base, 0x561b)) | set(range(0x5f46, s.end))
        s.t3 = [s.mem[0x561b+2*i] | s.mem[0x561c+2*i] << 8 for i in range(52)]; s.t0 = []; a = 0x5683
        while a < min(s.t3 + s.t0): s.t0.append(s.mem[a] | s.mem[a+1] << 8); a += 2
        s.seen |= set(range(0x561b, a)); s.instr = set()
        for p in s.t3: s.read(p, True)
        for p in s.t0: s.read(p, False)
    def read(s, a, noise):
        n0 = None
        while a not in s.seen:
            b = a; c = s.mem[a]
            if c == 0 or c == 0xff: a += 1
            else:
                if c < 0x80:
                    a += 1
                    if s.mem[a] < 0x80: a += 1
                    if s.mem[a] < 0x80: a += 1
                    c = s.mem[a]
                a += 1
                if c == 0xda:
                    if s.mem[a] < 0x80: s.instr.add(s.mem[a])
                    a += 1
                    while noise and s.mem[a-1] >= 0x80: s.instr.add(s.mem[a]) if s.mem[a] < 0x80 else None; a += 1
                elif c == 0xdd: a += 4
                elif c == 0xeb: a += 3
            s.seen.update(range(b, a))
            if s.mem[b] in (0, 0xff): return
    def gaps(s): return runs(s.base, s.end, s.seen)
def sfx_address(r):
    a = 0x0e8000; return a + 4 + len(block(r, a)[1])
def banks(r):
    a = sfx_address(r); a += 4 + len(block(r, a)[1]); L = {'map': a}
    b = a + 4 + len(block(r, a)[1]); L['level'] = b + 4; L['credits'] = 0x03e400
    return L
def report(v):
    r = load(v)
    for n, a in banks(r).items():
        m = Music(r, a); print(f'{n} music at {a:06X}: {len(m.songs)} songs', ' '.join(f'{p:04X}' for p in m.songs))
        print('  commands', ' '.join(f'{k:02X}x{c}' for k, c in sorted(m.cmds.items())), '| instruments', sorted(m.instr), '| bad', [hex(x) for x in m.bad])
        print('  unreferenced', [(f'{a:04X}', b - a, m.mem[a:b][:24].hex()) for a, b in m.gaps()])
    e = Effects(r); print('port 0 effects', len(e.t0), 'port 3 effects', len(e.t3), 'instruments', sorted(e.instr))
    print('  unreferenced', [(f'{a:04X}', b - a, e.mem[a:b][:24].hex()) for a, b in e.gaps()])
if __name__ == '__main__': report(sys.argv[1]) if sys.argv[1:] else generate()
