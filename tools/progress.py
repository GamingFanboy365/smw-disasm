#!/usr/bin/env python3
"""Measure progress per version and refresh the tracker in README.md."""
import math, os, re, sys
from versions import *
from disasm import Source
def measure(s):
    k = s.kind; n = 0x80000; c = [0]*8
    for x in k: c[x] += 1
    named = sum(1 for a in s.t.calls if a in s.t.ins and not s.lab.get(a, 'Sub_').startswith(('Sub_', 'loc_')))
    return dict(code=c[1], asset=c[2], table=c[4], doc=c[6], data=c[5], free=c[3], left=c[7], unk=c[0], dead=len(s.deadbytes),
                subs=sum(a in s.t.ins for a in s.t.calls), named=named, note=sum(1 for v in s.note.values() if v))
def chk(v):
    import hashlib
    for x in filter(None, (v, TREES[v])):
        f = os.path.join(ROOT, 'build', x + '.sfc')
        if not os.path.exists(f): return 'not built'
        if hashlib.sha1(open(f, 'rb').read()).hexdigest() != VERSIONS[x][0]: return '**no**'
    return 'yes'
def main():
    ref = Source('U'); rows = {}
    for v in TREES:
        if have(v): rows[v] = measure(ref if v == 'U' else Source(v, ref))
    N = 0x80000; P = lambda x: f'{100*x/N:.1f}%'
    F = lambda x: f'{math.floor(10000*x/N)/100:.2f}%'      # rounded down, so 100% means every byte
    m = rows['U']; ident = lambda m: m['code'] + m['asset'] + m['table'] + m['doc'] + m['free'] + m['left']
    pct = 100*ident(m)/N; bar = '█'*round(pct/4) + '░'*(25 - round(pct/4))
    t = [f'**USA version: {F(ident(m))} of the ROM identified**', '', f'`{bar}` {F(ident(m))}', '',
         '| Version | Identified | Code | Parsed assets | Jump tables | Documented tables | Free space | Leftovers in free space | Referenced, format not documented | Unexplained | Named routines | Rebuilds exactly |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for v, m in rows.items():
        nm = v + (f' / {TREES[v]}' if TREES[v] else '')
        t.append(f"| {nm} | **{F(ident(m))}** | {P(m['code'])} | {P(m['asset'])} | {P(m['table'])} | {P(m['doc'])} | {P(m['free'])} | {P(m['left'])} | {m['data']} bytes | {m['unk']} bytes | {m['named']}/{m['subs']} ({100*m['named']//m['subs']}%) | {chk(v)} |")
    spare = sum(n for _, n, nm, _ in ref.plain if nm.startswith('Unused_'))
    t += ['', f'{spare} of the USA bytes counted as documented tables are spare data that nothing reads (`Unused_` in the source).']
    import sound
    q = sound.Program(load('U')); calls = {v['@'] for a, (_, mn, _, v) in q.ins.items() if mn == 'call'}
    calls |= {q.word(0x0f90 + 2*i) for i in range(25)} - {0}
    nm = sum(not q.lab[a].startswith('Sub_') for a in calls); code = sum(x[0] for x in q.ins.values()); tb = sum(n * sound.KIND[k] for k, n, _ in q.tab.values())
    t += ['', f'**Sound program:** {100*(code+tb)/(q.end-q.base):.1f}% of its {q.end-q.base:,} bytes are code or known tables; {nm}/{len(calls)} routines named. Its bytes count as parsed assets above.']
    f = os.path.join(ROOT, 'README.md'); r = open(f).read()
    r = re.sub(r'(<!-- progress -->\n).*?(<!-- /progress -->)', lambda q: q[1] + '\n'.join(t) + '\n' + q[2], r, count=1, flags=re.S); assert t[0] in r; open(f, 'w').write(r)
    print('\n'.join(t))
if __name__ == '__main__': main()
