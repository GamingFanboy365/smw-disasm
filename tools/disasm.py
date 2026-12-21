#!/usr/bin/env python3
"""Generate ca65 source for every version from the ROM images in roms/."""
import os, sys, bisect
from versions import *
from cpu65816 import OPS, FMT
from trace import Trace
from match import pair
import assets, sound
CFG = os.path.join(ROOT, 'config')

def cfg(name):
    for ln in open(os.path.join(CFG, name)):
        ln = ln.rstrip('\n')
        if ln.strip() and ln[0] != '#': yield ln
def equates():
    d = {}
    for f in ('hardware.txt', 'ram.txt'):
        for ln in cfg(f): a, n = ln.split()[:2]; d[int(a, 16)] = n
    return d
def names():
    out = {}
    for ln in cfg('names.txt'):
        p = ln.split(None, 2); out[int(p[0], 16)] = (p[1], p[2] if len(p) > 2 else '')
    return out

def plain(files):
    for ln in (x for f in files if os.path.exists(os.path.join(CFG, f)) for x in cfg(f)):
        p = ln.split(None, 3); yield int(p[0], 16), int(p[1]), p[2], p[3] if len(p) > 3 else ''

class Source:
    def __init__(s, v, ref=None, inferred=True):
        s.v = v; s.rom = load(v); s.t = Trace(s.rom); s.assets = assets.find(s.rom)
        s.alt = load(TREES[v]) if TREES[v] and have(TREES[v]) else None
        s.eq = equates(); s.lab = {}; s.note = {}; s.missing = []
        mp = None
        if ref: code, data, s.diff = pair(ref.live, s.t); mp = {**data, **code}
        s.live = s.t; live = set(s.t.owner); s.dead = {}
        # decode code that nothing reaches, starting from the list in config/dead_code.txt
        for ln in cfg('dead_code.txt'):
            p = ln.split(None, 2); u = int(p[0], 16); a = u
            if ref:
                q = u - 1; t = ref.live     # anchor: last live instruction before it
                while q not in t.owner and u - q < 64: q -= 1
                q = t.owner.get(q); a = None
                if q in code: 
                    c = code[q] + u - q
                    if s.rom[pc(c):pc(c)+4] == ref.rom[pc(u):pc(u)+4]: a = c
            if a: s.dead[a] = (p[1], p[2] if len(p) > 2 else '')
        s.t = Trace(s.rom, extra=[(a, 1, 1) for a in s.dead])
        s.deadbytes = set(s.t.owner) - live
        for a, (n, c) in s.dead.items():
            if a in live: s.lab[a] = n.replace('Dead_', 'Debug_'); s.note[a] = 'Reachable in this version, unlike the retail releases.'
            else: s.lab[a] = n; s.note[a] = ('UNREACHABLE. ' + c).strip()
        for ln in cfg('tables.txt'):
            a, pre = ln.split()[:2]; a = int(a, 16); a = a if mp is None else mp.get(a)
            T = s.t.tables.get(a)
            if not T: continue
            s.lab[a] = pre + 'Table'
            for i in range(T['n']):
                g = s.t.tent(a, T, i)
                if g in s.t.ins: s.lab.setdefault(g, f'{pre}_{i:02X}')
        for a, (n, c) in names().items():
            b = a if mp is None else mp.get(a, a if a >= 0x05e000 and a < 0x060000 else None)
            if b is not None: s.lab[b] = n; s.note[b] = c
        s.plain = []
        for a, n, nm, c in plain(('data.txt', 'inferred.txt') if inferred else ('data.txt',)):
            b = a if mp is None else mp.get(a, a if 0x05e000 <= a < 0x060000 else None)
            if b is None and ref:       # reached through a constant or not matched: same bytes, found once
                k = ref.rom[pc(a):pc(a)+n]; i = s.rom.find(k)
                if i >= 0 and s.rom.find(k, i + 1) < 0: b = snes(i)
                near = next((q for q in (x for d in range(1, 1024) for x in (a - d, a + d)) if q in mp), None)
                if b is None and near:      # same bytes at the same distance from the nearest matched address
                    q = mp[near] + a - near
                    if q & 0x8000 and s.rom[pc(q):pc(q)+n] == k: b = q
            if b is None: s.missing.append(nm)
            else: s.plain.append((b, n, nm, c))
        s.layout()

    def layout(s):
        t, rom = s.t, s.rom
        s.kind = bytearray(0x80000)      # 0 unknown 1 code 2 asset 3 fill 4 jump table 5 referenced data 6 documented table
        for a in t.owner: s.kind[pc(a)] = 1
        s.asset = {}
        for st, en, k, lab in s.assets:
            if any(s.kind[st:en]): print(f'  {s.v}: {lab} overlaps code', file=sys.stderr); continue
            for i in range(st, en): s.kind[i] = 2
            s.lab.setdefault(snes(st), lab)
            while st < en:      # compressed streams run straight across bank boundaries
                cut = min(en, (st | 0x7fff) + 1); s.asset[st] = (cut, k, lab); st = cut
                if st < en: s.lab.setdefault(snes(st), lab + '_cont')
        s.tab = {}
        for a, T in t.tables.items():
            n = T['n'] * T['kind']; o = pc(a)
            if n and not any(s.kind[o:o+n]):
                s.tab[o] = T
                for i in range(o, o + n): s.kind[i] = 4
                s.lab.setdefault(a, f'JumpTable_{a:06X}')
        # header + vectors
        for i in range(0x7fb0, 0x8000): s.kind[i] = 2
        # ROM data referenced by code
        refs = {pc(a) for a in t.refs if a & 0x8000}
        s.refs = set()
        for o in refs:
            if s.kind[o] in (0,): s.refs.add(o); s.lab.setdefault(snes(o), f'Data_{snes(o):06X}')
        import re
        for m in re.finditer(rb'\xff{16,}|\x00{48,}', rom):
            for i in range(m.start(), m.end()):
                if s.kind[i] == 0: s.kind[i] = 3
        for o in s.refs: 
            while o < 0x80000 and s.kind[o] == 3: s.kind[o] = 0; o += 1
        for a, n, nm, c in s.plain:
            o = pc(a)
            if any(k not in (0, 3) for k in s.kind[o:o+n]): s.missing.append(nm); continue
            for i in range(o, o + n): s.kind[i] = 6
            s.lab[a] = nm; s.note[a] = c
        o = 0
        while o < 0x80000:
            if s.kind[o]: o += 1; continue
            e = o; lim = (o | 0x7fff) + 1
            while e < lim and not s.kind[e]: e += 1
            # trailing filler: a long single-byte run up to the end of the gap
            k = e
            while k > o and rom[k-1] == rom[e-1]: k -= 1
            if rom[e-1] not in (0, 0xff) or e - k < 16 or (any(x >= k for x in s.refs if o <= x < e)): k = e
            for i in range(k, e): s.kind[i] = 3
            hit = False
            for i in range(o, k):
                hit |= i in s.refs
                if hit: s.kind[i] = 5
            o = e
        for a in t.calls:
            if a in t.ins: s.lab.setdefault(a, f'Sub_{a:06X}')
        for a in t.jumps:
            if a in t.ins: s.lab.setdefault(a, f'loc_{a:06X}')
        s.keys = sorted(a for a in s.lab)

    def ref(s, a):
        """Symbol for a ROM address, falling back to label+offset."""
        a &= 0x7fffff
        if a in s.lab: return s.lab[a]
        o = pc(a)
        i = bisect.bisect_right(s.keys, a) - 1
        if i >= 0 and s.keys[i] >> 16 == a >> 16 and a - s.keys[i] < 0x400: return f'{s.lab[s.keys[i]]}+{a - s.keys[i]}'
        return f'${a:06X}'

    def operand(s, a, op, n, m, x):
        name, mode = OPS[op]; o = pc(a); v = int.from_bytes(s.rom[o+1:o+n], 'little'); bank = a & 0xff0000
        if n == 1: return 'a' if mode == 'acc' else ''
        if mode in ('im', 'ix'): return f'#${v:0{(n-1)*2}X}'
        if mode == 'i8': return ('#' if name in ('rep', 'sep') else '') + f'${v:02X}'
        if mode == 'mv': return f'#${v>>8:02X},#${v&255:02X}'
        if mode == 'r8' or mode == 'r16':
            d = (a + n + (v ^ 0x80) - 0x80) if n == 2 else a + n + v
            return s.ref(bank | d & 0xffff)
        w = n - 1
        if w == 3:
            u = v & 0xffff
            if u & 0x8000 and v >> 16 <= 0x0f: return FMT[mode].format('f:' + s.ref(v))
            if v in s.eq: t = 'f:' + s.eq[v]
            elif v >> 16 == 0x7e and u < 0x2000 and u in s.eq: t = f'f:$7E0000+{s.eq[u]}'
            else: t = f'f:${v:06X}'
            return FMT[mode].format(t)
        if w == 2:
            if v & 0x8000 and name != 'pea':
                r = s.ref(bank | v)
                if mode in ('absxi',): r = f'.loword({r})'
                if r[0] == '$': r = f'${v:04X}'
                return FMT[mode].format(r)
            t = s.eq.get(v, f'${v:04X}') if name != 'pea' else f'${v:04X}'
            return FMT[mode].format('a:' + t if v < 0x100 and name != 'pea' and mode not in ('absi', 'absil', 'absxi') else t)
        t = f'${v:02X}'
        if mode not in ('sr', 'sriy'): t = s.eq.get(v, t)
        return FMT[mode].format(t)

    def bytes_(s, f, a, b):
        """.byte rows, switching on the REISSUE symbol where the near-identical variant differs."""
        row = lambda d: '  .byte ' + ','.join(f'${c:02X}' for c in d) + '\n'
        while a < b:
            e = min(b, a + 16); d = s.rom[a:e]
            if s.alt and s.alt[a:e] != d: f.write('.ifdef REISSUE\n' + row(s.alt[a:e]) + '.else\n' + row(d) + '.endif\n')
            else: f.write(row(d))
            a = e

    def emit(s, out):
        os.makedirs(out, exist_ok=True)
        for b in range(16): 
            with open(os.path.join(out, f'bank_{b:02X}.asm'), 'w') as f: s.bank(f, b)
    def bank(s, f, b):
        t = s.t; o = b << 15; end = o + 0x8000; mx = None
        f.write(f'; {VERSIONS[s.v][1]} - bank ${b:02X}\n; Generated by tools/disasm.py; edit config/*.txt and regenerate.\n\n'
                f'.include "common.inc"\n.segment "BANK{b:02X}"\n')
        # labels that fall inside an instruction or table entry
        inner = {}
        while o < end:
            a = snes(o); k = s.kind[o]
            if o == 0x7fb0:
                f.write('\n; cartridge header and vectors\n'); s.bytes_(f, o, end); return
            if a in s.lab:
                n = s.note.get(a)
                if n: f.write('\n' + ''.join(f'; {ln.strip()}\n' for ln in n.split('|')) + f'{s.lab[a]}:\n')
                else: f.write(('\n' if not s.lab[a].startswith('loc_') else '') + s.lab[a] + ':\n')
            if k == 1:
                op, n, m, x = t.ins[a]
                if (m, x) != mx: f.write(f'.a{8 if m else 16}\n.i{8 if x else 16}\n'); mx = (m, x)
                for q in range(a + 1, a + n):
                    if q in s.lab: f.write(f'{s.lab[q]} = * + {q - a}\n')
                r = s.operand(a, op, n, m, x)
                f.write(f'  {OPS[op][0]}{" " + r if r else ""}\n'); o += n
                if OPS[op][0] in ('rts', 'rtl', 'rti'): f.write('\n')
            elif o in s.asset:
                e, kd, nm = s.asset[o]
                if nm.startswith('SPC_Engine'):     # assembled from src/sound/ by build.py
                    f.write(f'  .word {e - o - 4},$0500  ; size, destination\n  .incbin "sound.bin"\n'); o = e; continue
                f.write(f'  .incbin "baserom.sfc",${o:05X},{e - o}  ; {kd}\n'); o = e
            elif o in s.tab:
                T = s.tab[o]
                for i in range(T['n']):
                    g = t.tent(a, T, i)
                    ok = g & 0x8000 and (g in s.lab or g in t.ins)
                    if T['kind'] == 2: f.write(f'  .word {".loword(" + s.ref(g) + ")" if ok else f"${g & 0xffff:04X}"}\n')
                    else: f.write(f'  .faraddr {s.ref(g) if ok else f"${g:06X}"}\n')
                o += T['n'] * T['kind']
            elif k == 3:
                e = o
                while e < end and s.kind[e] == 3 and s.rom[e] == s.rom[o]: e += 1
                f.write(f'\n  .res {e - o},${s.rom[o]:02X}  ; free space\n'); o = e
            else:
                e = o + 1
                while e < end and s.kind[e] == k and snes(e) not in s.lab and e != 0x7fb0: e += 1
                if k == 0: f.write(f'; {a:06X}: no direct reference found\n')
                if b >= 8 and e - o > 512: f.write(f'  .incbin "baserom.sfc",${o:05X},{e - o}\n')
                else: s.bytes_(f, o, e)
                o = e

def common(path):
    with open(path, 'w') as f:
        f.write('.ifndef COMMON_INC\nCOMMON_INC = 1\n; Generated from config/hardware.txt and config/ram.txt\n.p816\n.linecont +\n')
        for a, n in sorted(equates().items()): f.write(f'{n} = ${a:0{2 if a < 256 else 4 if a < 65536 else 6}X}\n')
        f.write('.endif\n')

def main():
    want = sys.argv[1:] or [v for v in TREES if have(v)]
    ref = Source('U'); sound.generate()
    os.makedirs(os.path.join(ROOT, 'src'), exist_ok=True)
    common(os.path.join(ROOT, 'src', 'common.inc'))
    for v in want:
        s = ref if v == 'U' else Source(v, ref)
        out = os.path.join(ROOT, 'src', v); s.emit(out)
        with open(os.path.join(out, 'main.asm'), 'w') as f:
            f.write(''.join(f'.include "bank_{b:02X}.asm"\n' for b in range(16)))
        print(v, 'ok', 'tables not placed: ' + ' '.join(s.missing) if s.missing else '')
if __name__ == '__main__': main()
