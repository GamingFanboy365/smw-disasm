#!/usr/bin/env python3
"""Measure progress per version and refresh the tracker in README.md."""
import math, os, re, sys
from versions import *
from disasm import Source
# spare tables whose purpose is a guess from their values and place (docs/unused.md, "Data nothing reads")
LIKELY = {'Unused_' + x for x in '''TiltSteps TiltBossSlideSpeeds ConveyorSpriteXSteps ConveyorSpriteXStepsHigh YoshiSpitOutXSpeeds ChuckBouncePlayerXSpeeds
    EndingObjectSpacing Mode7PadSteps PadSteps OnOffFlip NetWaterClimbSpeeds ChaseSpeedLimits WallWalkerSideSteps KoopalingFlipBits
    YoshiSpitOutXSpeeds2'''.split()}
# the bytes listed in docs/unused.md as having no known use; any other unexplained byte counts as not accounted for
NO_USE = {bytes.fromhex(x) for x in ('ff011830', '7c00800000060001', 'f0eeec', '0cfcecdccc', '3054', '02030404040404040404',
                                     '0100ff00', '0a0e', '60a040d0d8c0c80cf4')}
def stray(s):
    n = o = 0
    while o < len(s.kind):
        if s.kind[o]: o += 1; continue
        e = o
        while e < len(s.kind) and not s.kind[e]: e += 1
        n += 0 if s.rom[o:e] in NO_USE else e - o; o = e
    return n
def measure(s):
    k = s.kind; n = 0x80000; c = [0]*8
    for x in k: c[x] += 1
    named = sum(1 for a in s.t.calls if a in s.t.ins and not s.lab.get(a, 'Sub_').startswith(('Sub_', 'loc_')))
    return dict(code=c[1], asset=c[2], table=c[4], doc=c[6], data=c[5], free=c[3], left=c[7], unk=c[0], stray=stray(s), likely=sum(n for _, n, nm, _ in s.plain if nm in LIKELY), dead=len(s.deadbytes),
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
    m = rows['U']
    known = lambda m: N - m['unk'] - m['data'] - m['likely']
    acc = lambda m: N - m['data'] - m['stray']
    bar = lambda x: '█'*math.floor(25*x/N) + '░'*(25 - math.floor(25*x/N))
    t = [f'**USA version: {F(acc(m))} accounted for, {F(known(m))} purpose known**', '', f'`{bar(acc(m))}` {F(acc(m))} accounted for', '', f'`{bar(known(m))}` {F(known(m))} purpose known', '',
         '| Version | Accounted for | Purpose known | Code | Parsed assets | Jump tables | Documented tables | Free space | Leftovers in free space | Purpose only likely | No known use | Named routines | Rebuilds exactly |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for v, m in rows.items():
        if m['data'] or m['stray']: print(f"{v}: {m['data']} bytes read by the game are not documented, {m['stray']} more are not in docs/unused.md", file=sys.stderr)
        nm = v + (f' / {TREES[v]}' if TREES[v] else '')
        t.append(f"| {nm} | **{F(acc(m))}** | **{F(known(m))}** | {P(m['code'])} | {P(m['asset'])} | {P(m['table'])} | {P(m['doc'])} | {P(m['free'])} | {P(m['left'])} | {m['likely']} bytes | {m['unk']} bytes | {m['named']}/{m['subs']} ({100*m['named']//m['subs']}%) | {chk(v)} |")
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
