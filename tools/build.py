#!/usr/bin/env python3
"""Assemble src/ with ca65/ld65 and compare every image with the original by SHA-1."""
import os, sys, subprocess, hashlib
from versions import *
B = os.path.join(ROOT, 'build')
def main():
    os.makedirs(B, exist_ok=True); cfg = os.path.join(B, 'lorom.cfg'); bad = 0
    with open(cfg, 'w') as f:
        f.write('MEMORY {\n' + ''.join(f'  B{b:02X}: start=${b:02X}8000,size=$8000,fill=yes;\n' for b in range(16)) + '}\nSEGMENTS {\n'
                + ''.join(f'  BANK{b:02X}: load=B{b:02X},type=ro;\n' for b in range(16)) + '}\n')
    for base, alt in TREES.items():
        if not have(base) or (sys.argv[1:] and base not in sys.argv[1:]): continue
        d = os.path.join(B, base); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'baserom.sfc'), 'wb').write(load(base))
        for v, fl in ((base, []), (alt, ['-D', 'REISSUE'])):
            if not v: continue
            o = os.path.join(d, v + '.o'); r = os.path.join(B, v + '.sfc')
            subprocess.run(['ca65', *fl, '-I', os.path.join(ROOT, 'src'), '-I', os.path.join(ROOT, 'src', base), '--bin-include-dir', d,
                            '-o', o, os.path.join(ROOT, 'src', base, 'main.asm')], check=True)
            subprocess.run(['ld65', '-C', cfg, '-o', r, o], check=True)
            ok = hashlib.sha1(open(r, 'rb').read()).hexdigest() == VERSIONS[v][0]; bad |= not ok
            print(f'{v:3} {"OK, identical to the original" if ok else "MISMATCH"}')
    sys.exit(bad)
if __name__ == '__main__': main()
