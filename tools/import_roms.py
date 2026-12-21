#!/usr/bin/env python3
"""Copy your own dumps into roms/ under the names the tools expect (matched by SHA-1)."""
import sys, os, hashlib
from versions import VERSIONS, ROMDIR
by = {s: v for v, (s, _) in VERSIONS.items()}
os.makedirs(ROMDIR, exist_ok=True)
for top in sys.argv[1:]:
    for d, _, fs in os.walk(top):
        for f in fs:
            p = os.path.join(d, f)
            if os.path.getsize(p) not in (0x80000, 0x80200): continue
            b = open(p, 'rb').read()[-0x80000:]
            v = by.get(hashlib.sha1(b).hexdigest())
            if v:
                open(os.path.join(ROMDIR, v + '.sfc'), 'wb').write(b); print(v, '<-', f)
