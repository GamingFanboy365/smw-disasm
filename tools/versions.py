"""Known ROM images, identified by SHA-1, and LoROM address helpers."""
import hashlib, os, sys
VERSIONS = {  # key: (sha1, description)
 'J':  ('f977afabf24ed269d86366209a460450bbc37e76', 'Japan'),
 'JC': ('84db8080746ed75b9174ffb59028ccd1fb9f4918', 'Japan, digital re-releases'),
 'U':  ('6b47bb75d16514b6a476aa0c73a683a2a4c18765', 'USA'),
 'UC': ('50a2312099ae7cdf7140e6e66ac0e0a44b9e4779', 'USA/Europe, digital re-releases'),
 'E0': ('56265120a74b55260ff7cacc00da1f21cbcb64f4', 'Europe'),
 'E1': ('46bf36be1c3a2ce9de7581323370bd2d891ad5a1', 'Europe, Rev 1'),
 'SS': ('06a6efc246c6fdb83efab1d402d61d2179a84494', 'Arcade (Nintendo Super System)'),
 'B':  ('6899b80730135075c71f42a0082591d1343f0305', 'Dump labelled "USA Beta 1990-10-25"'),
}
# A source tree covers a base image plus an optional near-identical variant.
TREES = {'J': 'JC', 'U': 'UC', 'E0': None, 'E1': None, 'SS': None, 'B': None}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROMDIR = os.path.join(ROOT, 'roms')

def load(v):
    p = os.path.join(ROMDIR, v + '.sfc')
    if not os.path.exists(p): sys.exit(f'missing {p}; run: python3 tools/import_roms.py <folder with your dumps>')
    d = open(p, 'rb').read()
    if hashlib.sha1(d).hexdigest() != VERSIONS[v][0]: sys.exit(f'{p}: wrong SHA-1')
    return d
def have(v): return os.path.exists(os.path.join(ROMDIR, v + '.sfc'))
def pc(a): return (a >> 16 & 0x7f) << 15 | a & 0x7fff
def snes(o): return o >> 15 << 16 | 0x8000 | o & 0x7fff
